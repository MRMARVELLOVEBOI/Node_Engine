# Node Engine V1.0.3 — Stable Windows Release

**Desktop VFX compositor** · Windows 10/11 x64 · MIT · By **MR MARVL LOVE BOI**

Node Engine is a native PySide6 node compositor with a 32-bit float linear RGBA pipeline, 2D/3D viewers, OpenEXR and OpenColorIO support, animation tools, and Python scripting.

## Install

1. Download `NodeEngine_Setup_V1.0.3.exe` to install for your Windows account, or download and extract `NodeEngine_Portable_V1.0.3_win64.zip`.
2. For the portable edition, keep the `_engine` folder beside `NodeEngine.exe`.
3. Launch Node Engine from the Start menu or open `NodeEngine.exe`.

Windows 10/11 x64 is required. The installer and portable edition bundle Python 3.12 and application dependencies. The installer can create an optional desktop shortcut. Builds are unsigned; compare SHA-256 values with `SHA256SUMS.txt` on the GitHub release.

## V1.0.3 highlights

- **Native `.ne` project files:** compressed, versioned project envelope with SHA-256 integrity verification and atomic saves. Open and Save default to `.ne`; legacy `.json` and `.nrea` projects remain readable and writable.
- **134 nodes across 12 categories**, including RotoPaint, Roto Engine, CameraTracker, Tracker, ColorWheels and RGBCurves.
- **Graph workflow tools:** left-to-right Auto Layout (`Ctrl+Alt+L`), workflow-aware backdrop names, dragging a backdrop moves its contained nodes, and right-click a wire to insert a Dot reroute.
- **Roto layers:** add, rename, delete and toggle vector Roto layers; visibility affects both the Viewer overlay and output.
- **Viewer compare:** side-by-side, top/bottom, difference and wipe modes.
- **Node previews:** toggle thumbnails for selected nodes with `Ctrl+Alt+P`.
- **Playback/cache:** responsive video playback with background frame caching; Roto Engine supports DirectML acceleration when available and CPU fallback.
- **Image pipeline:** 32-bit float RGBA, depth channel support, cycle-safe DAG evaluation and LRU caching.

## Node catalog

| Category | Nodes |
|---|---|
| Image | Read, Write, Constant, CheckerBoard, ColorBars |
| Draw | Roto, Noise, Ramp, Radial, Grid, Text2, Rectangle, Ellipse, RotoPaint, RotoEngine |
| Time | FrameHold, TimeOffset, TimeBlur, Retime, TimeWarp, Reverse, FrameRange, Loop, Strobe, VectorGenerator, OpticalFlowBlend |
| Channel | Copy, Shuffle, Remove, CopyAlpha, ChannelMerge, ShuffleCopy |
| Color | Grade, ColorCorrect, Saturation, HueShift, Exposure, Invert, Clamp, OCIOColorSpace, Add, Multiply, Gamma, Contrast, Posterize, Monochrome, HSVTool, Colorspace, Log2Lin, ColorMatrix, ColorLookup, SoftClip, Solarize, Vibrance, WhiteBalance, Grain, Expression, Normalize, ColorWheels, RGBCurves |
| Filter | Blur, Sharpen, Glow, Defocus, Erode, EdgeDetect, Median, Dilate, BoxBlur, Laplacian, Emboss, HighPass, UnsharpMask, Denoise, EdgeBlur, Bokeh, DirBlur, Pixelate, DropShadow, Vignette, Inpaint, VectorBlur, ZDefocus, EdgeExtend, GodRays, ChromaticAberration, MinMax |
| Keyer | Keyer, ScreenKeyer, LumaKey, ChromaKeyer, Despill, DifferenceKeyer, MatteControl |
| Merge | Merge2, Switch, Dissolve, Premult, Unpremult, Keymix, Difference, ZMerge, MergeExpression |
| Transform | Transform, Reformat, Crop, Mirror, CornerPin2D, Rotate, Scale, Translate, Flip, Flop, Tile, LensDistortion, Twirl, STMap, IDistort, Displace, Stabilize, Tracker, CameraTracker |
| 3D | Camera3D, Card3D, Sphere3D, Cube3D, Light3D, TransformGeo, Scene3D, ScanlineRender |
| Views | Viewer |
| Other | Dot, BackdropNode, Group |

Merge2 provides 30 operations, including custom per-channel expressions through MergeExpression.

## Keyboard shortcuts

| Context | Shortcut | Action |
|---|---|---|
| Node Graph | `Tab` | Search nodes |
| Node Graph | `R / W / M / G / C / B / T / K / O / .` | Create Read / Write / Merge2 / Grade / ColorCorrect / Blur / Transform / ScreenKeyer / Roto / Dot |
| Node Graph | `1`–`9` | Set or switch Viewer input |
| Node Graph | `Ctrl+Alt+L` | Auto Layout |
| Node Graph | Right-click wire / `Ctrl+Click` wire | Insert Dot reroute |
| Node Graph | `Ctrl+Shift+X` | Extract node and reconnect wire |
| Node Graph | `D` / `F` | Toggle bypass / frame all nodes |
| Viewer | `R / G / B / A` | Inspect a color channel |
| Viewer | `F` / `1` / `Space` | Fit / 100% zoom / play-pause |
| Global | `Ctrl+Alt+B` | Open Viewer Compare |
| Global | `Ctrl+Alt+P` | Toggle selected node thumbnails |
| Global | `Shift+S` / `S` / `F7` | Preferences / Project Settings / render selected Write |

## Known limits

This is a reconstructed release. Some baseline operations use bundled recovered bytecode. Nuke `.nk` interchange and third-party plug-ins have limited compatibility; validate important projects and renders before production use. Media paths refer to the original files.

## Source

The repository includes the Python application in `src/` and the recovered compatibility bytecode used by baseline operations in `Recovery/unpacked/modules/node_engine/`. The release packages additionally bundle Python 3.12, Qt and image libraries, the Roto Engine model, and DirectML runtime files. The source snapshot is provided for review and development; it does not replace the portable release bundle.

## License

MIT. See [LICENSE](LICENSE). Roto Engine includes the U²-Netp model from rembg; see the bundled model license and upstream acknowledgements.

[GitHub Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) · [Report an issue](https://github.com/MRMARVELLOVEBOI/Node_Engine/issues)
