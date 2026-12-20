# Node Engine — Desktop VFX Node Compositor

**V1.0.4-Beta** · 278 nodes · Windows x64 & Linux x86_64 · [MIT](LICENSE) · By **MR MARVL LOVE BOI** · [Portfolio](https://mrmarvelloveboi.github.io/IYAPPAN/)

Node Engine is a native PySide6/Qt6 desktop compositor for building visual effects with connected nodes. Combine footage, key backgrounds, track shots, rotoscope with AI or vector splines, grade in 32-bit float linear RGBA + `depth.Z`, build particle and Fusion-style (`FS`) graphs, and preview in 2D or 3D.

[GitHub Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) · [Release Notes](RELEASE_NOTES.md) · [Node Catalog](#node-catalog-278-nodes--13-categories-12-nk--fusion-fs) · [Keyboard Shortcuts](#keyboard-shortcuts) · [Report an issue](https://github.com/MRMARVELLOVEBOI/Node_Engine/issues)

> [!WARNING]
> **Pre-release (`V1.0.4-Beta`):** Beta release for testing and feedback. Back up important projects and validate renders before production use. For stable production testing, see `V1.0.3` in [Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases).

## Node Engine Hub (Launcher)

The Windows workspace includes **Node Engine Hub**, a desktop launcher for finding, installing, and opening Node Engine releases. To start it from a source checkout, run `Node Engine Launcher.cmd` from the project folder. The launcher opens with the latest preferred version and can also be opened directly with `Recovery/runtime/pythonw.exe` and `Launcher/launch_launcher.py`.

On Linux, build a launcher bundle from the project root with `bash Launcher/build_linux.sh`. This creates `Release/Launcher/NodeEngineHub-linux-x86_64.tar.gz`; extract it and run `NodeEngineHub`. Linux requires Python 3 and PySide6 (`python3 -m pip install --user PySide6`). Set `PYTHON` to select another Python interpreter.

### Launcher features

- **Home:** See the preferred release, installed-version count, and recently available releases. Launch the preferred version or install it if it is not installed.
- **Versions:** Browse local and GitHub releases, filter by stable or prerelease channels, refresh the release list, and install or launch individual versions. Portable ZIP packages are downloaded, extracted, and registered in the install directory.
- **Projects:** Find `.ne`, `.json`, and `.nk` project files in the workspace, add another project folder, open its containing folder, or open a project with an installed engine version.
- **Downloads:** Track active installs and their progress, and cancel an install in progress.
- **Settings:** Choose the engine install directory and GitHub `owner/repo`, control prerelease visibility, and enable or disable automatic release checks at startup.

Launcher settings, installed-version records, and custom project paths are stored in `%LOCALAPPDATA%\NodeEngine\Launcher\launcher_state.json` by default. Set `NODE_ENGINE_LAUNCHER_DATA` to use a different settings folder. If GitHub is unavailable, the launcher can still use releases found locally in the workspace.

## Install

Open [Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) and download the package for your OS:

### Windows 10 / 11 (x64 · .NET Framework 4.8)

| Package | How to run |
| --- | --- |
| `NodeEngine_Setup_V1.0.4-Beta.exe` | Run the per-user installer for Start Menu shortcuts, optional Desktop shortcut, and `Uninstall_NodeEngine.exe`. |
| `NodeEngine_Portable_V1.0.4-Beta_win64.zip` | Extract the full ZIP and open `NodeEngine.exe`. Keep `_engine` beside it. |

Windows binaries are unsigned. Verify downloads with PowerShell against `SHA256SUMS.txt`:

```powershell
Get-FileHash .\NodeEngine_Setup_V1.0.4-Beta.exe -Algorithm SHA256
Get-FileHash .\NodeEngine_Portable_V1.0.4-Beta_win64.zip -Algorithm SHA256
```

### Linux (x86_64 · Ubuntu 24.04 LTS)

| Package | How to run |
| --- | --- |
| `NodeEngine_V1.0.4-Beta_linux_x86_64.tar.gz` | Standalone Linux x86_64 bundle — extract the archive and run `./NodeEngine` inside `NodeEngine_V1.0.4-Beta_linux_x86_64`. |

Install system graphics/media libraries if missing and verify checksums against `SHA256SUMS.txt`:

```bash
sudo apt-get update && sudo apt-get install -y libgl1 libegl1 libxkbcommon-x11-0 libxcb-cursor0 ffmpeg
sha256sum -c SHA256SUMS.txt --ignore-missing
tar -xzf NodeEngine_V1.0.4-Beta_linux_x86_64.tar.gz
cd NodeEngine_V1.0.4-Beta_linux_x86_64
./NodeEngine
```

## SHA-256 Checksums

```text
DBA6C52294C7BA274995EA57AB4894DC4B52C4ED6009325143C221E5B9E6F4ED  NodeEngine_Setup_V1.0.4-Beta.exe
D2D82F5AC6DAD0EF6DBD7FAB0C6D9EDA50F5DB40BD8EB3FE1A69041C3F49FAD7  NodeEngine_Portable_V1.0.4-Beta_win64.zip
2212D545684CCEFFE106B057993BA9F18D045AF61704847D4B314AF5F68A39B1  NodeEngine_V1.0.4-Beta_linux_x86_64.tar.gz
```

## What's New in V1.0.4-Beta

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

This is a Beta pre-release (`V1.0.4-Beta`). Full Nuke `.nk` script interchange and third-party plug-ins are unverified. AI matte and tracking results vary with footage; inspect difficult frames and renders before delivery. On Linux, Roto Engine defaults to OpenCV CPU inference unless an ONNX Runtime execution provider is present, and the RAM/GPU resource policy uses the Python fallback unless the optional Rust native helper (`node_engine/core/native`) is built. Media paths refer to original files on disk, and only run Python scripts, User Fuses (`*.py`), or `.gizmo.json` presets you trust.

## License

Released under the [MIT License](LICENSE). Bundled third-party open-source libraries and the U²-Netp model (`U2NET-LICENSE.txt`) retain their respective licenses.
