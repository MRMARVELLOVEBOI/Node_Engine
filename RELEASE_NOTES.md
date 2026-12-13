# Node Engine V1.0.2 Stable

Windows x64 stable release by **MR MARVL LOVE BOI** · [MIT License](LICENSE)

## Downloads

Download the latest packages from [GitHub Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases):

- `NodeEngine_Setup_V1.0.2.exe`: installs for the current user with a Start Menu shortcut, optional desktop shortcut, and `Uninstall_NodeEngine.exe`.
- `NodeEngine_Portable_V1.0.2_win64.zip`: portable build — extract the full ZIP and open `NodeEngine.exe`. Keep the `_engine` directory beside it.
- `SHA256SUMS.txt`: SHA-256 checksums for both downloads.

Requires Windows 10 or 11 x64 with .NET Framework 4.8. Python 3.12 and application dependencies are bundled inside `_engine`, and compiled modules run from an encrypted bytecode pack via a native Windows loader. These binaries are unsigned.

## Changes since V1.0.1

- Added native `.ne` project files with a compressed, versioned envelope, SHA-256 integrity verification, and atomic saves.
- Open and Save default to `.ne`; legacy `.json` and `.nrea` project files remain readable and writable.
- Expanded to 134 nodes across 12 categories, including seven new node types (`RotoPaint`, `RotoEngine`, `ColorWheels`, `RGBCurves`, `Tracker`, `CameraTracker`, and `Group`) plus expanded Draw, Color, Filter, and Transform tools.
- Added workflow-aware automatic backdrop titles, backdrop-contained node dragging, and dependency-based Auto Layout (`Ctrl+Alt+L`).
- Right-click or `Ctrl+Click` a graph wire to insert a `Dot` reroute.
- Added Roto layer management with layer visibility affecting both the Viewer overlay and rendered output.
- Added Viewer Compare (`Ctrl+Alt+B`), node thumbnails (`Ctrl+Alt+P`), responsive video playback, and background RAM/disk preview caching.
- Roto Engine uses DirectML acceleration when available, with OpenCV CPU fallback.

## Features

### Node suite

- **134 registered nodes across 12 categories:** Image, Draw, Time, Channel, Color, Filter, Keyer, Merge, Transform, 3D, Views, and Other.
- **Draw:** `Roto`, `RotoPaint`, `RotoEngine`, `Noise`, `Ramp`, `Radial`, `Grid`, `Text2`, `Rectangle`, and `Ellipse`.
- **Time:** `FrameHold`, `TimeOffset`, `TimeBlur`, `Retime`, `TimeWarp`, `Reverse`, `FrameRange`, `Loop`, `Strobe`, `VectorGenerator`, and `OpticalFlowBlend`.
- **Color:** `Grade`, `ColorCorrect`, `ColorWheels`, `RGBCurves`, `Saturation`, `HueShift`, `Exposure`, `Invert`, `Clamp`, `OCIOColorSpace`, `Contrast`, `Gamma`, `WhiteBalance`, and more.
- **Filter & Keyer:** `Blur`, `Sharpen`, `Glow`, `Defocus`, `Erode`, `EdgeDetect`, `Denoise`, `Bokeh`, `Keyer`, `ScreenKeyer`, `ChromaKeyer`, `Despill`, and `MatteControl`.
- **Merge:** `Merge2` provides 30 blend operations; `MergeExpression` supports custom per-channel expressions. Additional merge nodes include `Switch`, `Dissolve`, `Keymix`, `Difference`, and `ZMerge`.
- **Transform & 3D:** `Transform`, `Reformat`, `Crop`, `CornerPin2D`, `Tracker`, `CameraTracker`, `Camera3D`, `Card3D`, `Sphere3D`, `Cube3D`, `Light3D`, `Scene3D`, and `ScanlineRender`.

### Node graph and workspace

- Tab node search, configurable node shortcuts, nine Viewer inputs, node disable controls, and adjustable graph zoom limits.
- Right-click a wire or `Ctrl+Click` it to insert a `Dot` reroute; extract a node while preserving the connection; use graph alignment and left-to-right dependency Auto Layout (`Ctrl+Alt+L`).
- Create workflow-named backdrops, rename them with local AI naming, drag backdrops with their contained nodes, and resize or recolor them.
- Group connected 2D effects, edit the internal graph, choose the output, and save or load reusable `.gizmo.json` presets.
- Toggle node thumbnails (`Ctrl+Alt+P`), use Viewer regions of interest (`Ctrl+Alt+R`) for supported effects, and save or restore named workspace layouts.

### Roto and Roto Engine

- Nuke-style Roto toolbar with Bézier, Cusped Bézier, B-spline, freehand, ellipse, and rectangle drawing tools. Edit points and tangents, transform shapes, and adjust feather and opacity.
- Roto supports undo/redo, automatic key creation when a shape is edited on a new frame, pose interpolation between keys, and hold outside the keyed range.
- Select, drag to retime, copy, paste, and delete timeline keys (`Ctrl+C`/`Ctrl+V`, `Ctrl+Z`/`Ctrl+Shift+Z`).
- Manage Roto layers; layer visibility affects both the Viewer overlay and rendered output.
- Roto Engine uses a local U²-Netp AI model for foreground masks. Include/exclude points, adjust threshold/softness/feather/expansion, and output Cutout, Alpha, or Matte.
- Trace an editable spline from the AI mask, draw or adjust its outline, propagate shapes across frames with optical flow, correct and lock keys, then bake the animation to an editable `Roto` node. Smart Roto can refine outline points from the AI matte.
- DirectML inference is used when available, with OpenCV CPU fallback. Review edges, occlusions, cuts, and fast motion.

### Viewer, playback, and cache

- 2D/3D Viewer with nine inputs, RGBA/RGB/channel inspection, adjustable controls, zoom and fit, fullscreen (`F11`), and pixel inspection.
- Compare two inputs (`Ctrl+Alt+B`) with side-by-side, top/bottom, difference, or adjustable wipe modes. Histogram, waveform, and vectorscope are available in Studio tools (`Ctrl+Alt+T`).
- Video playback starts before the full range is cached. A background RAM cache prioritizes the playhead and upcoming frames; timeline progress shows cached ranges. Uncached Roto Engine playback uses a live optical-flow mask preview.
- Playback uses a lightweight preview and follows project FPS; pause to inspect at the selected Viewer resolution. NVIDIA NVDEC is used for supported footage when available, with OpenCV decoding fallback.
- RAM cache has configurable capacity. Roto Engine preview frames can persist to disk and be reused for matching graphs.

### Projects, formats, and scripting

- Native `.ne` project files store the graph in a compressed, versioned envelope with SHA-256 integrity verification and atomic saves. Open and Save default to `.ne`; `.json` and `.nrea` remain readable and writable as legacy formats.
- Supports OpenEXR, PNG, JPEG, TIFF, image sequences, and video. Nuke `.nk` import/export is provided as a compatibility path.
- Includes Python scripting, Curve Editor, Dope Sheet, and render controls. Project recovery autosaves changed graphs locally.
- The image pipeline uses 32-bit float linear RGBA with depth support, cycle-safe graph evaluation, and LRU frame caching.

## SHA-256 Checksums

```text
E3116DC6DE5ADDF12FED7D4FF89313444C67AB5F0C9B6A23317498F25FF82D40  NodeEngine_Setup_V1.0.2.exe
6FE861626B7BEDBA779CF1D777C02EC0F6AC47F561151016C6DA9239A5425512  NodeEngine_Portable_V1.0.2_win64.zip
```

## Known limits

Full `.nk` interchange and third-party plug-ins are not verified. AI matte and tracking quality varies with footage; inspect difficult frames and renders. Media paths refer to the original files. Only run scripts you trust.

## License

Released under the [MIT License](LICENSE). Bundled third-party open-source libraries and the U²-Netp model retain their respective licenses.

[README](README.md) · [GitHub Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) · [Report an issue](https://github.com/MRMARVELLOVEBOI/Node_Engine/issues)
