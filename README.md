# .hack//Versus — native port for Android and Windows

*English · [Español](README.es.md)*

A **native** port of the PS3 fighting game .hack//Versus to **Android (ARM64)** and **Windows (x64)**. It is not an
emulator: the game's code was translated to C++ by static recompilation with
[ps3recomp](https://github.com/sp00nznet/ps3recomp) and compiled for each platform; the PS3 graphics chip is
reproduced on Vulkan.

> [!IMPORTANT]
> No game files are included. You need your own legally obtained copy of **.hack//Versus** (PS3, BLJS93008) as a
> disc image (`.iso`). A fan project, not affiliated with CyberConnect2, Bandai Namco or Sony.

![Fight: Sora vs Sora in Aura's Garden](docs/pelea.png)

## Contents

- [Status](#status)
- [Download and play](#download-and-play)
- [Controls](#controls)
- [Options](#options-hv_envtxt)
- [Online versus](#online-versus-experimental)
- [Character mods](#character-mods-experimental)
- [Known issues](#known-issues)
- [Building from source](#building-from-source)
- [Credits and license](#credits-and-license)

## Status

| | Android | Windows |
|---|---|---|
| Fights | Steady 30 fps (the game's cap), battery saver on | Steady 30 fps |
| Menus, saving, sound | Yes | Yes |
| Controllers | Bluetooth (DualShock 4 and compatibles) + on-screen touch pad | Any SDL controller + keyboard |
| Story Mode | Yes | Yes |
| Online | No | No |

Tested on a Samsung Galaxy S22 Ultra (Snapdragon 8 Gen 1, Android 16) and a Windows 10 PC (Ryzen 7 5700X3D,
RTX 3050). Bug reports and pull requests are welcome.

## Download and play

Download from **[Releases](../../releases)**.

### Supported disc

| Disc | Status |
|---|---|
| BLJS93008 (Japan, the only release) with the English translation patch | Fully tested |
| BLJS93008 unpatched | Should work (texts in Japanese), untested |

The game's translated executable ships with the port: nothing to decrypt, no PS3 firmware.

### Android

Needs an ARM64 phone with Vulkan 1.1, Android 12+, 8 GB of RAM recommended, and about 2 GB free for the game's
HDD install (the ISO is read in place, not copied).

1. Install `hackversus.apk` (allow "unknown apps" if asked).
2. Copy your `.iso` anywhere on the phone (Downloads, for example).
3. Open the app, tap **Elegir ISO** ("Choose ISO") and select the image. The first start takes a few minutes (the
   game installs ~2 GB to its virtual HDD and shaders compile); afterwards it starts in about 20 seconds.

<details>
<summary>Other ways to give it the game, and where data is kept</summary>

- Put the ISO in `/sdcard/PS3/` and tap **Dar permiso** ("Grant permission") to allow all-files access (same folder
  the ARMSX3 emulator uses).
- Or extract the disc on a PC (`python tools/iso_extract.py <your.iso> all disc`) and copy `disc/PS3_GAME` to
  `Android/data/com.hackversus.port/files/PS3/vfs/PS3_GAME`.

```
Android/data/com.hackversus.port/files/
  PS3/dev_hdd0/game/BLJS93008/           the game's HDD install
  PS3/dev_hdd0/home/00000001/savedata/   saves
  PS3/hv_env.txt                         options
  PS3/hv_mods.txt                        character mods
  log.txt                                session log
```
Uninstalling the app deletes this folder, **saves included**: back them up first.
</details>

### Windows

Needs Windows 10/11 64-bit, a CPU with AVX2 (Intel Haswell / AMD Zen or later) and a Vulkan 1.1 GPU.

1. Unzip `hackversus-windows.zip` anywhere.
2. Run `hackversus.exe` and choose your `.iso` (or drop the ISO onto the exe). It is remembered for next time.

Windows mounts the ISO read-only while the game runs. Saves, caches and `log.txt` go to `data/` next to the exe.

## Controls

| | |
|---|---|
| Controller | PS3 layout: ✕○□△, L1/R1/L2/R2, L3/R3, START/SELECT, d-pad and sticks. On Android pair it before opening the app. |
| Touch pad (Android) | Always active as player 1; the **PAD** button hides it. |
| Keyboard (Windows) | Arrows = d-pad · Z/X/A/S = ✕/○/□/△ · Q/W = L1/R1 · 1/2 = L2/R2 · Enter = START · Tab = SELECT |
| Window (Windows) | F11 or Alt+Enter toggle full screen; Esc leaves full screen. |

The move lists are in the game: during a fight, START → "Command List".

## Options (`hv_env.txt`)

A text file with one `VARIABLE=value` per line, in `files/PS3/` on Android or next to `hackversus.exe` on Windows.

| Variable | Effect |
|---|---|
| `PS3_OSK_TEXT=NAME` | Name typed for you when Story Mode asks (8 characters max). Default `PLAYER`. |
| `HV_KEEP_ASPECT=1` | 16:9 with black bars instead of stretching. |
| `HV_INTRO=orig` | Full intro (by default only the Bandai Namco and CRIWARE logos). `HV_INTRO=0,17` skips the logos too. |
| `HV_PIPE_PREWARM=0` | Do not precreate graphics pipelines at start (on by default; avoids stutters the first time an effect appears). |
| `HV_JC_PAR=n` | Threads for SPU jobs (default 3). |
| `HV_AUDIO_LEGACY_PACE=1` | ps3recomp's original audio mixer. |
| `HV_LOG=0` | Do not write `log.txt`. |
| `PS3RECOMP_VK_FULLSCREEN=0` | Windows: start in a window. |

## Online versus (experimental)

The game's own **VERSUS MODE > Online** works through [psnr](https://github.com/sp00nznet/psnr), a small server
that stands in for PSN's matchmaking. Windows and Android can play each other. The fight itself goes directly between
the two players; the server only puts them in the same room.

1. **One person runs the server.** On Windows, open `start-online-server.cmd` from the Windows zip (it starts
   `psnr.exe`) and allow it in the firewall prompt (private networks). It listens on TCP port 36100. Find that PC's
   IP with `ipconfig` (for example `192.168.1.10`).
2. **Every player** adds these lines to `hv_env.txt` (Windows: next to `hackversus.exe`; Android:
   `Android/data/com.hackversus.port/files/PS3/`, reachable from a PC over USB), with the server's IP and a name of
   their own (3-16 letters, digits, `-` or `_`):
   ```
   PS3_NET_ONLINE=1
   PSNR_SERVER=192.168.1.10
   PS3_NP_ONLINE_ID=Kite
   ```
   On the PC running the server, `PSNR_SERVER=127.0.0.1`.
3. In the game: **VERSUS MODE > Online > Casual Match**. One player picks **Create Match**, the other **Quick Match**.
   Then character select, stage, fight.

- **Same network (Wi-Fi / LAN):** that is all.
- **Over the internet:** the easiest way is a virtual LAN (Tailscale, ZeroTier, Radmin VPN...): every player joins it
  and `PSNR_SERVER` is the server PC's address on it. Forwarding ports on a router (TCP 36100 to the server, UDP 3658
  to each player) has not been tried yet.
- Two copies on one PC need a different `PS3_NP_ONLINE_ID` each and `PS3_NET_P2P_PORT=3659` on the second one.
- Tested: two copies on one Windows PC, 12 fights in a row in sync. Android ↔ Windows over Wi-Fi has not been tested
  yet. If a fight ends with "Connection to opponent lost", please report it with both `log.txt`.

## Character mods (experimental)

The port can add another model to a character **as an extra colour** in the character select, leaving the original
colours untouched.

**Ready to use: Azure Kite** (from .hack//G.U. Last Recode) as Kite's colour 3. Download `azurekite-mod.zip` from
[Releases](../../releases), copy `hv_mods.txt` and the `mods` folder to `Android/data/com.hackversus.port/files/PS3/` (Windows: the `data`
folder next to `hackversus.exe`),
pick Kite and go to colour 3 in "PC Colour Settings". Delete `hv_mods.txt` to remove it.

Mods are shipped as patches (`.hvpatch`) that hold only what the mod changes, never data from the disc: on its first
start the port builds the mod from your own game (under a second) and keeps the result next to the patch
(`<patch>.built`). The list goes in `hv_mods.txt` (`files/PS3/` on Android, `data/` on Windows):

```
# subst <model> <colour index> <carousel slot> <entry offset in DATA.CPK, hex> <entry length> <file>
subst 1kit01 2 3 BE07800 7393184 mods/azurekite.hvpatch
```

Kite is slot 3 of the carousel (Sora 0, Sakuya 1, Haseo 2, Kite 3, BlackRose 4, Tsukasa 5, Ovan 6, Tokio 7); colour
index 2 is the third colour. The file can also be a ready-built entry of exactly the original size. Needs APK v0.4.1
or later (Windows: v0.4.1 or later). To make your own, see [tools/mods](tools/mods/README.md).

## Known issues

- Story Mode asks for a name with the on-screen keyboard; the port fills it in (`PS3_OSK_TEXT`) and it cannot be
  changed later.
- No online, trophies or custom music.
- After long sessions the phone heats up and slows down; that is the phone, not the port.
- **Arm Mali / Immortalis GPUs** showed a pink screen on a Galaxy Tab S11 (MediaTek, Mali-G925 Immortalis MC12): its
  Vulkan driver cannot sample the game's DXT (BC1-3) textures, so every texture fell back to the magenta "nothing
  bound" placeholder. The port now decodes DXT to RGBA8 on the CPU when the GPU lacks `textureCompressionBC`
  (`log.txt` then says `no BC texture support: decoding DXT textures on the CPU`). It costs more GPU memory and a
  little load time; Adreno keeps the native path. Tested only on the Tab S11, where the game boots and plays with the
  right textures; other Mali devices (other Dimensity chips, Exynos, Tensor) are untested: reports welcome.

**Roadmap:** online Versus between PC and Android through a replacement lobby server (the original servers are gone).

## Building from source

Nothing is installed system-wide. The toolchains live in one folder shared with other ports, by default
`C:\git-personal\toolchains` (override with `HV_TOOLCHAINS`, and the Android sysroot with `HV_SYSROOT_ANDROID`).

<details>
<summary>Build steps</summary>

1. **Toolchain** (not included), in the toolchains folder: Android NDK r30, CMake ≥ 3.28, Ninja, JDK 17,
   build-tools 35.0.1 and the API 35 `android.jar`, and SDL2 + glslang for `arm64-v8a` in `sysroot-android/` (SDL2
   2.32.10, the version of `apk/java/org/libsdl`; glslang with HLSL). In the project: Python 3.10 in `.venv/` with
   `pip install -r ps3recomp-0.18.0/requirements.txt`.
2. **Lift the game** once. `game/EBOOT.ELF` is the decrypted executable: take `EBOOT.BIN` out of the ISO with
   `python tools/iso_extract.py <your.iso> get PS3_GAME/USRDIR/EBOOT.BIN game/EBOOT.BIN`, decrypt it with
   [RPCS3](https://rpcs3.net) (`rpcs3 --decrypt game/EBOOT.BIN`, or Utilities > Decrypt PS3 Binaries) and rename the
   `game/EBOOT.elf` it writes to `EBOOT.ELF`.
   ```
   P=.venv/Scripts/python; R=ps3recomp-0.18.0/tools
   $P $R/ppu_loader.py game/EBOOT.ELF -o analysis/
   $P $R/find_functions.py game/EBOOT.ELF --seed-json analysis/EBOOT.functions.json --output analysis/functions.json
   $P $R/extract_spu_images.py game/EBOOT.ELF --output spu_programs/
   $P $R/ppu_lifter.py game/EBOOT.ELF --functions analysis/functions.json --hle-stubs analysis/EBOOT.imports.json \
       --code-end 0x7bf7b0 --chunks 64 -o recomp/
   $P tools/extract_spu_jobs.py game/EBOOT.ELF spu_jobs/
   ```
   The game's five SPURS jobs (skinning among them) are in the EBOOT as raw code, not ELFs, so
   `extract_spu_images.py` misses them; `tools/extract_spu_jobs.py` finds them through the TOC and saves them as
   `spu_jobs/*.elf`. Without them the game stays on a black screen at boot (`log.txt`: `SPURS job dispatch of an SPU
   program with no lifted image`). A job it does not find can still be dumped on the phone with
   `SPU_DUMP_MISS=<dir>` and added with `extract_spu_jobs.py game/EBOOT.ELF spu_jobs/ --raw <dump.bin>`.
3. **APK:** `tools/build_apk.sh` → `out/hackversus.apk`. Before compiling, the scripts bring the generated code to
   the form the runtime expects (`tools/prepare_recomp.py`: LF line endings, the `__restrict` context, the
   `PPU_MM_SNAP` copy published once, `tools/decomp/patch_ppu_mm.py`) and patch the port's hooks into it
   (`tools/apply_recomp_hooks.py`).
   Releases use a profile-guided build: `HV_PGO=gen` to build an instrumented APK, play a fight, merge the profile
   with `llvm-profdata merge -o pgo/fight.profdata hackversus.profraw`, then build with `HV_PGO=use:<path>`.
4. **Windows:** with [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) (ucrt, x86_64) in the toolchains folder, run
   `tools/build_win_deps.sh` once, then `tools/build_win.sh` → `out-win/hackversus.exe`.

Test helpers in `tools/`: `goto_title.sh`, `goto_fight.sh`, `measure_fight.sh` (phone over adb, the device is
detected automatically) and `win_fight.sh` (PC, reaches a CPU vs CPU fight with the keyboard).
</details>

<details>
<summary>What changed from ps3recomp 0.18.0</summary>

The toolkit is in `ps3recomp-0.18.0/` with this port's changes (MIT licence). Highlights: a Vulkan backend for
Android (merged render passes, draw batches, a submit thread, asynchronous present, pipeline prewarm), shader
register files scalarised for Adreno, a CPU DXT decode for GPUs without BC textures (Mali), SPURS jobs in parallel threads, SPU event queues for the sound driver, VMX and
scalar FP on NEON, NEON vertex and index fetch, a working `cellOskDialog`, saving, touch pad and controller, and a
file-read hook used by the character mods. For Windows: the Vulkan backend built with mingw, SDL2 for pad and audio,
a GCM callback thread and the keyboard fallback. The ISO reader (`hackversus/isofs.c`) sits under the host file API.
Details are in the code comments.
</details>

## Credits and license

- CyberConnect2 and Bandai Namco, creators of .hack//Versus.
- [sp00nznet](https://github.com/sp00nznet/ps3recomp) for ps3recomp and [psnr](https://github.com/sp00nznet/psnr) (MIT).
- The team behind the .hack//Versus English translation patch.
- SDL2, glslang, the Android NDK and llvm-mingw.

The code here is under the [MIT license](LICENSE); third-party parts keep their own licenses. It grants no rights to
the game, which belongs to CyberConnect2 and Bandai Namco. The repository contains no game data; the builds contain
the game's code translated by static recompilation and need a legitimate copy of the disc to run. If the rights
holders ask, it comes down.
