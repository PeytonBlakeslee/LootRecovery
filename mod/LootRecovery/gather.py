"""
Moves existing pickups to the player. Never creates, collects or destroys anything.

Beware: the engine silently ignores calls from Python to natives with an index, `native(123)` in the
decompiled source, e.g. FastTrace, Trace, SetBase and Destroy. They do nothing and return zero. Call
a script function that uses them instead.
"""
from __future__ import annotations

import math
import time
import traceback
from collections import deque
from collections.abc import Callable, Iterator
from typing import Any

import unrealsdk
from mods_base import get_pc, hook
from unrealsdk import logging
from unrealsdk.hooks import Type
from unrealsdk.unreal import BoundFunction, UObject, WeakPointer, WrappedStruct

from . import options
from .loot_rules import GEAR, RARITY_MIN, Point, classify, is_protected_source, slots

NM_STANDALONE, NM_LISTEN_SERVER = 0, 2
PHYS_WALKING = 1
RBCC_WILLOW_PICKUP = 24  # The collision channel all loot is in.
THROWN_BY_PLAYER = 5  # WillowInventory.ItemLocation

LANDING_TIMEOUT = 15.0
COOLDOWN = 0.5
# Work per frame. Waking rigid bodies is what costs, so cap the count as well as the time.
FRAME_BUDGET = 0.0015
MAX_MOVES_PER_FRAME = 4 if options.IS_TPS else 8
MAX_FAILURES = 3
# Follow the player if they have moved this far since the layout was planned.
REPLAN_DISTANCE = 250.0
FLOOR_DEPTH = 300.0
HEAD_HEIGHT = 60.0  # Above the middle of the body.


def log_error(what: str) -> None:
    logging.error(f"[LootRecovery] {what}\n{traceback.format_exc()}")


def notify(pc: UObject, message: str) -> None:
    if options.feedback.value:
        pc.ShowInGameNotification_Internal(f"Loot Recovery: {message}", 2.5)


def to_vector(point: Point) -> WrappedStruct:
    return unrealsdk.make_struct("Vector", X=point[0], Y=point[1], Z=point[2])


def to_point(vector: WrappedStruct) -> Point:
    return vector.X, vector.Y, vector.Z


# ----- Gear the local player threw away ----------------------------------------------------------

# Inventory address -> weak pointer. The engine clears the pickup's Instigator, so the throw itself
# is the only moment ownership is known.
_own_drops: dict[int, WeakPointer] = {}


# Inventory screen, and the throw weapon hotkey, respectively.
@hook("WillowGame.WillowPawn:TossSpecificItem", Type.POST)
@hook("WillowGame.WillowPawn:TossInventory", Type.POST)
def track_own_drop(pawn: UObject, args: WrappedStruct, _ret: Any, func: BoundFunction) -> None:
    pc = get_pc(possibly_loading=True)
    if pc is None or pawn != pc.GetInventoryPawn():  # Not .Pawn, that's the car while driving.
        return
    inventory = args.Item if func.func.Name == "TossSpecificItem" else args.Inv
    if inventory is None:
        return
    if len(_own_drops) >= 256:
        for address in [a for a, ref in _own_drops.items() if ref() is None]:
            del _own_drops[address]
    _own_drops[inventory._get_address()] = WeakPointer(inventory)


def is_own_drop(inventory: UObject, solo: bool) -> bool:
    ref = _own_drops.get(inventory._get_address())
    if ref is not None and ref() is not None:
        return True
    # Covers gear thrown before the mod was enabled. In co-op this could be anyone's.
    return solo and inventory.ItemLocation == THROWN_BY_PLAYER


# ----- Gathering ---------------------------------------------------------------------------------


def floor_probe(pawn: UObject, origin: Point) -> Callable[[Point], bool]:
    """
    Returns a check that a point is in sight of the player and has ground under it.

    Traces start at the middle of the body, or at the head if the middle is inside some scenery. If
    both are, no point can be trusted, so all are refused and the loot goes to their feet.

    Finding no ground below the player is fine: they may be leaning over a ledge, or be on something
    the trace ignores. The points around them still need ground, or the loot goes to their feet.
    """
    x, y, z = origin

    def is_clear(end: Point, begin: WrappedStruct) -> bool:
        # Returns the end, or where the world was hit on the way there.
        *_, hit = pawn.TraceCameraLocation(pawn, begin, to_vector(end))
        return math.dist(end, to_point(hit)) < 1

    for height in (0, HEAD_HEIGHT):
        start = to_vector((x, y, z + height))
        if is_clear((x, y, z + height + 5), start):
            break
    else:
        logging.info("[LootRecovery] can't check for walls and ledges here, inside scenery")
        return lambda _: False

    if is_clear((x, y, z - FLOOR_DEPTH), start):
        logging.info(f"[LootRecovery] no ground seen below the player, standing on {pawn.Base}")

    def is_safe(point: Point) -> bool:
        px, py, pz = point
        return is_clear(point, start) and not is_clear((px, py, pz - FLOOR_DEPTH), to_vector(point))

    return is_safe


def calm(pickup: UObject) -> None:
    """
    Stops a pickup from being flung away, which in low gravity can carry it out of reach.

    Loot landing on or inside other loot gets pushed apart, harder the more there is of it. Gathered
    loot passes through other loot instead. It still collides with the world, and starts at rest.
    """
    body = pickup.CollisionComponent
    if body is None:
        return
    try:
        body.SetRBCollidesWithChannel(RBCC_WILLOW_PICKUP, False)
        zero = to_vector((0.0, 0.0, 0.0))
        body.SetRBLinearVelocity(zero)
        body.SetRBAngularVelocity(zero)
    except (AttributeError, RuntimeError, TypeError, ValueError):
        pass  # An unusual pickup can still fall normally.


class Gather:
    """One press of the gather key. Everything it knows is dropped when it ends."""

    def __init__(self, pc: UObject, pawn: UObject) -> None:
        self.world = WeakPointer(pc.WorldInfo)
        self.pawn = WeakPointer(pawn)
        self.solo = pc.WorldInfo.NetMode == NM_STANDALONE
        # None until the player is on the ground and the first batch starts.
        self.queue: deque[WeakPointer] | None = None
        # Container loot waits here until all loose loot has taken the closest slots.
        self.attached: deque[WeakPointer] = deque()
        self.loose_done = False
        self.categories: dict[int, str | None] = {}
        self.rarities: dict[int, int] = {}
        self.globals: UObject = pc.GetWillowGlobals()
        self.origin: Point = (0.0, 0.0, 0.0)
        self.slots: Iterator[Point] | None = None
        self.deadline = 0.0
        self.moved = 0
        self.failed = 0

    def step(self, pc: UObject) -> bool:
        """Does one frame of work. Returns True once finished."""
        pawn = pc.Pawn
        if pawn is None or pawn != self.pawn() or pc.WorldInfo != self.world():
            return True  # Travelled, died or got in a vehicle.

        now = time.perf_counter()
        if self.deadline and now >= self.deadline:
            return True
        if pawn.Physics != PHYS_WALKING:
            self.deadline = self.deadline or now + LANDING_TIMEOUT
            return False
        self.deadline = 0.0

        if self.queue is None:
            self.queue = deque(WeakPointer(p) for p in self.globals.PickupList)
        self.plan(pawn)

        frame_end = time.perf_counter() + FRAME_BUDGET
        moves_left = MAX_MOVES_PER_FRAME
        while True:
            if not self.queue:
                if self.loose_done or not self.attached:
                    return True
                self.queue, self.loose_done = self.attached, True
            moves_left -= self.process(self.queue.popleft())
            if self.failed >= MAX_FAILURES:
                return True
            if moves_left <= 0 or time.perf_counter() >= frame_end:
                return False

    def process(self, ref: WeakPointer) -> bool:
        """Handles one pickup. Returns True if it was moved, or at least tried to be."""
        pickup = ref()
        if pickup is None or not self.wants(pickup):
            return False
        if pickup.bIsPickupAttachedToSomething and not self.loose_done:
            self.attached.append(ref)
            return False
        if self.move(pickup, next(self.slots)):
            self.moved += 1
        else:
            self.failed += 1
        return True

    def plan(self, pawn: UObject) -> None:
        """Lays out slots around the player, again if they've since walked away."""
        here = to_point(pawn.Location)
        if self.slots is not None and sum(
            (a - b) ** 2 for a, b in zip(here, self.origin, strict=True)
        ) < REPLAN_DISTANCE**2:
            return
        self.origin = here
        # Once loose loot is done, the queue is the container loot
        left = len(self.queue) + (0 if self.loose_done else len(self.attached))
        self.slots = slots(
            here, pawn.Rotation.Yaw, floor_probe(pawn, here), tps=options.IS_TPS, pile_size=left,
        )

    def category(self, definition: UObject) -> str | None:
        address = definition._get_address()
        if address not in self.categories:
            self.categories[address] = classify(
                definition._path_name(), definition.Class.Name, definition.bAutomaticallyPickup,
            )
        return self.categories[address]

    def rarity(self, level: int) -> int:
        """
        Asks the game which rarity (EItemRarity) a level belongs to.

        Levels aren't in order, E-Tech is 6 while the first legendaries are 5.
        """
        if level not in self.rarities:
            # Levels added by other mods are unknown (0) to the game, go by the number instead.
            rarity = self.globals.GetGlobalsDefinition().GetRarityForLevel(level)
            self.rarities[level] = int(rarity) or level
        return self.rarities[level]

    def wants(self, pickup: UObject) -> bool:
        """Checks a pickup against the filters. Runs right before the move, so it's never stale."""
        if (
            pickup.bDeleteMe
            or not pickup.bPickupable  # Scripted: machine still spinning, mission not ready...
            or pickup.bIsMissionItem
            or pickup.bIsMissionDirector
            or pickup.bCostsToPickUp
            or pickup.WorldInfo != self.world()
        ):
            return False
        definition = pickup.GetPickupableInventoryDefinition()
        category = None if definition is None else self.category(definition)
        if category is None or not options.BY_CATEGORY[category].value:
            return False

        is_gear = category in GEAR
        minimum = RARITY_MIN[options.rarity.value]
        if is_gear and minimum and self.rarity(pickup.InventoryRarityLevel) < minimum:
            return False
        attached = pickup.bIsPickupAttachedToSomething
        if is_gear or category == "customization":
            if attached and not options.containers.value:
                return False
            if not options.own_drops.value:
                inventory = pickup.GetPickupableInventory()
                if inventory is None or is_own_drop(inventory, self.solo):
                    return False
        return not (attached and self.is_protected(pickup))

    @staticmethod
    def is_protected(pickup: UObject) -> bool:
        base = pickup.Base
        if base is None:
            return True  # Couldn't be put back if the move failed.
        for actor in (base, base.Owner, pickup.Owner):
            if actor is None:
                continue
            definition = getattr(actor, "InteractiveObjectDefinition", None)
            path = "" if definition is None else definition._path_name()
            if is_protected_source(actor.Class.Name, path):
                return True
        return False

    @staticmethod
    def move(pickup: UObject, target: Point) -> bool:
        old_location = to_point(pickup.Location)
        attached = pickup.bIsPickupAttachedToSomething
        base, bone = pickup.Base, pickup.BaseBoneName
        try:
            pickup.bIsPickupAttachedToSomething = False
            pickup.Location = to_vector(target)
            # The same two calls the game makes for a fresh drop, so it falls and settles normally.
            # Starting to fall is also what detaches it from its container.
            pickup.AdjustPickupPhysicsAndCollisionForBeingDropped()
            pickup.InitializePickupForRBPhysics()
            if options.IS_TPS:
                calm(pickup)
            pickup.bPickupAtRest = False
            pickup.bForceNetUpdate = True
            pickup.bNetDirty = True
        except Exception:  # noqa: BLE001 - must put the pickup back whatever went wrong
            log_error("moving a pickup failed, putting it back")
        else:
            return True
        try:
            if attached:
                pickup.AttachPickupToWorldBody(base, bone)
            pickup.Location = to_vector(old_location)
            if not attached:
                pickup.AdjustPickupPhysicsAndCollisionForBeingDropped()
                pickup.InitializePickupForRBPhysics()
        except Exception:  # noqa: BLE001
            log_error("putting a pickup back failed")
        return False

    def result(self) -> str:
        if self.failed:
            return f"gathered {self.moved}, but {self.failed} could not be moved"
        if self.queue is None:
            return "cancelled"
        if not self.moved:
            return "no matching loot found"
        return f"gathered {self.moved} item{'' if self.moved == 1 else 's'}"


_current: Gather | None = None
_ready_at = 0.0


def in_menu(pc: UObject) -> bool:
    """True if the key press was meant for a menu or the chat box, not the game."""
    chat = pc.TextChatMovie
    return pc.bIsTyping or not pc.CanShowPauseMenu() or (chat is not None and chat.bCaptureInput)


def start() -> None:
    """Keybind callback."""
    global _current
    pc = get_pc(possibly_loading=True)
    if _current is not None or time.perf_counter() < _ready_at or pc is None:
        return
    try:
        pawn = pc.Pawn
        if pawn is None or in_menu(pc):
            return
        if pc.WorldInfo.NetMode not in (NM_STANDALONE, NM_LISTEN_SERVER):
            notify(pc, "only the host can gather loot")
            return
        if "vehicle" in pawn.Class.Name.lower():
            notify(pc, "leave the vehicle first")
            return
        if pawn.Physics != PHYS_WALKING:
            notify(pc, "gathering when you land")
        _current = Gather(pc, pawn)
        on_tick.enable()
    except Exception:  # noqa: BLE001 - never let an error escape into the game's input handling
        log_error("could not start gathering")
        stop()


# Only hooked while a gather is running, so the mod costs nothing the rest of the time.
@hook("WillowGame.WillowPlayerController:PlayerTick", Type.PRE)
def on_tick(pc: UObject, _args: WrappedStruct, _ret: Any, _func: BoundFunction) -> None:
    if _current is None or pc != get_pc(possibly_loading=True):
        return
    try:
        if not _current.step(pc):
            return
        message = _current.result()
        travelled = pc.WorldInfo != _current.world()
        stop()
        logging.info(f"[LootRecovery] {message}")
        if not travelled:
            notify(pc, message)
    except Exception:  # noqa: BLE001
        log_error("gathering stopped")
        stop()


def stop() -> None:
    """Ends the running gather, if any. Loot already moved stays where it is."""
    global _current, _ready_at
    _current = None
    _ready_at = time.perf_counter() + COOLDOWN
    on_tick.disable()


def disable() -> None:
    stop()
    _own_drops.clear()
