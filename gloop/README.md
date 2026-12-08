# Gloop on Chromium

This repository builds Gloop on top of Chromium for Windows x64, using the
GitHub Actions pipeline from ungoogled-chromium-windows (BSD-3-Clause, see
LICENSE). The build is split into chained jobs so it fits GitHub's job limits.

Gloop's own changes live in this folder:

- `apply.py` runs after the patches and sets Gloop's name and icon.
- `gloop.ico` is the app icon.

Run the `build-x64` workflow to build. The installer and zip come out as the
`chromium` artifact of the run.
