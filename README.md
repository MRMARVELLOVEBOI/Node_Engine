# Node Engine — Desktop VFX Node Compositor

**V1.0.3** · 140 nodes · Windows x64 & Linux x86_64 · [MIT](LICENSE) · By **MR MARVL LOVE BOI**

**Portfolio:** [IYAPPAN](https://mrmarvelloveboi.github.io/IYAPPAN/)

Node Engine is a native PySide6/Qt6 desktop compositor for building visual effects with connected nodes. Combine footage, key backgrounds, track shots, rotoscope with AI or vector splines, grade in 32-bit float linear RGBA + `depth.Z`, and preview in 2D or 3D.

[GitHub Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) · [Release Notes](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases/tag/V1.0.3) · [Architecture & Roadmap](#architecture--version-roadmap) · [Node Catalog](#node-catalog-140-nodes--12-categories) · [Keyboard Shortcuts](#keyboard-shortcuts) · [Report an issue](https://github.com/MRMARVELLOVEBOI/Node_Engine/issues)

## Install

Open [Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) and download the package for your OS:

### Windows 10 / 11 (x64 · .NET Framework 4.8)

| Package | How to run |
| --- | --- |
| `NodeEngine_Setup_V1.0.3.exe` | Run the per-user installer for Start Menu shortcuts, optional Desktop shortcut, and `Uninstall_NodeEngine.exe`. |
| `NodeEngine_Portable_V1.0.3_win64.zip` | Extract the full ZIP and open `NodeEngine.exe`. Keep `_engine` beside it. |

Windows binaries are unsigned. Verify downloads with PowerShell against `SHA256SUMS.txt`:

```powershell
Get-FileHash .\NodeEngine_Setup_V1.0.3.exe -Algorithm SHA256
Get-FileHash .\NodeEngine_Portable_V1.0.3_win64.zip -Algorithm SHA256
```

### Linux (x86_64 · Ubuntu 24.04 LTS)

| Package | How to run |
| --- | --- |
| `NodeEngine_Closed_V1.0.3_linux_x86_64.tar.gz` | Standalone Linux x86_64 bundle — extract the archive and run `./NodeEngine` inside `NodeEngine_V1.0.3_Closed_linux_x86_64`. |

Install system graphics/media libraries if missing and verify checksums against `SHA256SUMS.txt`:

```bash
sudo apt-get update && sudo apt-get install -y libgl1 libegl1 libxkbcommon-x11-0 libxcb-cursor0 ffmpeg
sha256sum -c SHA256SUMS.txt --ignore-missing
tar -xzf NodeEngine_Closed_V1.0.3_linux_x86_64.tar.gz
cd NodeEngine_V1.0.3_Closed_linux_x86_64
./NodeEngine
```

## What's New in V1.0.3

- **Obsidian Red & Black Theme + Live Switcher:** Defaults to **Red & Black** with instant live switching via **Edit → UI Theme** (`Red & Black` or `Classic Blue`).
- **140 Nodes across 12 Categories:** Added `CubeLUT` (1D & 3D `.cube` LUT interpolation in `sRGB` or `linear` space) alongside `ToneMap` (`aces`/`reinhard`/`uncharted2`), `Halation`, `Scanlines`, `Glitch`, `LightWrap`, `RotoPaint`, `RotoEngine`, `ColorWheels`, `RGBCurves`, `Tracker`, `CameraTracker`, and `Group` presets (`.gizmo.json`).
- **Starter Comp Templates & Drag-and-Drop Import:** One-click comps under **File → New from Template** (*Film Grade + Halation + LUT*, *AI Roto Engine Cutout*, *Green Screen Key + LightWrap*, *3D Card + Camera + ScanlineRender*), plus drag-and-drop media, `.cube` LUTs, and `.ne`/`.json`/`.nk` projects onto the graph or window.
- **Command Palette (`Ctrl+Shift+K`) & About Diagnostics:** Searchable palette indexing menu commands and all 140 nodes, plus **Help → About Node Engine** showing live PySide6, OpenCV, OpenCL, OpenEXR, OpenColorIO, DirectML, and FFmpeg status.
- **Batch Render ETA & Cancel:** `Render` progress dialogs show per-frame ETA estimates, `[batch/total]` headers, and clean multi-Write cancellation in **Render → Render All Write Nodes...**.
- **Upgraded Node Graph, Viewer, Properties & Timeline:** Minimap Radar, **Find Node (`Ctrl+F`)**, **Swap A/B (`Shift+X`)**, **Quick Rename (`F2`)**, **Branch Selection**, **Wire Razor Cut (`Alt+Right-Drag`)**, **Snap to Grid (`24px`)**, error badges (`!`), timing badges (`ms`), Framing Guides, HUD telemetry, **Viewer Snapshot (`Ctrl+Shift+P`)**, Properties filter/reset/Expression Presets, and Timeline Loop/Ping-Pong/Once modes + keyframe jumps (`◄◆` / `◆►`).
- **Roto, AI Matte, Playback & `.ne` Projects:** Multi-layer vector Roto with auto-keying and key retiming, local U²-Netp `RotoEngine` (DirectML on Windows + OpenCV CPU fallback), predictive RAM/disk preview caching with NVDEC decode support, and compressed, SHA-256-verified `.ne` project saves (with `.nk`/`.json`/`.nrea` compatibility).

## Architecture & Version Roadmap

Visual overview of the **Node Engine** architecture (including upcoming `V1.0.4-Alpha` workspace & 180-node pipeline) and version-by-version evolution from `V1.0.0-Alpha` to `V1.0.4-Alpha`:

### System Architecture Mind Map

<img width="9718" height="7795" alt="image" src="https://github.com/user-attachments/assets/fd05a228-27cb-4b28-8ce9-24fb46a95c5b" />


### Version-by-Version Roadmap & Evolution

<img width="7066" height="5410" alt="image" src="https://github.com/user-attachments/assets/d1b85e73-ad4f-4609-a46a-346bc2936dec" />


## Node Catalog (140 Nodes · 12 Categories)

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
<summary>Color (30)</summary>

`Grade`, `ColorCorrect`, `Saturation`, `HueShift`, `Exposure`, `Invert`, `Clamp`, `OCIOColorSpace`, `Add`, `Multiply`, `Gamma`, `Contrast`, `Posterize`, `Monochrome`, `HSVTool`, `Colorspace`, `Log2Lin`, `ColorMatrix`, `ColorLookup`, `SoftClip`, `Solarize`, `Vibrance`, `WhiteBalance`, `Grain`, `ToneMap`, `CubeLUT`, `Expression`, `Normalize`, `ColorWheels`, `RGBCurves`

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
| Node Graph | `Ctrl+Shift+K` | Open Command Palette (menus + all 140 nodes) |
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

Full Nuke `.nk` script interchange and third-party plug-ins are unverified. AI matte and tracking results vary with footage; inspect difficult frames and renders before delivery. Media paths refer to original files on disk, and only run Python scripts or `.gizmo.json` presets you trust.

## License

The default branch contains documentation. The [V1.0.3 release](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases/tag/V1.0.3) provides packaged builds and GitHub-generated source archives.

Released under the [MIT License](LICENSE). Bundled third-party open-source libraries and the U²-Netp model (`U2NET-LICENSE.txt`) retain their respective licenses.
