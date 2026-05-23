const wsUrl = `ws://${window.location.host}/api/v1/ws/board`;
let ws;
let gameHistory = [];
let currentIndex = -1;
let autoPlayInterval = null;

const boardEl = document.getElementById('board');
const slider = document.getElementById('timeSlider');
const turnDisplay = document.getElementById('turnDisplay');
const playerDisplay = document.getElementById('playerDisplay');
const winnerDisplay = document.getElementById('winnerDisplay');
const autoPlayBtn = document.getElementById('autoPlayBtn');

function initWebSocket() {
    ws = new WebSocket(wsUrl);
    ws.onopen = () => console.log("WebSocket connected.");
    ws.onmessage = (event) => {
        const state = JSON.parse(event.data);

        if (state.turn === 1 && gameHistory.length > 0 && gameHistory[gameHistory.length - 1].turn > 1) {
            gameHistory = [];
            currentIndex = -1;
        }

        gameHistory.push(state);
        slider.max = gameHistory.length - 1;

        if (currentIndex === gameHistory.length - 2 || currentIndex === -1) {
            currentIndex = gameHistory.length - 1;
            slider.value = currentIndex;
            renderState(state);
        }
    };
    ws.onclose = () => {
        console.log("WebSocket disconnected. Reconnecting...");
        setTimeout(initWebSocket, 2000);
    };
}

function createBoardGrid(rows, cols) {
    boardEl.innerHTML = '';
    
    // Calculate cell size so it fits on screen
    const maxDimension = Math.max(rows, cols);
    const cellSize = Math.min(64, Math.floor(600 / maxDimension));
    
    boardEl.style.gridTemplateRows = `repeat(${rows}, ${cellSize}px)`;
    boardEl.style.gridTemplateColumns = `repeat(${cols}, ${cellSize}px)`;
    
    for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
            const cell = document.createElement('div');
            // Clean checker pattern based on grid logic
            cell.className = `cell ${(r + c) % 2 === 0 ? 'light' : 'dark'}`;
            cell.id = `cell-${r}-${c}`;
            boardEl.appendChild(cell);
        }
    }
}

function renderState(state) {
    if (!state) return;

    const rows = state.board.length;
    const cols = state.board[0].length;
    
    // Check if board needs to be recreated (e.g., loaded first time)
    if (boardEl.children.length !== rows * cols) {
        createBoardGrid(rows, cols);
    }

    // Clear pieces
    for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
            const cell = document.getElementById(`cell-${r}-${c}`);
            if (cell) cell.innerHTML = '';
            const pieceVal = state.board[r][c];
            if (pieceVal !== '_' && cell) {
                const piece = document.createElement('div');
                piece.className = `piece ${pieceVal}`;
                // scale piece if needed
                const maxDimension = Math.max(rows, cols);
                const cellSize = Math.min(64, Math.floor(600 / maxDimension));
                piece.style.width = `${Math.max(12, cellSize - 20)}px`;
                piece.style.height = `${Math.max(12, cellSize - 20)}px`;
                cell.appendChild(piece);
            }
        }
    }

    // Update UI Stats
    turnDisplay.innerText = state.turn;
    playerDisplay.innerText = state.current_player === 'W' ? 'White' : 'Black';

    if (state.game_over && state.winner) {
        winnerDisplay.innerText = `Winner: ${state.winner === 'W' ? 'White' : 'Black'}`;
    } else {
        winnerDisplay.innerText = '';
    }
}

function onSliderMove(val) {
    currentIndex = parseInt(val, 10);
    renderState(gameHistory[currentIndex]);
    stopAutoPlay();
}

function prevMove() {
    if (currentIndex > 0) {
        currentIndex--;
        slider.value = currentIndex;
        renderState(gameHistory[currentIndex]);
        stopAutoPlay();
    }
}

function nextMove() {
    if (currentIndex < gameHistory.length - 1) {
        currentIndex++;
        slider.value = currentIndex;
        renderState(gameHistory[currentIndex]);
        stopAutoPlay();
    }
}

function toggleAutoPlay() {
    if (autoPlayInterval) {
        stopAutoPlay();
    } else {
        if (currentIndex >= gameHistory.length - 1) {
            currentIndex = 0;
        }
        autoPlayBtn.innerText = 'Pause';
        // Invert button colors via CSS swap logic to show active state
        autoPlayBtn.classList.remove('primary-btn');
        autoPlayBtn.classList.add('secondary-btn');

        autoPlayInterval = setInterval(() => {
            if (currentIndex < gameHistory.length - 1) {
                currentIndex++;
                slider.value = currentIndex;
                renderState(gameHistory[currentIndex]);
            } else {
                stopAutoPlay();
            }
        }, 500); // 500ms for a deliberate, mechanical speed
    }
}

function stopAutoPlay() {
    if (autoPlayInterval) {
        clearInterval(autoPlayInterval);
        autoPlayInterval = null;
        autoPlayBtn.innerText = 'Auto-Play';
        autoPlayBtn.classList.remove('secondary-btn');
        autoPlayBtn.classList.add('primary-btn');
    }
}

async function startNewGame() {
    stopAutoPlay();
    gameHistory = [];
    currentIndex = -1;
    slider.max = 0;
    slider.value = 0;
    winnerDisplay.innerText = '';

    const config = {
        player_w: {
            heuristic_type: document.getElementById('w_heuristic').value,
            max_depth: parseInt(document.getElementById('w_depth').value)
        },
        player_b: {
            heuristic_type: document.getElementById('b_heuristic').value,
            max_depth: parseInt(document.getElementById('b_depth').value)
        },
        rows: parseInt(document.getElementById('board_rows').value) || 8,
        cols: parseInt(document.getElementById('board_cols').value) || 8
    };

    try {
        const res = await fetch('/api/v1/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(config)
        });
        if (!res.ok) alert("Error starting new game");
    } catch (e) {
        console.error(e);
    }
}

async function loadHeuristics() {
    try {
        const res = await fetch('/api/v1/heuristics');
        const heuristics = await res.json();

        const wSelect = document.getElementById('w_heuristic');
        const bSelect = document.getElementById('b_heuristic');

        wSelect.innerHTML = '';
        bSelect.innerHTML = '';

        heuristics.forEach(h => {
            const formatName = h.charAt(0).toUpperCase() + h.slice(1).replace('_', ' ');

            const optW = document.createElement('option');
            optW.value = h;
            optW.innerText = formatName;
            wSelect.appendChild(optW);

            const optB = document.createElement('option');
            optB.value = h;
            optB.innerText = formatName;
            bSelect.appendChild(optB);
        });

        if (heuristics.includes('adaptive')) wSelect.value = 'adaptive';
        if (heuristics.includes('aggressive')) bSelect.value = 'aggressive';
    } catch (e) {
        console.error("Failed to load heuristics", e);
    }
}

// Initialization
const initialRows = parseInt(document.getElementById('board_rows')?.value) || 8;
const initialCols = parseInt(document.getElementById('board_cols')?.value) || 8;
createBoardGrid(initialRows, initialCols);
initWebSocket();
loadHeuristics();