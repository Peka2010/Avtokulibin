//
//  CachedDiagnosisEntity.swift
//  AutoKulibin
//
//  Core Data entity for cached Diagnosis data (offline access).
//  Attributes: diagnosis_id, query_text, status, confidence_level,
//             needs_stc, result_summary (JSON), causes (JSON),
//             car_id, user_id, created_at, cached_at
//  TTL: 24 hours (stale indicator after expiry)
//  Storage: Core Data with cached_at timestamp
//  Client cache: query_text, status, confidence_level, result_summary, causes
//

import Foundation
import CoreData

// MARK: - CachedDiagnosisEntity

@objc(CachedDiagnosisEntity)
public class CachedDiagnosisEntity: NSManagedObject {
    @NSManaged public var diagnosisId: String
    @NSManaged public var queryText: String
    @NSManaged public var status: String
    @NSManaged public var confidenceLevel: String?
    @NSManaged public var needsSTC: Bool
    @NSManaged public var resultSummary: String?
    @NSManaged public var causesJson: String?
    @NSManaged public var carId: String
    @NSManaged public var createdAt: String
    @NSManaged public var cachedAt: String
}

// MARK: - CachedDiagnosisEntity+Fetch

extension CachedDiagnosisEntity {
    @nonobjc public class func fetchRequest() -> NSFetchRequest<CachedDiagnosisEntity> {
        NSFetchRequest<CachedDiagnosisEntity>(entityName: "CachedDiagnosisEntity")
    }

    public static func fetchByDiagnosisId(_ id: String, context: NSManagedObjectContext) throws -> CachedDiagnosisEntity? {
        let request: NSFetchRequest<CachedDiagnosisEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "diagnosisId == %@", id)
        request.fetchLimit = 1
        return try context.fetch(request).first
    }

    /// Fetch all non-expired diagnoses for a car (or all cars if carId is nil)
    public static func fetchValid(forCar carId: String?, context: NSManagedObjectContext) throws -> [CachedDiagnosisEntity] {
        let request: NSFetchRequest<CachedDiagnosisEntity> = fetchRequest()
        request.sortDescriptors = [NSSortDescriptor(keyPath: \CachedDiagnosisEntity.createdAt, ascending: false)]

        var predicates: [NSPredicate] = [
            // Only return non-expired entries (24h TTL)
            NSPredicate(format: "cachedAt >= %@", cachedAtThreshold())
        ]

        if let carId = carId {
            predicates.append(NSPredicate(format: "carId == %@", carId))
        }

        request.predicate = NSCompoundPredicate(andPredicateWithSubpredicates: predicates)
        return try context.fetch(request)
    }

    /// Purge expired diagnoses
    public static func purgeExpired(context: NSManagedObjectContext) throws -> Int {
        let request: NSFetchRequest<CachedDiagnosisEntity> = fetchRequest()
        request.predicate = NSPredicate(format: "cachedAt < %@", cachedAtThreshold())
        let count = try context.count(for: request)
        if count > 0 {
            try context.delete(request)
        }
        return count
    }

    /// Delete a specific diagnosis
    public static func deleteById(_ id: String, context: NSManagedObjectContext) throws {
        if let entity = try fetchByDiagnosisId(id, context: context) {
            context.delete(entity)
        }
    }

    private static func cachedAtThreshold() -> String {
        let formatter = ISO8601DateFormatter()
        let threshold = Calendar.current.date(byAdding: .hour, value: -24, to: Date()) ?? Date()
        return formatter.string(from: threshold)
    }
}

// MARK: - DiagnosisItem → CachedDiagnosisEntity mapping

extension CachedDiagnosisEntity {
    /// Create or update from diagnosis data
    static func upsert(from id: String, query: String, status: String,
                       confidenceLevel: String?, needsSTC: Bool,
                       summary: String?, causes: String?,
                       carId: String, context: NSManagedObjectContext) {
        do {
            let entity = try Self.fetchByDiagnosisId(id, context: context)
            if let existing = entity {
                existing.queryText = query
                existing.status = status
                existing.confidenceLevel = confidenceLevel
                existing.needsSTC = needsSTC
                existing.resultSummary = summary
                existing.causesJson = causes
                existing.carId = carId
                existing.cachedAt = ISO8601DateFormatter().string(from: Date())
            } else {
                let entity = CachedDiagnosisEntity(context: context)
                entity.diagnosisId = id
                entity.queryText = query
                entity.status = status
                entity.confidenceLevel = confidenceLevel
                entity.needsSTC = needsSTC
                entity.resultSummary = summary
                entity.causesJson = causes
                entity.carId = carId
                entity.createdAt = ISO8601DateFormatter().string(from: Date())
                entity.cachedAt = entity.createdAt
            }
        } catch {
            #if DEBUG
            print("⚠️ CachedDiagnosisEntity upsert failed: \(error.localizedDescription)")
            #endif
        }
    }
}
