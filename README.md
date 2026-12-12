# Node Engine — Desktop VFX Node Compositor

**V1.0.1 Stable** · Windows x64 · MIT · By **MR MARVL LOVE BOI**

Node Engine is a desktop compositor for building visual effects with connected nodes. Combine footage, key a background, grade a shot, and preview the result in 2D or 3D. The PySide6 interface uses a left-to-right, Blueprint-style graph. The image pipeline processes linear RGBA in 32-bit floating point and supports auxiliary channels such as `depth.Z`.

[GitHub Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) · [Node catalog](#node-catalog) · [Keyboard shortcuts](#keyboard-shortcuts) · [Report an issue](https://github.com/MRMARVELLOVEBOI/Node_Engine/issues)

## What's new in V1.0.1

- **127 nodes across 12 categories.** The 80 additions include `Expression`, `Shuffle`, `ZDefocus`, `VectorBlur`, `Stabilize`, and `OpticalFlowBlend`.
- **30 Merge2 operations**, up from 14. Use `MergeExpression` for a custom two-input formula.
- **Resizable workspace.** Drag the highlighted divider between Properties and Viewer. On narrow windows, scroll the Viewer toolbar horizontally.
- **Direct slider control.** Click a property slider to jump to a value, then drag to fine-tune it.
- **Frame handling.** `FrameHold` and `TimeOffset` now evaluate the requested upstream frame.

## Install on Windows

Use Windows 10 or 11 x64 with .NET Framework 4.8. Both packages include Python 3.12 and the compositor libraries.

Open [Releases](https://github.com/MRMARVELLOVEBOI/Node_Engine/releases) and check the version before downloading. Choose one V1.0.1 package.

| Package | How to run |
| --- | --- |
| `NodeEngine_Setup_V1.0.1.exe` | Run the installer for your Windows account. Open Node Engine from the Start menu. A desktop shortcut is optional. |
| `NodeEngine_Portable_V1.0.1_win64.zip` | Extract the entire ZIP, then open `NodeEngine.exe`. Keep the `_engine` folder beside the executable. |

The Windows binaries are unsigned. To check the download, compare the hash printed by PowerShell with the corresponding entry in `SHA256SUMS.txt` from the same release.

```powershell
Get-FileHash .\NodeEngine_Setup_V1.0.1.exe -Algorithm SHA256
Get-FileHash .\NodeEngine_Portable_V1.0.1_win64.zip -Algorithm SHA256
```

To uninstall the setup build, use **Windows Settings → Apps → Installed apps**. For the portable build, move any saved projects out of the extracted folder before removing it.

## Your first composite

1. Move the pointer over the Node Graph. Press `Tab`, search for `CheckerBoard`, and press `Enter`.
2. With the checkerboard selected, press `G` to add a `Grade` node. Connect the checkerboard output to the Grade image input if needed.
3. Select `Grade` and press `1` to send its output to Viewer input 1.
4. Double-click `Grade` and adjust a property slider. Press `D` over the graph to bypass the selected node, then press it again to restore the grade.
5. Save the project as JSON to preserve Node Engine settings. To render an image or sequence, connect a `Write` node, set its output path, select it, and press `F7`.

## Workspace and pipeline

- **Node Graph** — Drag a node onto a wire to insert it, or near a pin to snap-connect. Shake an inline node to extract it while preserving the upstream connection. Hold `Ctrl` to reveal reroute handles.
- **Preferences** — Open **Edit → Preferences** to choose 45° or 90° routing, Bézier curves, or straight wires. Adjust line thickness, corner radius, animated bubbles, and category colors. Choose Blueprint, Darker Nodes, Nuke Classic, or Minimal Glass. Preferences are stored in `~/.node_engine/preferences.json`.
- **Viewer** — Switch between nine inputs, compare images with an A/B wipe, inspect RGBA, luminance, or depth, and sample RGBA/HSV values. Adjust gain, gamma, and proxy resolution. Use the transform gizmo, draw roto polygons, or switch to the 3D viewport.
- **Animation and scripting** — Edit keyframes in the Curve Editor and Dope Sheet. Run trusted Python code in the Script Editor with `Ctrl+Enter`.
- **Media and color** — Work with OpenEXR float images and depth, PNG, JPEG, TIFF, and numbered sequences using `%04d` or `####`. MP4 and MOV support depends on available codecs. Use OpenColorIO for color-space transforms.
- **Evaluation** — The graph checks new connections for cycles and caches evaluated images using a least-recently-used policy.

## Node catalog

Expand a category to see every registered node. **Bold** names were added in V1.0.1.

<details>
<summary>Image (5)</summary>

Read, Write, Constant, CheckerBoard, ColorBars

</details>

<details>
<summary>Draw (8)</summary>

Roto, Noise, **Ramp**, **Radial**, **Grid**, **Text2**, **Rectangle**, **Ellipse**

</details>

<details>
<summary>Time (11)</summary>

FrameHold, TimeOffset, **TimeBlur**, **Retime**, **TimeWarp**, **Reverse**, **FrameRange**, **Loop**, **Strobe**, **VectorGenerator**, **OpticalFlowBlend**

</details>

<details>
<summary>Channel (6)</summary>

Copy, **Shuffle**, **Remove**, **CopyAlpha**, **ChannelMerge**, **ShuffleCopy**

</details>

<details>
<summary>Color (26)</summary>

Grade, ColorCorrect, Saturation, HueShift, Exposure, Invert, Clamp, OCIOColorSpace, **Add**, **Multiply**, **Gamma**, **Contrast**, **Posterize**, **Monochrome**, **HSVTool**, **Colorspace**, **Log2Lin**, **ColorMatrix**, **ColorLookup**, **SoftClip**, **Solarize**, **Vibrance**, **WhiteBalance**, **Grain**, **Expression**, **Normalize**

</details>

<details>
<summary>Filter (27)</summary>

Blur, Sharpen, Glow, Defocus, Erode, EdgeDetect, **Median**, **Dilate**, **BoxBlur**, **Laplacian**, **Emboss**, **HighPass**, **UnsharpMask**, **Denoise**, **EdgeBlur**, **Bokeh**, **DirBlur**, **Pixelate**, **DropShadow**, **Vignette**, **Inpaint**, **VectorBlur**, **ZDefocus**, **EdgeExtend**, **GodRays**, **ChromaticAberration**, **MinMax**

</details>

<details>
<summary>Keyer (7)</summary>

Keyer, ScreenKeyer, **LumaKey**, **ChromaKeyer**, **Despill**, **DifferenceKeyer**, **MatteControl**

</details>

<details>
<summary>Merge (9)</summary>

Merge2, Switch, Dissolve, Premult, Unpremult, **Keymix**, **Difference**, **ZMerge**, **MergeExpression**

</details>

<details>
<summary>Transform (17)</summary>

Transform, Reformat, Crop, Mirror, CornerPin2D, **Rotate**, **Scale**, **Translate**, **Flip**, **Flop**, **Tile**, **LensDistortion**, **Twirl**, **STMap**, **IDistort**, **Displace**, **Stabilize**

</details>

<details>
<summary>3D (8)</summary>

Camera3D, Card3D, Sphere3D, Cube3D, Light3D, TransformGeo, Scene3D, ScanlineRender

</details>

<details>
<summary>Views (1)</summary>

Viewer

</details>

<details>
<summary>Other (2)</summary>

Dot, BackdropNode

</details>

<details>
<summary>All 30 Merge2 operations</summary>

`over`, `under`, `plus`, `minus`, `multiply`, `screen`, `overlay`, `max`, `min`, `difference`, `atop`, `stencil`, `mask`, `copy`, `average`, `divide`, `from`, `geometric`, `hypot`, `exclusion`, `hard-light`, `soft-light`, `color-burn`, `color-dodge`, `linear-light`, `pin-light`, `in`, `out`, `xor`, `matte`

</details>

## Expressions and motion tools

The `Expression` node evaluates `expr0` through `expr3` for red, green, blue, and alpha respectively. Available variables include `r`, `g`, `b`, `a`, `x`, `y`, `width`, `height`, `frame`, and `pi`.

| Node | What to try |
| --- | --- |
| `Expression` | Set `expr0` to `clamp(1-r)` to invert and clamp red. Use `x/max(width-1,1)` for a horizontal ramp. |
| `MergeExpression` | Enter `A*0.25+B*0.75` to blend 25% of input A with 75% of input B. |
| `VectorGenerator` | Inspect red and green for horizontal and vertical motion in pixels. |
| `Stabilize` | Set a reference frame to compensate for translation. |
| `ZDefocus` | Connect a depth map to the second input. The node reads its red channel. Without that input, it uses embedded depth or falls back to alpha. |
| `STMap` | Supply normalized U and V coordinates in the red and green channels. |

Invalid expressions leave the affected channel unchanged. An invalid merge formula falls back to the selected operation.

## Keyboard shortcuts

| Context | Shortcut | Action |
| --- | --- | --- |
| Node Graph | `Tab` | Search for a node |
| Node Graph | `R` / `W` / `M` | Create Read / Write / Merge2 |
| Node Graph | `G` / `C` / `B` | Create Grade / ColorCorrect / Blur |
| Node Graph | `T` / `K` / `O` / `.` | Create Transform / ScreenKeyer / Roto / Dot |
| Node Graph | `1`–`9` | Connect the selection to a Viewer input or switch inputs |
| Node Graph | `Q` / `Shift+A` | Align horizontally / vertically |
| Node Graph | `Ctrl+Click` on a wire | Insert a Dot |
| Node Graph | `Ctrl+Shift+X` | Extract an inline node and reconnect the wire |
| Node Graph | `D` / `F` | Toggle bypass / frame all nodes |
| Viewer | `R` / `G` / `B` / `A` | Inspect red / green / blue / alpha |
| Viewer | `F` / `1` / `Space` | Fit / zoom to 100% / play or pause |
| Script Editor | `Ctrl+Enter` | Run Python code |
| Global | `Shift+S` / `S` / `F7` | Preferences / Project Settings / render selected Write |

## Compatibility and release checks

Node Engine supports `.nk` import and export. Some nodes implement a subset of Nuke controls, and full script interchange is unverified. Keep a JSON copy before exchanging projects. `Text2` uses OpenCV fonts with limited character support.

V1.0.1 includes compiled Python modules from the original application. Use the Windows packages to run this build. The repository alone does not contain a complete source build.

Both Windows packages were extracted and checked on the build machine. Tests covered startup, creation of all 127 node types, sample rendering for the 80 additions, all 30 Merge2 operations, JSON round trips, undo/redo, Tab search, and panel and slider dragging.

## License

Node Engine is released under the [MIT License](LICENSE). Bundled third-party libraries retain their own licenses.
