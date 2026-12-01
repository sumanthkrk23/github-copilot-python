# Refactor a Sudoku Game written in Python Flask

Use this simple Sudoku game as a starting point to practice your skills with GitHub Copilot. The goal is to refactor the code to use modern technologies, while also adding new features and improving the overall user experience.

## Getting Started

Follow these instructions to get a copy of the project up and running on your local machine.

### Dependencies

```
- Modern web browser (Chrome, Firefox, Edge, etc.)
- Python 3
```

### Installation

1. Fork this repository to your GitHub account. (You can use the "Fork" button on the top right corner of the repository page.)

2. Clone your forked repository to your local machine.

3. Open a terminal window and navigate to the "github-copilot-python/starter" directory.

4. Create a Python virtual environment and activate it (optional but highly recommended).

```bash
python3 -m venv .venv
source .venv/bin/activate
```

5. Install required Python packages.

```bash
pip install -r requirements.txt
```

6. Run the Flask app.

```bash
python app.py
```

7. Open http://127.0.0.1:5000 in your browser.

### Running the tests

From the repository root, install the development dependencies and run the test suite:

```bash
cd starter
python3 -m pip install -r requirements-dev.txt
python3 -m pytest -q
```

The Sudoku page includes live duplicate-entry feedback, a per-game timer, hint tracking, and a Top 10 leaderboard stored in the browser's local storage. Scores are local to the browser and can be cleared with its site data. The Flask tests cover `/check` board validation; browser checks are needed for live conflicts, timer behavior, hint counting, completion/name entry, and Top 10 persistence.

## Refactoring notes

The refactor keeps the application small and separates responsibilities by layer:

- `starter/sudoku_logic.py` contains board creation, safe placements, bounded solution counting, clue removal, and puzzle generation. A clue removal is kept only when the puzzle still has one solution. Generation stops after a fixed retry limit and reports failure instead of returning a puzzle with the wrong clue count.
- `starter/app.py` owns the Flask routes and validates request data before calling the generator or comparing a submitted board. It returns JSON responses with clear status codes, logs generation failures on the server, and updates the active puzzle only after generation succeeds.
- `starter/static/main.js` owns browser interactions: delegated board input, conflict feedback, requests, timer and hint state, completion, theme switching, and local Top 10 storage. The HTML provides labeled controls and live regions; CSS contains the responsive layout, focus treatment, and light/dark palettes.

### Error handling

`GET /new` returns HTTP 400 for an invalid clue count and HTTP 503 with a retry message if unique puzzle generation exhausts its attempts. The internal exception is logged and is not sent to the client. `POST /check` and `POST /hint` validate that the submitted board is a 9×9 grid of integers from 0 through 9; malformed boards and requests without an active game receive clear HTTP 400 JSON errors. `/hint` returns HTTP 409 when no eligible empty cell remains. In the browser, failed HTTP, network, or JSON responses are shown in the existing message area; the current board is retained, and a failed hint does not fill or count a cell. Local-storage reads and writes are guarded so malformed or unavailable storage does not falsely report a saved score.

### Comments and documentation

Comments in the Sudoku logic identify row, column, and box validation. Docstrings explain the less-obvious invariants in solution counting, clue removal, and board validation: counting can stop after a second solution, recursive search restores temporary cell values, and a clue is removed only when uniqueness remains. These notes help a future maintainer change the generator without weakening its guarantees. The root-level [`instruction.md`](instruction.md) gives Copilot project context, naming and layering conventions, validation rules, accessibility expectations, test commands, and example prompts.

### Build and verification

There is no separate asset build step or JavaScript framework in this project. Run the app from `starter/` with `python3 app.py`. The automated suite is run with `python3 -m pytest -q` from `starter/`; the most recent run passed all 33 tests. `node --check starter/static/main.js` checks JavaScript syntax, and `git diff --check` checks the patch for whitespace errors. Browser-only behavior is not covered by the Flask suite; use the manual checks below before release.

Manual browser checks:

1. Switch themes during a game and confirm entries, timer, difficulty, hints, and scores remain intact.
2. At desktop and narrow mobile widths, confirm the board fits without horizontal scrolling, cells stay square, the nine boxes alternate, and controls wrap cleanly.
3. Tab through cells and controls; check visible focus, cell labels, and announced feedback.
4. Check clue, hint, conflict, and incorrect-cell contrast in both themes.
5. Complete a puzzle, skip or save a name, and confirm Top 10 ordering, ten-entry limit, and persistence after reload. Also check malformed or unavailable local storage if possible.

### References

- [GitHub Copilot instructions](https://github.blog/changelog/2024-03-27-github-copilot-workflows-and-instructions/) and [prompt-writing practices](https://docs.github.com/en/copilot/using-github-copilot/best-practices-for-writing-prompts)
- [Refactoring Guru: Refactoring](https://refactoring.guru/refactoring)
- [MDN: JavaScript modules](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules) and [try...catch](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/try...catch)
- [Google JavaScript Style Guide: comments](https://google.github.io/styleguide/jsguide.html#formatting-comments)
- [W3C WCAG: contrast minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)

## Project Instructions

Use GitHub Copilot to refactor the code for this game to add more advanced features. The goal is to create a more modern and maintainable codebase and add additional functionality to the final product. You can use any combination of code completion and chat features, like Ask, Edit, or Agent modes.

- Errors should be handled gracefully with appropriate messages to the user.
- Implement a Sudoku board generator that creates a valid Sudoku puzzle with a unique solution.
- Add a timer to track how long it takes to solve the puzzle.
- Implement a solution checker that verifies if the user's solution is correct using event delegation.
- Add a difficulty selector to allow users to choose between easy, medium, and hard puzzles.
- Add a hint feature that provides clues for the user that are noted with unique colors.
- Add a check puzzle button that checks the current state of the board against the solution.
- User should get immediate feedback on their input, such as highlighting invalid entries.
- Top 10 scores should be saved in local storage and displayed on the page with the user's name, time taken, hints used, and difficulty level.
- The game should be responsive and work well on both desktop and mobile devices.
- UI colors should be visually appealing and accessible.
- Completed and correct puzzles should display a congratulatory message with the time taken and hints used and ask for the user's name for Top 10 times.
