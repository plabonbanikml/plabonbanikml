import { Chess } from './vendor/chess.js';

const board = document.querySelector('#board');
const status = document.querySelector('#status');
const reset = document.querySelector('#reset');
const promotion = document.querySelector('#promotion');
const files = 'abcdefgh';
const glyphs = { p: '♟', n: '♞', b: '♝', r: '♜', q: '♛', k: '♚' };
const pieceNames = { p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen', k: 'king' };

let game = new Chess();
let selectedSquare = null;
let legalMoves = [];
let promotionMove = null;
let engine = null;
let engineReady = false;
let engineFailed = false;
let engineError = null;
let thinking = false;
let startupTimer = null;
let searchTimer = null;

function isHumanTurn() {
  return !game.isGameOver() && game.turn() === 'w' && !promotionMove && !thinking;
}

function updateStatus() {
  if (game.isCheckmate()) {
    status.textContent = game.turn() === 'w' ? 'Checkmate · Computer wins' : 'Checkmate · You win';
  } else if (game.isDraw()) {
    status.textContent = game.isStalemate() ? 'Stalemate · Draw' : 'Draw · Game over';
  } else if (promotionMove) {
    status.textContent = 'Choose a promotion piece';
  } else if (engineFailed) {
    status.textContent = engineError;
  } else if (game.turn() === 'b') {
    status.textContent = engineReady ? 'Computer is thinking…' : 'Starting the computer…';
  } else {
    status.textContent = `Your move${game.isCheck() ? ' · CHECK' : ''}`;
  }
}

function animateMove(lastMove, sourceRect) {
  if (!lastMove || !sourceRect || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    return;
  }
  const target = board.querySelector(`[data-square="${lastMove.to}"]`);
  const piece = target?.querySelector('.piece');
  if (!target || !piece || typeof piece.animate !== 'function') {
    return;
  }
  const targetRect = target.getBoundingClientRect();
  piece.animate(
    [
      {
        transform: `translate(${sourceRect.left - targetRect.left}px, ${sourceRect.top - targetRect.top}px)`,
      },
      { transform: 'translate(0, 0)' },
    ],
    { duration: 180, easing: 'ease-out' },
  );
}

function render() {
  const history = game.history({ verbose: true });
  const lastMove = history.length ? history[history.length - 1] : null;
  const sourceRect = lastMove
    ? board.querySelector(`[data-square="${lastMove.from}"]`)?.getBoundingClientRect()
    : null;
  board.replaceChildren();

  for (let rank = 8; rank >= 1; rank -= 1) {
    for (let file = 0; file < 8; file += 1) {
      const square = `${files[file]}${rank}`;
      const piece = game.get(square);
      const button = document.createElement('button');
      const moveToSquare = legalMoves.find(move => move.to === square);
      const isLightSquare = (rank + file) % 2 === 0;

      button.type = 'button';
      button.className = `sq ${isLightSquare ? 'light' : 'dark'}`;
      button.dataset.square = square;
      button.setAttribute(
        'aria-label',
        `${square}${piece ? ` ${piece.color === 'w' ? 'white' : 'black'} ${pieceNames[piece.type]}` : ''}`,
      );
      button.disabled = !isHumanTurn();
      button.draggable = Boolean(piece?.color === 'w' && isHumanTurn());

      if (piece) {
        const glyph = document.createElement('span');
        glyph.className = `piece ${piece.color === 'w' ? 'white-piece' : 'black-piece'}`;
        glyph.textContent = glyphs[piece.type];
        button.append(glyph);
      }

      if (lastMove && (lastMove.from === square || lastMove.to === square)) {
        button.classList.add('last');
      }
      if (selectedSquare === square) {
        button.classList.add('selected');
      }
      if (moveToSquare) {
        button.classList.add('legal');
        if (moveToSquare.captured || moveToSquare.flags.includes('e')) {
          button.classList.add('capture');
        }
      }
      if (file === 0 || rank === 1) {
        const coordinate = document.createElement('span');
        coordinate.className = 'coord';
        coordinate.setAttribute('aria-hidden', 'true');
        coordinate.textContent = `${file === 0 ? rank : ''}${rank === 1 ? files[file] : ''}`;
        button.append(coordinate);
      }

      button.addEventListener('click', () => handleSquareClick(square));
      button.addEventListener('dragstart', event => handleDragStart(event, square, button));
      button.addEventListener('dragover', event => {
        if (legalMoves.some(move => move.to === square)) {
          event.preventDefault();
          button.classList.add('drag-over');
        }
      });
      button.addEventListener('dragleave', () => button.classList.remove('drag-over'));
      button.addEventListener('drop', event => {
        event.preventDefault();
        button.classList.remove('drag-over');
        handleSquareClick(square);
      });
      button.addEventListener('dragend', () => {
        if (selectedSquare && !promotionMove) {
          clearSelection();
          render();
        }
      });
      board.append(button);
    }
  }

  promotion.hidden = !promotionMove;
  updateStatus();
  animateMove(lastMove, sourceRect);
}

function clearSelection() {
  selectedSquare = null;
  legalMoves = [];
}

function updateHighlights() {
  for (const square of board.querySelectorAll('.sq')) {
    const name = square.dataset.square;
    const move = legalMoves.find(candidate => candidate.to === name);
    square.classList.toggle('selected', selectedSquare === name);
    square.classList.toggle('legal', Boolean(move));
    square.classList.toggle(
      'capture',
      Boolean(move && (move.captured || move.flags.includes('e'))),
    );
  }
}

function handleDragStart(event, square, button) {
  if (!isHumanTurn() || game.get(square)?.color !== 'w') {
    event.preventDefault();
    return;
  }
  selectedSquare = square;
  legalMoves = game.moves({ square, verbose: true });
  button.classList.add('dragging');
  event.dataTransfer?.setData('text/plain', square);
  if (event.dataTransfer) {
    event.dataTransfer.effectAllowed = 'move';
  }
  updateHighlights();
}

function handleSquareClick(square) {
  if (!isHumanTurn()) {
    return;
  }

  const destinationMoves = legalMoves.filter(move => move.to === square);
  if (destinationMoves.length) {
    if (destinationMoves.some(move => move.promotion)) {
      promotionMove = { from: selectedSquare, to: square };
      render();
      promotion.querySelector('button')?.focus();
      return;
    }
    playMove({ from: selectedSquare, to: square });
    return;
  }

  if (game.get(square)?.color === 'w') {
    selectedSquare = square;
    legalMoves = game.moves({ square, verbose: true });
  } else {
    clearSelection();
  }
  render();
}

function playMove(move) {
  game.move(move);
  clearSelection();
  promotionMove = null;
  if (game.turn() === 'b' && !game.isGameOver()) {
    requestComputerMove();
  } else {
    render();
  }
}

function requestComputerMove() {
  if (engineReady) {
    thinking = true;
    render();
    const moves = game.history({ verbose: true })
      .map(move => `${move.from}${move.to}${move.promotion || ''}`)
      .join(' ');
    engine.postMessage(`position startpos${moves ? ` moves ${moves}` : ''}`);
    engine.postMessage('go movetime 2500');
    searchTimer = setTimeout(() => {
      if (thinking) {
        failEngine('Stockfish took too long to respond. Refresh the page to try again.');
      }
    }, 12000);
  } else {
    render();
  }
}

function handleEngineMessage(instance, message) {
  if (instance !== engine) {
    return;
  }
  const line = String(message).trim();
  if (line === 'uciok') {
    instance.postMessage('setoption name Threads value 1');
    instance.postMessage('setoption name Hash value 32');
    instance.postMessage('isready');
    return;
  }
  if (line === 'readyok') {
    clearTimeout(startupTimer);
    startupTimer = null;
    engineReady = true;
    render();
    if (game.turn() === 'b' && !game.isGameOver()) {
      requestComputerMove();
    }
    return;
  }
  if (!line.startsWith('bestmove ')) {
    return;
  }
  clearTimeout(searchTimer);
  searchTimer = null;

  const match = /^bestmove\s+([a-h][1-8][a-h][1-8][qrbn]?)/.exec(line);
  if (!match || game.turn() !== 'b' || game.isGameOver()) {
    failEngine('The chess engine returned an invalid move. Refresh the page to try again.');
    return;
  }

  try {
    const uci = match[1];
    game.move({
      from: uci.slice(0, 2),
      to: uci.slice(2, 4),
      ...(uci.length === 5 ? { promotion: uci[4] } : {}),
    });
  } catch {
    failEngine('The chess engine returned an illegal move. Refresh the page to try again.');
    return;
  }

  thinking = false;
  render();
}

function failEngine(message) {
  clearTimeout(startupTimer);
  clearTimeout(searchTimer);
  startupTimer = null;
  searchTimer = null;
  engineFailed = true;
  engineError = message;
  thinking = false;
  if (engine) {
    engine.terminate();
    engine = null;
  }
  status.textContent = message;
  render();
}

function startEngine() {
  engineReady = false;
  engineFailed = false;
  engineError = null;
  try {
    engine = new Worker('./stockfish/stockfish.js');
  } catch {
    failEngine('Stockfish could not start in this browser. Refresh the page to try again.');
    return;
  }
  const instance = engine;
  startupTimer = setTimeout(() => {
    if (instance === engine && !engineReady) {
      failEngine('Stockfish took too long to load. Refresh the page to try again.');
    }
  }, 30000);
  instance.addEventListener('message', event => handleEngineMessage(instance, event.data));
  instance.addEventListener('error', event => {
    event.preventDefault();
    if (instance === engine) {
      failEngine('Stockfish could not load. Refresh the page to try again.');
    }
  });
  instance.addEventListener('messageerror', () => {
    if (instance === engine) {
      failEngine('Stockfish sent an unreadable response. Refresh the page to try again.');
    }
  });
  instance.postMessage('uci');
}

function restartGame() {
  clearTimeout(startupTimer);
  clearTimeout(searchTimer);
  startupTimer = null;
  searchTimer = null;
  if (engine) {
    engine.terminate();
    engine = null;
  }
  thinking = false;
  promotionMove = null;
  clearSelection();
  game.reset();
  engineError = null;
  render();
  startEngine();
}

promotion.addEventListener('click', event => {
  const button = event.target.closest('[data-promo]');
  if (button && promotionMove) {
    playMove({ ...promotionMove, promotion: button.dataset.promo });
  }
});
reset.addEventListener('click', restartGame);

render();
startEngine();
