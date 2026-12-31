<div align="center">
  <img src="assets/logos/logo-1024x1024-transparent.png" alt="RouterLib logo" width="200" />
  <h1>RouterLib</h1>
  <img src="assets/banners/tagline.png" alt="Tagline" width="700" />
  <p>RouterLib is a Minecraft library for Minecraft item state and enchant indicators. All in the form of <b>a simple resource pack</b>.</p>
</div>

> RouterLib is **still in beta**, contents of this page are not to be taken as a gurantee and are subject to change.

## Why RouterLib?
One word: **compatibility**.

Minecraft has packs called "Indicator Packs" that change how an item looks based on its state or enchantments.
- For example: [Mace Enchant Indicator - Breach and Density](https://modrinth.com/resourcepack/mace-enchant-indicator) turns the mace blue when it has breach and red when it has density.

Indicator Packs are completely Vanilla but when two packs change how the same item is chosen, only the top one works.

With RouterLib, Indicator Packs only carry textures and thus the code doesn't conflict and both work cleanly as long as both packs target different enchantments or states' textures.

As a result, packs that require RouterLib would never conflict with each other.

## Install
1. Download RouterLib and an Official Item Indicator pack.
2. Enable both, with RouterLib **below** the indicator pack.

# For Developers

## What it is
Simply put, RouterLib is a library that rewrites Minecraft's code about weapon states and routes it to its dependents (in search of textures).

Think of this as a railway system. RouterLib is the railway track and its dependents are the trains. Similarly, RouterLib provides the foundation and routing logic while its dependents give the textures that will show based on the relevant weapon state.

## How it works
![How RouterLib works diagram](assets/diagrams/how-routerlib-works.png)

## Why RouterLib
One word, compatibility. Item and enchant state packs have existed for a long while, but RouterLib fixes something that has never been fixed before.[^1] Their compatibility, it was always one or the other.
  
If you had two packs that show different textures based on the state of the same item, only the one on top would work, the one below wouldn't. This is because their code interferes with each other and Minecraft only uses the top pack's code. So we fixed it, all code lives on RouterLib, the other pack only carries the textures.

RouterLib was originally built to fix this issue for PrecisionZero's Combat Indicator series, but I thought of making it public, for other developers to base on it.

### And it Actually Works
Being the owner of **Mace Enchant Indicator - Breach and Density** I always told my users that the pack was *"Not compatible with texture packs or mods that change the shape of the mace (3D maces, short maces, etc.)"*.[^2]

But testing with RouterLib proved that wrong. With it I successfully managed to run **Mace Enchant Indicator - Breach and Density** with a custom small mace pack, and it worked. The small mace showed whether or not Mace Enchant Indicator was present, as long as RouterLib was preset at the very bottom of the active pack list.

[^1]: As per my knowledge as of 31 December 2026
[^2]: As of 31 December 2026, at the bottom of the pack's Modrinth or CurseForge page the notice is visible
