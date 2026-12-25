<p align="center">
  <img src="assets/node_engine_badge.png" width="96" height="96" alt="Node Engine logo" />
</p>

<h1 align="center">Node Engine</h1>

<p align="center">
  <strong>A 32-bit float VFX node compositor and video editor for Windows 11/10 and Linux x86_64. Built in Python &amp; Qt6 with Nuke-style <code>NK</code> and Fusion-style <code>FS</code> workflows.</strong>
</p>

<p align="center">
  <a href="https://github.com/MRMARVELLOVEBOI/Node_Engine/releases/tag/V1.0.4"><img src="https://img.shields.io/badge/release-V1.0.4-D91E2A?style=flat" alt="Release V1.0.4" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-2D7FA8?style=flat" alt="MIT Licence" /></a>
  <img src="https://img.shields.io/badge/Windows-11%20%7C%2010-2D7FA8?style=flat" alt="Windows 11 | 10" />
  <img src="https://img.shields.io/badge/Linux-x86__64-2D7FA8?style=flat" alt="Linux x86_64" />
  <img src="https://img.shields.io/badge/nodes-278-238A5C?style=flat" alt="278 Nodes" />
</p>

<p align="center">
  <a href="https://github.com/MRMARVELLOVEBOI/Node_Engine/releases/tag/LauncherV1.0.3">
    <img src="assets/download_hub_button.svg" width="270" height="68" alt="Install and update with Node Engine Hub" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/MRMARVELLOVEBOI/Node_Engine/releases/download/V1.0.4/NodeEngine_Setup_V1.0.4.exe"><strong>⬇️ Download NodeEngine_Setup_V1.0.4.exe</strong></a>
</p>

<p align="center">
  <a href="https://mrmarvelloveboi.github.io/Node_Engine_Web/">Website</a> ·
  <a href="https://github.com/MRMARVELLOVEBOI/Node_Engine/releases">All Releases</a> ·
  <a href="#coming-in-v105-in-development">V1.0.5 Preview</a> ·
  <a href="#editions--license-keys">Editions &amp; Keys</a> ·
  <a href="#node-catalog-278-nodes--13-categories-12-nk--fusion-fs">Node Catalog</a> ·
  <a href="https://mrmarvelloveboi.github.io/IYAPPAN/">Portfolio</a>
</p>

> <h3 align="center">V1.0.4 is the latest stable release</h3>
>
> <p align="center">
>   278 nodes across <code>NK</code> and Fusion <code>FS</code> categories, 3D Workspace Pro, local AI Roto Engine, OpenCL GPU acceleration, and key-gated Base / Pro / Studio editions — managed by one self-updating <strong>Node Engine Hub</strong> launcher.
> </p>
>
> <p align="center">
>   Now in development for <strong>V1.0.5</strong>: 110 drag-and-drop VFX plugins, Premiere-style <code>COMP | EDIT</code> video editing workspace, 10 VFX assistants, 50 production &amp; 50 cross-app workflow tools, and Ed25519 signed keys.
>   Please <a href="https://github.com/MRMARVELLOVEBOI/Node_Engine/issues">report what doesn't work</a> or DM <strong><code>loveboiiyppan</code></strong> on Discord for a Pro or Studio key.
> </p>

<p align="center">
  <img src="assets/preview_split.jpg" width="900" alt="Node Engine raw green-screen EXR vs keyed movie composite split" />
</p>

<p align="center">
  <img src="assets/preview_comp.jpg" width="49%" alt="Node Engine COMP Node Graph and Viewer" />
  <img src="assets/preview_edit.jpg" width="49%" alt="Node Engine V1.0.5 Premiere-style EDIT page preview" />
</p>

---

## Coming in V1.0.5 (In Development)

The latest published installer release is **`V1.0.4`**. The following upgrades are built locally for **`V1.0.5`**:

- **110 Dynamic VFX Plugins (11 Categories) & Drag-and-Drop:** Compact Red & Black plugin palette inside the unified **`Plugins`** menu (plus `Effects & Presets` — no extra tab or clutter). Drag any plugin or preset straight onto empty Graph, any Node (inline splice), or Viewer to create a live node named directly after the plugin.
- **Premiere Pro–inspired `EDIT` Page (`COMP | EDIT` Bar):** Bottom page switcher toggling between the Node Compositor (`COMP`) and a full-bleed 4-quadrant video editor (`EDIT`): Source/Program Monitors, Project Bin, vertical tool strip (`V`, `C`, `Y`, `M`, Ripple, Blade All), V-above-A multitrack timeline with waveforms, fades, transitions, SRT/WebVTT subtitles, stereo dB meters, Keyframe Graph toggle, Social Safe Zones, and MP4/GIF export + 20 Edit Pro tools.
- **10 VFX Assistants (`Plugins → VFX Assistants (10)`):** Smart Screen Replace, One-click Comp Check, Auto AOV Setup (real multi-layer OpenEXR), Shot Match Assistant, Paint Assist, Edge Fix Assistant, click-to-focus Depth Focus Tool, Plate Repair (`t-1 / t+1`), Light Group Mixer, and Project Plugin Browser (`*.py` & `*.gizmo.json`).
- **50 Production & Review Pipeline Tools + 50 Cross-App Workflows:** Wipe/Heatmap/Before-After compare, WAV audio sync, SMPTE timecode sync, Media Contact Sheets, Relink suggestions, Delivery Packages, HTML Review Bundles, SHA-256 Shot Archive ZIP, live Scopes, Procedural Textures, safe AST math expressions, Git-style checkpoints, `.nelock` file locks, and radial Pie Menus.
- **Core, Security & Fixes:** Ed25519 per-user offline signed keys, Multi-layer OpenEXR 3.x, Planar Tracker, Interactive AI Roto V2, Auto-Save / Crash Recovery, CLI headless `--render`, Discord Webhook & Rich Presence, Tear-off Dual-Monitor Viewer, Real Audio Playback, Windows Rust DLL + Linux `.so`, and persistent Roto Layers fix (layers no longer vanish on empty Roto nodes or project reloads).

## Editions & License Keys

All Node Engine releases (**`V1.0.1`–`V1.0.4`**) ship with a key-gated 3-tier edition system:

| Version | `Base Node Engine` (Default) | `Node Engine` (Pro Key) | `Node Engine Studio` (Studio Key) |
| --- | --- | --- | --- |
| **`V1.0.4`** | `129` nodes | `264` nodes | `278` nodes (all) |
| **`V1.0.3`** *(Windows)* | `106` nodes | `139` nodes | `140` nodes (all) |
| **`V1.0.2`** | `105` nodes | `133` nodes | `134` nodes (all) |
| **`V1.0.1`** | `101` nodes | `127` nodes | `127` nodes (all) |

- **How to get a key:** DM **`loveboiiyppan`** on Discord for a **Pro** or **Studio** license key.
- **How to activate:** Enter your key during the Windows Setup wizard, inside the app via **Help → Edition / License → Activate License Key…**, or inside **Node Engine Hub Launcher `V1.0.3`**.
- **Security & Locked Nodes:** Keys are verified locally via salted SHA-256 hashes (no plaintext keys bundled). Locked nodes show `🔒 [Pro]` / `🔒 [Studio]` badges in menus/pickers, open the activation dialog when clicked, and pass through with a translucent `LOCKED` watermark when loading existing `.ne` projects on a lower tier. Tampered edition settings clamp back to the highest unlocked tier, and you can return to Base anytime via **Deactivate License**.

## Node Engine Hub (Launcher `V1.0.3`)

**Node Engine Hub** (`LauncherV1.0.3`) is the desktop launcher for finding, installing, activating, self-updating, and opening Node Engine releases from GitHub. Download it from the [`LauncherV1.0.3` release](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases/tag/LauncherV1.0.3).

### Launcher features

- **Self-Update Button:** Checks GitHub for newer `LauncherV*` releases and shows an **`↑ Update V*`** button in the **TopBar**, a **Home** update banner, Sidebar **`↑ Check Hub Update`**, and a **`Launcher Updates`** card in **Settings** — downloading, SHA-256 verifying, swapping in place, and relaunching while keeping your settings and license key.
- **Key-Gated Edition Selector:** Defaults to **`Base Node Engine`**. Activate a **Pro** or **Studio** license key (DM **`loveboiiyppan`** on Discord) right from the **TopBar**, **Home** card, or **Settings** page — synced automatically to OS settings (`HKCU\Software\NodeEngine\Editions` on Windows / `QSettings` on Linux). Includes **Deactivate License** to return to Base.
- **Home:** See the preferred release, active edition, installed-version count, and recently available releases. Launch or install directly.
- **Versions:** Browse local and GitHub releases, filter by stable or prerelease channels, refresh the release list, and install or launch individual versions.
- **Projects:** Find `.ne`, `.json`, and `.nk` project files, add project folders, open containing folders, or open projects with an installed engine version.
- **Downloads & Settings:** Track/cancel active installs, choose the engine install directory and GitHub `owner/repo`, control prerelease visibility, and toggle startup update checks.

Launcher settings are stored in `%LOCALAPPDATA%\NodeEngine\Launcher\launcher_state.json` by default (`NODE_ENGINE_LAUNCHER_DATA` overrides it).

## Install

Open [Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) and download the package for your OS:

### Windows 10 / 11 (x64 · .NET Framework 4.8)

| Package | How to run |
| --- | --- |
| `NodeEngine_Setup_V1.0.4.exe` | Run the per-user installer for Start Menu shortcuts, optional Desktop shortcut, optional License Key entry, and `Uninstall_NodeEngine.exe`. |
| `NodeEngine_Portable_V1.0.4_win64.zip` | Extract the full ZIP and open `NodeEngine.exe`. Keep `_engine` beside it. |
| `NodeEngine_Launcher_Setup_V1.0.3.exe` | Custom Red & Black Node Engine Setup wizard (includes `Uninstall_NodeEngineHub.exe`) for managing versions, self-updates, and edition license keys. |
| `NodeEngine_Launcher_Portable_V1.0.3_win64.zip` | Portable launcher ZIP — extract and run `NodeEngineLauncher.exe`. Keep `_hub` beside it. |

Windows binaries are unsigned. Verify downloads with PowerShell against `SHA256SUMS.txt`:

```powershell
Get-FileHash .\NodeEngine_Setup_V1.0.4.exe -Algorithm SHA256
Get-FileHash .\NodeEngine_Portable_V1.0.4_win64.zip -Algorithm SHA256
```

### Linux (x86_64 · Ubuntu 24.04 LTS)

| Package | How to run |
| --- | --- |
| `NodeEngine_V1.0.4_linux_x86_64.tar.gz` | Standalone Linux x86_64 bundle — extract the archive and run `./NodeEngine` inside `NodeEngine_V1.0.4_linux_x86_64`. |
| `NodeEngineHub-linux-x86_64.tar.gz` | Optional Linux launcher bundle (requires Python 3 and `PySide6`). |

Install system graphics/media libraries if missing and verify checksums against `SHA256SUMS.txt`:

```bash
sudo apt-get update && sudo apt-get install -y libgl1 libegl1 libxkbcommon-x11-0 libxcb-cursor0 ffmpeg
sha256sum -c SHA256SUMS.txt --ignore-missing
tar -xzf NodeEngine_V1.0.4_linux_x86_64.tar.gz
cd NodeEngine_V1.0.4_linux_x86_64
./NodeEngine
```

## SHA-256 Checksums

### Node Engine `V1.0.4`

```text
83B724B1B7E9BB31B2F1836E71D1DE156E122F2D6EBC6314A1A0012845D315E2  NodeEngine_Setup_V1.0.4.exe
8C823D1C8B8D8100BB138B63225A4104989694EEE66B2CD54AFCD0A62F0308CB  NodeEngine_Portable_V1.0.4_win64.zip
3C9E93545184C0FAE56BC96C1955EA4DBC6C8C036832D748420A8318C27B3CC4  NodeEngine_V1.0.4_linux_x86_64.tar.gz
```

### Node Engine Hub Launcher `V1.0.3`

```text
8A2E5F867A074561C4BDADEBFF87B70CE1AF429C71C046EEC3C93E37E37D73FA  NodeEngine_Launcher_Setup_V1.0.3.exe
D3834F1D06D580DC4B5BE87490112D5BB843C3E8597BF4E67949649324F4D1CD  NodeEngine_Launcher_Portable_V1.0.3_win64.zip
D2AAC7B8CA814637D2A7B4B71B9334D76644BDE469A20B6796112084D3517FC8  NodeEngineHub-linux-x86_64.tar.gz
```

## What's New in V1.0.4

- **Key-Gated 3-Tier Editions (Across `V1.0.1`–`V1.0.4` & Launcher `V1.0.3`):** Fresh downloads start in **`Base Node Engine`**. Upgrade to **`Node Engine` (Pro)** or **`Node Engine Studio` (Full)** with a license key (DM **`loveboiiyppan`** on Discord), verified locally via salted SHA-256 hashes with anti-spoof clamping, locked node badges, and translucent `LOCKED` pass-through watermarks.
- **278 Total Nodes (Nuke 17 Part 1 & Part 2 Coverage):** Expanded from 180 to **278** nodes across 13 categories (`12 NK + Fusion FS`), adding 98 Nuke 17 nodes across `Image`, `Draw`, `Channel`, `Color`, `Filter`, `Keyer`, `Merge`, `Transform`, and `Time` (including `UDIM Import`, `UnrealReader`, `Cryptomatte`, `Keylight`, `Primatte`, `Ultimatte`, `IBKColor`, `IBKGizmo`, `GridWarp`, `SplineWarp`, `Kronos`, `OFlow`, `SmartVector`, `TimeEcho`, `Add 3:2 pulldown`, `Remove 3:2 pulldown`, `PointsTo3D`, `Reconcile3D`, and full `OCIO*` suite).
- **Function-Grouped Hover Submenus (`3D`, `NK`, & `FS Aliases`):** Right-click / hover menus split **3D** (`Geometry`, `Camera & Lights`, `Transform & Scene`, `Render & Projection`, `3D Tracking & Match`), large `NK` categories (`Draw`, `Time`, `Color`, `Filter`, `Merge`, `Transform`), and `FS Aliases (FS -> NK)` into compact function-based submenus so menus stay cleanly on-screen.
- **Nuke-Inspired Workspace & Red & Black Home Page:** Opens with a themed **Home** page (`New Project`, `Open Project…`, `Create from Template…`, `Recent Projects`; `Ctrl+Shift+H`), compact `36px` left node palette, Viewer + Timeline + Node Graph vertical splitter, and **Project** panel folders (`+ Folder`, `Import`, `Import to`, drag/drop media, `Save Project`).
- **Rust RAM/GPU Resource Policy:** Bundled `node_engine_resource.dll` (with automatic Python fallback) tracks available RAM, caps the image-cache budget, and gates oversized OpenCL allocations — with live free RAM & cache budget readouts in **Studio**.
- **Roto Engine Local Color Learner:** Normal click trains foreground and `Shift+Click` trains background HSV color histograms stored per project, with sample counts, gentle matte refinement on uncertain edges, and a **Reset learned colors** button.
- **Safer Save & Layout Polish:** Custom themed **Save / Discard / Cancel** close prompt comparing a serializable graph snapshot against the last saved/opened/new baseline, `15 px` node creation clearance, wider starter template & preset chain spacing, compact combo dropdown arrows, `&Cache` menu, and fixed `.nk` input stack ordering (`inputs 3+1`).
- **DaVinci Resolve Fusion Suite (`FS` · 32 Nodes + User Fuses):** `Ctrl+N` (All NK Nodes), `Ctrl+F` (All FS Nodes), `Ctrl+Shift+F` (Find Node in Graph), `Ctrl+Shift+V` Paste Instance / `Make Local`, FS Expression Modifiers (`wiggle`, `wave`, `bounce`, `audio_peak`), drop-in User Fuses (`*.py`), and 3 Fusion Starter Templates.
- **3D Workspace Pro, GPU Accel & Render Queue:** `ReadGeo` (`.obj`/`.stl`/`.ply`), `Project3D`, enhanced `ScanlineRender` with Y-up projection, `Light3D` shading, 3D Viewport HUD (`Persp`/`Front`/`Top`/`Side`/`Back`/`Cam Node`, `Shaded`/`Wire`/`Shaded+Wire`, `F` Fit), OpenCL GPU benchmark in **Studio**, `Shift+W` Split Wipe / `Shift+Q` Dual A|B, `1:8` Proxy (`Ctrl+P`), audio waveform scrubber, **Effects & Presets** (`Ctrl+Alt+E`), and **Render Queue Manager** (`Ctrl+Shift+R`).

## Node Catalog (278 Nodes · 13 Categories: 12 NK + Fusion FS)

<details>
<summary>Image (10)</summary>

`Read`, `Write`, `Constant`, `CheckerBoard`, `ColorBars`, `ColorWheel`, `CurveTool`, `Profile`, `UDIM Import`, `UnrealReader`

</details>

<details>
<summary>Draw (18)</summary>

`Roto`, `Noise`, `Ramp`, `Radial`, `Grid`, `Text2`, `Rectangle`, `Ellipse`, `Dither`, `DustBust`, `Flare`, `Glint`, `MarkerRemoval`, `ScannedGrain`, `Sparkles`, `Text`, `RotoPaint`, `RotoEngine`

</details>

<details>
<summary>Time (23)</summary>

`FrameHold`, `TimeOffset`, `TimeBlur`, `Retime`, `TimeWarp`, `Reverse`, `FrameRange`, `Loop`, `Strobe`, `Add 3:2 pulldown`, `AppendClip`, `FrameBlend`, `Kronos`, `NoTimeBlur`, `OFlow`, `Remove 3:2 pulldown`, `SmartVector`, `TemporalMedian`, `TimeClip`, `TimeEcho`, `VectorToMotion`, `VectorGenerator`, `OpticalFlowBlend`

</details>

<details>
<summary>Channel (7)</summary>

`Copy`, `Shuffle`, `Remove`, `CopyAlpha`, `ChannelMerge`, `ShuffleCopy`, `AddChannels`

</details>

<details>
<summary>Color (52)</summary>

`Grade`, `ColorCorrect`, `Saturation`, `HueShift`, `Exposure`, `Invert`, `Clamp`, `OCIOColorSpace`, `Add`, `Multiply`, `Gamma`, `Contrast`, `Posterize`, `Monochrome`, `HSVTool`, `Colorspace`, `Log2Lin`, `ColorMatrix`, `ColorLookup`, `SoftClip`, `Solarize`, `Vibrance`, `WhiteBalance`, `Grain`, `ToneMap`, `CubeLUT`, `SplitTone`, `MatchGrade`, `ClipTest`, `CMSTestPattern`, `ColorTransfer`, `CrossTalk`, `GenerateLUT`, `HistEQ`, `Histogram`, `HueCorrect`, `MinColor`, `OCIOCDLTransform`, `OCIODisplay`, `OCIOFileTransform`, `OCIOLogConvert`, `OCIOLookTransform`, `PLogLin`, `RollOffContrast`, `Sampler`, `Toe`, `Truelight`, `Vectorfield`, `Expression`, `Normalize`, `ColorWheels`, `RGBCurves`

</details>

<details>
<summary>Filter (47)</summary>

`Blur`, `Sharpen`, `Glow`, `Defocus`, `Erode`, `EdgeDetect`, `Median`, `Dilate`, `BoxBlur`, `Laplacian`, `Emboss`, `HighPass`, `UnsharpMask`, `Denoise`, `EdgeBlur`, `Bokeh`, `DirBlur`, `Pixelate`, `DropShadow`, `Vignette`, `Halation`, `Scanlines`, `Glitch`, `Inpaint`, `AnamorphicStreak`, `Bilateral`, `BumpBoss`, `Convolve`, `DegrainBlue`, `DegrainSimple`, `Erode (blur)`, `Erode (fast)`, `Erode (filter)`, `LevelSet`, `Matrix`, `MotionBlur`, `MotionBlur2D`, `MotionBlur3D`, `Soften`, `VolumeRays`, `ZSlice`, `VectorBlur`, `ZDefocus`, `EdgeExtend`, `GodRays`, `ChromaticAberration`, `MinMax`

</details>

<details>
<summary>Keyer (15)</summary>

`Keyer`, `ScreenKeyer`, `LumaKey`, `ChromaKeyer`, `Despill`, `DifferenceKeyer`, `Cryptomatte`, `Encryptomatte`, `HueKeyer`, `IBKColor`, `IBKGizmo`, `Keylight`, `Primatte`, `Ultimatte`, `MatteControl`

</details>

<details>
<summary>Merge (26)</summary>

`Merge2` (30 blend ops), `Switch`, `Dissolve`, `Premult`, `Unpremult`, `Keymix`, `LightWrap`, `Difference`, `ZMerge`, `MergeExpression`, `LayerContactSheet`, `Absminus`, `AddMix`, `Blend`, `CopyBBox`, `CopyRectangle`, `In`, `Matte`, `Max`, `Merge`, `Min`, `Out`, `Plus`, `Screen`, `TimeDissolve`, `VariableSwitch`

</details>

<details>
<summary>Transform (33)</summary>

`Transform`, `Reformat`, `Crop`, `Mirror`, `CornerPin2D`, `Rotate`, `Scale`, `Translate`, `Flip`, `Flop`, `Tile`, `LensDistortion`, `Twirl`, `STMap`, `IDistort`, `Displace`, `CameraShake`, `AdjustBBox`, `BlackOutside`, `GridWarp`, `GridWarpTracker`, `PointsTo3D`, `Position`, `Reconcile3D`, `SphericalTransform`, `SplineWarp`, `TransformMasked`, `TVIScale`, `VectorCornerPin`, `VectorDistort`, `Stabilize`, `Tracker`, `CameraTracker`

</details>

<details>
<summary>3D (10)</summary>

`Camera3D`, `Card3D`, `Sphere3D`, `Cube3D`, `Light3D`, `TransformGeo`, `Scene3D`, `ScanlineRender`, `ReadGeo`, `Project3D`

</details>

<details>
<summary>Views & Other (5)</summary>

`Viewer`, `ContactSheet`, `Dot`, `BackdropNode`, `Group`

</details>

<details>
<summary>Fusion (FS) (32)</summary>

`MultiMerge`, `DeltaKeyer`, `DVE`, `SoftGlow`, `BackgroundFS`, `FastNoise`, `TextPlus`, `Plasma`, `ColorGainFS`, `ColorCurvesFS`, `BrightnessContrast`, `HueCurvesFS`, `ChannelBooleans`, `LumaKeyerFS`, `MatteControlFS`, `DissolveFS`, `DirectionalBlur`, `Dent`, `Vortex`, `Trails`, `pEmitterFS`, `pTurbulenceFS`, `pDirectionalForceFS`, `pRenderFS`, `DuplicateFS`, `GridWarpFS`, `SwitchFS`, `TimeSpeedFS`, `AudioReactiveFS`, `DeepSampleFS`, `DisparityStereoFS`, `ZToNormalsFS`

</details>

## Keyboard Shortcuts

| Context | Shortcut | Action |
| --- | --- | --- |
| Node Graph | `Tab` / `Ctrl+N` / `Ctrl+F` | Search all nodes / NK nodes / Fusion FS nodes |
| Node Graph | `Ctrl+Shift+F` / `Ctrl+Shift+K` | Find node in graph / Command Palette (menus + 278 nodes) |
| Node Graph | `R / W / M / G / C / B / T / K / O / .` | Create Read / Write / Merge2 / Grade / ColorCorrect / Blur / Transform / ScreenKeyer / Roto / Dot |
| Node Graph | `Shift+X` / `F2` / `Ctrl+Shift+V` | Swap A/B inputs / Rename node / Paste Instance |
| Node Graph | `Ctrl+Click` wire / `Alt+Right-Drag` | Insert Dot reroute / Razor cut wires |
| Node Graph | `Ctrl+Alt+L` / `Ctrl+Alt+D` | Auto Layout / Workflow-named Backdrop |
| Node Graph | `Ctrl+Shift+1..9` / `Shift+1..9` | Save / Jump to DAG viewport bookmarks |
| Node Graph | `Ctrl+G` / `Ctrl+Shift+G` | Group / Ungroup selection |
| Node Graph | `1`–`9` / `D` / `F` | Viewer inputs / Toggle disable / Frame all |
| Viewer | `Shift+W` / `Shift+Q` | Toggle A/B Split Wipe / Dual Side-by-Side A \| B |
| Viewer | `Ctrl+P` / `R / G / B / A` / `F` / `1` / `Space` | Cycle proxy (`1:1`–`1:8`) / Inspect channel / Fit / 100% / Play-pause |
| Global | `Ctrl+Shift+H` | Return to Home page |
| Global | `Ctrl+Shift+P` / `Ctrl+Shift+R` / `F7` | Save Viewer Snapshot / Render Queue Manager / Render selected Write |
| Global | `Ctrl+Alt+B` / `Ctrl+Alt+P` / `Ctrl+Alt+R` / `Ctrl+Alt+T` / `Ctrl+Alt+E` | Compare / Thumbnails / ROI / Studio Scopes / Effects & Presets |
| Global | `F11` / `Shift+S` / `S` | Fullscreen Viewer / Preferences / Project Settings |

## Known Limits

Full Nuke `.nk` script interchange and third-party plug-ins are unverified. AI matte and tracking results vary with footage; inspect difficult frames and renders before delivery. On Linux, Roto Engine defaults to OpenCV CPU inference unless an ONNX Runtime execution provider is present, and the RAM/GPU resource policy uses the Python fallback unless the optional Rust native helper (`node_engine/core/native`) is built. Media paths refer to original files on disk, and only run Python scripts, User Fuses (`*.py`), or `.gizmo.json` presets you trust.

## License

Released under the [MIT License](LICENSE). Bundled third-party open-source libraries and the U²-Netp model (`U2NET-LICENSE.txt`) retain their respective licenses.
