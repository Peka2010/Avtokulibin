//
//  CachedCarEntity.swift
//  AutoKulibin
//
//  Core Data entity for cached Car data (offline access).
//  Attributes: car_id, make, model, year, vin (encrypted), color, body_type,
//             engine, is_primary, created_at, cached_at
//  TTL: persistent (no expiry — cars are core user data)
//  Storage: Core Data (no TTL)
//  Client cache: full entity (make, model, year, color — no VIN plaintext in UI)
//

import Foundation
import CoreData

// MARK: - CachedCarEntity

@objc(CachedCarEntity)
public class CachedCarEntity: NSManagedObject {
    @NSManaged public var carId: String
    @NSManaged public var make: String
    @NSManaged public var model: String
    @NSManaged public var year: Int16
    @NSManaged public var vin: String?
    @NSManaged public var color: String?
    @NSManaged public var bodyType: String?
    @NSManaged public var engine: String?
    @NSManaged public var isPrimary: Bool
    @NSManaged public var createdAt: String
    @NSManaged public var cachedAt: String
}

// MARK: - CachedCarEntity+Fetch

extension CachedCarEntity {
    @nonobjc public class func fetchRequest() -> NSFetchRequest<CachedCarEntity> {
        NSFetchRequest<CachedCarEntity>(entityName: "CachedCarEntity")
    }

    /// Fetch request by car_id
    public static func fetchByCarId(_ carId: String, context: NSManagedObjectContext) throws -> CachedCarEntity? {
        let request: NSFetchRequest<CachedCarEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "carId == %@", carId)
        request.fetchLimit = 1
        return try context.fetch(request).first
    }

    /// Fetch all cached cars
    public static func fetchAll(context: NSManagedObjectContext) throws -> [CachedCarEntity] {
        let request: NSFetchRequest<CachedCarEntity> = fetchRequest()
        request.sortDescriptors = [NSSortDescriptor(keyPath: \CachedCarEntity.isPrimary, ascending: false)]
        return try context.fetch(request)
    }

    /// Delete cached car by ID
    public static func deleteById(_ carId: String, context: NSManagedObjectContext) throws {
        if let entity = try fetchByCarId(carId, context: context) {
            context.delete(entity)
        }
    }

    /// Purge all cached cars
    public static func purgeAll(context: NSManagedObjectContext) throws {
        let request: NSFetchRequest<CachedCarEntity> = fetchRequest()
        let count = try context.count(for: request)
        if count > 0 {
            let deleteRequest = NSBatchDeleteRequest(fetchRequest: request)
            try context.execute(deleteRequest)
        }
    }
}

// MARK: - CarItem → CachedCarEntity mapping

extension CachedCarEntity {
    /// Create or update from CarItem
    static func upsert(from car: CarItem, context: NSManagedObjectContext) {
        do {
            let entity = try Self.fetchByCarId(car.id, context: context)
            if let existing = entity {
                existing.make = car.make
                existing.model = car.model
                existing.year = Int16(car.year)
                existing.vin = car.vin
                existing.color = nil // not in CarItem
                existing.bodyType = car.bodyType
                existing.engine = car.engine
                existing.isPrimary = false // CarItem doesn't have this
                existing.createdAt = car.createdAt
                existing.cachedAt = ISO8601DateFormatter().string(from: Date())
            } else {
                let entity = CachedCarEntity(context: context)
                entity.carId = car.id
                entity.make = car.make
                entity.model = car.model
                entity.year = Int16(car.year)
                entity.vin = car.vin
                entity.color = nil
                entity.bodyType = car.bodyType
                entity.engine = car.engine
                entity.isPrimary = false
                entity.createdAt = car.createdAt
                entity.cachedAt = ISO8601DateFormatter().string(from: Date())
            }
        } catch {
            // Silent fail — network is available, cache is best-effort
            #if DEBUG
            print("⚠️ CachedCarEntity upsert failed: \(error.localizedDescription)")
            #endif
        }
    }
}
