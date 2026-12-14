# Node Engine — Desktop VFX Node Compositor

**V1.0.3-Beta** · Windows x64 & Linux x86_64 · [MIT](LICENSE) · By **MR MARVL LOVE BOI**

Node Engine is a native PySide6/Qt6 desktop compositor for building visual effects with connected nodes. Combine footage, key backgrounds, track shots, rotoscope with AI or vector splines, grade in 32-bit float linear RGBA + `depth.Z`, and preview in 2D or 3D.

[GitHub Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) · [Release Notes](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases/tag/V1.0.3-Beta) · [Node Catalog](#node-catalog-139-nodes--12-categories) · [Keyboard Shortcuts](#keyboard-shortcuts) · [Report an issue](https://github.com/MRMARVELLOVEBOI/Node_Engine/issues)

> [!WARNING]
> **Latest pre-release (`V1.0.3-Beta`):** Beta build for testing and feedback. For the previous stable Windows build (`V1.0.2`), check [Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases).

## Install

Open [Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) and download the package for your OS:

### Windows 10 / 11 (x64 · .NET Framework 4.8)

| Package | How to run |
| --- | --- |
| `NodeEngine_Setup_V1.0.3-Beta.exe` | Run the per-user installer for Start Menu shortcuts, optional Desktop shortcut, and `Uninstall_NodeEngine.exe`. |
| `NodeEngine_Portable_V1.0.3-Beta_win64.zip` | Extract the full ZIP and open `NodeEngine.exe`. Keep `_engine` beside it. |

Windows binaries are unsigned. Verify downloads with PowerShell against `SHA256SUMS.txt`:

```powershell
Get-FileHash .\NodeEngine_Setup_V1.0.3-Beta.exe -Algorithm SHA256
Get-FileHash .\NodeEngine_Portable_V1.0.3-Beta_win64.zip -Algorithm SHA256
```

### Linux (x86_64 · Ubuntu 24.04 LTS)

| Package | How to run |
| --- | --- |
| `NodeEngine_V1.0.3-Beta_linux_x86_64.tar.gz` | Extract the archive and run `./NodeEngine` inside `NodeEngine_V1.0.3-Beta_Closed_linux_x86_64`. |

Install system graphics/media libraries if missing and verify checksums against `SHA256SUMS.txt`:

```bash
sudo apt-get update && sudo apt-get install -y libgl1 libegl1 libxkbcommon-x11-0 libxcb-cursor0 ffmpeg
sha256sum -c SHA256SUMS.txt --ignore-missing
tar -xzf NodeEngine_V1.0.3-Beta_linux_x86_64.tar.gz
cd NodeEngine_V1.0.3-Beta_Closed_linux_x86_64
./NodeEngine
```

## Highlights in V1.0.3-Beta

- **Obsidian Red & Black Theme + Live Switcher:** Defaults to **Red & Black** with instant switching via **Edit → UI Theme** (`Red & Black` or `Classic Blue`).
- **139 Nodes across 12 Categories:** Includes `ToneMap`, `Halation`, `Scanlines`, `Glitch`, and `LightWrap`, alongside `RotoPaint`, `RotoEngine`, `ColorWheels`, `RGBCurves`, `Tracker`, `CameraTracker`, and `Group` presets (`.gizmo.json`).
- **Upgraded Node Graph:** Minimap Radar overlay, **Find Node (`Ctrl+F`)**, **Swap A/B (`Shift+X`)**, **Quick Rename (`F2`)**, **Select Upstream/Downstream Branch**, **Wire Razor Cut (`Alt+Right-Drag`)**, **Snap to Grid (`24px`)**, error badges (`!`), timing badges (`ms`), workflow-named Backdrops, Auto Layout (`Ctrl+Alt+L`), and node thumbnails (`Ctrl+Alt+P`).
- **Viewer, Properties & Timeline:** Framing Guides (`Title/Action Safe`, `Rule of Thirds`, `Center Cross`, `All Guides`), HUD telemetry, A/B Compare (`Ctrl+Alt+B`), ROI (`Ctrl+Alt+R`), RGB/Waveform/Vectorscope (`Ctrl+Alt+T`), **Viewer Snapshot (`Ctrl+Shift+P`)**, **Render All Write Nodes**, Properties knob filter / reset (`↺`) / Expression Presets, and Timeline `Loop` / `Ping-Pong` / `Once` + keyframe jumps (`◄◆` / `◆►`).
- **Roto, AI Matte & Playback Cache:** Multi-layer vector Roto with auto-keying and key retiming, local U²-Netp `RotoEngine` (DirectML on Windows + OpenCV CPU fallback) with Smart Roto spline propagation/bake, and background RAM/disk preview caching with NVDEC hardware decode support.
- **Native `.ne` Projects:** Compressed, versioned envelope with SHA-256 integrity verification and atomic saves (`.json`, `.nrea`, and `.nk` compatibility paths also included).

## Node Catalog (139 Nodes · 12 Categories)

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
<summary>Color (29)</summary>

`Grade`, `ColorCorrect`, `Saturation`, `HueShift`, `Exposure`, `Invert`, `Clamp`, `OCIOColorSpace`, `Add`, `Multiply`, `Gamma`, `Contrast`, `Posterize`, `Monochrome`, `HSVTool`, `Colorspace`, `Log2Lin`, `ColorMatrix`, `ColorLookup`, `SoftClip`, `Solarize`, `Vibrance`, `WhiteBalance`, `Grain`, `ToneMap`, `Expression`, `Normalize`, `ColorWheels`, `RGBCurves`

</details>

<details>
<summary>Filter (30)</summary>

`Blur`, `Sharpen`, `Glow`, `Defocus`, `Erode`, `EdgeDetect`, `Median`, `Dilate`, `BoxBlur`, `Laplacian`, `Emboss`, `HighPass`, `UnsharpMask`, `Denoise`, `EdgeBlur`, `Bokeh`, `DirBlur`, `Pixelate`, `DropShadow`, `Vignette`, `Halation`, `Scanlines`, `Glitch`, `Inpaint`, `VectorBlur`, `ZDefocus`, `EdgeExtend`, `GodRays`, `ChromaticAberration`, `MinMax`

</details>

<details>
<summary>Keyer (7)</summary>

`Keyer`, `ScreenKeyer`, `LumaKey`, `ChromaKeyer`, `Despill`, `DifferenceKeyer`, `MatteControl`

</details>

<details>
<summary>Merge (10)</summary>

`Merge2` (30 blend ops), `Switch`, `Dissolve`, `Premult`, `Unpremult`, `Keymix`, `LightWrap`, `Difference`, `ZMerge`, `MergeExpression`

</details>

<details>
<summary>Transform (19)</summary>

`Transform`, `Reformat`, `Crop`, `Mirror`, `CornerPin2D`, `Rotate`, `Scale`, `Translate`, `Flip`, `Flop`, `Tile`, `LensDistortion`, `Twirl`, `STMap`, `IDistort`, `Displace`, `Stabilize`, `Tracker`, `CameraTracker`

</details>

<details>
<summary>3D (8)</summary>

`Camera3D`, `Card3D`, `Sphere3D`, `Cube3D`, `Light3D`, `TransformGeo`, `Scene3D`, `ScanlineRender`

</details>

<details>
<summary>Views & Other (4)</summary>

`Viewer`, `Dot`, `BackdropNode`, `Group`

</details>

## Keyboard Shortcuts

| Context | Shortcut | Action |
| --- | --- | --- |
| Node Graph | `Tab` / `Ctrl+F` | Search / Find node in graph |
| Node Graph | `R / W / M / G / C / B / T / K / O / .` | Create Read / Write / Merge2 / Grade / ColorCorrect / Blur / Transform / ScreenKeyer / Roto / Dot |
| Node Graph | `Shift+X` / `F2` | Swap A/B inputs / Rename or label node |
| Node Graph | `Ctrl+Click` wire / `Alt+Right-Drag` | Insert Dot reroute / Razor cut wires |
| Node Graph | `Ctrl+Alt+L` / `Ctrl+Alt+D` | Auto Layout / Workflow-named Backdrop |
| Node Graph | `Ctrl+G` / `Ctrl+Shift+G` | Group / Ungroup selection |
| Node Graph | `1`–`9` / `D` / `F` | Viewer inputs / Toggle disable / Frame all |
| Viewer | `R / G / B / A` / `F` / `1` / `Space` | Inspect channel / Fit / 100% / Play-pause |
| Global | `Ctrl+Shift+P` / `F7` | Save Viewer Snapshot / Render selected Write |
| Global | `Ctrl+Alt+B` / `Ctrl+Alt+P` / `Ctrl+Alt+R` / `Ctrl+Alt+T` | Compare / Thumbnails / ROI / Studio Scopes |
| Global | `F11` / `Shift+S` / `S` | Fullscreen Viewer / Preferences / Project Settings |

## Known Limits

`V1.0.3-Beta` is a pre-release beta build. Full Nuke `.nk` script interchange and third-party plug-ins are unverified. AI matte and tracking results vary with footage; inspect difficult frames and renders before delivery. Media paths refer to original files on disk, and only run Python scripts or `.gizmo.json` presets you trust.

## License

Released under the [MIT License](LICENSE). Bundled third-party open-source libraries and the U²-Netp model (`U2NET-LICENSE.txt`) retain their respective licenses.
