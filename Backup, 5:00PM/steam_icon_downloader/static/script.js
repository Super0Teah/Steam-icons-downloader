// ═══════════════════════════════════════════════════════════════════════════
// STEAM ICON DOWNLOADER - WEB UI SCRIPT
// ═══════════════════════════════════════════════════════════════════════════

const socket = io();

// ─────────────────────────────────────────────────────────────────────────
// DOM Elements
// ─────────────────────────────────────────────────────────────────────────

const startBtn = document.getElementById('startBtn');
const pauseBtn = document.getElementById('pauseBtn');
const stopBtn = document.getElementById('stopBtn');
const browserSelect = document.getElementById('browserSelect');
const statusIndicator = document.getElementById('statusIndicator');

const statDownloaded = document.getElementById('statDownloaded');
const statLeft = document.getElementById('statLeft');
const statRetrying = document.getElementById('statRetrying');
const statErrors = document.getElementById('statErrors');

const downloadedBar = document.getElementById('downloadedBar');
const leftBar = document.getElementById('leftBar');
const retryingBar = document.getElementById('retryingBar');
const errorsBar = document.getElementById('errorsBar');

const overallProgress = document.getElementById('overallProgress');
const progressText = document.getElementById('progressText');

const logConsole = document.getElementById('logConsole');
const clearLogBtn = document.getElementById('clearLogBtn');

// ─────────────────────────────────────────────────────────────────────────
// State Management
// ─────────────────────────────────────────────────────────────────────────

let state = {
    isRunning: false,
    isPaused: false,
    downloaded: 0,
    left: 0,
    retrying: 0,
    errors: 0,
    maxGames: 0
};

// ─────────────────────────────────────────────────────────────────────────
// Socket.IO Event Handlers
// ─────────────────────────────────────────────────────────────────────────

socket.on('connect', () => {
    addLog('✓ Connected to server', 'success');
    loadStatus();
});

socket.on('disconnect', () => {
    addLog('✗ Disconnected from server', 'error');
});

socket.on('status', (data) => {
    addLog(data.data, 'info');
});

socket.on('download_started', () => {
    state.isRunning = true;
    state.isPaused = false;
    updateUIState();
    addLog('▶ Downloader launched', 'success');
});

socket.on('download_paused', () => {
    state.isPaused = true;
    updateUIState();
    addLog('⏸ Downloader paused', 'warning');
});

socket.on('download_resumed', () => {
    state.isPaused = false;
    updateUIState();
    addLog('▶ Downloader resumed', 'success');
});

socket.on('download_stopped', () => {
    state.isRunning = false;
    state.isPaused = false;
    updateUIState();
    addLog('⊗ Downloader stopped', 'warning');
});

socket.on('download_complete', () => {
    state.isRunning = false;
    state.isPaused = false;
    updateUIState();
    addLog('✓ Download complete!', 'success');
});

socket.on('stats_update', (data) => {
    state.downloaded = data.downloaded;
    state.left = data.left;
    state.retrying = data.retrying;
    state.errors = data.errors;
    state.maxGames = data.downloaded + data.left + data.retrying + data.errors;
    updateStats();
});

socket.on('log', (data) => {
    addLog(data.message, 'info');
});

socket.on('error', (data) => {
    addLog(`✗ Error: ${data.message}`, 'error');
    statusIndicator.textContent = 'Error';
    statusIndicator.className = 'status-indicator error';
});

// ─────────────────────────────────────────────────────────────────────────
// UI Update Functions
// ─────────────────────────────────────────────────────────────────────────

function updateUIState() {
    if (state.isRunning) {
        startBtn.disabled = true;
        pauseBtn.disabled = false;
        stopBtn.disabled = false;
        browserSelect.disabled = true;
        
        statusIndicator.textContent = state.isPaused ? 'Paused' : 'Running';
        statusIndicator.className = state.isPaused
            ? 'status-indicator paused'
            : 'status-indicator running';
        
        pauseBtn.querySelector('span:last-child').textContent = state.isPaused ? 'Resume' : 'Pause';
    } else {
        startBtn.disabled = false;
        pauseBtn.disabled = true;
        stopBtn.disabled = true;
        browserSelect.disabled = false;
        
        statusIndicator.textContent = 'Idle';
        statusIndicator.className = 'status-indicator';
    }
}

function updateStats() {
    statDownloaded.textContent = state.downloaded;
    statLeft.textContent = state.left;
    statRetrying.textContent = state.retrying;
    statErrors.textContent = state.errors;
    
    // Update progress bars
    const total = state.maxGames || 1;
    downloadedBar.style.width = ((state.downloaded / total) * 100) + '%';
    leftBar.style.width = ((state.left / total) * 100) + '%';
    retryingBar.style.width = ((state.retrying / total) * 100) + '%';
    errorsBar.style.width = ((state.errors / total) * 100) + '%';
    
    // Update overall progress
    const processed = state.downloaded;
    const progress = ((processed / state.maxGames) * 100) || 0;
    overallProgress.style.width = progress + '%';
    progressText.textContent = `${processed} / ${state.maxGames} games processed`;
}

function addLog(message, type = 'info') {
    const entry = document.createElement('div');
    entry.className = `log-entry log-${type}`;
    
    const timestamp = new Date().toLocaleTimeString();
    entry.textContent = `[${timestamp}] ${message}`;
    
    logConsole.appendChild(entry);
    logConsole.scrollTop = logConsole.scrollHeight;
    
    // Limit log entries to prevent memory issues
    while (logConsole.children.length > 1000) {
        logConsole.removeChild(logConsole.firstChild);
    }
}

function loadStatus() {
    fetch('/api/status')
        .then(res => res.json())
        .then(data => {
            if (data.running) {
                state.isRunning = true;
                state.isPaused = data.paused;
                state.downloaded = data.stats.downloaded;
                state.left = data.stats.left;
                state.retrying = data.stats.retrying;
                state.errors = data.stats.errors;
                state.maxGames = state.downloaded + state.left + state.retrying + state.errors;
                
                updateUIState();
                updateStats();
            }
        });
    
    // Load recent logs
    fetch('/api/logs')
        .then(res => res.json())
        .then(data => {
            if (data.logs) {
                const lines = data.logs.split('\n').filter(line => line.trim());
                lines.forEach(line => addLog(line, 'info'));
            }
        });
}

// ─────────────────────────────────────────────────────────────────────────
// Button Event Handlers
// ─────────────────────────────────────────────────────────────────────────

startBtn.addEventListener('click', () => {
    const selectedBrowser = browserSelect.value;
    addLog(`Launching downloader with ${selectedBrowser}...`, 'info');
    socket.emit('start_download', { browser: selectedBrowser });
});

pauseBtn.addEventListener('click', () => {
    socket.emit('pause_download');
});

stopBtn.addEventListener('click', () => {
    if (confirm('Are you sure you want to stop the downloader?')) {
        socket.emit('stop_download');
    }
});

clearLogBtn.addEventListener('click', () => {
    logConsole.innerHTML = '<div class="log-entry log-info">--- Log cleared ---</div>';
});

// ─────────────────────────────────────────────────────────────────────────
// Keyboard Shortcuts
// ─────────────────────────────────────────────────────────────────────────

document.addEventListener('keydown', (e) => {
    // Ctrl+S to start/stop
    if (e.ctrlKey && e.key === 's') {
        e.preventDefault();
        if (state.isRunning) {
            stopBtn.click();
        } else {
            startBtn.click();
        }
    }
    
    // Ctrl+P to pause/resume
    if (e.ctrlKey && e.key === 'p') {
        e.preventDefault();
        if (state.isRunning) {
            pauseBtn.click();
        }
    }
    
    // Ctrl+L to clear log
    if (e.ctrlKey && e.key === 'l') {
        e.preventDefault();
        clearLogBtn.click();
    }
});

// ─────────────────────────────────────────────────────────────────────────
// Initialization
// ─────────────────────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    updateUIState();
    addLog('Steam Icon Downloader Web UI loaded', 'info');
    addLog('Tip: Use Ctrl+S to start/stop, Ctrl+P to pause, Ctrl+L to clear logs', 'info');
});

// Auto-refresh status every 5 seconds (fallback in case WebSocket fails)
setInterval(loadStatus, 5000);

console.log('🎮 Steam Icon Downloader Web UI initialized');
