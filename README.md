# Node Engine — Desktop VFX Node Compositor

**V1.0.4-Alpha** · Windows x64 & Linux x86_64 · [MIT](LICENSE) · By **MR MARVL LOVE BOI** · [Portfolio](https://mrmarvelloveboi.github.io/IYAPPAN/)

Node Engine is a native PySide6/Qt6 desktop compositor for building visual effects with connected nodes. Combine footage, key backgrounds, track shots, rotoscope with AI or vector splines, grade in 32-bit float linear RGBA + `depth.Z`, build particle and Fusion-style (`FS`) graphs, and preview in 2D or 3D.

[GitHub Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) · [Release Notes](RELEASE_NOTES.md) · [Node Catalog](#node-catalog-180-nodes--13-categories-12-nk--fusion-fs) · [Keyboard Shortcuts](#keyboard-shortcuts) · [Report an issue](https://github.com/MRMARVELLOVEBOI/Node_Engine/issues)

> [!WARNING]
> **Pre-release (`V1.0.4-Alpha`):** Feature preview release for testing and feedback. Back up important projects and validate renders before production use. For stable production testing, see `V1.0.3` in [Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases).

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
| `NodeEngine_Setup_V1.0.4-Alpha.exe` | Run the per-user installer for Start Menu shortcuts, optional Desktop shortcut, and `Uninstall_NodeEngine.exe`. |
| `NodeEngine_Portable_V1.0.4-Alpha_win64.zip` | Extract the full ZIP and open `NodeEngine.exe`. Keep `_engine` beside it. |

Windows binaries are unsigned. Verify downloads with PowerShell against `SHA256SUMS.txt`:

```powershell
Get-FileHash .\NodeEngine_Setup_V1.0.4-Alpha.exe -Algorithm SHA256
Get-FileHash .\NodeEngine_Portable_V1.0.4-Alpha_win64.zip -Algorithm SHA256
```

### Linux (x86_64 · Ubuntu 24.04 LTS)

| Package | How to run |
| --- | --- |
| `NodeEngine_V1.0.4-Alpha_linux_x86_64.tar.gz` | Standalone Linux x86_64 bundle — extract the archive and run `./NodeEngine` inside `NodeEngine_V1.0.4-Alpha_linux_x86_64`. |

Install system graphics/media libraries if missing and verify checksums against `SHA256SUMS.txt`:

```bash
sudo apt-get update && sudo apt-get install -y libgl1 libegl1 libxkbcommon-x11-0 libxcb-cursor0 ffmpeg
sha256sum -c SHA256SUMS.txt --ignore-missing
tar -xzf NodeEngine_V1.0.4-Alpha_linux_x86_64.tar.gz
cd NodeEngine_V1.0.4-Alpha_linux_x86_64
./NodeEngine
```

## What's New in V1.0.4-Alpha

- **DaVinci Resolve Fusion Suite (`FS` · 32 Nodes + User Fuses):** Grouped under `FS` toolbars below the 12 `NK` categories, with `Ctrl+N` (All NK Nodes), `Ctrl+F` (All FS Nodes), `Ctrl+Shift+F` (Find Node in Graph), `Ctrl+Shift+V` Paste Instance / `Make Local`, FS Expression Modifiers (`wiggle`, `wave`, `bounce`, `audio_peak`), drop-in User Fuses (`*.py`), and 3 Fusion Starter Templates.
- **3D Workspace Pro (`ReadGeo`, `Project3D`, Enhanced `ScanlineRender`):** Load `.obj`, `.stl`, and `.ply` meshes with UVs and transform controls, project 2D images onto 3D geometry via `Project3D`, and navigate the 3D Viewport HUD (`Persp`/`Front`/`Top`/`Side`/`Back`/`Cam Node`, `Shaded`/`Wire`/`Shaded+Wire`, `F` Fit Scene).
- **OpenCL GPU Acceleration & Studio Benchmark:** `cv2.UMat` OpenCL acceleration for heavy blur/warp/look-dev nodes plus a **Run GPU Benchmark (1080p)** tool in **Studio**.
- **2D Viewer & Timeline Upgrades:** `Shift+W` A/B Split Wipe, `Shift+Q` Dual Side-by-Side A | B view, 2D Viewer TRS/Crop/CornerPin2D gizmos, `1:8` Proxy (`Ctrl+P`), WAV/FFmpeg audio peak waveform on the Timeline scrubber, and one-click `Tracker` → animated `CornerPin2D` bake.
- **DAG, Presets & Render Queue:** Expression dependency wires (`[fx]`) and bookmarks (`Ctrl+Shift+1..9` / `Shift+1..9`), After Effects–style **Effects & Presets** (`Ctrl+Alt+E`) and **Window** workspace persistence, interactive Curve Editor & Dope Sheet (`ease_in`/`ease_out`), Command Palette (`Ctrl+Shift+K`), and **Render Queue Manager** (`Ctrl+Shift+R`).
- **Roto, AI Matte & `.ne` Projects:** Multi-layer vector Roto with marquee drag-select and auto-keying, local U²-Netp `RotoEngine` (DirectML on Windows + OpenCV CPU fallback), predictive RAM/disk preview caching with NVDEC decode support, and SHA-256-verified `.ne` project saves.

## Node Catalog (180 Nodes · 13 Categories: 12 NK + Fusion FS)

<details>
<summary>Image (5)</summary>

`Read`, `Write`, `Constant`, `CheckerBoard`, `ColorBars`

</details>

<details>
<summary>Draw (10)</summary>

`Roto`, `Noise`, `Ramp`, `Radial`, `Grid`, `Text2`, `Rectangle`, `Ellipse`, `RotoPaint`, `RotoEngine`

</details>

<details>
<summary>Time (11)</summary>

`FrameHold`, `TimeOffset`, `TimeBlur`, `Retime`, `TimeWarp`, `Reverse`, `FrameRange`, `Loop`, `Strobe`, `VectorGenerator`, `OpticalFlowBlend`

</details>

<details>
<summary>Channel (6)</summary>

`Copy`, `Shuffle`, `Remove`, `CopyAlpha`, `ChannelMerge`, `ShuffleCopy`

</details>

<details>
<summary>Color (32)</summary>

`Grade`, `ColorCorrect`, `Saturation`, `HueShift`, `Exposure`, `Invert`, `Clamp`, `OCIOColorSpace`, `Add`, `Multiply`, `Gamma`, `Contrast`, `Posterize`, `Monochrome`, `HSVTool`, `Colorspace`, `Log2Lin`, `ColorMatrix`, `ColorLookup`, `SoftClip`, `Solarize`, `Vibrance`, `WhiteBalance`, `Grain`, `ToneMap`, `CubeLUT`, `SplitTone`, `MatchGrade`, `Expression`, `Normalize`, `ColorWheels`, `RGBCurves`

</details>

<details>
<summary>Filter (31)</summary>

`Blur`, `Sharpen`, `Glow`, `Defocus`, `Erode`, `EdgeDetect`, `Median`, `Dilate`, `BoxBlur`, `Laplacian`, `Emboss`, `HighPass`, `UnsharpMask`, `Denoise`, `EdgeBlur`, `Bokeh`, `DirBlur`, `Pixelate`, `DropShadow`, `Vignette`, `Halation`, `Scanlines`, `Glitch`, `Inpaint`, `AnamorphicStreak`, `VectorBlur`, `ZDefocus`, `EdgeExtend`, `GodRays`, `ChromaticAberration`, `MinMax`

</details>

<details>
<summary>Keyer (7)</summary>

`Keyer`, `ScreenKeyer`, `LumaKey`, `ChromaKeyer`, `Despill`, `DifferenceKeyer`, `MatteControl`

</details>

<details>
<summary>Merge (11)</summary>

`Merge2` (30 blend ops), `Switch`, `Dissolve`, `Premult`, `Unpremult`, `Keymix`, `LightWrap`, `Difference`, `ZMerge`, `MergeExpression`, `LayerContactSheet`

</details>

<details>
<summary>Transform (20)</summary>

`Transform`, `Reformat`, `Crop`, `Mirror`, `CornerPin2D`, `Rotate`, `Scale`, `Translate`, `Flip`, `Flop`, `Tile`, `LensDistortion`, `Twirl`, `STMap`, `IDistort`, `Displace`, `CameraShake`, `Stabilize`, `Tracker`, `CameraTracker`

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
| Node Graph | `Ctrl+Shift+F` / `Ctrl+Shift+K` | Find node in graph / Command Palette (menus + 180 nodes) |
| Node Graph | `R / W / M / G / C / B / T / K / O / .` | Create Read / Write / Merge2 / Grade / ColorCorrect / Blur / Transform / ScreenKeyer / Roto / Dot |
| Node Graph | `Shift+X` / `F2` / `Ctrl+Shift+V` | Swap A/B inputs / Rename node / Paste Instance |
| Node Graph | `Ctrl+Click` wire / `Alt+Right-Drag` | Insert Dot reroute / Razor cut wires |
| Node Graph | `Ctrl+Alt+L` / `Ctrl+Alt+D` | Auto Layout / Workflow-named Backdrop |
| Node Graph | `Ctrl+Shift+1..9` / `Shift+1..9` | Save / Jump to DAG viewport bookmarks |
| Node Graph | `Ctrl+G` / `Ctrl+Shift+G` | Group / Ungroup selection |
| Node Graph | `1`–`9` / `D` / `F` | Viewer inputs / Toggle disable / Frame all |
| Viewer | `Shift+W` / `Shift+Q` | Toggle A/B Split Wipe / Dual Side-by-Side A \| B |
| Viewer | `Ctrl+P` / `R / G / B / A` / `F` / `1` / `Space` | Cycle proxy (`1:1`–`1:8`) / Inspect channel / Fit / 100% / Play-pause |
| Global | `Ctrl+Shift+P` / `Ctrl+Shift+R` / `F7` | Save Viewer Snapshot / Render Queue Manager / Render selected Write |
| Global | `Ctrl+Alt+B` / `Ctrl+Alt+P` / `Ctrl+Alt+R` / `Ctrl+Alt+T` / `Ctrl+Alt+E` | Compare / Thumbnails / ROI / Studio Scopes / Effects & Presets |
| Global | `F11` / `Shift+S` / `S` | Fullscreen Viewer / Preferences / Project Settings |

## Known Limits

This is an Alpha feature preview release (`V1.0.4-Alpha`). Full Nuke `.nk` script interchange and third-party plug-ins are unverified. AI matte and tracking results vary with footage; inspect difficult frames and renders before delivery. On Linux, Roto Engine defaults to OpenCV CPU inference unless an ONNX Runtime execution provider is present. Media paths refer to original files on disk, and only run Python scripts, User Fuses (`*.py`), or `.gizmo.json` presets you trust.

## License

Released under the [MIT License](LICENSE). Bundled third-party open-source libraries and the U²-Netp model (`U2NET-LICENSE.txt`) retain their respective licenses.

