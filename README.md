<div align="center">
  <img src="assets/logos/logo-1024x1024-transparent.png" alt="RouterLib logo" width="200" />
  <h1>RouterLib</h1>
  <img src="assets/banners/tagline.png" alt="Tagline" width="700" />
  <p>RouterLib is a Minecraft library for item state and enchant indicators, all in the form of <b>a simple resource pack</b>.</p>
</div>

<p align="center">
  <a href="./DEPENDENTS.md"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FPZStudios%2FRouterLib%2Fmain%2Fdependents%2Fcount.json&amp;style=for-the-badge&amp;logo=minecraft&amp;logoColor=white" alt="Dependents"></a>
  <a href="MODRINTH_URL"><img src="https://img.shields.io/modrinth/dt/PROJECT_ID?style=for-the-badge&amp;logo=modrinth&amp;logoColor=white" alt="Modrinth Downloads"></a>
  <a href="CURSEFORGE_URL"><img src="https://img.shields.io/curseforge/dt/PROJECT_ID?style=for-the-badge&amp;logo=curseforge&amp;logoColor=white" alt="CurseForge Downloads"></a>
  <a href="https://github.com/PZStudios/RouterLib/releases"><img src="https://img.shields.io/github/v/release/PZStudios/RouterLib?style=for-the-badge&amp;logo=github&amp;logoColor=white" alt="Latest Version"></a>
</p>

<p align="center">
  <a href="https://github.com/PZStudios/RouterLib/stargazers"><img src="https://img.shields.io/github/stars/PZStudios/RouterLib?style=for-the-badge&amp;logo=github&amp;logoColor=white" alt="Stars"></a>
  <a href="https://github.com/PZStudios/RouterLib/commits/main"><img src="https://img.shields.io/github/commit-activity/t/PZStudios/RouterLib?style=for-the-badge&amp;logo=git&amp;logoColor=white&amp;label=Commits" alt="Commits"></a>
  <a href="DISCORD_INVITE"><img src="https://img.shields.io/badge/Discord-Join%20Server-5865F2?style=for-the-badge&amp;logo=discord&amp;logoColor=white" alt="Discord"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/PZStudios/RouterLib?style=for-the-badge&amp;logo=github&amp;logoColor=white" alt="Licence"></a>
</p>

> RouterLib is **still in beta**. The contents of this page are not to be taken as a guarantee and are subject to change.

## Why RouterLib?
One word: **compatibility**.

Minecraft has packs called "Indicator Packs" that change how an item looks based on its state or enchantments.
- For example: [Mace Enchant Indicator - Breach and Density](https://modrinth.com/resourcepack/mace-enchant-indicator) turns the mace blue when it has Breach and red when it has Density.

Indicator Packs are completely Vanilla, but when two packs change how the same item is chosen, only the top one works.

With RouterLib, Indicator Packs only carry textures. Thus, the code doesn't conflict and both work cleanly, as long as the packs' textures target different enchantments or states.

As a result, packs that require RouterLib don't conflict with each other this way.

## Install
1. Download RouterLib and an Official Item Indicator pack.
2. Enable both, with RouterLib **below** the indicator pack.

# For Developers

## What it is
Simply put, RouterLib is a library that changes what item definitions Minecraft uses and routes the game to RouterLib's dependents (in search of textures for those item definitions once conditions are met).

Think of this as a railway system. RouterLib is the railway track and its dependents are the trains. Similarly, RouterLib provides the foundation and routing logic, while its dependents give the textures that will show based on the relevant weapon state.

## How it works
![How RouterLib works diagram](assets/diagrams/how-routerlib-works.png)

## Why RouterLib
Item and enchant state packs have existed for a long while, but RouterLib fixes something that has never been fixed before:[^1] their compatibility. It was always one or the other.

If you had two packs that show different textures based on the state of the same item, only the one on top would work; the one below wouldn't. This is because their code interferes with each other and Minecraft only uses the top pack's code. So we fixed it: all code lives on RouterLib, and the Indicator Pack only carries the textures.

RouterLib was originally built to fix this issue for PrecisionZero's Combat Indicator series, but I thought of making it public, for other developers to build on.

### And it Actually Works
As the owner of **Mace Enchant Indicator - Breach and Density**, I always told my users that the pack was *"Not compatible with texture packs or mods that change the shape of the mace (3D maces, short maces, etc.)"*.[^2]

But testing with RouterLib proved that wrong. With it, I successfully managed to run **Mace Enchant Indicator - Breach and Density** with a custom small mace pack, and it worked. The small mace showed whether or not Mace Enchant Indicator was present, as long as RouterLib was present at the very bottom of the active pack list.

[^1]: As per my knowledge as of 31 December 2026
[^2]: As of 31 December 2026, the notice is visible at the bottom of the pack's Modrinth or CurseForge page
