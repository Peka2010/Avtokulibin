//
//  CachedPartEntity.swift
//  AutoKulibin
//
//  Core Data entity for cached Parts data (offline access).
//  Attributes: part_id, name, article, brand, price, original_price,
//             availability, compatibility_json
//  TTL: 30 minutes (short — parts catalog changes frequently)
//  Storage: Core Data with cached_at timestamp
//  Client cache: name, article, brand, price, availability
//

import Foundation
import CoreData

// MARK: - CachedPartEntity

@objc(CachedPartEntity)
public class CachedPartEntity: NSManagedObject {
    @NSManaged public var partId: String
    @NSManaged public var name: String
    @NSManaged public var article: String
    @NSManaged public var brand: String
    @NSManaged public var price: Double
    @NSManaged public var originalPrice: Double?
    @NSManaged public var availability: String?
    @NSManaged public var compatibilityJson: String?
    @NSManaged public var cachedAt: String
}

// MARK: - CachedPartEntity+Fetch

extension CachedPartEntity {
    @nonobjc public class func fetchRequest() -> NSFetchRequest<CachedPartEntity> {
        NSFetchRequest<CachedPartEntity>(entityName: "CachedPartEntity")
    }

    public static func fetchByPartId(_ id: String, context: NSManagedObjectContext) throws -> CachedPartEntity? {
        let request: NSFetchRequest<CachedPartEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "partId == %@", id)
        request.fetchLimit = 1
        return try context.fetch(request).first
    }

    /// Fetch all non-expired parts
    public static func fetchValid(context: NSManagedObjectContext) throws -> [CachedPartEntity] {
        let request: NSFetchRequest<CachedPartEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "cachedAt >= %@", cachedAtThreshold())
        request.sortDescriptors = [NSSortDescriptor(keyPath: \CachedPartEntity.brand, ascending: true)]
        return try context.fetch(request)
    }

    /// Purge expired parts
    public static func purgeExpired(context: NSManagedObjectContext) throws -> Int {
        let request: NSFetchRequest<CachedPartEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "cachedAt < %@", cachedAtThreshold())
        let count = try context.count(for: request)
        if count > 0 {
            try context.delete(request)
        }
        return count
    }

    private static func cachedAtThreshold() -> String {
        let formatter = ISO8601DateFormatter()
        let threshold = Calendar.current.date(byAdding: .minute, value: -30, to: Date()) ?? Date()
        return formatter.string(from: threshold)
    }
}

// MARK: - PartItem → CachedPartEntity mapping

extension CachedPartEntity {
    static func upsert(from part: PartItem, context: NSManagedObjectContext) {
        do {
            let entity = try Self.fetchByPartId(part.id, context: context)
            if let existing = entity {
                existing.name = part.name
                existing.article = part.article
                existing.brand = part.manufacturer ?? ""
                existing.price = part.priceMin
                existing.originalPrice = part.priceMax
                existing.availability = nil // not in PartItem
                existing.compatibilityJson = nil // not in PartItem
                existing.cachedAt = ISO8601DateFormatter().string(from: Date())
            } else {
                let entity = CachedPartEntity(context: context)
                entity.partId = part.id
                entity.name = part.name
                entity.article = part.article
                entity.brand = part.manufacturer ?? ""
                entity.price = part.priceMin
                entity.originalPrice = part.priceMax
                entity.availability = nil
                entity.compatibilityJson = nil
                entity.cachedAt = ISO8601DateFormatter().string(from: Date())
            }
        } catch {
            #if DEBUG
            print("⚠️ CachedPartEntity upsert failed: \(error.localizedDescription)")
            #endif
        }
    }
}
