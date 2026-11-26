//
//  CachedTechCardEntity.swift
//  AutoKulibin
//
//  Core Data entity for cached TechCard data (offline access).
//  Attributes: techcard_id, car_id, diagnosis_id, status,
//             parts_list (JSON), generated_at, downloaded_at
//  TTL: 24 hours
//  Storage: Core Data with cached_at timestamp
//  Client cache: status, parts_list, generated_at
//

import Foundation
import CoreData

// MARK: - CachedTechCardEntity

@objc(CachedTechCardEntity)
public class CachedTechCardEntity: NSManagedObject {
    @NSManaged public var techcardId: String
    @NSManaged public var carId: String
    @NSManaged public var diagnosisId: String?
    @NSManaged public var status: String
    @NSManaged public var partsListJson: String?
    @NSManaged public var generatedAt: String?
    @NSManaged public var downloadedAt: String?
    @NSManaged public var cachedAt: String
}

// MARK: - CachedTechCardEntity+Fetch

extension CachedTechCardEntity {
    @nonobjc public class func fetchRequest() -> NSFetchRequest<CachedTechCardEntity> {
        NSFetchRequest<CachedTechCardEntity>(entityName: "CachedTechCardEntity")
    }

    public static func fetchByTechcardId(_ id: String, context: NSManagedObjectContext) throws -> CachedTechCardEntity? {
        let request: NSFetchRequest<CachedTechCardEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "techcardId == %@", id)
        request.fetchLimit = 1
        return try context.fetch(request).first
    }

    /// Fetch all non-expired techcards for a car
    public static func fetchValid(forCar carId: String, context: NSManagedObjectContext) throws -> [CachedTechCardEntity] {
        let request: NSFetchRequest<CachedTechCardEntity> = fetchRequest()
        request.predicate = NSCompoundPredicate(andPredicateWithSubpredicates: [
            NSPredicate(format: "cachedAt >= %@", cachedAtThreshold()),
            NSPredicate(format: "carId == %@", carId)
        ])
        request.sortDescriptors = [NSSortDescriptor(keyPath: \CachedTechCardEntity.generatedAt, ascending: false)]
        return try context.fetch(request)
    }

    /// Purge expired techcards
    public static func purgeExpired(context: NSManagedObjectContext) throws -> Int {
        let request: NSFetchRequest<CachedTechCardEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "cachedAt < %@", cachedAtThreshold())
        let count = try context.count(for: request)
        if count > 0 {
            try context.delete(request)
        }
        return count
    }

    private static func cachedAtThreshold() -> String {
        let formatter = ISO8601DateFormatter()
        let threshold = Calendar.current.date(byAdding: .hour, value: -24, to: Date()) ?? Date()
        return formatter.string(from: threshold)
    }
}

// MARK: - TechCardItem → CachedTechCardEntity mapping

extension CachedTechCardEntity {
    static func upsert(from id: String, carId: String, diagnosisId: String?,
                       status: String, partsJson: String?,
                       generatedAt: String?, context: NSManagedObjectContext) {
        do {
            let entity = try Self.fetchByTechcardId(id, context: context)
            if let existing = entity {
                existing.status = status
                existing.partsListJson = partsJson
                existing.generatedAt = generatedAt
                existing.cachedAt = ISO8601DateFormatter().string(from: Date())
            } else {
                let entity = CachedTechCardEntity(context: context)
                entity.techcardId = id
                entity.carId = carId
                entity.diagnosisId = diagnosisId
                entity.status = status
                entity.partsListJson = partsJson
                entity.generatedAt = generatedAt
                entity.downloadedAt = nil
                entity.cachedAt = ISO8601DateFormatter().string(from: Date())
            }
        } catch {
            #if DEBUG
            print("⚠️ CachedTechCardEntity upsert failed: \(error.localizedDescription)")
            #endif
        }
    }
}
