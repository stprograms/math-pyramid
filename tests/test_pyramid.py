import random

import pytest

from mathe_pyramide.pyramid import build_pyramid, create_puzzle


def test_build_pyramid_sums_adjacent_values() -> None:
    """Check that pyramid rows contain the sums of adjacent lower values."""
    assert build_pyramid([1, 2, 3, 4]) == [
        [20],
        [8, 12],
        [3, 5, 7],
        [1, 2, 3, 4],
    ]


def test_create_puzzle_is_reproducible_and_has_random_blanks() -> None:
    """Check seeded generation, expected shape, and the requested blank count."""
    puzzle = create_puzzle(4, 9, random.Random(12))
    assert puzzle == create_puzzle(4, 9, random.Random(12))
    assert [len(row) for row in puzzle] == [1, 2, 3, 4]
    assert sum(value is None for row in puzzle for value in row) == 5
    assert any(value is not None for row in puzzle for value in row)


def test_empty_percentage_accepts_zero_and_one_hundred() -> None:
    """Check that zero and one hundred percent hide the expected cells."""
    no_blanks = create_puzzle(2, 9, random.Random(1), empty_percent=0)
    all_blanks = create_puzzle(2, 9, random.Random(1), empty_percent=100)
    assert not any(value is None for row in no_blanks for value in row)
    assert all(value is None for row in all_blanks for value in row)


def test_create_puzzle_rejects_invalid_arguments() -> None:
    """Check that invalid base sizes, maxima, and percentages are rejected."""
    with pytest.raises(ValueError):
        create_puzzle(1, 9)
    with pytest.raises(ValueError):
        create_puzzle(2, -1)
    with pytest.raises(ValueError):
        create_puzzle(2, 9, empty_percent=101)
