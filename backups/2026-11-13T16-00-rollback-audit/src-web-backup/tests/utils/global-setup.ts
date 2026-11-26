/**
 * Global setup — runs before all Playwright tests.
 * Ensures backend dev_server.py is running.
 */

import { startBackendServer } from './test-server';

export default async function globalSetup() {
  console.log('\n🚀 Global Setup: Starting test environment...\n');
  await startBackendServer();
  console.log('✅ Global Setup complete.\n');
}
