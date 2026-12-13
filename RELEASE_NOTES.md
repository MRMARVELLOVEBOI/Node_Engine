# Node Engine V1.0.3 Stable

Windows x64 stable release by MR MARVL LOVE BOI

## Downloads

- `NodeEngine_Setup_V1.0.3.exe`: per-user installer with Start Menu shortcut and optional desktop shortcut.
- `NodeEngine_Portable_V1.0.3_win64.zip`: extract the entire archive and launch `NodeEngine.exe`. Keep `_engine` beside the executable.
- `SHA256SUMS.txt`: SHA-256 checksums for both packages.

Requires Windows 10/11 x64. Python 3.12 and application dependencies are bundled. These builds are unsigned.

## Changes since V1.0.2

- Added native `.ne` project files with a compressed, versioned envelope and SHA-256 integrity verification.
- Open and Save default to `.ne`; legacy `.json` and `.nrea` project files remain supported.

## Known limits

This is a reconstructed build. Some baseline operations use bundled recovered bytecode. Nuke `.nk` interchange and third-party plug-ins have limited compatibility. Validate important projects and renders before production use.

Project and issue tracker: https://github.com/MRMARVELLOVEBOI/Node_Engine
