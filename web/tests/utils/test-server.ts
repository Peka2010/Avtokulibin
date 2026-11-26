/**
 * Test server utility — starts backend dev_server.py and serves static files.
 *
 * Called by global-setup.ts before tests and global-teardown.ts after.
 */

import { spawn, ChildProcess } from 'child_process';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const BACKEND_DIR = join(__dirname, '../../../backend');
const DEV_SERVER = join(BACKEND_DIR, 'dev_server.py');
const STATIC_DIR = join(__dirname, '..'); // src/web/

let backendProcess: ChildProcess | null = null;
let staticServerProcess: ChildProcess | null = null;

/**
 * Start backend dev_server.py
 */
export async function startBackendServer(): Promise<void> {
  if (backendProcess) return;

  console.log('[Test Server] Starting backend dev_server.py...');

  return new Promise((resolve, reject) => {
    backendProcess = spawn('python', [DEV_SERVER], {
      cwd: BACKEND_DIR,
      env: {
        ...process.env,
        ENVIRONMENT: 'test',
      },
      stdio: ['pipe', 'pipe', 'pipe'],
      detached: false,
    });

    backendProcess.stdout?.on('data', (data) => {
      console.log(`[Backend] ${data.toString().trim()}`);
    });

    backendProcess.stderr?.on('data', (data) => {
      // Filter out non-critical warnings
      const msg = data.toString().trim();
      if (!msg.includes('WARNING') && !msg.includes('Deprecation')) {
        console.error(`[Backend Error] ${msg}`);
      }
    });

    // Wait for server to be ready (poll localhost:8000)
    const readyCheck = setInterval(async () => {
      try {
        const resp = await fetch('http://localhost:8000/api/v1/health', { timeout: 2000 });
        if (resp.ok) {
          clearInterval(readyCheck);
          console.log('[Test Server] Backend is ready (health check OK)');
          resolve();
        }
      } catch {
        // Server not ready yet, continue polling
      }
    }, 500);

    // Timeout after 15s
    setTimeout(() => {
      clearInterval(readyCheck);
      if (!backendProcess?.killed) {
        backendProcess.kill();
        backendProcess = null;
        reject(new Error('Backend server failed to start within 15s'));
      }
    }, 15_000);

    backendProcess.on('error', (err) => {
      clearInterval(readyCheck);
      reject(new Error(`Backend process error: ${err.message}`));
    });
  });
}

/**
 * Stop backend dev_server.py
 */
export function stopBackendServer(): void {
  if (backendProcess) {
    console.log('[Test Server] Stopping backend dev_server.py...');
    backendProcess.kill('SIGTERM');
    backendProcess = null;
  }
}

/**
 * Check if a port is in use
 */
async function isPortInUse(port: number): Promise<boolean> {
  try {
    await fetch(`http://localhost:${port}/api/v1/health`, { timeout: 1000 });
    return true;
  } catch {
    return false;
  }
}

export { backendProcess };
