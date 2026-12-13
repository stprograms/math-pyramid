# Copilot Instructions

## Project architecture

This is a `uv`-managed Python package using a `src/` layout and Hatchling. The `mathe-pyramide` console command is registered in `pyproject.toml` and enters through `mathe_pyramide.cli:main`.

The CLI parses options and coordinates generation and output. `pyramid.py` builds top-first addition pyramids and chooses which values to hide. `render.py` owns shared cell geometry and writes SVG, PNG (Pillow), or vector PDF (ReportLab). PDF output automatically lays puzzles out on A4 pages; SVG and PNG output one timestamped file per puzzle.

## Build and test commands

- Install/sync dependencies: `uv sync`
- Run the full test suite: `uv run pytest`
- Run one test module: `uv run pytest tests/test_render.py -v`
- Run one test: `uv run pytest tests/test_render.py::test_save_pdf_automatically_paginates -v`
- Build distributions: `uv build`
- Check the lockfile: `uv lock --check`

There is no configured CLI lint command. VS Code is configured to use Ruff for formatting and explicit code actions.

## Codebase conventions

- `Puzzle` is a top-first `list[list[int | None]]`; `None` represents a blank cell. Preserve this shape across generation and renderers.
- `build_pyramid` derives each row by summing adjacent values below it. The base has at least two values. Generated base values are integers from zero through `max`, inclusive.
- `create_puzzle` accepts an injectable `random.Random`; use a seeded instance when a test needs repeatable puzzles. `empty_percent` is an integer from 0 to 100 and applies across every cell, including the base. The blank count is rounded to the nearest whole cell using `(cell_count * empty_percent + 50) // 100`.
- Keep renderer geometry in sync through `_dimensions` and `_cell_positions`. SVG and PNG use pixel coordinates; PDF converts those coordinates to points and uses A4 pages. Changes to cell size or placement should be exercised across the relevant renderer tests.
- Preserve the CLI defaults unless a request explicitly changes them: `--base 10`, `--max 9`, `--empty 50`, `--count 1`, SVG output, and the `output/` directory. `--count` produces separate timestamped SVG/PNG files or one auto-paginated PDF.
- Keep runtime dependencies in `pyproject.toml` and resolve them with `uv`; `uv.lock` records the resolved dependency set.
- Keep Python lines at or below 99 characters; Ruff is configured for a 99-character line length and LF line endings.
- Use type annotations for every function parameter and return value, including private helpers and tests.
- Give every function an English docstring describing its purpose. Use Google-style `Args:` and `Returns:` sections where applicable, and document meaningful exceptions with `Raises:`.
- Write new code identifiers, comments, docstrings, CLI help/error text, and documentation in English. Preserve existing German user-facing text unless a task asks to translate it.
- Use LF line endings and leave exactly one final newline at the end of each file.

## Test-driven changes

For behavior changes, add or update the smallest focused pytest first and run it with the single-test command above. Confirm the test fails for the intended reason, implement the behavior, then run the focused test, full suite, and `uv build` when packaging or dependencies are affected.
