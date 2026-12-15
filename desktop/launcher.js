/**
 * CHASE Desktop App Launcher
 * Boots the local FastAPI backend and launches the Windows desktop application window.
 */
const { spawn, exec } = require('child_process');
const path = require('path');
const http = require('http');

const ROOT_DIR = path.resolve(__dirname, '..');
const BACKEND_DIR = path.join(ROOT_DIR, 'backend');
const FRONTEND_DIST = path.join(ROOT_DIR, 'frontend', 'dist');

console.log('======================================================');
console.log('  CHASE — Personal Desktop AI Assistant (Windows)     ');
console.log('======================================================');
console.log('Starting local backend server...');

// 1. Launch FastAPI Backend
const pythonPath = 'C:\\Users\\lenovo\\AppData\\Local\\Programs\\Python\\Python313\\python.exe';
const backendProc = spawn(pythonPath, ['-m', 'uvicorn', 'main:app', '--host', '127.0.0.1', '--port', '8000'], {
  cwd: BACKEND_DIR,
  stdio: 'inherit',
  shell: false,
});

backendProc.on('error', (err) => {
  console.error('Backend startup error:', err);
});

// 2. Poll until backend is responsive
function checkBackendReady(retries = 30) {
  if (retries <= 0) {
    console.error('Backend timed out.');
    return;
  }

  http.get('http://127.0.0.1:8000/api/health', (res) => {
    if (res.statusCode === 200) {
      console.log('Backend ready! Launching CHASE desktop window...');
      launchAppWindow();
    } else {
      setTimeout(() => checkBackendReady(retries - 1), 500);
    }
  }).on('error', () => {
    setTimeout(() => checkBackendReady(retries - 1), 500);
  });
}

// 3. Launch App Window in Dedicated App Mode (Edge/Chrome app window or browser)
function launchAppWindow() {
  const devUrl = 'http://localhost:5173';
  // Try launching Edge in dedicated app mode
  const edgeAppCmd = `start msedge --app="http://localhost:5173" --window-size=1280,820`;
  
  exec(edgeAppCmd, (err) => {
    if (err) {
      console.log('Opening default browser to CHASE application...');
      exec(`start http://localhost:5173`);
    } else {
      console.log('CHASE Desktop window opened successfully!');
    }
  });
}

checkBackendReady();

process.on('SIGINT', () => {
  backendProc.kill();
  process.exit();
});

