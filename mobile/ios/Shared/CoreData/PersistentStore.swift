//
//  PersistentStore.swift
//  AutoKulibin
//
//  Core Data stack: NSPersistentContainer for autokulibin.sqlite.
//  Provides managedObjectContext (main) and backgroundContext (async).
//  Used by OfflineStore for local caching of Cars, Diagnoses, Parts,
//  TechCards, and Collections.
//

import Foundation
import CoreData

// MARK: - PersistentStore

/// Singleton Core Data stack shared across the app.
///
/// - Main context: `.mainQueueConfinement` — use from MainActor/UI
/// - Background context: `.privateQueueConfinement` — async saves, sync operations
struct PersistentStore: Sendable {
    static let modelName = "AutoKulibin"
    static let shared = PersistentStore()

    private let container: NSPersistentCloudKitContainer

    // Main context — bound to MainActor
    private var _mainContext: NSManagedObjectContext?

    /// The main managed object context (UI-thread).
    var mainContext: NSManagedObjectContext {
        if let ctx = _mainContext { return ctx }
        let ctx = container.newBackgroundContext()
        ctx.mergePolicy = NSMergeByPropertyObjectTrumpMergePolicy
        ctx.name = NSManagedObjectContext.Name("autokulibin.mainContext")
        _mainContext = ctx
        return ctx
    }

    /// Background context for async operations.
    var backgroundContext: NSManagedObjectContext {
        let ctx = container.newBackgroundContext()
        ctx.mergePolicy = NSMergeByPropertyObjectTrumpMergePolicy
        ctx.name = NSManagedObjectContext.Name("autokulibin.backgroundContext")
        return ctx
    }

    // MARK: - Init

    private init() {
        container = NSPersistentCloudKitContainer(name: Self.modelName)

        let description = NSPersistentStoreDescription()
        description.shouldMigrateStoreAutomatically = true
        description.shouldInferMappingModelAutomatically = true
        description.type = SQLCipherStoreType // SQLite (swap for SQLCipher if encryption needed)
        description.setOption(true as NSNumber, forKey: NSPersistentStoreRemoteChangeNotificationPostOptionKey)
        description.cachesDirectory = FileManager.default.urls(
            for: .cachesDirectory,
            in: .userDomainMask
        ).first!

        container.persistentStoreDescriptions = [description]

        container.viewContext.mergePolicy = NSMergeByPropertyObjectTrumpMergePolicy
        container.viewContext.automaticallyMergesChangesFromParent = true
        container.viewContext.name = NSManagedObjectContext.Name("autokulibin.viewContext")

        container.loadPersistentStores { _, error in
            if let error = error {
                fatalError("CoreData load failed: \(error.localizedDescription)")
            }
        }
    }

    // MARK: - Context management

    /// Save the main context synchronously (for critical operations).
    func saveMainContext() {
        let ctx = mainContext
        if ctx.hasChanges {
            try? ctx.save()
        }
    }

    /// Save a background context.
    func saveBackgroundContext(_ context: NSManagedObjectContext) {
        if context.hasChanges {
            try? context.save()
        }
    }
}

// MARK: - NSPersistentCloudKitContainer (alias for standard SQLite)

/// Standard NSPersistentContainer (without CloudKit integration).
/// CloudKit sync is not needed for MVP offline cache.
final class NSPersistentCloudKitContainer: NSPersistentContainer {
    override init(name modelName: String, managedObjectModel model: NSManagedObjectModel? = nil) {
        super.init(name: modelName, managedObjectModel: model)
    }
}
