# VoidLauncher

<<<<<<< HEAD
A minimalist Minecraft launcher: play, add content and join VoidServer from a single interface.

**[Official website](https://voidstudio-create.github.io/Void-Launcher/)**

**[Download the latest release](https://github.com/VoidStudio-create/Void-Launcher/releases/latest)** (Windows `.exe`, free, version 1.6)

## Features

| Feature | Description |
|---|---|
| Play | Vanilla, Forge, Fabric and OptiFine. Forge and Fabric get one game folder per Minecraft version. |
| VoidServer | Join our modded server in one click. |
| Mods | Search Modrinth, CurseForge and GitHub. Enable, disable or uninstall. Required mods are added automatically (Modrinth and CurseForge). |
| Modpacks | Install Modrinth (`.mrpack`) and CurseForge packs for Forge or Fabric, and remove them cleanly. |
| Data packs | Add them to the world of your choice. |
| Resource packs | Browse, install and remove. |
| Shaders | Shader packs for Iris (Fabric) or OptiFine. |
| Worlds | Download or import world zips, list and delete them. |
| Settings | Game memory, close the launcher on start, CurseForge API key. |
| About | Folders, system information and **Copy debug info**. |

## VoidServer

Minecraft **1.20.1** with Forge **47.4.32**.

1. Open the **VoidServer** tab.
2. Enter a username (letters, digits and underscores, 16 characters at most).
3. Click **Join**.

The launcher downloads Minecraft, Java, Forge and the mods into `instances/voidserver-1.20.1`. Required mods are verified with SHA-1. If the menu mod is unavailable, the launcher tries to connect to the server directly.

| Mod | Version |
|---|---|
| Create | 6.0.8 |
| Create: New Age | 1.2.0 |
| Easy NPC | 7.23.0 |
| Easy NPC Config UI | 7.23.0 |
| WorldEdit | 7.2.15 |
| Xaero's Minimap | 26.6.0 |
| JEI | 15.75.0.244 |
| MezzConfig | 0.7.6 |
| Embeddium | 0.3.31 |
| VoidMenu (optional) | latest |

## Installation

1. Download the `.exe` from the release page.
2. Double-click it.
3. Pick a username, a loader and a version, then click **Play**.

The `.exe` is not code-signed, so Windows SmartScreen may warn you. Only download it from the official release page, then click **More info** > **Run anyway**.

## CurseForge

CurseForge needs a free API key. Create one at [console.curseforge.com](https://console.curseforge.com/) and paste it in **Settings**. Modrinth and GitHub need no key (GitHub allows 60 requests per hour).

## Run from source

```bash
pip install minecraft-launcher-lib requests pillow
python Launcher/launcher.py
```

Pillow is optional and only used for images.

## Local data

- Config: `~/.voidlauncher.json`
- Image cache: `~/.voidlauncher_cache`
- Installed modpacks index: `~/.voidlauncher_modpacks.json`

## Limits

- Offline mode only: servers that require Microsoft authentication are not accessible.
- Modpacks: Forge and Fabric only (no NeoForge or Quilt).
- Shaders need Iris (Fabric) or OptiFine.
- Deleting a world is permanent.
- The released `.exe` is for Windows.

## Feedback

[Open an issue](https://github.com/VoidStudio-create/Void-Launcher/issues/new) and paste the text from **About > Copy debug info**.

## Credits and license

Created by VoidStudio, co-developed with Claude. All rights reserved.

VoidLauncher is not affiliated with Mojang Studios or Microsoft. Minecraft is a trademark of Mojang Studios.
=======
A minimalist Minecraft launcher built by **VoidStudio** for Windows, running in offline mode with no Mojang account required.

## Download & Official Website

- **Official Website:** [Void Launcher Site](https://voidstudio-create.github.io/Void-Launcher/)

## Features

- **Home:** Choose your username (up to 16 alphanumeric/underscore characters), loader (**Vanilla**, **Forge**, **Fabric**, **OptiFine**), and version, with online status checking (`launchermeta.mojang.com`).
- **Isolated Instances:** Forge and Fabric each get a dedicated folder per version (`instances/<loader>-<version>`) to keep mods and saves separated.
- **Mods:** Search, sort, install with required dependencies (depending on the source), enable/disable (`.jar` / `.jar.disabled`), and uninstall.
- **Modpacks:** Install and cleanly uninstall **Modrinth** (`.mrpack`) and **CurseForge** (`.zip`) packs for Forge or Fabric.
- **Data Packs:** Add data packs directly to a chosen world (`saves/<world>/datapacks`).
- **Resource Packs & Shaders:** Browse, install, import `.zip` files, and manage packs (shaders target Iris on Fabric or OptiFine).
- **Worlds:** Download or import `.zip` worlds, view them, and delete them.
- **Sources:** **Modrinth** (no key required), **CurseForge** (optional free API key), **GitHub Releases**, and **OptiFine** (`optifine.net`).
- **Settings:** RAM allocation (from 1 GB up to detected system memory), auto-close on launch, CurseForge API key, and quick access to the game folder.
- **About:** Paths overview, image cache stats, library/runtime versions, and one-click debug info copy.

## Local Data

- **Config:** `~/.voidlauncher.json`
- **Image cache:** `~/.voidlauncher_cache`
- **Installed modpacks index:** `~/.voidlauncher_modpacks.json`

*VoidLauncher is not affiliated with Mojang Studios or Microsoft. Minecraft is a trademark of Mojang Studios.*
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
