// Client-side rendering and interaction for the Flask-backed Sudoku
const SIZE = 9;
const SCORE_STORAGE_KEY = 'sudokuTopScores';
let puzzle = [];
let gameDifficulty = null;
let hintsUsed = 0;
let gameStartedAt = null;
let completedTime = 0;
let timerInterval = null;
let gameCompleted = false;
let newGameRequestId = 0;

function createBoardElement() {
  const boardDiv = document.getElementById('sudoku-board');
  boardDiv.innerHTML = '';
  for (let i = 0; i < SIZE; i++) {
    const rowDiv = document.createElement('div');
    rowDiv.className = 'sudoku-row';
    for (let j = 0; j < SIZE; j++) {
      const input = document.createElement('input');
      input.type = 'text';
      input.maxLength = 1;
      input.className = 'sudoku-cell';
      input.dataset.row = i;
      input.dataset.col = j;
      input.setAttribute('aria-label', `Row ${i + 1}, column ${j + 1}`);
      input.inputMode = 'numeric';
      input.autocomplete = 'off';
      if ((Math.floor(i / 3) + Math.floor(j / 3)) % 2 === 1) {
        input.classList.add('box-shaded');
      }
      rowDiv.appendChild(input);
    }
    boardDiv.appendChild(rowDiv);
  }
}

function renderPuzzle(puz) {
  puzzle = puz;
  createBoardElement();
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');
  for (let i = 0; i < SIZE; i++) {
    for (let j = 0; j < SIZE; j++) {
      const idx = i * SIZE + j;
      const val = puzzle[i][j];
      const inp = inputs[idx];
      if (val !== 0) {
        inp.value = val;
        inp.disabled = true;
        inp.classList.add('prefilled');
      } else {
        inp.value = '';
        inp.disabled = false;
      }
    }
  }
}

function readBoard(inputs) {
  const board = [];
  for (let i = 0; i < SIZE; i++) {
    board[i] = [];
    for (let j = 0; j < SIZE; j++) {
      const val = inputs[i * SIZE + j].value;
      board[i][j] = val ? parseInt(val, 10) : 0;
    }
  }
  return board;
}

function formatTime(seconds) {
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const remainingSeconds = seconds % 60;
  const paddedMinutes = String(minutes).padStart(2, '0');
  const paddedSeconds = String(remainingSeconds).padStart(2, '0');
  return hours > 0
    ? `${hours}:${paddedMinutes}:${paddedSeconds}`
    : `${paddedMinutes}:${paddedSeconds}`;
}

function elapsedSeconds() {
  return Math.floor((performance.now() - gameStartedAt) / 1000);
}

function updateTimer() {
  if (gameStartedAt !== null) {
    document.getElementById('timer').textContent = formatTime(elapsedSeconds());
  }
}

function stopTimer() {
  if (timerInterval !== null) {
    window.clearInterval(timerInterval);
    timerInterval = null;
  }
}

function startTimer() {
  stopTimer();
  gameStartedAt = performance.now();
  document.getElementById('timer').textContent = '00:00';
  timerInterval = window.setInterval(updateTimer, 1000);
}

function updateConflicts() {
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = Array.from(boardDiv.getElementsByTagName('input'));
  const conflicts = new Set();
  const feedback = document.getElementById('entry-feedback');

  inputs.forEach((input) => {
    input.classList.remove('conflict');
    input.removeAttribute('aria-invalid');
  });

  for (let first = 0; first < inputs.length; first++) {
    const firstValue = inputs[first].value;
    if (!firstValue) continue;
    const firstRow = Number(inputs[first].dataset.row);
    const firstCol = Number(inputs[first].dataset.col);

    for (let second = first + 1; second < inputs.length; second++) {
      if (inputs[second].value !== firstValue) continue;
      const secondRow = Number(inputs[second].dataset.row);
      const secondCol = Number(inputs[second].dataset.col);
      const sameRow = firstRow === secondRow;
      const sameColumn = firstCol === secondCol;
      const sameBox =
        Math.floor(firstRow / 3) === Math.floor(secondRow / 3) &&
        Math.floor(firstCol / 3) === Math.floor(secondCol / 3);

      if (sameRow || sameColumn || sameBox) {
        conflicts.add(inputs[first]);
        conflicts.add(inputs[second]);
      }
    }
  }

  conflicts.forEach((input) => {
    input.classList.add('conflict');
    if (!input.disabled) input.setAttribute('aria-invalid', 'true');
  });
  feedback.textContent = conflicts.size > 0
    ? 'Duplicate numbers are highlighted.'
    : '';
}

function onBoardInput(event) {
  const input = event.target;
  if (!input.classList.contains('sudoku-cell') || gameCompleted) return;

  input.value = input.value.replace(/[^1-9]/g, '');
  document.querySelectorAll('.sudoku-cell.incorrect').forEach((cell) => {
    cell.classList.remove('incorrect');
  });
  updateConflicts();
}

function validateScores(scores) {
  if (!Array.isArray(scores) || scores.length > 10) return false;
  return scores.every((score, index) =>
    score !== null &&
    typeof score === 'object' &&
    typeof score.name === 'string' &&
    score.name.trim().length > 0 &&
    score.name.length <= 30 &&
    Number.isInteger(score.time) &&
    score.time >= 0 &&
    ['Easy', 'Medium', 'Hard'].includes(score.difficulty) &&
    Number.isInteger(score.hintsUsed) &&
    score.hintsUsed >= 0 &&
    (index === 0 || scores[index - 1].time <= score.time)
  );
}

function readScores() {
  const stored = window.localStorage.getItem(SCORE_STORAGE_KEY);
  if (stored === null) return [];
  const scores = JSON.parse(stored);
  if (!validateScores(scores)) {
    throw new Error('Saved score data is invalid.');
  }
  return scores;
}

function renderScores(scores) {
  const tbody = document.getElementById('top-scores-body');
  tbody.replaceChildren();

  if (scores.length === 0) {
    const row = document.createElement('tr');
    const cell = document.createElement('td');
    cell.colSpan = 4;
    cell.textContent = 'No scores yet.';
    row.appendChild(cell);
    tbody.appendChild(row);
    return;
  }

  scores.forEach((score) => {
    const row = document.createElement('tr');
    [score.name, formatTime(score.time), score.difficulty, String(score.hintsUsed)]
      .forEach((value) => {
        const cell = document.createElement('td');
        cell.textContent = value;
        row.appendChild(cell);
      });
    tbody.appendChild(row);
  });
}

function loadScores() {
  const status = document.getElementById('scores-status');
  try {
    const scores = readScores();
    renderScores(scores);
    status.textContent = '';
  } catch (error) {
    console.error('Could not load Top 10 scores', error);
    status.textContent = 'Saved scores could not be read; existing data was left unchanged.';
  }
}

function restoreCurrentDifficulty() {
  if (gameDifficulty !== null) {
    document.getElementById('difficulty').value = gameDifficulty;
  }
}

async function newGame() {
  const msg = document.getElementById('message');
  const requestId = ++newGameRequestId;
  const clues = document.getElementById('difficulty').value;
  try {
    const res = await fetch(`/new?clues=${encodeURIComponent(clues)}`);
    const data = await res.json();
    if (requestId !== newGameRequestId) return;
    if (!res.ok) {
      msg.style.color = 'var(--error-color)';
      msg.textContent = data.error || 'Could not start a new game. Please try again.';
      restoreCurrentDifficulty();
      return;
    }
    renderPuzzle(data.puzzle);
    gameDifficulty = clues;
    hintsUsed = 0;
    completedTime = 0;
    gameCompleted = false;
    document.getElementById('completion').hidden = true;
    document.getElementById('score-form').hidden = false;
    document.getElementById('score-form').reset();
    document.getElementById('score-status').textContent = '';
    document.getElementById('entry-feedback').textContent = '';
    document.getElementById('check-solution').disabled = false;
    document.getElementById('hint').disabled = false;
    startTimer();
    msg.style.color = '';
    msg.textContent = '';
  } catch (error) {
    if (requestId !== newGameRequestId) return;
    console.error('Could not start a new game', error);
    msg.style.color = 'var(--error-color)';
    msg.textContent = 'Could not start a new game. Please try again.';
    restoreCurrentDifficulty();
  }
}

async function getHint() {
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');
  const msg = document.getElementById('message');
  try {
    const res = await fetch('/hint', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({board: readBoard(inputs)})
    });
    const data = await res.json();
    if (!res.ok) {
      msg.style.color = 'var(--error-color)';
      msg.textContent = data.error || 'Could not provide a hint. Please try again.';
      return;
    }
    if (
      !Number.isInteger(data.row) || data.row < 0 || data.row >= SIZE ||
      !Number.isInteger(data.col) || data.col < 0 || data.col >= SIZE ||
      !Number.isInteger(data.value) || data.value < 1 || data.value > SIZE
    ) {
      throw new Error('Invalid hint response');
    }
    const input = inputs[data.row * SIZE + data.col];
    if (input.disabled || input.value) {
      msg.style.color = 'var(--error-color)';
      msg.textContent = 'The hinted cell is no longer empty. Please try again.';
      return;
    }
    input.value = data.value;
    input.disabled = true;
    input.classList.add('prefilled', 'hinted');
    hintsUsed++;
    updateConflicts();
    msg.style.color = 'var(--success-color)';
    msg.textContent = `Hint revealed at row ${data.row + 1}, column ${data.col + 1}.`;
  } catch (error) {
    console.error('Could not get a hint', error);
    msg.style.color = 'var(--error-color)';
    msg.textContent = 'Could not provide a hint. Please try again.';
  }
}

function finishGame(seconds) {
  gameCompleted = true;
  completedTime = seconds;
  stopTimer();
  document.getElementById('timer').textContent = formatTime(seconds);
  document.querySelectorAll('.sudoku-cell').forEach((input) => {
    input.disabled = true;
  });
  document.getElementById('check-solution').disabled = true;
  document.getElementById('hint').disabled = true;

  const summary = `Congratulations! You solved it in ${formatTime(seconds)} with ${hintsUsed} hints used.`;
  const msg = document.getElementById('message');
  msg.style.color = 'var(--success-color)';
  msg.textContent = summary;
  document.getElementById('completion-summary').textContent = summary;
  document.getElementById('score-status').textContent = '';
  document.getElementById('completion').hidden = false;
  document.getElementById('player-name').focus();
}

async function checkSolution() {
  if (gameCompleted) return;
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');
  const board = readBoard(inputs);
  const msg = document.getElementById('message');
  try {
    const res = await fetch('/check', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({board})
    });
    const data = await res.json();
    if (!res.ok || data.error) {
      throw new Error(data.error || 'Could not check the puzzle. Please try again.');
    }
    if (
      !Array.isArray(data.incorrect) ||
      data.incorrect.some((cell) =>
        !Array.isArray(cell) || cell.length !== 2 ||
        !Number.isInteger(cell[0]) || cell[0] < 0 || cell[0] >= SIZE ||
        !Number.isInteger(cell[1]) || cell[1] < 0 || cell[1] >= SIZE
      )
    ) {
      throw new Error('The puzzle check returned an invalid response.');
    }
    const incorrect = new Set(data.incorrect.map(([row, col]) => row * SIZE + col));
    for (let idx = 0; idx < inputs.length; idx++) {
      const input = inputs[idx];
      input.classList.remove('incorrect');
      if (incorrect.has(idx)) input.classList.add('incorrect');
    }
    if (incorrect.size === 0) {
      finishGame(elapsedSeconds());
    } else {
      msg.style.color = 'var(--error-color)';
      msg.textContent = 'Some cells are incorrect.';
    }
  } catch (error) {
    console.error('Could not check the puzzle', error);
    msg.style.color = 'var(--error-color)';
    msg.textContent = error.message || 'Could not check the puzzle. Please try again.';
  }
}

async function saveScore(event) {
  event.preventDefault();
  const nameInput = document.getElementById('player-name');
  const scoreStatus = document.getElementById('score-status');
  const name = nameInput.value.trim();
  nameInput.setCustomValidity(name ? '' : 'Enter a name or choose Skip.');
  if (!name || name.length > 30) {
    nameInput.reportValidity();
    return;
  }

  const difficulty = {40: 'Easy', 35: 'Medium', 30: 'Hard'}[gameDifficulty];
  const score = {
    name,
    time: completedTime,
    difficulty,
    hintsUsed
  };
  try {
    const scores = readScores();
    const topScores = [...scores, score]
      .sort((first, second) => first.time - second.time)
      .slice(0, 10);
    if (!topScores.includes(score)) {
      scoreStatus.textContent = 'Your time did not make the Top 10; it was not saved.';
      document.getElementById('score-form').hidden = true;
      return;
    }

    window.localStorage.setItem(SCORE_STORAGE_KEY, JSON.stringify(topScores));
    renderScores(topScores);
    document.getElementById('scores-status').textContent = '';
    scoreStatus.textContent = 'Your score was saved.';
    document.getElementById('score-form').hidden = true;
  } catch (error) {
    console.error('Could not save Top 10 score', error);
    scoreStatus.textContent = 'Could not save your score. Local storage may be unavailable or invalid.';
  }
}

function skipScore() {
  document.getElementById('score-form').hidden = true;
  document.getElementById('score-status').textContent = 'Score not saved.';
}

function setTheme(theme) {
  const isDark = theme === 'dark';
  document.body.dataset.theme = isDark ? 'dark' : 'light';
  const toggle = document.getElementById('theme-toggle');
  toggle.setAttribute('aria-pressed', String(isDark));
  toggle.textContent = 'Dark mode';
}

// Wire buttons
window.addEventListener('load', () => {
  document.getElementById('sudoku-board').addEventListener('input', onBoardInput);
  document.getElementById('new-game').addEventListener('click', newGame);
  document.getElementById('check-solution').addEventListener('click', checkSolution);
  document.getElementById('hint').addEventListener('click', getHint);
  document.getElementById('score-form').addEventListener('submit', saveScore);
  document.getElementById('player-name').addEventListener('input', (event) => {
    event.target.setCustomValidity('');
  });
  document.getElementById('skip-score').addEventListener('click', skipScore);
  setTheme('light');
  document.getElementById('theme-toggle').addEventListener('click', () => {
    setTheme(document.body.dataset.theme === 'dark' ? 'light' : 'dark');
  });
  loadScores();
  newGame();
});