"""Loot Recovery: bring the map's loot to you with one key press."""
from __future__ import annotations

from collections.abc import Iterator

from mods_base import (
    SETTINGS_DIR, BaseOption, ButtonOption, CoopSupport, EInputEvent, Game, GroupedOption,
    KeybindOption, KeybindType, build_mod,
)

from . import gather, options

__version__ = "2.6.0"
__author__ = "Peyton"

# Pressed, not released: the Enter that closes a menu or sends a chat message is let go of after
# the menu is gone, and would start a gather.
gather_key = KeybindType(
    "Gather All Loot", "Enter", gather.start,
    event_filter=EInputEvent.IE_Pressed,
    description="Bring all matching loot on the map to you. Single player or co-op host only.",
)


def reset(_button: ButtonOption) -> None:
    for option in options.ALL:
        option.value = option.default_value
    gather_key.key = gather_key.default_key
    mod.save_settings()
    try:
        # The menu doesn't redraw by itself, so the old values would stay on screen.
        from willow2_mod_menu.options_menu import latest_list

        if (page := latest_list()) is not None:
            page.Refresh()
    except (ImportError, AttributeError):
        pass  # A different mod menu.


reset_button = ButtonOption(
    "Reset to Defaults", on_press=reset,
    description="Put every Loot Recovery setting and the gather key back to default.",
)

mod = build_mod(
    name="Loot Recovery",
    author=__author__,
    version=__version__,
    description=(
        "Press one key to bring the map's loot to you, filtered by type and rarity. Nothing is"
        " created or picked up for you. Single player or co-op host only."
    ),
    supported_games=Game.BL2 | Game.TPS,
    coop_support=CoopSupport.HostOnly,
    settings_file=SETTINGS_DIR / "LootRecovery.json",
    keybinds=[gather_key],
    options=[*options.ALL, reset_button],
    hooks=[gather.track_own_drop],
    commands=[],
    on_disable=gather.disable,
)


def _display_options() -> Iterator[BaseOption]:
    """Groups the menu without nesting the settings file."""
    yield GroupedOption("Equipment", options.EQUIPMENT)
    yield GroupedOption("Ammo, Money and Health", options.RESOURCES)
    yield GroupedOption("General", [options.feedback, reset_button])
    yield GroupedOption("Keybinds", [KeybindOption.from_keybind(gather_key)])


mod.iter_display_options = _display_options
