import copy

import pytest

import app as app_module


SOLUTION = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9],
]


@pytest.fixture
def client():
    app_module.CURRENT.update(puzzle=None, solution=None)
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as test_client:
        yield test_client
    app_module.CURRENT.update(puzzle=None, solution=None)


def test_index_returns_successful_response(client):
    response = client.get("/")

    assert response.status_code == 200


def test_index_has_labeled_difficulty_selector_with_medium_default(client):
    response = client.get("/")
    page = response.get_data(as_text=True)

    assert '<label for="difficulty">Difficulty:</label>' in page
    assert '<select id="difficulty">' in page
    assert '<option value="40">Easy</option>' in page
    assert '<option value="35" selected>Medium</option>' in page
    assert '<option value="30">Hard</option>' in page


def test_index_includes_game_timer_completion_form_and_top_scores(client):
    response = client.get("/")
    page = response.get_data(as_text=True)

    assert 'id="timer"' in page
    assert 'id="completion"' in page
    assert 'aria-labelledby="completion-title"' in page
    assert ' hidden>' in page
    assert 'id="player-name"' in page
    assert 'id="score-form"' in page
    assert 'id="top-scores"' in page


def test_new_returns_puzzle_and_stores_game(client, monkeypatch):
    puzzle = copy.deepcopy(SOLUTION)
    puzzle[0][0] = 0
    generated = (puzzle, copy.deepcopy(SOLUTION))
    requested_clues = []

    def generate_puzzle(clues):
        requested_clues.append(clues)
        return generated

    monkeypatch.setattr(app_module.sudoku_logic, "generate_puzzle", generate_puzzle)

    response = client.get("/new?clues=80")

    assert response.status_code == 200
    assert response.get_json() == {"puzzle": puzzle}
    assert requested_clues == [80]
    assert app_module.CURRENT == {"puzzle": puzzle, "solution": SOLUTION}


@pytest.mark.parametrize("clues", [40, 35, 30])
def test_new_accepts_each_difficulty_clue_count(client, monkeypatch, clues):
    puzzle = copy.deepcopy(SOLUTION)
    requested_clues = []

    def generate_puzzle(requested):
        requested_clues.append(requested)
        return puzzle, SOLUTION

    monkeypatch.setattr(app_module.sudoku_logic, "generate_puzzle", generate_puzzle)

    response = client.get(f"/new?clues={clues}")

    assert response.status_code == 200
    assert response.get_json() == {"puzzle": puzzle}
    assert requested_clues == [clues]


def test_new_rejects_invalid_clue_count_without_changing_game(client):
    previous_game = {
        "puzzle": copy.deepcopy(SOLUTION),
        "solution": copy.deepcopy(SOLUTION),
    }
    app_module.CURRENT.update(previous_game)

    response = client.get("/new?clues=16")

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "Clue count must be an integer from 17 to 81."
    }
    assert app_module.CURRENT == previous_game


def test_new_reports_generation_failure_without_changing_game(
    client, monkeypatch, caplog
):
    previous_game = {
        "puzzle": copy.deepcopy(SOLUTION),
        "solution": copy.deepcopy(SOLUTION),
    }
    app_module.CURRENT.update(previous_game)

    def fail_generation(clues):
        raise RuntimeError("internal generation details")

    monkeypatch.setattr(
        app_module.sudoku_logic, "generate_puzzle", fail_generation
    )

    with caplog.at_level("ERROR", logger=app_module.app.logger.name):
        response = client.get("/new")

    assert response.status_code == 503
    assert response.get_json() == {
        "error": "Could not generate a puzzle right now. Please try again."
    }
    assert "internal generation details" not in response.get_data(as_text=True)
    assert "Sudoku puzzle generation failed" in caplog.text
    assert app_module.CURRENT == previous_game


def test_check_without_active_game_returns_error(client):
    response = client.post("/check", json={"board": SOLUTION})

    assert response.status_code == 400
    assert response.get_json() == {"error": "No game in progress"}


def test_check_returns_no_incorrect_cells_for_solution(client):
    app_module.CURRENT["solution"] = copy.deepcopy(SOLUTION)

    response = client.post("/check", json={"board": SOLUTION})

    assert response.status_code == 200
    assert response.get_json() == {"incorrect": []}


def test_check_reports_incorrect_cell_coordinates(client):
    app_module.CURRENT["solution"] = copy.deepcopy(SOLUTION)
    board = copy.deepcopy(SOLUTION)
    board[0][0] = 0
    board[8][8] = 0

    response = client.post("/check", json={"board": board})

    assert response.status_code == 200
    assert response.get_json() == {"incorrect": [[0, 0], [8, 8]]}


@pytest.mark.parametrize(
    "payload",
    [
        None,
        [],
        {},
        {"board": []},
        {"board": [[0] * 9 for _ in range(8)]},
        {"board": [[0] * 9 for _ in range(8)] + [[0] * 8 + [10]]},
        {"board": [[0] * 9 for _ in range(8)] + [[0] * 8 + [True]]},
        {"board": [[0] * 9 for _ in range(8)] + [[0] * 8 + ["1"]]},
    ],
)
def test_check_rejects_malformed_boards(client, payload):
    app_module.CURRENT["solution"] = copy.deepcopy(SOLUTION)

    response = client.post("/check", json=payload)

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "Board must be a 9x9 grid of integers from 0 to 9."
    }


def test_hint_returns_first_empty_cell_and_preserves_game_state(client):
    puzzle = copy.deepcopy(SOLUTION)
    puzzle[0][0] = 0
    puzzle[0][1] = 0
    solution = copy.deepcopy(SOLUTION)
    app_module.CURRENT.update(puzzle=puzzle, solution=solution)
    original_game = copy.deepcopy(app_module.CURRENT)
    board = copy.deepcopy(puzzle)
    board[0][0] = solution[0][0]

    response = client.post("/hint", json={"board": board})

    assert response.status_code == 200
    assert response.get_json() == {"row": 0, "col": 1, "value": solution[0][1]}
    assert app_module.CURRENT == original_game


def test_hint_without_active_game_returns_error(client):
    response = client.post("/hint", json={"board": SOLUTION})

    assert response.status_code == 400
    assert response.get_json() == {"error": "No game in progress"}


@pytest.mark.parametrize(
    "board",
    [
        [],
        [[0] * 9 for _ in range(8)],
        [[0] * 9 for _ in range(8)] + [[0] * 8 + [10]],
    ],
)
def test_hint_rejects_malformed_board(client, board):
    app_module.CURRENT.update(
        puzzle=copy.deepcopy(SOLUTION),
        solution=copy.deepcopy(SOLUTION),
    )
    original_game = copy.deepcopy(app_module.CURRENT)

    response = client.post("/hint", json={"board": board})

    assert response.status_code == 400
    assert "error" in response.get_json()
    assert app_module.CURRENT == original_game


def test_hint_returns_conflict_when_no_eligible_empty_cell_remains(client):
    app_module.CURRENT.update(
        puzzle=copy.deepcopy(SOLUTION),
        solution=copy.deepcopy(SOLUTION),
    )
    original_game = copy.deepcopy(app_module.CURRENT)

    response = client.post("/hint", json={"board": SOLUTION})

    assert response.status_code == 409
    assert response.get_json() == {"error": "No empty cells remain for a hint"}
    assert app_module.CURRENT == original_game
