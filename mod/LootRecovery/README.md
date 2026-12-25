# Loot Recovery 2.6.1

Press one key and the loot scattered around the map comes to you, in Borderlands 2 and Borderlands: The Pre-Sequel.

## Install

You need the [Willow2 Mod Manager](https://bl-sdk.github.io/willow2-mod-db/) for your game.

1. Close the game.
2. If you have an older version, delete the `LootRecovery` folder and `LootRecovery.sdkmod` from `sdk_mods`, whichever you have. Your settings are stored separately and are kept.
3. Download **one** of these from the [Releases page](https://github.com/PeytonBlakeslee/LootRecovery/releases). Both contain the same mod:
   - **`LootRecovery.sdkmod`** (recommended): put the file in the game's `sdk_mods` folder. Do not unzip it.
   - **ZIP**, the folder version: extract it into `sdk_mods`, so that `sdk_mods/LootRecovery/__init__.py` exists.
4. Start the game and open the Mods menu. Enable Loot Recovery if it isn't already.

Do not install both: the game would only load the folder. Versions before 2.6.0 only come as a ZIP. GitHub's own "Source code" downloads can't be installed.

To uninstall, close the game and delete `LootRecovery.sdkmod` or the `LootRecovery` folder from `sdk_mods`.

It only moves loot that already exists. It doesn't create items, open chests or pick anything up for you.

## Use

Press **Enter**. Loot lands in front of you, closest first, with container loot behind it. In The Pre-Sequel, gathered loot passes through other loot and is spread wider, so big piles shouldn't fly apart in low gravity.

- **In the air:** it starts when you land, and gives up after 15 seconds.
- **In a vehicle:** get out first.
- **In a menu, chat or the console:** the key does nothing.
- **In co-op:** only the host can gather.

## Settings

| Setting | Default | What it does |
| --- | --- | --- |
| Gather All Loot | Enter | The key. |
| Minimum Gear Rarity | Any | Leaves gear below this rarity where it is. E-Tech counts as the rarity the game gives it, below legendary. |
| Weapons, Shields, Grenade Mods, Class Mods, Relics / Oz Kits | On | Which gear to gather. |
| Customizations | On | Skins and heads. Ignores the rarity setting. |
| Teleport Container Gear | Off | Also takes gear and customizations still sitting in opened containers. |
| Teleport My Dropped Gear | On | Turn off to leave gear you threw away. |
| Ammo, money and currencies, health and consumables | On | Also taken out of opened containers. |
| Show Messages | On | Shows the result on screen. |
| Reset to Defaults | | Resets everything, including the key. |

Mission items, ECHO logs, items with a price, and anything held by an NPC, slot machine, vending machine or the Grinder are always left alone.

## Good to know

- Loot is kept out of walls and off ledges where the game can tell. If no spot nearby is safe, it is piled up where you stand. Moving platforms and unusual terrain may still fool it, so avoid gathering valuable loot on tiny ledges.
- Gear that has already fallen out of a container counts as normal loot.

## If something goes wrong

- **"No matching loot found":** check the filters and the minimum rarity.
- **Nothing happens at all:** check that the mod is enabled, the key is set and no menu is open.
- **Anything else:** [Report it](https://github.com/PeytonBlakeslee/LootRecovery/issues) with the game, what you did, whether you were alone or in co-op, and the matching lines from `Binaries/Win32/Plugins/unrealsdk.log`. Remove personal names and paths first.

## Compatibility

Borderlands 2 and Borderlands: The Pre-Sequel on Windows, in single player. In co-op only the host can gather, and everyone's loot moves. Co-op is untested. Proton and Wine are untested.
