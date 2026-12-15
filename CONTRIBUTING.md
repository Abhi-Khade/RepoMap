# Contributing to RepoMap

RepoMap is an early-stage open-source project. Clear bug reports and focused pull requests are welcome.

1. Open an issue describing the problem and how to reproduce it. For dependency resolution bugs, provide the smallest **public or synthetic** code sample that reproduces the problem; do not upload private source code.
2. Keep changes focused. The scanner is `universal.py`, the local server and CLI are `repomap.py`, and the interface is `index.html`.
3. Run `python3 -m unittest discover -s tests -v` and `python3 -m py_compile repomap.py universal.py` before proposing changes.
4. Document the languages or project structures you tested. Do not claim compiler-accurate results for heuristic dependency detection.
5. Include screenshots for visual changes, making sure paths and file contents are safe to share.

Please be constructive and respectful in issues, discussions, and code reviews.
