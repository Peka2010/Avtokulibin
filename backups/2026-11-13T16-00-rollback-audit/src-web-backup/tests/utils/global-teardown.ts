/**
 * Global teardown — runs after all Playwright tests.
 * Cleans up backend dev_server.py.
 */

import { stopBackendServer } from './test-server';

export default async function globalTeardown() {
  console.log('\n🛑 Global Teardown: Stopping test environment...\n');
  stopBackendServer();
  console.log('✅ Global Teardown complete.\n');
}
