[![Pytest](https://github.com/stprograms/math-pyramid/actions/workflows/pytest.yml/badge.svg)](https://github.com/stprograms/math-pyramid/actions/workflows/pytest.yml)
# Math Pyramid Generator

A command-line program that generates random math pyramid puzzles as SVG, PNG, or PDF files. Each block is the sum of the two blocks directly below it. A configurable percentage of blocks is randomly omitted, which can allow a puzzle to have multiple solutions.

## Requirements

- Python 3.10 or newer
- [uv](https://docs.astral.sh/uv/)

## Usage

```bash
uv run mathe-pyramide
uv run mathe-pyramide --base 6 --max 12 --empty 40 --format png --output-dir bilder
uv run mathe-pyramide --count 12 --format pdf
```

Options:

- `--base`: Number of values in the bottom row (default: `10`, minimum: `2`)
- `--max`: Maximum value of the random base values, inclusive (default: `9`, minimum: `0`)
- `--empty`: Percentage of empty blocks (default: `50`, valid range: `0` to `100`; rounded to a whole block)
- `--count`: Number of puzzles to generate (default: `1`; SVG/PNG creates separate files, while PDF uses worksheet pages)
- `--format`: `svg`, `png`, or `pdf` (default: `svg`; PDF automatically uses A4 pages and distributes larger quantities across multiple pages to keep the pyramids readable)
- `--output-dir`: Folder for the generated images (default: `output`; created automatically when needed)

Each generated file receives a unique timestamp in its name. Installation and tests:

```bash
uv sync
uv run pytest
uv run pytest tests/test_render.py::test_save_pdf_automatically_paginates -v
```

## License

This project is licensed under the [MIT License](LICENSE).


## Example
The generated pyramids look similar to this:

![Example math pyramid](doc/example_pyramid.svg)
