import random
from collections.abc import Sequence

Puzzle = list[list[int | None]]


def build_pyramid(base: Sequence[int]) -> list[list[int]]:
    """Build a top-first addition pyramid from its bottom row.

    Args:
        base: Integer values for the bottom row.

    Returns:
        All pyramid rows, starting at the top.

    Raises:
        ValueError: If the base contains fewer than two values.
    """
    if len(base) < 2:
        raise ValueError("The base must contain at least two values.")

    rows = [list(base)]
    while len(rows[-1]) > 1:
        lower = rows[-1]
        rows.append([lower[index] + lower[index + 1] for index in range(len(lower) - 1)])
    return list(reversed(rows))


def create_puzzle(
    base_count: int = 10,
    max_value: int = 9,
    rng: random.Random | None = None,
    empty_percent: int = 50,
) -> Puzzle:
    """Create a puzzle with random base values and randomly hidden cells.

    Args:
        base_count: Number of values in the bottom row.
        max_value: Inclusive upper bound for randomly generated base values.
        rng: Optional random number generator for repeatable output.
        empty_percent: Percentage of all cells to hide, from 0 to 100.

    Returns:
        A top-first pyramid with hidden cells represented by None.

    Raises:
        ValueError: If the base size, maximum, or empty percentage is invalid.
    """
    if base_count < 2:
        raise ValueError("base must be at least 2.")
    if max_value < 0:
        raise ValueError("max must be at least 0.")
    if not 0 <= empty_percent <= 100:
        raise ValueError("empty must be between 0 and 100.")

    generator = rng if rng is not None else random.Random()
    rows = build_pyramid([generator.randint(0, max_value) for _ in range(base_count)])
    coordinates = [
        (row_index, column_index)
        for row_index, row in enumerate(rows)
        for column_index in range(len(row))
    ]
    hidden_count = (len(coordinates) * empty_percent + 50) // 100
    for row_index, column_index in generator.sample(coordinates, hidden_count):
        rows[row_index][column_index] = None
    return rows
