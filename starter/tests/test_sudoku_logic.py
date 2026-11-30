import pytest

import sudoku_logic


def assert_valid_solution(board):
    expected = set(range(1, sudoku_logic.SIZE + 1))

    assert len(board) == sudoku_logic.SIZE
    assert all(len(row) == sudoku_logic.SIZE for row in board)
    assert all(set(row) == expected for row in board)
    assert all(
        {board[row][col] for row in range(sudoku_logic.SIZE)} == expected
        for col in range(sudoku_logic.SIZE)
    )
    assert all(
        {
            board[row][col]
            for row in range(box_row, box_row + 3)
            for col in range(box_col, box_col + 3)
        }
        == expected
        for box_row in range(0, sudoku_logic.SIZE, 3)
        for box_col in range(0, sudoku_logic.SIZE, 3)
    )


@pytest.mark.parametrize("clues", [40, 30])
def test_generate_puzzle_preserves_solution_and_requested_clue_count(clues):
    puzzle, solution = sudoku_logic.generate_puzzle(clues)

    assert_valid_solution(solution)
    assert len(puzzle) == sudoku_logic.SIZE
    assert all(len(row) == sudoku_logic.SIZE for row in puzzle)
    assert all(
        value in range(sudoku_logic.SIZE + 1)
        for row in puzzle
        for value in row
    )
    assert sum(value != sudoku_logic.EMPTY for row in puzzle for value in row) == clues
    assert all(
        puzzle[row][col] == sudoku_logic.EMPTY
        or puzzle[row][col] == solution[row][col]
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
    )
    assert sudoku_logic.count_solutions(puzzle) == 1


def test_generate_puzzle_uses_default_clue_count():
    puzzle, solution = sudoku_logic.generate_puzzle()

    assert sum(value != sudoku_logic.EMPTY for row in puzzle for value in row) == 35
    assert sudoku_logic.count_solutions(puzzle) == 1


def test_count_solutions_returns_one_and_restores_board():
    board = sudoku_logic.create_empty_board()
    assert sudoku_logic.fill_board(board)
    original = sudoku_logic.deep_copy(board)

    assert sudoku_logic.count_solutions(board) == 1
    assert board == original


def test_count_solutions_stops_at_two_and_restores_board():
    board = sudoku_logic.create_empty_board()
    original = sudoku_logic.deep_copy(board)

    assert sudoku_logic.count_solutions(board) == 2
    assert board == original


def test_count_solutions_returns_zero_for_conflicting_clues():
    board = sudoku_logic.create_empty_board()
    board[0][0] = 1
    board[0][1] = 1
    original = sudoku_logic.deep_copy(board)

    assert sudoku_logic.count_solutions(board) == 0
    assert board == original


def test_generate_puzzle_reports_when_target_cannot_be_reached(monkeypatch):
    monkeypatch.setattr(sudoku_logic, "MAX_GENERATION_ATTEMPTS", 1)
    monkeypatch.setattr(sudoku_logic, "fill_board", lambda board: True)
    monkeypatch.setattr(sudoku_logic, "remove_cells", lambda board, clues: False)

    with pytest.raises(RuntimeError, match="exactly 40 clues"):
        sudoku_logic.generate_puzzle(40)
