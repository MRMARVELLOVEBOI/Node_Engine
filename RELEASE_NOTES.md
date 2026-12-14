# Node Engine V1.0.3-Beta

Windows x64 & Linux x86_64 beta pre-release by **MR MARVL LOVE BOI** · Proprietary (Closed Source)

> [!WARNING]
> **Pre-release (`V1.0.3-Beta`):** This is a beta pre-release intended for testing and feedback, not final production use. Features, UI behavior, and project compatibility may change before `V1.0.3` Stable. Always back up important projects and validate renders before production delivery.

## Downloads

Download the packages for your platform from [GitHub Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases).

### Windows (x64)

- `NodeEngine_Setup_V1.0.3-Beta.exe`: per-user Windows Setup wizard with Start Menu shortcuts, optional desktop shortcut, and `Uninstall_NodeEngine.exe`.
- `NodeEngine_Portable_V1.0.3-Beta_win64.zip`: portable build — extract the full ZIP and open `NodeEngine.exe`. Keep the `_engine` directory beside it.
- `SHA256SUMS.txt`: SHA-256 checksums for the Windows downloads.

Requires Windows 10 or 11 x64 with .NET Framework 4.8. Python 3.12 and application dependencies are bundled inside `_engine`, and proprietary modules run from an encrypted bytecode pack via a native Windows loader. These binaries are unsigned.

### Linux (x86_64 · Ubuntu 24.04 LTS)

- `NodeEngine_Closed_V1.0.3-Beta_linux_x86_64.tar.gz`: standalone Linux bundle — extract the archive and run `./NodeEngine` inside `NodeEngine_V1.0.3-Beta_Closed_linux_x86_64`.
- `SHA256SUMS.txt`: SHA-256 checksum for the Linux archive.

Tested on Ubuntu 24.04 LTS x86_64. Python 3.12 and application libraries are bundled alongside the encrypted `ne_core.pak` and native `ne_loader.so` runtime. Install system graphics/media libraries if missing:

```bash
sudo apt-get update && sudo apt-get install -y libgl1 libegl1 libxkbcommon-x11-0 libxcb-cursor0 ffmpeg
tar -xzf NodeEngine_Closed_V1.0.3-Beta_linux_x86_64.tar.gz
cd NodeEngine_V1.0.3-Beta_Closed_linux_x86_64
./NodeEngine
```

Verify downloads on Windows with `Get-FileHash <file> -Algorithm SHA256` or on Linux with `sha256sum <file>`.

## What's New in V1.0.3-Beta

### Theme, Finishing Nodes & Batch Render

- **Obsidian Red & Black Theme + Live Switcher**: Defaults to the **Red & Black** theme with instant live switching via **Edit → UI Theme** (`Red & Black` or `Classic Blue`), persisted locally.
- **5 New Finishing & Look-Dev Nodes (139 Total across 12 Categories)**:
  - **Color (`ToneMap`)**: `aces`, `reinhard`, and `uncharted2` 32-bit float HDR tone mapping.
  - **Filter (`Halation`, `Scanlines`, `Glitch`)**: photographic film halation bloom, CRT/broadcast scanline synthesizer, and seeded scanline/chromatic glitch displacement.
  - **Merge (`LightWrap`)**: 2-input edge wrap from background luminance onto foreground alpha.
- **Viewer Snapshot & Batch Render**:
  - **Render → Save Viewer Snapshot...** (`Ctrl+Shift+P`) exports the active Viewer frame directly.
  - **Render → Render All Write Nodes...** batch-renders all enabled `Write` nodes across the project range.

### Node Graph Upgrades

- **Minimap Radar**: Interactive viewport radar overlay with click/drag panning and graph zoom visibility.
- **Find Node (`Ctrl+F`)**: Instant search popup to jump directly to any node in the graph.
- **Swap A/B Inputs (`Shift+X`)**: Reverses primary two-input connections (`B`/`A` on `Merge2`, `LightWrap`, etc.).
- **Quick Rename / Label (`F2`)**: Rename or relabel selected nodes inline.
- **Branch Selection**: **Select Upstream Branch** and **Select Downstream Branch** via the **Tools** menu and context menu.
- **Wire Razor Cut (`Alt+Right-Drag`)**: Draw across pipes to slice connections cleanly.
- **Snap to Grid (`24px`)**, **Error Badges (`!`)**, and **Per-Node Timing Badges (`ms`)**: Toggleable via **Tools**.

### Viewer, Properties & Timeline Upgrades

- **Viewer Framing Guides & HUD Telemetry**: Toggleable `Title/Action Safe`, `Rule of Thirds`, `Center Cross`, or `All Guides`, plus an on-canvas `HUD` telemetry readout (`Viewer` toolbar and `&Viewer` menu).
- **Properties Filter, Reset & Expression Presets**: Live `"Filter knobs..."` search bar, card-level `↺` Reset All and per-knob `↺` Reset, plus right-click Expression Presets (`frame`, `frame * 0.1`, `sin(frame * 0.2) * 0.5 + 0.5`, `clamp(frame / 100.0, 0.0, 1.0)`, `Clear Expression`).
- **Timeline Loop Modes & Keyframe Jumps**: Cycle `Loop` / `Ping-Pong` / `Once` playback modes and jump directly across animated knob keys and Roto shape keys with `◄◆` / `◆►`.

### Reliability & Core Fixes

- Restored `.nk` export/import round-trip compatibility including single-input nodes with optional `mask` sockets.
- Hardened Roto Layers dock state sync, `Write` path validation, stale Roto/Studio/Viewer cleanup across project transitions, first-press playback with Roto Engine predictive cache, Dock recovery, and `NodeGraphView` Tab/Shift+Tab focus routing.
- Added cross-platform Linux x86_64 runtime support, including `onnxruntime` provider checking for clean CPU fallback when CUDA/DirectML is unavailable.

## Node Catalog (139 Nodes · 12 Categories)

| Category | Nodes |
|---|---|
| Image (5) | `Read`, `Write`, `Constant`, `CheckerBoard`, `ColorBars` |
| Draw (10) | `Roto`, `Noise`, `Ramp`, `Radial`, `Grid`, `Text2`, `Rectangle`, `Ellipse`, `RotoPaint`, `RotoEngine` |
| Time (11) | `FrameHold`, `TimeOffset`, `TimeBlur`, `Retime`, `TimeWarp`, `Reverse`, `FrameRange`, `Loop`, `Strobe`, `VectorGenerator`, `OpticalFlowBlend` |
| Channel (6) | `Copy`, `Shuffle`, `Remove`, `CopyAlpha`, `ChannelMerge`, `ShuffleCopy` |
| Color (29) | `Grade`, `ColorCorrect`, `Saturation`, `HueShift`, `Exposure`, `Invert`, `Clamp`, `OCIOColorSpace`, `Add`, `Multiply`, `Gamma`, `Contrast`, `Posterize`, `Monochrome`, `HSVTool`, `Colorspace`, `Log2Lin`, `ColorMatrix`, `ColorLookup`, `SoftClip`, `Solarize`, `Vibrance`, `WhiteBalance`, `Grain`, `ToneMap`, `Expression`, `Normalize`, `ColorWheels`, `RGBCurves` |
| Filter (30) | `Blur`, `Sharpen`, `Glow`, `Defocus`, `Erode`, `EdgeDetect`, `Median`, `Dilate`, `BoxBlur`, `Laplacian`, `Emboss`, `HighPass`, `UnsharpMask`, `Denoise`, `EdgeBlur`, `Bokeh`, `DirBlur`, `Pixelate`, `DropShadow`, `Vignette`, `Halation`, `Scanlines`, `Glitch`, `Inpaint`, `VectorBlur`, `ZDefocus`, `EdgeExtend`, `GodRays`, `ChromaticAberration`, `MinMax` |
| Keyer (7) | `Keyer`, `ScreenKeyer`, `LumaKey`, `ChromaKeyer`, `Despill`, `DifferenceKeyer`, `MatteControl` |
| Merge (10) | `Merge2`, `Switch`, `Dissolve`, `Premult`, `Unpremult`, `Keymix`, `LightWrap`, `Difference`, `ZMerge`, `MergeExpression` |
| Transform (19) | `Transform`, `Reformat`, `Crop`, `Mirror`, `CornerPin2D`, `Rotate`, `Scale`, `Translate`, `Flip`, `Flop`, `Tile`, `LensDistortion`, `Twirl`, `STMap`, `IDistort`, `Displace`, `Stabilize`, `Tracker`, `CameraTracker` |
| 3D (8) | `Camera3D`, `Card3D`, `Sphere3D`, `Cube3D`, `Light3D`, `TransformGeo`, `Scene3D`, `ScanlineRender` |
| Views (1) | `Viewer` |
| Other (3) | `Dot`, `BackdropNode`, `Group` |

## SHA-256 Checksums

### Windows (x64)

```text
560950A4813323C18C358A25C4BB4093354D9F66538BF8A481E2A875DCE75530  NodeEngine_Setup_V1.0.3-Beta.exe
BA06D14821A2E93D5B2B60643115F217FBF8D1C7B5A1FBA0AF824F5DF2645941  NodeEngine_Portable_V1.0.3-Beta_win64.zip
```

### Linux (x86_64)

See `SHA256SUMS.txt` generated alongside `NodeEngine_Closed_V1.0.3-Beta_linux_x86_64.tar.gz` on the release page.

## Known limits

This is a beta release (`V1.0.3-Beta`). Full `.nk` interchange and third-party plug-ins are not verified. AI matte and tracking quality varies with footage; inspect difficult frames and renders. On Linux, Roto Engine defaults to OpenCV CPU inference unless an ONNX Runtime execution provider is present. Media paths refer to the original files. Only run scripts you trust.

## License

Proprietary (All Rights Reserved). See bundled `LICENSE.txt`. Third-party open-source libraries and the U²-Netp model (`U2NET-LICENSE.txt`) retain their respective licenses.

[GitHub Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) · [Report an issue](https://github.com/MRMARVELLOVEBOI/Node_Engine/issues)
