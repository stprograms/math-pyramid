from pathlib import Path

import pytest

from mathe_pyramide.pyramid import build_pyramid
from mathe_pyramide.render import save_pdf, save_puzzle


def test_save_svg(tmp_path: Path) -> None:
    """Check that SVG rendering writes an SVG document.

    Args:
        tmp_path: Temporary directory supplied by pytest.

    Returns:
        None.
    """
    puzzle = [[3], [1, None]]
    svg_path = tmp_path / "puzzle.svg"
    save_puzzle(puzzle, svg_path, "svg")
    assert "<svg" in svg_path.read_text(encoding="utf-8")


def test_save_png(tmp_path: Path) -> None:
    """Check that PNG rendering writes a valid image.

    Args:
        tmp_path: Temporary directory supplied by pytest.

    Returns:
        None.
    """
    from PIL import Image

    puzzle = [[3], [1, None]]
    png_path = tmp_path / "puzzle.png"
    save_puzzle(puzzle, png_path, "png")
    with Image.open(png_path) as image:
        assert image.format == "PNG"
        assert image.width > image.height


def test_save_pdf_automatically_paginates(tmp_path: Path) -> None:
    """Check that larger PDF batches use multiple A4 pages.

    Args:
        tmp_path: Temporary directory supplied by pytest.

    Returns:
        None.
    """
    puzzle = build_pyramid([9] * 10)
    pdf_path = tmp_path / "worksheet.pdf"
    save_pdf([puzzle] * 4, pdf_path)

    pdf_data = pdf_path.read_bytes()
    assert pdf_data.startswith(b"%PDF-")
    assert b"/Count 2" in pdf_data
    assert b"/MediaBox [ 0 0 595.2756 841.8898 ]" in pdf_data


def test_save_pdf_rejects_empty_puzzle_list(tmp_path: Path) -> None:
    """Check that PDF rendering rejects an empty puzzle list.

    Args:
        tmp_path: Temporary directory supplied by pytest.

    Returns:
        None.
    """
    pdf_path = tmp_path / "worksheet.pdf"
    with pytest.raises(ValueError):
        save_pdf([], pdf_path)
