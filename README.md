# Lever Torch

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/lever-torch"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

A torch that is secretly a lever.

![Torches on a brick wall around an open iron door. The two beside the door are lever torches: the left one, at rest, looks like any wall torch; the right one is pulled, swung upright, and holds the door open](screenshots/lever-torch-door.jpg)

## What it does

- **A lever, exactly**: placement, attachment, the click, the signal and the pull are vanilla's, inherited whole from the lever block. Anything a lever does, this does.
- **A torch, exactly**: while off it is the vanilla torch, pixel for pixel, in whichever placement it sits: upright on the floor, angled out from a wall, hanging from a ceiling.
- **The tell is the swing**: pulling it swings the torch over toward the way it faces, the way a lever's handle throws.
- **Lit either way**: it burns at a torch's light level in both states, so the light never gives the state away.

## Hangs from a slab

Vanilla will not hang a lever from the underside of a top slab, because that face is not at the block's edge. It is a flat face all the same, so here a lever hangs from it (the lever torch and vanilla's own lever alike), and on a Pandorical client the model lifts half a block to meet the slab rather than floating under it.

## Crafting

A lever and a torch, shapeless.

## For server owners

### Pandorical

Lever Torch runs server-side, and needs [Fabric API](https://modrinth.com/mod/fabric-api) and [Pandorical](https://github.com/fatlard1993/pandorical) there: the server will not load this mod without them. It registers its block and item models through Pandorical's content sync.

**The Pandorical mod must be installed client-side** to see the Lever Torch rendered as a torch. Without it the block still works (a connecting client can pull it and it still powers what it is wired to), but it does not render correctly. A lever hung from a slab is seen hanging at the block's ceiling line.

### Development

Installing and the art pipeline are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
