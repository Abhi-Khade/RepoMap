# RepoMap v0.9 Public Beta

Initial public beta of the offline, CLI-first codebase visualization tool developed by AbhiKhade.

## Included

- Launch from a project directory using `repomap`.
- Detect common source, markup, configuration and image formats.
- Interactive 2D/3D SVG dependency graph with node dragging and camera controls.
- Folder browsing, search, selection, estimated impact, symbol inspection and export.
- Local text/image previews, fullscreen, label toggle and read-only server.
- Installers for Linux/macOS (`install.sh`) and Windows (`install.ps1`).

## Known limitations

- Language identification is broader than dependency resolution coverage.
- Import, symbol and resource links can be incomplete or inaccurate.
- Very large graphs may require aggregation; 90 FPS has not been verified.
- Browser visual regressions and installation on physical Windows/macOS systems require additional testing.

Please report reproducible issues through GitHub Issues. Avoid sharing proprietary source files.
