# Agent Guidelines

- Keep all documentation in English, including README files, guides, comments intended for maintainers, and updates to this file.
- Keep the application in `src/screenshot_saver` and the corresponding unit tests in `tests/unit/screenshot_saver`.
- Preserve the separation between UI, area selection, capture, configuration, and file persistence.
- Never overwrite existing captures; preserve PNG numbering and display failures to the user.
- Initial support is Linux/X11, not Wayland. Do not assume that Qt coordinates and physical coordinates are equivalent on screens with scaling other than 100%.
- Run `uv sync` after dependency changes and `uv run pytest -q` for tests. Run the application with `uv run python main.py`.
- Update `docs/usage.md` when behavior, requirements, or usage instructions change.
