![Loot Recovery](assets/banner.svg)

[![Latest release](https://img.shields.io/github/v/release/PeytonBlakeslee/LootRecovery?label=release)](https://github.com/PeytonBlakeslee/LootRecovery/releases/latest) ![Games: Borderlands 2 and The Pre-Sequel](https://img.shields.io/badge/games-BL2%20%7C%20TPS-orange) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Press one key and the loot scattered around the map comes to you, in Borderlands 2 and Borderlands: The Pre-Sequel.

**[Download](https://github.com/PeytonBlakeslee/LootRecovery/releases/latest)** · [Installation](#installation) · [User guide](mod/LootRecovery/README.md) · [Report a problem](https://github.com/PeytonBlakeslee/LootRecovery/issues)

## Features

- One key (default **Enter**) brings the loot on the map to you.
- Filter by item type and rarity, and choose whether to include opened chests and gear you dropped.
- Puts loot on solid ground in sight of you where the game can tell, not in walls or over ledges.
- In The Pre-Sequel, gathered loot doesn't knock other loot around, so big piles shouldn't fly apart in low gravity.
- Leaves slot machines, vending machines, the Grinder, NPCs, mission items and ECHO logs alone.

It only moves loot that already exists. It never creates items or picks them up for you.

## Installation

You need the [Willow2 Mod Manager](https://bl-sdk.github.io/willow2-mod-db/) for your game.

1. Close the game.
2. If you have an older version, delete the `LootRecovery` folder and `LootRecovery.sdkmod` from `sdk_mods`, whichever you have. Your settings are stored separately and are kept.
3. Download **one** of these from the [Releases page](https://github.com/PeytonBlakeslee/LootRecovery/releases). Both contain the same mod:
   - **`LootRecovery.sdkmod`** (recommended): put the file in the game's `sdk_mods` folder. Do not unzip it.
   - **ZIP**, the folder version: extract it into `sdk_mods`, so that `sdk_mods/LootRecovery/__init__.py` exists.
4. Start the game and open the Mods menu. Enable Loot Recovery if it isn't already.

Do not install both: the game would only load the folder. Versions before 2.6.0 only come as a ZIP. GitHub's own "Source code" downloads can't be installed.

## Main settings

| Setting | Default | What it does |
| --- | --- | --- |
| Gather All Loot | Enter | The key. |
| Gear, customizations and resources | On | Which kinds of loot to bring. |
| Minimum Gear Rarity | Any | Leaves gear below this rarity where it is. |
| Teleport Container Gear | Off | Also takes gear still sitting in opened containers. |
| Teleport My Dropped Gear | On | Turn off to leave gear you threw away. |

The [user guide](mod/LootRecovery/README.md) explains every setting and what to do when something goes wrong.

## Compatibility

Borderlands 2 and Borderlands: The Pre-Sequel on Windows, in single player. In co-op only the host can gather, and everyone's loot moves. Co-op is untested. Proton and Wine are untested.

## More

[User guide](mod/LootRecovery/README.md) · [Changelog](CHANGELOG.md) · [Report a problem](https://github.com/PeytonBlakeslee/LootRecovery/issues) · [MIT license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)

This is an unofficial mod, not affiliated with Gearbox or 2K.

<details>
<summary>Other mods for Borderlands 2 and The Pre-Sequel</summary>

- [Auto Pickup](https://github.com/PeytonBlakeslee/AutoPickup)
- [Controller Deadzone Control](https://github.com/PeytonBlakeslee/ControllerDeadzone)
- [Controller Manager](https://github.com/PeytonBlakeslee/ControllerManager)
- [No Warp Tunnel](https://github.com/PeytonBlakeslee/NoWarpTunnel)
- [OmniMovement](https://github.com/PeytonBlakeslee/OmniMovement)

</details>