# Changelog

## 2.6.1

In The Pre-Sequel, gathered loot no longer collides with other loot, starts at rest and is spread wider, so big piles shouldn't fly apart in low gravity. If you're standing inside scenery where walls can't be checked, loot now goes to your feet, never through a wall.

## 2.6.0

Changes since 1.0.0.

A rewrite for Borderlands 2 and The Pre-Sequel. Your settings and key are kept.

### Install
- Available as a single `LootRecovery.sdkmod` file, or as a ZIP with the mod's folder. Use only one. **Delete the old `sdk_mods/LootRecovery` folder first**, or the game may keep loading the old version.

### New
- The Pre-Sequel is supported.
- A setting for skins and heads.
- On-screen messages are on by default, and explain why nothing happened.

### Fixed
- Slot machines, vending machines and the Grinder are now really left alone.
- Pressing Enter in a menu, the chat or the console no longer starts a gather.
- Leaving your own dropped gear also covers weapons thrown with the hotkey.
- "Legendary+" no longer lets E-Tech gear through.
- One item that can't be moved no longer stops the whole gather, and container loot that fails to move is put back.
- Loot the game has switched off, such as a prize still being revealed, is skipped.

### Changed
- Loot is no longer placed inside walls or past ledges when the game can detect them. If there is no safe spot, it is piled up where you stand, with every item in its own place.
- Large amounts of loot land in a compact group.
- Gathering is spread over frames, so it doesn't cause a hitch. The mod does nothing per frame otherwise.
- "Exclude My Dropped Gear" is now "Teleport My Dropped Gear", with the same saved choice.
- Bones, Torgue Tokens and similar currencies follow the money setting.

## 1.0.0

See the [release notes](https://github.com/PeytonBlakeslee/LootRecovery/releases/tag/v1.0.0).
