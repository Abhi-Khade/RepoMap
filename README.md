# RepoMap

**Explore a codebase as an interactive network.**

RepoMap is a free, local-first codebase explorer that turns files and detected source-code references into a navigable graph. Open a terminal in your project, run `repomap`, and investigate its structure in your browser.

Built by **AbhiKhade** · **v0.9 public beta** · MIT licensed

> **Beta status:** RepoMap is a static-analysis and visualization tool, not a compiler, vulnerability scanner, or dependency resolver with complete language semantics. Relationships outside supported analysis patterns may be missed. Frame rates vary with graph size and hardware.

## What you can do

- **2D and 3D graph views:** orbit the 3D camera, drag nodes, pan and zoom, and switch views without uploading your code.
- **Explore relationships:** inspect detected internal imports and inferred symbol references, focus on neighbors, and view an *estimated* reverse-dependency impact radius.
- **Preview local files:** select code, documentation, configuration, or image nodes to open a bounded, read-only preview.
- **Find your way around:** search filenames, browse folder structure, use folder and tree views, and inspect repository statistics.
- **Export:** save the current graph as SVG.
- **Work offline:** no cloud account, API key, paid service, or Python package dependencies. All analysis happens on your device.

The interface uses a charcoal palette and muted amber, green, lavender and silver nodes. Connections follow their nodes as the force-directed graph moves.

## Screenshots

Explore the Routivell Android project in RepoMap. Select a screenshot to open it at full size.

| Repository overview | Fullscreen graph |
| :---: | :---: |
| [![3D graph alongside the file explorer and repository statistics](assets/repository-overview-3d.webp)](assets/repository-overview-3d.webp) | [![Expanded graph showing connections between Kotlin files](assets/fullscreen-dependency-graph.webp)](assets/fullscreen-dependency-graph.webp) |
| **Source preview and impact radius** | **Image preview** |
| [![OnboardingIcons.kt source preview with 14 potentially affected files](assets/source-preview-impact-radius.webp)](assets/source-preview-impact-radius.webp) | [![Preview of welcome-light.png beside its selected node](assets/image-asset-preview.webp)](assets/image-asset-preview.webp) |

## Quick start

**Requirements:** Python **3.9+**, a modern desktop browser, and a local project directory. Python must be on your PATH. No third-party Python packages are needed.

### Linux (including Arch Linux)

Download the source ZIP and extract it, or clone this repository:

```bash
git clone https://github.com/Abhi-Khade/RepoMap.git
cd RepoMap
sh install.sh
```

Open a **new terminal** if necessary, then make sure `~/.local/bin` is on PATH:

```bash
# Bash or Zsh, for this shell session
export PATH="$HOME/.local/bin:$PATH"
```

For Fish:

```fish
fish_add_path ~/.local/bin
```

Launch RepoMap inside any project:

```bash
cd /path/to/your/project
repomap
```

### macOS

Install Python 3.9 or newer if `python3 --version` fails. Then:

```bash
git clone https://github.com/Abhi-Khade/RepoMap.git
cd RepoMap
sh install.sh
```

Ensure `~/.local/bin` is in PATH, as in the Linux steps. Run `repomap` from your project directory. The dashboard uses your default browser.

> The macOS installer uses a standard shell script. This release has **not** been independently tested on macOS.

### Windows 10/11

Install Python 3.9+ from [python.org](https://www.python.org/downloads/windows/) and enable the Python launcher or Python on PATH. Download and extract the project, then run **PowerShell** from the extracted RepoMap directory:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

Close and reopen PowerShell/Windows Terminal to pick up the user PATH change. Then:

```powershell
cd C:\path\to\your\project
repomap
```

Alternatively, without installing a command:

```powershell
py -3 C:\path\to\RepoMap\repomap.py C:\path\to\your\project
```

> Windows installation is supplied but **not yet verified on an actual Windows machine**. Please report installation issues.

### Run without installing (any platform)

From the extracted RepoMap source directory:

```bash
python3 repomap.py /path/to/project
```

On Windows, replace `python3` with `py -3` or `python` as appropriate.

## CLI

```text
repomap                         Analyze the current directory
repomap /path/to/project        Analyze a specified directory
repomap --no-browser            Print local server URL without opening a browser
repomap --port 8080             Use a specific local port
repomap --help                  Show available options
```

The dashboard opens at `http://127.0.0.1:<port>`; the port is randomly selected unless overridden. Stop the server with **Ctrl+C**. The application does not write to or modify the scanned repository.

## Navigation

| Action | Result |
| --- | --- |
| Hover a node | Highlight its connected files |
| Click a node | Inspect references and open a local preview |
| Drag a node | Reposition it while keeping connections attached |
| Click blank canvas / press `Esc` | Clear selection |
| Scroll | Zoom |
| Drag blank canvas in 2D | Pan |
| Drag blank canvas in 3D | Orbit camera |
| Shift + drag in 3D | Pan camera |
| `2D` / `3D` buttons | Change graph projection |
| `Physics` | Pause or resume force simulation |
| `Labels` | Toggle filenames |
| `F` / Fullscreen | Expand the graph |

## Language coverage

RepoMap identifies many popular source, configuration and documentation formats, including Python, JavaScript, TypeScript, HTML, CSS, Vue, Svelte, Java, Kotlin, Go, Rust, C, C++, Swift, C#, Dart, PHP, Ruby, Shell, JSON, YAML, XML and others.

**Recognition does not imply complete dependency analysis.** Python references are extracted using the built-in `ast` module. Other languages currently rely mainly on import and path patterns, with additional **best-effort** Kotlin/Java symbol and Android XML resource inference. Dynamically generated imports, runtime wiring, aliases and advanced build systems may not resolve. Unrelated nodes are not connected artificially.

## Current limits

- Scans up to **2,000 recognized files**; individual source files above **2 MB** are excluded from parsing.
- Common generated/decompiled directories, such as `node_modules`, `build`, `dist`, `.git`, `decompiled` and `smali`, are skipped.
- Image preview supports common raster formats up to **8 MiB**; text preview reads up to **128 KiB** and displays the first **350 lines**.
- The graph uses perspective-projected **SVG**, not WebGL. Large graphs may be automatically aggregated and performance depends on the browser and device. **90 FPS is not guaranteed.**
- The estimated impact radius uses detected reverse references, not runtime execution or a verified change-impact model.
- Labels may overlap in dense graphs; the Labels toggle can reduce clutter.

## Privacy and security

RepoMap is designed for local use. The HTTP server binds to `127.0.0.1`, and file previews are read-only, restricted to files indexed within the selected project, with a session token and size limits. The interface does not upload source code or require an online service.

**Do not expose the local port to the internet, proxy it publicly, or open untrusted projects without reviewing their contents.** The local preview server is not a production-hardened multi-user service. Screenshots, exported graphs, and logs may reveal private file paths or filenames; review them before publishing.

See [SECURITY.md](SECURITY.md) for reporting guidance.

## Development and testing

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile repomap.py universal.py
```

The test suite exercises basic source scanning, local web responses and preview access controls. Cross-platform browser and graphical regression testing is still needed. Contributions with reproducible test cases are welcome.

## Roadmap

- Improve TypeScript/JavaScript import resolution and Kotlin/Java semantics.
- Add better automatic layouts for very large repositories.
- Improve label collision avoidance and visual accessibility.
- Add repeatable browser performance benchmarks and platform-specific CI checks.
- Offer richer architecture and source preview workflows.

For bugs or feature requests, [open an issue](https://github.com/Abhi-Khade/RepoMap/issues) with the RepoMap version, OS, Python version, steps to reproduce, and a screenshot if it does not contain sensitive information.

## License

[MIT License](LICENSE). Copyright (c) 2026 AbhiKhade.
