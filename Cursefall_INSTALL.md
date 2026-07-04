# Install and debug

## Play

Open `Cursefall.mcaddon` with Minecraft, then enable both Cursefall packs on the world.

## Develop

All editable Behavior Pack code is at the repository root. The complete Resource Pack
is under `resource_pack/`. Run `./build-addon.ps1` after editing; it replaces the single
`Cursefall.mcaddon` in this directory.

Minecraft Bedrock writes script diagnostics to:

`%APPDATA%\Minecraft Bedrock\logs\ContentLog*.txt`

Operator utilities:

- `/scriptevent cursefall:status`
- `/scriptevent cursefall:reroll`
- `/scriptevent cursefall:reset`
- `/scriptevent cursefall:activate 52`
- `/scriptevent cursefall:deactivate 52`
