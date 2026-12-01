import copy
import random

SIZE = 9
EMPTY = 0
MIN_CLUES = 17
MAX_GENERATION_ATTEMPTS = 100

def deep_copy(board):
    return copy.deepcopy(board)

def create_empty_board():
    return [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]

def is_safe(board, row, col, num):
    # Check row and column
    for x in range(SIZE):
        if board[row][x] == num or board[x][col] == num:
            return False
    # Check 3x3 box
    start_row = row - row % 3
    start_col = col - col % 3
    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False
    return True

def fill_board(board):
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] == EMPTY:
                possible = list(range(1, SIZE + 1))
                random.shuffle(possible)
                for candidate in possible:
                    if is_safe(board, row, col, candidate):
                        board[row][col] = candidate
                        if fill_board(board):
                            return True
                        board[row][col] = EMPTY
                return False
    return True

def count_solutions(board):
    """Count solutions up to two, enough to distinguish unique from ambiguous.

    Recursive search restores each temporary assignment so callers retain the
    board they passed in, including when a second solution is found early.
    """
    for row in range(SIZE):
        for col in range(SIZE):
            value = board[row][col]
            if value == EMPTY:
                continue
            if value not in range(1, SIZE + 1):
                return 0
            board[row][col] = EMPTY
            try:
                if not is_safe(board, row, col, value):
                    return 0
            finally:
                board[row][col] = value

    solutions = 0

    def search():
        nonlocal solutions
        if solutions >= 2:
            return

        for row in range(SIZE):
            for col in range(SIZE):
                if board[row][col] != EMPTY:
                    continue
                for candidate in range(1, SIZE + 1):
                    if is_safe(board, row, col, candidate):
                        board[row][col] = candidate
                        try:
                            search()
                        finally:
                            board[row][col] = EMPTY
                        if solutions >= 2:
                            return
                return

        solutions += 1

    search()
    return solutions

def remove_cells(board, clues):
    """Remove clues only when the remaining puzzle still has one solution."""
    cells = [(row, col) for row in range(SIZE) for col in range(SIZE)]
    random.shuffle(cells)
    remaining_clues = SIZE * SIZE

    for row, col in cells:
        if remaining_clues == clues:
            return True
        value = board[row][col]
        board[row][col] = EMPTY
        if count_solutions(board) == 1:
            remaining_clues -= 1
        else:
            board[row][col] = value

    return remaining_clues == clues

def generate_puzzle(clues=35):
    """Generate a puzzle with exactly ``clues`` clues and a unique solution.

    Raise ValueError for unsupported clue counts and RuntimeError if bounded
    generation attempts cannot produce the requested puzzle.
    """
    if not isinstance(clues, int) or not MIN_CLUES <= clues <= SIZE * SIZE:
        raise ValueError(
            f"clues must be an integer between {MIN_CLUES} and {SIZE * SIZE}"
        )

    for _ in range(MAX_GENERATION_ATTEMPTS):
        board = create_empty_board()
        if not fill_board(board):
            continue
        solution = deep_copy(board)
        if remove_cells(board, clues):
            return deep_copy(board), solution

    raise RuntimeError(
        f"Could not generate a unique puzzle with exactly {clues} clues "
        f"after {MAX_GENERATION_ATTEMPTS} attempts"
    )
