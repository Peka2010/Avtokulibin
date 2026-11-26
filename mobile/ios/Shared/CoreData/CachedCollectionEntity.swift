//
//  CachedCollectionEntity.swift
//  AutoKulibin
//
//  Core Data entity for cached Collection data (offline access).
//  Attributes: collection_id, name, description, items (JSON), created_at
//  TTL: 1 hour
//  Storage: Core Data with cached_at timestamp
//  Client cache: name, description, items, created_at
//

import Foundation
import CoreData

// MARK: - CachedCollectionEntity

@objc(CachedCollectionEntity)
public class CachedCollectionEntity: NSManagedObject {
    @NSManaged public var collectionId: String
    @NSManaged public var name: String
    @NSManaged public var description: String?
    @NSManaged public var itemsJson: String
    @NSManaged public var createdAt: String
    @NSManaged public var cachedAt: String
}

// MARK: - CachedCollectionEntity+Fetch

extension CachedCollectionEntity {
    @nonobjc public class func fetchRequest() -> NSFetchRequest<CachedCollectionEntity> {
        NSFetchRequest<CachedCollectionEntity>(entityName: "CachedCollectionEntity")
    }

    public static func fetchByCollectionId(_ id: String, context: NSManagedObjectContext) throws -> CachedCollectionEntity? {
        let request: NSFetchRequest<CachedCollectionEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "collectionId == %@", id)
        request.fetchLimit = 1
        return try context.fetch(request).first
    }

    /// Fetch all non-expired collections
    public static func fetchValid(context: NSManagedObjectContext) throws -> [CachedCollectionEntity] {
        let request: NSFetchRequest<CachedCollectionEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "cachedAt >= %@", cachedAtThreshold())
        request.sortDescriptors = [NSSortDescriptor(keyPath: \CachedCollectionEntity.createdAt, ascending: false)]
        return try context.fetch(request)
    }

    /// Purge expired collections
    public static func purgeExpired(context: NSManagedObjectContext) throws -> Int {
        let request: NSFetchRequest<CachedCollectionEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "cachedAt < %@", cachedAtThreshold())
        let count = try context.count(for: request)
        if count > 0 {
            try context.delete(request)
        }
        return count
    }

    /// Delete a specific collection
    public static func deleteById(_ id: String, context: NSManagedObjectContext) throws {
        if let entity = try fetchByCollectionId(id, context: context) {
            context.delete(entity)
        }
    }

    private static func cachedAtThreshold() -> String {
        let formatter = ISO8601DateFormatter()
        let threshold = Calendar.current.date(byAdding: .hour, value: -1, to: Date()) ?? Date()
        return formatter.string(from: threshold)
    }
}

// MARK: - CollectionItem → CachedCollectionEntity mapping

extension CachedCollectionEntity {
    static func upsert(from id: String, name: String, description: String?,
                       itemsJson: String, createdAt: String,
                       context: NSManagedObjectContext) {
        do {
            let entity = try Self.fetchByCollectionId(id, context: context)
            if let existing = entity {
                existing.name = name
                existing.description = description
                existing.itemsJson = itemsJson
                existing.createdAt = createdAt
                existing.cachedAt = ISO8601DateFormatter().string(from: Date())
            } else {
                let entity = CachedCollectionEntity(context: context)
                entity.collectionId = id
                entity.name = name
                entity.description = description
                entity.itemsJson = itemsJson
                entity.createdAt = createdAt
                entity.cachedAt = ISO8601DateFormatter().string(from: Date())
            }
        } catch {
            #if DEBUG
            print("⚠️ CachedCollectionEntity upsert failed: \(error.localizedDescription)")
            #endif
        }
    }
}
