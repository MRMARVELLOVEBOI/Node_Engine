# Node Engine V1.0.2 Stable

Windows x64 stable release by MR MARVL LOVE BOI

## Downloads

- `NodeEngine_Setup_V1.0.2.exe`: per-user installer with Start Menu shortcut and optional desktop shortcut.
- `NodeEngine_Portable_V1.0.2_win64.zip`: extract the entire archive and launch `NodeEngine.exe`. Keep `_engine` beside the executable.
- `SHA256SUMS.txt`: SHA-256 checksums for both packages.

Requires Windows 10/11 x64. Python 3.12 and application dependencies are bundled. These builds are unsigned.

## Changes since V1.0.1

- Added native `.ne` project files with a compressed, versioned envelope, SHA-256 integrity verification, and atomic saves.
- Open and Save default to `.ne`; legacy `.json` and `.nrea` project files remain supported.
- 134 nodes across 12 categories, including seven new node types (`RotoPaint`, `RotoEngine`, `ColorWheels`, `RGBCurves`, `Tracker`, `CameraTracker`, and `Group`) and expanded Draw, Color and Transform tools.
- Workflow-aware automatic backdrop titles, backdrop-contained node dragging, and dependency-based Auto Layout (`Ctrl+Alt+L`).
- Right-click or `Ctrl+Click` a graph wire to insert a Dot reroute.
- Roto layer management with layer visibility affecting the Viewer and rendered result.
- Viewer Compare modes, node thumbnails (`Ctrl+Alt+P`), responsive video playback and background cache.
- Roto Engine uses DirectML when available and CPU fallback otherwise.

## Known limits

This is a reconstructed build. Some baseline operations use bundled recovered bytecode. Nuke `.nk` interchange and third-party plug-ins have limited compatibility. Validate important projects and renders before production use.

Project and issue tracker: https://github.com/MRMARVELLOVEBOI/Node_Engine
