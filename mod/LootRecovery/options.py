"""Settings. Identifiers are the keys in LootRecovery.json; never rename them."""
from __future__ import annotations

from mods_base import BoolOption, Game, SpinnerOption

from .loot_rules import RARITY_MIN

IS_TPS = Game.get_current() is Game.TPS


class InvertedBoolOption(BoolOption):
    """Shows "Teleport X" while the settings file keeps the original "Exclude X" key."""

    def _to_json(self) -> bool:
        return not self.value

    def _from_json(self, value: object) -> None:
        super()._from_json(value)
        self.value = not self.value


weapons = BoolOption("Weapons", True, description="Gather weapons.")
shields = BoolOption("Shields", True, description="Gather shields.")
grenades = BoolOption("Grenade Mods", True, description="Gather grenade mods.")
class_mods = BoolOption("Class Mods", True, description="Gather class mods.")
relics = BoolOption(
    "Relics", True,
    display_name="Oz Kits" if IS_TPS else "Relics",
    description="Gather Oz Kits." if IS_TPS else "Gather relics.",
)
customizations = BoolOption(
    "Teleport Customizations", True,
    display_name="Customizations",
    description="Gather character skins, heads and vehicle skins. The rarity filter does not apply.",
)
ammo = BoolOption("Ammo", True, description="Gather ammo and grenades.")
currency = BoolOption(
    "Money and Currencies", True,
    display_name="Money and Moonstones" if IS_TPS else "Money and Currencies",
    description=(
        "Gather cash and Moonstones." if IS_TPS
        else "Gather cash, Eridium, Torgue Tokens and Seraph Crystals."
    ),
)
consumables = BoolOption(
    "Health and Consumables", True,
    description="Gather health, oxygen and similar drops." if IS_TPS
    else "Gather health vials and similar drops.",
)
rarity = SpinnerOption(
    "Minimum Gear Rarity", "Any", list(RARITY_MIN),
    description=(
        "Leave gear below this rarity where it is. Only affects weapons, shields, grenade mods,"
        " class mods and " + ("Oz Kits." if IS_TPS else "relics.")
    ),
)
containers = BoolOption(
    "Include Spawned Container Loot", False,
    display_name="Teleport Container Gear",
    description=(
        "Also take gear and customizations still sitting in opened chests and lockers. Slot"
        " machines, vending machines, " + ("the Grinder " if IS_TPS else "") + "and NPCs are"
        " always left alone."
    ),
)
own_drops = InvertedBoolOption(
    "Exclude My Dropped Gear", True,
    display_name="Teleport My Dropped Gear",
    description="Turn off to leave gear you threw out of your own inventory where it is.",
)
feedback = BoolOption(
    "Show Teleport Feedback", True,
    display_name="Show Messages",
    description="Show a short on-screen message with the result of each gather.",
)

BY_CATEGORY = {
    "weapon": weapons, "shield": shields, "grenade": grenades, "classmod": class_mods,
    "relic": relics, "customization": customizations, "ammo": ammo, "currency": currency,
    "other": consumables,
}
EQUIPMENT = [rarity, weapons, shields, grenades, class_mods, relics, customizations,
             containers, own_drops]
RESOURCES = [ammo, currency, consumables]
ALL = [feedback, *EQUIPMENT, *RESOURCES]
