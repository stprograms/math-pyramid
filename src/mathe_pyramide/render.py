import math
from collections.abc import Iterator, Sequence
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen.canvas import Canvas

Puzzle = list[list[int | None]]
PAGE_WIDTH, PAGE_HEIGHT = A4

CELL_HEIGHT = 44
CELL_GAP = 8
ROW_GAP = 10
PADDING = 20
PAGE_MARGIN = 36
PAGE_GAP = 18
POINTS_PER_PIXEL = 0.75
MIN_SCALE = 0.5


def _dimensions(puzzle: Puzzle) -> tuple[int, int, int]:
    """Calculate the drawing dimensions and cell width for a puzzle.

    Args:
        puzzle: Top-first pyramid to measure.

    Returns:
        Width, height, and cell width in pixels.

    Raises:
        ValueError: If the puzzle or any of its rows is empty.
    """
    if not puzzle or any(not row for row in puzzle):
        raise ValueError("The pyramid and its rows must not be empty.")
    max_digits = max(
        (len(str(value)) for row in puzzle for value in row if value is not None),
        default=1,
    )
    cell_width = max(54, max_digits * 11 + 24)
    width = 2 * PADDING + len(puzzle[-1]) * cell_width + (len(puzzle[-1]) - 1) * CELL_GAP
    height = 2 * PADDING + len(puzzle) * CELL_HEIGHT + (len(puzzle) - 1) * ROW_GAP
    return width, height, cell_width


def _cell_positions(puzzle: Puzzle) -> Iterator[tuple[float, int, int, int | None]]:
    """Yield the drawing coordinates and values of each cell.

    Args:
        puzzle: Top-first pyramid to position.

    Returns:
        Cell x/y positions, widths, and values in row order.

    Raises:
        ValueError: If the puzzle or any of its rows is empty.
    """
    width, _, cell_width = _dimensions(puzzle)
    for row_index, row in enumerate(puzzle):
        row_width = len(row) * cell_width + (len(row) - 1) * CELL_GAP
        x_start = (width - row_width) / 2
        y = PADDING + row_index * (CELL_HEIGHT + ROW_GAP)
        for column_index, value in enumerate(row):
            x = x_start + column_index * (cell_width + CELL_GAP)
            yield x, y, cell_width, value


def save_svg(puzzle: Puzzle, destination: Path) -> None:
    """Render a puzzle as a standalone SVG file.

    Args:
        puzzle: Top-first pyramid to render.
        destination: Path where the SVG file will be written.

    Returns:
        None.

    Raises:
        OSError: If the destination cannot be written.
        ValueError: If the puzzle has an empty row.
    """
    width, height, _ = _dimensions(puzzle)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
    ]
    for x, y, cell_width, value in _cell_positions(puzzle):
        parts.append(
            f'<rect x="{x:g}" y="{y}" width="{cell_width}" height="{CELL_HEIGHT}" '
            'fill="white" stroke="black" stroke-width="2"/>'
        )
        if value is not None:
            parts.append(
                f'<text x="{x + cell_width / 2:g}" y="{y + CELL_HEIGHT / 2:g}" '
                'text-anchor="middle" dominant-baseline="central" '
                f'font-family="sans-serif" font-size="18">{value}</text>'
            )
    parts.append("</svg>")
    destination.write_text("\n".join(parts), encoding="utf-8")


def save_png(puzzle: Puzzle, destination: Path) -> None:
    """Render a puzzle as a PNG image.

    Args:
        puzzle: Top-first pyramid to render.
        destination: Path where the PNG file will be written.

    Returns:
        None.

    Raises:
        OSError: If the destination cannot be written.
        ValueError: If the puzzle has an empty row.
    """
    from PIL import Image, ImageDraw, ImageFont

    width, height, _ = _dimensions(puzzle)
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=18)

    for x, y, cell_width, value in _cell_positions(puzzle):
        draw.rectangle((x, y, x + cell_width, y + CELL_HEIGHT), outline="black", width=2)
        if value is not None:
            draw.text(
                (x + cell_width / 2, y + CELL_HEIGHT / 2),
                str(value),
                fill="black",
                font=font,
                anchor="mm",
            )

    image.save(destination, format="PNG")


def _best_grid(
    item_count: int,
    tile_width: float,
    tile_height: float,
    max_columns: int,
    max_rows: int,
) -> tuple[int, int, float]:
    """Choose the largest-fitting grid for a set of equal-sized tiles.

    Args:
        item_count: Number of tiles to arrange on one page.
        tile_width: Width of each tile in points.
        tile_height: Height of each tile in points.
        max_columns: Maximum allowed grid columns.
        max_rows: Maximum allowed grid rows.

    Returns:
        Column count, row count, and scale factor.
    """
    available_width = PAGE_WIDTH - 2 * PAGE_MARGIN
    available_height = PAGE_HEIGHT - 2 * PAGE_MARGIN
    best_layout = (1, 1, 0.0)

    for columns in range(1, min(item_count, max_columns) + 1):
        rows = math.ceil(item_count / columns)
        if rows > max_rows:
            continue
        scale = min(
            (available_width - (columns - 1) * PAGE_GAP) / (columns * tile_width),
            (available_height - (rows - 1) * PAGE_GAP) / (rows * tile_height),
        )
        if scale > best_layout[2]:
            best_layout = (columns, rows, scale)

    return best_layout


def _draw_pdf_puzzle(
    canvas: Canvas,
    puzzle: Puzzle,
    left: float,
    top: float,
    scale: float,
) -> None:
    """Draw one pyramid on the PDF canvas.

    Args:
        canvas: ReportLab canvas to draw on.
        puzzle: Top-first pyramid to render.
        left: Tile's left edge in PDF points.
        top: Tile's top edge in PDF points.
        scale: Scale factor applied to the puzzle geometry.

    Returns:
        None.

    Raises:
        ValueError: If the puzzle or any of its rows is empty.
    """
    for x, y, cell_width, value in _cell_positions(puzzle):
        x_pt = left + x * POINTS_PER_PIXEL * scale
        y_pt = PAGE_HEIGHT - (top + (y + CELL_HEIGHT) * POINTS_PER_PIXEL * scale)
        cell_width_pt = cell_width * POINTS_PER_PIXEL * scale
        cell_height_pt = CELL_HEIGHT * POINTS_PER_PIXEL * scale
        canvas.setLineWidth(2 * POINTS_PER_PIXEL * scale)
        canvas.rect(x_pt, y_pt, cell_width_pt, cell_height_pt)

        if value is not None:
            font_size = 18 * POINTS_PER_PIXEL * scale
            canvas.setFont("Helvetica", font_size)
            center_y = PAGE_HEIGHT - (
                top + (y + CELL_HEIGHT / 2) * POINTS_PER_PIXEL * scale
            )
            ascent, descent = pdfmetrics.getAscentDescent("Helvetica", font_size)
            baseline = center_y - (ascent + descent) / 2
            canvas.drawCentredString(
                x_pt + cell_width_pt / 2,
                baseline,
                str(value),
            )


def save_pdf(puzzles: Sequence[Puzzle], destination: Path) -> None:
    """Arrange puzzles on automatically paginated A4 PDF pages.

    Args:
        puzzles: Puzzles to render, in output order.
        destination: Path where the PDF file will be written.

    Returns:
        None.

    Raises:
        OSError: If the destination cannot be written.
        ValueError: If no puzzles are provided or a puzzle has an empty row.
    """
    if not puzzles:
        raise ValueError("At least one puzzle is required for PDF output.")

    dimensions = [_dimensions(puzzle) for puzzle in puzzles]
    tile_width = max(width for width, _, _ in dimensions) * POINTS_PER_PIXEL
    tile_height = max(height for _, height, _ in dimensions) * POINTS_PER_PIXEL
    available_width = PAGE_WIDTH - 2 * PAGE_MARGIN
    available_height = PAGE_HEIGHT - 2 * PAGE_MARGIN
    max_columns = math.floor(
        (available_width + PAGE_GAP) / (tile_width * MIN_SCALE + PAGE_GAP)
    )
    max_rows = math.floor(
        (available_height + PAGE_GAP) / (tile_height * MIN_SCALE + PAGE_GAP)
    )
    if max_columns < 1 or max_rows < 1:
        max_columns = max_rows = 1

    page_capacity = max_columns * max_rows
    items_per_page = min(len(puzzles), page_capacity)
    columns, _, scale = _best_grid(
        items_per_page,
        tile_width,
        tile_height,
        max_columns,
        max_rows,
    )

    canvas = Canvas(str(destination), pagesize=A4)
    for page_start in range(0, len(puzzles), page_capacity):
        page_puzzles = puzzles[page_start : page_start + page_capacity]
        for index, puzzle in enumerate(page_puzzles):
            column = index % columns
            row = index // columns
            left = PAGE_MARGIN + column * (tile_width * scale + PAGE_GAP)
            top = PAGE_MARGIN + row * (tile_height * scale + PAGE_GAP)
            puzzle_width = dimensions[page_start + index][0] * POINTS_PER_PIXEL
            puzzle_height = dimensions[page_start + index][1] * POINTS_PER_PIXEL
            left += (tile_width - puzzle_width) * scale / 2
            top += (tile_height - puzzle_height) * scale / 2
            _draw_pdf_puzzle(canvas, puzzle, left, top, scale)
        canvas.showPage()
    canvas.save()


def save_puzzle(puzzle: Puzzle, destination: Path, image_format: str) -> None:
    """Save a puzzle using the selected raster or vector image format.

    Args:
        puzzle: Top-first pyramid to render.
        destination: Path where the image file will be written.
        image_format: Either ``svg`` or ``png``.

    Returns:
        None.

    Raises:
        OSError: If the destination cannot be written.
        ValueError: If the format is unsupported or the puzzle is invalid.
    """
    if image_format == "svg":
        save_svg(puzzle, destination)
    elif image_format == "png":
        save_png(puzzle, destination)
    else:
        raise ValueError("The image format must be 'svg' or 'png'.")
