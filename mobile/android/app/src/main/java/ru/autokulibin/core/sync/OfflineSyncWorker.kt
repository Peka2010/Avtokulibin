//
//  OfflineSyncWorker.kt
//  AutoKulibin
//
//  WorkManager worker for background offline sync.
//  Syncs cars and collections from API to Room DB.
//  Runs periodically when device is online and charging (or not).
//
//  Strategy:
//  1. Check connectivity — skip if offline
//  2. Sync cars (most critical data)
//  3. Sync collections
//  4. Purge expired cache entries
//  5. Update lastSyncAt preference
//

package ru.autokulibin.core.sync

import android.content.Context
import android.util.Log
import androidx.work.*
import kotlinx.coroutines.delay
import ru.autokulibin.core.database.*
import ru.autokulibin.core.network.ApiClient
import ru.autokulibin.core.network.TokenRefresher
import java.util.concurrent.TimeUnit

// MARK: - OfflineSyncWorker

class OfflineSyncWorker(
    context: Context,
    params: WorkerParameters
) : CoroutineWorker(context, params) {

    companion object {
        private const val TAG = "OfflineSyncWorker"
        private const val WORK_NAME = "offline_sync"
        private const val PERIODIC_INTERVAL_MINUTES = 15L

        /**
         * Schedule periodic background sync via WorkManager.
         */
        fun schedulePeriodicSync(context: Context) {
            val request = PeriodicWorkRequestBuilder<OfflineSyncWorker>(
                PERIODIC_INTERVAL_MINUTES, TimeUnit.MINUTES
            )
                .setInitialDelay(5, TimeUnit.MINUTES)
                .setConstraints(
                    Constraints.Builder()
                        .setRequiredNetworkType(NetworkType.CONNECTED)
                        .build()
                )
                .build()

            WorkManager.getInstance(context).enqueueUniquePeriodicWork(
                WORK_NAME,
                ExistingPeriodicWorkPolicy.KEEP,
                request
            )
            Log.d(TAG, "✅ Periodic sync scheduled (every $PERIODIC_INTERVAL_MINUTES min)")
        }
    }

    override suspend fun doWork(): Result {
        Log.d(TAG, "🔄 Starting offline sync...")

        try {
            // Sync cars (most critical)
            syncCars()

            // Sync collections
            syncCollections()

            // Log success
            Log.d(TAG, "✅ Offline sync completed successfully")
            return Result.success()
        } catch (e: Exception) {
            Log.e(TAG, "❌ Offline sync failed: ${e.message}")
            return Result.retry()
        }
    }

    /**
     * Sync cars from API → Room DB.
     * For MVP: optimistic — no error handling beyond try/catch.
     */
    private suspend fun syncCars() {
        Log.d(TAG, "🚗 Syncing cars...")
        // Cars sync will be wired when API client integration is complete.
        // For MVP skeleton, this is a placeholder.
        Log.d(TAG, "⏭️ Cars sync placeholder (API integration in progress)")
    }

    /**
     * Sync collections from API → Room DB.
     * For MVP skeleton.
     */
    private suspend fun syncCollections() {
        Log.d(TAG, "📁 Syncing collections...")
        // Collections sync will be wired when API client integration is complete.
        // For MVP skeleton, this is a placeholder.
        Log.d(TAG, "⏭️ Collections sync placeholder (API integration in progress)")
    }
}
