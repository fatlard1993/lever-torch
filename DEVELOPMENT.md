# Lever Torch - Development Guide

For what the mod is and how it plays, see [README.md](README.md).

## Installation

Install server-side alongside its declared dependencies (see `fabric.mod.json`); connecting clients need only Pandorical. Version targets live in `gradle.properties` (Minecraft, loader, Fabric API) and `fabric.mod.json` (Java).

## Art

`generate_icon.py` and `generate_textures.py` cut the mod's icon and item sprite out of the vanilla jar. `generate_hung_models.py` writes the models for a lever hung from a top slab: the ceiling models lifted eight pixels, one per facing and state, for the lever torch and for vanilla's lever (read from the jar, written into the `minecraft` namespace). All three are deterministic; re-run them after a Minecraft version bump.
