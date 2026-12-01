# Copilot Instructions for the Sudoku Project

## Project context

This repository contains a Flask Sudoku application. The Python backend and puzzle rules are in `starter/app.py` and `starter/sudoku_logic.py`. The browser interface uses plain HTML, CSS, and JavaScript in `starter/templates/` and `starter/static/`. Keep the project dependency-light; use the existing Flask app and browser APIs unless a change is requested.

## Coding conventions

- Preserve the current routes and user-facing behavior unless the task explicitly changes them.
- Use `snake_case` for Python names and `camelCase` for JavaScript names. Keep HTML IDs and CSS classes descriptive and consistent with existing names.
- Keep puzzle-generation rules in `sudoku_logic.py`, HTTP validation and JSON responses in `app.py`, and DOM behavior in `main.js`.
- Prefer small functions, clear names, and focused changes. Reuse existing helpers instead of duplicating validation or state logic.
- Add comments or docstrings when they explain a non-obvious algorithm, invariant, or error-handling decision. Avoid comments that only restate the code.
- Do not add dependencies, frameworks, hints, or unrelated UI features unless requested.

## Correctness and error handling

- A generated puzzle must be a valid 9×9 Sudoku with the requested clue count and exactly one solution. Keep the bounded solution counter and explicit generation failure; do not silently return a puzzle with different properties.
- Validate request data before using it. Return clear JSON errors with appropriate HTTP status codes, log unexpected server-side generation failures, and never expose internal exception details to the browser.
- On a failed request, preserve the current puzzle and its client-side game state. Only replace the board or reset its timer after a new puzzle has been generated successfully.
- Keep hinted and prefilled cells locked, preserve the existing theme, difficulty, timer, completion, and Top 10 behavior when changing unrelated code.
- Render user-provided names as text, validate local-storage data before using it, and provide useful fallback messages when browser storage is unavailable or malformed.

## Accessibility and interface

- Keep controls labeled and keyboard accessible, preserve visible focus styles, and announce important game feedback through the existing live regions.
- Check both light and dark themes and narrow-screen layouts when changing UI or CSS.
- Do not change Sudoku cell dimensions or grid alignment to add visual decoration.

## Tests and verification

- Add or update focused tests in `starter/tests/` for backend behavior and regressions.
- Run the Python suite from `starter/` with `python3 -m pytest -q` after installing `requirements-dev.txt`.
- Run `node --check starter/static/main.js` for JavaScript syntax and `git diff --check` for whitespace errors.
- Report which checks were run. Do not claim browser behavior was verified unless it was exercised in a browser; list any remaining manual checks.

## Example Copilot prompts

- “Inspect the relevant route and tests, propose a small change, and do not edit files yet.”
- “Implement the agreed change in the smallest set of files, preserve existing behavior, add focused tests, run the documented checks, and summarize the diff and results.”
- “Review this diff for correctness, accessibility, and error handling. Do not modify files; list only actionable issues with file and line references.”
