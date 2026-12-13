import argparse
from datetime import datetime
from pathlib import Path

from mathe_pyramide.pyramid import create_puzzle
from mathe_pyramide.render import save_pdf, save_puzzle


def _positive_integer(value: str) -> int:
    """Parse a base size of at least two.

    Args:
        value: Raw command-line value.

    Returns:
        The parsed base size.

    Raises:
        argparse.ArgumentTypeError: If the value is invalid or less than two.
    """
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if parsed < 2:
        raise argparse.ArgumentTypeError("must be at least 2")
    return parsed


def _nonnegative_integer(value: str) -> int:
    """Parse a nonnegative integer for the maximum base value.

    Args:
        value: Raw command-line value.

    Returns:
        The parsed nonnegative integer.

    Raises:
        argparse.ArgumentTypeError: If the value is invalid or negative.
    """
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be at least 0")
    return parsed


def _positive_count(value: str) -> int:
    """Parse a positive number of puzzles to generate.

    Args:
        value: Raw command-line value.

    Returns:
        The parsed positive count.

    Raises:
        argparse.ArgumentTypeError: If the value is invalid or less than one.
    """
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return parsed


def _percentage(value: str) -> int:
    """Parse an integer percentage from zero to one hundred.

    Args:
        value: Raw command-line value.

    Returns:
        The parsed percentage.

    Raises:
        argparse.ArgumentTypeError: If the value is not an integer from 0 to 100.
    """
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a whole-number percentage") from error
    if not 0 <= parsed <= 100:
        raise argparse.ArgumentTypeError("must be between 0 and 100")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser.

    Returns:
        The configured argument parser.
    """
    parser = argparse.ArgumentParser(
        description="Generate math pyramid puzzles as SVG, PNG, or A4 PDF."
    )
    parser.add_argument(
        "--base",
        type=_positive_integer,
        default=10,
        help="Number of values in the bottom row (default: 10)",
    )
    parser.add_argument(
        "--max",
        dest="max_value",
        type=_nonnegative_integer,
        default=9,
        help="Maximum value for base numbers, inclusive (default: 9)",
    )
    parser.add_argument(
        "--empty",
        type=_percentage,
        default=50,
        help="Percentage of cells to leave blank (default: 50)",
    )
    parser.add_argument(
        "--count",
        type=_positive_count,
        default=1,
        help="Number of puzzles to generate (default: 1)",
    )
    parser.add_argument(
        "--format",
        choices=("svg", "png", "pdf"),
        default="svg",
        help="Output format (default: svg)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Output directory (default: output)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Generate puzzles and save them in the selected format.

    Args:
        argv: Command-line arguments, or None to use the process arguments.

    Returns:
        Zero after successfully generating the requested output.

    Raises:
        SystemExit: If the arguments are invalid or output cannot be written.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        puzzles = [
            create_puzzle(args.base, args.max_value, empty_percent=args.empty)
            for _ in range(args.count)
        ]
        args.output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        if args.format == "pdf":
            destination = args.output_dir / f"mathe_pyramiden_{timestamp}.pdf"
            save_pdf(puzzles, destination)
            print(f"Worksheet saved: {destination}")
        else:
            for index, puzzle in enumerate(puzzles, start=1):
                suffix = f"_{index:03d}" if args.count > 1 else ""
                destination = (
                    args.output_dir
                    / f"mathe_pyramide_{timestamp}{suffix}.{args.format}"
                )
                save_puzzle(puzzle, destination, args.format)
                print(f"Puzzle saved: {destination}")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0
