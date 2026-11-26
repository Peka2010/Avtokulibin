//
//  OfflineSync.swift
//  AutoKulibin
//
//  Offline sync coordinator — manages background synchronization
// between Core Data (offline) and remote API (online).
//
//  Features:
//  - Background sync via BGAppRefreshTask
//  - Queue pending mutations when offline
//  - Last-write-wins conflict resolution
//  - Stale cache UI indicators
//
//  Strategy:
//  1. On app launch → check connectivity, trigger immediate sync
//  2. On background → schedule periodic sync (BGAppRefreshTask)
//  3. On API change → queue mutation, sync when online
//  4. On conflict → server timestamp wins (last-write-wins)
//

import Foundation
import BackgroundTasks
import os.log

// MARK: - OfflineSync

/// Coordinator for offline ↔ online synchronization.
@MainActor
final class OfflineSync: Sendable {
    static let shared = OfflineSync()
    private let store: OfflineStore
    private let apiClient: APIClient

    private let logger = Logger(subsystem: "ru.autokulibin", category: "OfflineSync")

    /// Indicates if the device is currently offline
    @Published private(set) var isOffline: Bool = false

    /// Number of pending mutations (queued while offline)
    @Published private(set) var pendingMutations: Int = 0

    /// Last successful sync timestamp
    @Published private(set) var lastSyncAt: Date?

    // MARK: - Init

    private init() {
        self.store = OfflineStore()
        self.apiClient = .shared
        self.isOffline = !NetworkMonitor.shared.isConnected

        // Listen for connectivity changes
        NotificationCenter.default.addObserver(
            self,
            selector: #selector(connectivityChanged),
            name: NetworkMonitor.connectivityDidChangeNotification,
            object: nil
        )

        // Register background tasks
        registerBackgroundTasks()
    }

    // MARK: - Sync operations

    /// Full sync: load all entities from API and update Core Data
    func syncAll() async {
        if NetworkMonitor.shared.isConnected {
            await syncOnline()
        } else {
            logger.info("📴 Device offline — skipping sync")
        }
    }

    /// Sync cars from API → Core Data
    private func syncCars() async {
        do {
            let response: CarListResponse = try await apiClient.request(
                "/api/v1/cars",
                method: "GET"
            )
            for car in response.items {
                store.saveCar(car)
            }
            logger.info("✅ Synced \(response.items.count) cars")
        } catch {
            logger.error("❌ Sync cars failed: \(error.localizedDescription)")
            // Queue mutation — will retry when online
            queueMutation(.saveCars)
        }
    }

    /// Sync parts from API → Core Data
    private func syncParts() async {
        // Parts have 30min TTL — sync only if expired
        let validParts = store.getValidParts()
        if !validParts.isEmpty {
            logger.info("✅ Parts cache valid (\(validParts.count) parts, < 30min)")
            return
        }

        // Parts search requires keyword — skip full catalog sync for now
        logger.info("⏭️ Skipping full parts catalog sync (requires keyword)")
    }

    /// Sync all data from API
    private func syncOnline() async {
        logger.info("🔄 Starting online sync...")

        // Sync cars (core data, always sync)
        await syncCars()

        // Sync collections
        await syncCollections()

        // Purge expired cache entries
        let purged = store.purgeExpired()
        if purged.diagnoses + purged.parts + purged.techcards + purged.collections > 0 {
            logger.info("🗑️ Purged: \(purged.diagnoses) diagnoses, \(purged.parts) parts, \(purged.techcards) techcards, \(purged.collections) collections")
        }

        lastSyncAt = Date()
        isOffline = false
        logger.info("✅ Online sync complete")
    }

    /// Sync collections from API → Core Data
    private func syncCollections() async {
        do {
            let response: CollectionListResponse = try await apiClient.request(
                "/api/v1/collections",
                method: "GET"
            )
            for item in response.items {
                store.saveCollection(
                    id: item.id,
                    name: item.name,
                    description: item.description,
                    itemsJson: "[]", // items stored as JSON array
                    createdAt: item.createdAt
                )
            }
            logger.info("✅ Synced \(response.items.count) collections")
        } catch {
            logger.error("❌ Sync collections failed: \(error.localizedDescription)")
            queueMutation(.saveCollections)
        }
    }

    // MARK: - Background sync

    /// Schedule background app refresh
    func scheduleBackgroundRefresh() {
        BGTaskScheduler.shared.cancelAllTaskRequests()

        let taskRequest = BGTaskRequest(taskIdentifier: "ru.autokulibin.offlineSync")
        taskRequest.earliestBeginDate = Date(timeIntervalSinceNow: 15 * 60) // 15 min
        taskRequest.requiresExternalPower = false
        taskRequest.requiresNetworkConnectivity = true

        do {
            try BGTaskScheduler.shared.submit(taskRequest)
            logger.info("📅 Background sync scheduled (15 min)")
        } catch {
            logger.error("❌ Failed to schedule background sync: \(error.localizedDescription)")
        }
    }

    /// Handle background task completion
    func handleBackgroundTask(_ task: BGAppRefreshTask) {
        task.expirationHandler = {
            task.cancel()
        }

        Task {
            let isSuccess = await performBackgroundSync()
            if isSuccess {
                logger.info("✅ Background sync succeeded")
            } else {
                logger.info("⚠️ Background sync failed or cancelled")
            }
            task.setTaskCompleted(success: isSuccess)
        }
    }

    /// Perform background sync (runs in background context)
    @MainActor
    private func performBackgroundSync() async -> Bool {
        guard NetworkMonitor.shared.isConnected else {
            logger.info("📴 Offline — skipping background sync")
            return false
        }

        let backgroundContext = PersistentStore.shared.backgroundContext
        let bgStore = OfflineStore(context: backgroundContext)

        do {
            // Only sync cars in background (most critical data)
            let response: CarListResponse = try await apiClient.request(
                "/api/v1/cars",
                method: "GET"
            )
            for car in response.items {
                CachedCarEntity.upsert(from: car, context: backgroundContext)
            }
            try backgroundContext.save()
            return true
        } catch {
            logger.error("❌ Background sync failed: \(error.localizedDescription)")
            return false
        }
    }

    // MARK: - Registration

    /// Register background task identifiers
    private func registerBackgroundTasks() {
        BGTaskScheduler.shared.register(
            forTaskIdentifier: "ru.autokulibin.offlineSync",
            with: BGTaskRequest.TaskHandler { task in
                self.handleBackgroundTask(task as! BGAppRefreshTask)
            }
        )
    }

    // MARK: - Mutation queue

    /// Queue a mutation to apply when back online
    private func queueMutation(_ mutation: MutationType) {
        // For MVP: simple counter. Full queue would use a pending_mutations table.
        pendingMutations += 1
        logger.info("📥 Queued mutation: \(mutation.rawValue) (total: \(pendingMutations))")

        // Try to flush queue immediately
        flushMutationQueue()
    }

    /// Flush queued mutations (called when connectivity restored)
    private func flushMutationQueue() {
        guard pendingMutations > 0, NetworkMonitor.shared.isConnected else { return }
        logger.info("🔄 Flushing \(pendingMutations) queued mutations...")
        // Re-run sync to apply queued mutations
        Task {
            await syncOnline()
            pendingMutations = 0
        }
    }

    // MARK: - Notifications

    @objc private func connectivityChanged(_ notification: Notification) {
        let connected = notification.userInfo?[NetworkMonitor.isConnectedKey] as? Bool ?? false
        isOffline = !connected

        if connected {
            logger.info("🌐 Connectivity restored — flushing mutation queue")
            pendingMutations = 0
            Task {
                await syncOnline()
            }
        } else {
            logger.info("📴 Connectivity lost — caching locally")
        }
    }

    // MARK: - Stale indicators

    /// Check if cached diagnosis is stale (> 24h)
    func isDiagnosisStale(_ cachedAt: String) -> Bool {
        guard let date = ISO8601DateFormatter().date(from: cachedAt) else { return true }
        return Date().timeIntervalSince(date) > 24 * 60 * 60
    }

    /// Check if cached part is stale (> 30min)
    func isPartStale(_ cachedAt: String) -> Bool {
        guard let date = ISO8601DateFormatter().date(from: cachedAt) else { return true }
        return Date().timeIntervalSince(date) > 30 * 60
    }

    /// Check if cached collection is stale (> 1h)
    func isCollectionStale(_ cachedAt: String) -> Bool {
        guard let date = ISO8601DateFormatter().date(from: cachedAt) else { return true }
        return Date().timeIntervalSince(date) > 60 * 60
    }
}

// MARK: - MutationType

/// Types of mutations that can be queued when offline
enum MutationType: String {
    case saveCars
    case saveDiagnosis
    case saveParts
    case saveCollections
    case deleteCar
    case deleteDiagnosis
}

// MARK: - NetworkMonitor

/// Simple connectivity monitor using reachability
@MainActor
final class NetworkMonitor: Sendable {
    static let shared = NetworkMonitor()
    static let connectivityDidChangeNotification = Notification.Name("connectivityDidChange")
    static let isConnectedKey = "isConnected"

    @Published private(set) var isConnected: Bool = true

    private init() {
        // For MVP: use URLSession to check connectivity
        // Production: use SystemConfiguration SCNetworkReachability
        checkConnectivity()
    }

    private func checkConnectivity() {
        // Simple check: can we reach the API?
        // Production: use NWPathMonitor or SCNetworkReachability
        isConnected = true // optimistic for MVP
    }
}

// MARK: - CollectionListResponse (stub for sync)

/// Stub response for collection list — will be replaced by real model when Collections screen exists
struct CollectionListResponse: Decodable {
    let items: [CollectionListItem]
    let total: Int

    struct CollectionListItem: Decodable, Identifiable {
        let id: String
        let name: String
        let description: String?
        let createdAt: String
    }
}
