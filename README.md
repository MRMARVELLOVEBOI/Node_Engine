# Node Engine — Desktop VFX Node Compositor

**Author:** MR MARVL LOVE BOI

Native **PySide6 (Qt6)** desktop node-based VFX compositor built on a **32-bit float linear RGBA** image pipeline, featuring an **Unreal Engine 5 / Electronic Nodes** styled Node Graph, 2D + 3D Viewer, OpenEXR, OpenColorIO, and Python scripting.

---

## Features

- **32-bit Float Linear Image Pipeline**: Internal `float32` RGBA + `depth.Z` channel buffer with LRU frame caching and cycle-safe DAG evaluation.
- **Unreal Blueprint-Styled Node Graph (DAG)**:
  - **Left-to-Right flow** with glossy category headers, UE5 exec chevron pins, drop shadows, and selection halos.
  - **Drag-to-Auto-Connect**: Drag a node onto any wire to splice it in, or near a pin to snap-connect.
  - **Shake Node to Disconnect**: Rapidly shake an inline node left-right to extract it while keeping `upstream -> downstream` connected (`Ctrl+Shift+X` also extracts).
  - **Ctrl Reroute Pins**: Hold `Ctrl` to reveal midpoint `+` pin handles on pipes and `Ctrl+Click` any wire to insert a `Dot` reroute pin.
  - **Straight-Line Alignment**: Press `Q` to align selected nodes horizontally (flat wires) or `Shift+A` to align vertically.
  - **Tab Fuzzy Node Search** & Nuke-compatible hotkeys (`R`, `W`, `M`, `G`, `C`, `B`, `T`, `K`, `O`, `.`).
- **Node Graph Preferences (`Edit > Preferences...` / `Shift+S`)**:
  - **Node Angle**: `Subway (45°)`, `Subway + Ribbon (90°)`, `Bezier (Curved)`, `Straight`, plus Node/Pin priority overwrite routing, corner radius, thickness (`1x`/`1.5x`/`2x`), and animated **Draw Bubbles (Moving)**.
  - **Node Style**: `Blueprint (Glossy)`, `Darker Nodes (Flat)`, `Nuke Classic`, `Minimal Glass`.
  - **Node Color**: Customizable wire, grid, background, selection, and per-category header colors persisted to `~/.node_engine/preferences.json`.
- **2D & 3D Viewer**:
  - 9 Viewer inputs (`1`–`9`), channel views (`rgba`, `rgb`, `r`, `g`, `b`, `a`, `luminance`, `depth` + `R`/`G`/`B`/`A` hotkeys), f-stop Gain & Gamma sliders, A/B Wipe, Checkerboard alpha toggle, Proxy scale (`1:1`, `1:2`, `1:4`), live pixel RGBA/HSV probe, Transform gizmo, Roto polygon drawing, and interactive 3D viewport (`2D / 3D`).
- **Comprehensive Node Suite**:
  - **Image / Draw**: `Read`, `Write`, `Constant`, `CheckerBoard`, `ColorBars`, `Roto`, `Noise`
  - **Color**: `Grade`, `ColorCorrect`, `Saturation`, `HueShift`, `Exposure`, `Invert`, `Clamp`, `OCIOColorSpace`
  - **Filter / Keyer**: `Blur`, `Sharpen`, `Glow`, `Defocus`, `Erode`, `EdgeDetect`, `Keyer`, `ScreenKeyer` (normalized linear screen keying + spill suppression + Viewer `Pick` eyedropper)
  - **Merge / Transform / Time**: `Merge2` (14 blend ops), `Switch`, `Dissolve`, `Copy`, `Premult`, `Unpremult`, `Transform`, `Reformat`, `Crop`, `Mirror`, `CornerPin2D`, `FrameHold`, `TimeOffset`
  - **3D**: `Camera3D`, `Card3D`, `Sphere3D`, `Cube3D`, `Light3D`, `TransformGeo`, `Scene3D`, `ScanlineRender`
- **Formats & Scripting**:
  - OpenEXR (`32f` + `Z`), PNG/JPG/TIFF, `%04d`/`####` sequences, MP4/MOV video (OpenCV + FFmpeg), `.nk` script import/export, Curve Editor / Dope Sheet, and Python Script Editor (`Ctrl+Enter`).

---

## Quick Start

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the desktop app
python main.py
```

On Windows, you can also double-click `run_node_engine.bat`.

---

## Keyboard Shortcuts

| Context | Shortcut | Action |
|---|---|---|
| Node Graph | `Tab` | Fuzzy node search popup |
| Node Graph | `R / W / M / G / C / B / T / K / O / .` | Create `Read / Write / Merge2 / Grade / ColorCorrect / Blur / Transform / ScreenKeyer / Roto / Dot` |
| Node Graph | `1`–`9` | Connect selected node to Viewer input `1..9` (or switch Viewer input) |
| Node Graph | `Q` / `Shift+A` | Align selected nodes horizontal / vertical |
| Node Graph | `Ctrl + Click Pipe` | Insert `Dot` reroute pin on wire |
| Node Graph | `Shake Node` / `Ctrl+Shift+X` | Disconnect / extract node while keeping pipe intact |
| Node Graph | `D` / `F` | Toggle disable / Frame all nodes |
| Viewer | `R` / `G` / `B` / `A` | Inspect Red / Green / Blue / Alpha channel |
| Viewer | `F` / `1` / `Space` | Fit view / 100% zoom / Play-Pause |
| Global | `Shift+S` / `S` / `F7` | Preferences / Project Settings / Render Write |

---

## Running Tests

```powershell
python -m pytest -v tests/test_node_engine.py
```

## License

MIT — see [LICENSE](LICENSE).
