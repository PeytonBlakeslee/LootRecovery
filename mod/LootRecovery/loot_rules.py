"""Pure rules: what a pickup is, and where gathered pickups go. No game access."""
from __future__ import annotations

import math
from collections.abc import Callable, Iterator
from itertools import count

type Point = tuple[float, float, float]

GEAR = frozenset({"weapon", "shield", "grenade", "classmod", "relic"})
_GEAR_CLASSES = {
    "weapontypedefinition": "weapon",
    "turretweapontypedefinition": "weapon",
    "vehicleweapontypedefinition": "weapon",
    "buzzaxeweapontypedefinition": "weapon",
    "shielddefinition": "shield",
    "grenademoddefinition": "grenade",
    "classmoddefinition": "classmod",
    "crossdlcclassmoddefinition": "classmod",
    "artifactdefinition": "relic",
}

# Setting -> lowest GlobalsDefinition.EItemRarity.
RARITY_MIN = {"Any": 0, "Green+": 2, "Blue+": 3, "Purple+": 4, "Legendary+": 5}

# Matched against the InteractiveObjectDefinition an attached pickup sits on, e.g.
# gd_slotmachine.slotmachine, gd_ma_grinder.interactiveobjects.io_grinder, gd_nast_vending.io_*.
_MACHINE_TOKENS = ("slotmachine", "grinder", "vend")

# Ring layout, in unreal units.
FIRST_RING = 155.0
ITEM_SPACING = 60.0
MAX_RADIUS = 1000.0
HALF_ARC = math.radians(80)
HEIGHT = 40.0
STACK_HEIGHT = 30.0
MAX_STACK = 4
# How far apart items sharing a spot are put. Well within the space the player takes up.
PILE_RADIUS = 20.0
GOLDEN_ANGLE = math.pi * (3 - math.sqrt(5))
# Blocked slots in a row before giving up on a direction.
MAX_MISSES = 20


def classify(path: str, class_name: str, auto_pickup: bool) -> str | None:
    """Returns the filter category of an inventory definition, or None to leave it alone."""
    path, class_name = path.lower(), class_name.lower()
    if gear := _GEAR_CLASSES.get(class_name):
        return gear
    # ECHO logs and quest items must stay where the level designer put them.
    if class_name == "missionitemdefinition" or not path or "echo" in path:
        return None
    if class_name == "usablecustomizationitemdefinition":
        return "customization"
    if path.startswith("gd_ammodrops."):
        return "ammo"
    if any(token in path for token in ("currency", "torguetoken", "seraphcrystal")):
        return "currency"
    if auto_pickup or path.startswith("gd_buffdrinks.a_item.buffdrink_"):
        return "other"
    return None


def is_protected_source(class_name: str, definition_path: str) -> bool:
    """True if an actor holding an attached pickup is an NPC or a machine, not a container."""
    class_name, definition_path = class_name.lower(), definition_path.lower()
    return (
        "pawn" in class_name
        or "vendingmachine" in class_name
        or any(token in definition_path for token in _MACHINE_TOKENS)
    )


def _arc(facing: float, spacing: float, offset: float) -> Iterator[tuple[float, float]]:
    """Yields offsets in rings centred on `facing`, middle of each ring first."""
    radius = FIRST_RING
    while radius <= MAX_RADIUS:
        # Leave a full item width between the front and back arcs.
        extent = min(HALF_ARC, math.pi / 2 - spacing / (2 * radius))
        per_side = int(extent * radius / spacing - offset)
        for index in range(2 * per_side + 1):
            column = (index + 1) // 2 * (1 if index % 2 else -1)
            angle = facing + (column + offset) * spacing / radius
            yield math.cos(angle) * radius, math.sin(angle) * radius
        radius += spacing + 2.0


def slots(
    origin: Point, yaw: int, is_safe: Callable[[Point], bool], *, tps: bool = False, pile_size: int = 0,
) -> Iterator[Point]:
    """
    Endlessly yields places to put pickups: in front of the player, then behind, then stacked.

    Falls back to a pile where the player stands, which is always reachable, if nowhere else is safe.
    """
    x, y, z = origin
    facing = yaw * math.pi / 32768
    # In low gravity nearby bodies can scatter before reaching the floor.
    # Leave more space, start at waist height and stagger overflow layers.
    spacing = ITEM_SPACING
    if tps:
        # Open-ground capacities of the two wider layouts. Prefer one layer
        # over dropping a second wave onto loot that is still settling.
        if pile_size <= 290:
            spacing = 92.0
        elif pile_size <= 516:
            spacing = 74.0
    start_z = z if tps else z + HEIGHT
    for layer in count():
        # Never the same offset twice, so items sharing a spot don't start inside each other
        angle = layer * GOLDEN_ANGLE
        pile_x, pile_y = x + math.cos(angle) * PILE_RADIUS, y + math.sin(angle) * PILE_RADIUS
        base_x, base_y = (pile_x, pile_y) if layer > MAX_STACK else (x, y)
        height = start_z + min(layer, MAX_STACK) * STACK_HEIGHT
        found = False
        for direction in (facing, facing + math.pi):
            misses = 0
            for dx, dy in _arc(direction, spacing, 0.5 if tps and layer % 2 else 0.0):
                point = (base_x + dx, base_y + dy, height)
                if is_safe(point):
                    found, misses = True, 0
                    yield point
                elif (misses := misses + 1) >= MAX_MISSES:
                    break
        if not found:
            yield (pile_x, pile_y, z + HEIGHT - layer % 3 * PILE_RADIUS)
