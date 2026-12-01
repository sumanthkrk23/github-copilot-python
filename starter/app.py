from flask import Flask, render_template, jsonify, request
import sudoku_logic

app = Flask(__name__)

# Keep a simple in-memory store for current puzzle and solution
CURRENT = {
    'puzzle': None,
    'solution': None
}


def is_valid_board(board):
    """Return whether board is a 9x9 grid of integer Sudoku values."""
    return (
        isinstance(board, list)
        and len(board) == sudoku_logic.SIZE
        and all(
            isinstance(row, list) and len(row) == sudoku_logic.SIZE
            for row in board
        )
        and all(
            type(value) is int and value in range(sudoku_logic.SIZE + 1)
            for row in board
            for value in row
        )
    )


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/new')
def new_game():
    minimum_clues = sudoku_logic.MIN_CLUES
    maximum_clues = sudoku_logic.SIZE * sudoku_logic.SIZE
    try:
        clues = int(request.args.get('clues', 35))
        if not minimum_clues <= clues <= maximum_clues:
            raise ValueError
        puzzle, solution = sudoku_logic.generate_puzzle(clues)
    except ValueError:
        return jsonify({
            'error': (
                f'Clue count must be an integer from {minimum_clues} '
                f'to {maximum_clues}.'
            )
        }), 400
    except RuntimeError:
        app.logger.exception('Sudoku puzzle generation failed')
        return jsonify({
            'error': 'Could not generate a puzzle right now. Please try again.'
        }), 503

    CURRENT['puzzle'] = puzzle
    CURRENT['solution'] = solution
    return jsonify({'puzzle': puzzle})

@app.route('/check', methods=['POST'])
def check_solution():
    solution = CURRENT.get('solution')
    if solution is None:
        return jsonify({'error': 'No game in progress'}), 400

    data = request.get_json(silent=True)
    board = data.get('board') if isinstance(data, dict) else None
    if not is_valid_board(board):
        return jsonify({
            'error': (
                f'Board must be a {sudoku_logic.SIZE}x{sudoku_logic.SIZE} '
                f'grid of integers from 0 to {sudoku_logic.SIZE}.'
            )
        }), 400

    incorrect = []
    for i in range(sudoku_logic.SIZE):
        for j in range(sudoku_logic.SIZE):
            if board[i][j] != solution[i][j]:
                incorrect.append([i, j])
    return jsonify({'incorrect': incorrect})

@app.route('/hint', methods=['POST'])
def get_hint():
    puzzle = CURRENT.get('puzzle')
    solution = CURRENT.get('solution')
    if puzzle is None or solution is None:
        return jsonify({'error': 'No game in progress'}), 400

    data = request.get_json(silent=True)
    board = data.get('board') if isinstance(data, dict) else None
    if not is_valid_board(board):
        return jsonify({
            'error': (
                f'Board must be a {sudoku_logic.SIZE}x{sudoku_logic.SIZE} '
                f'grid of integers from 0 to {sudoku_logic.SIZE}.'
            )
        }), 400

    for row in range(sudoku_logic.SIZE):
        for col in range(sudoku_logic.SIZE):
            if (
                puzzle[row][col] == sudoku_logic.EMPTY
                and board[row][col] == sudoku_logic.EMPTY
            ):
                return jsonify({
                    'row': row,
                    'col': col,
                    'value': solution[row][col],
                })

    return jsonify({'error': 'No empty cells remain for a hint'}), 409

if __name__ == '__main__':
    app.run(debug=True)
