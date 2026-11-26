//
//  OfflineStore.swift
//  AutoKulibin
//
//  Unified offline storage service over Core Data.
//  Provides save/cache/get/purge operations for all cached entities:
//  - CachedCarEntity (persistent, no TTL)
//  - CachedDiagnosisEntity (24h TTL)
//  - CachedPartEntity (30min TTL)
//  - CachedTechCardEntity (24h TTL)
//  - CachedCollectionEntity (1h TTL)
//
//  Strategy: last-write-wins. Stale entries are purged on access.
//  Background sync is handled by OfflineSync coordinator.
//

import Foundation
import CoreData

// MARK: - OfflineStore

/// Main offline storage service. Thread-safe (Sendable).
struct OfflineStore: Sendable {
    private let context: NSManagedObjectContext

    /// Creates an OfflineStore bound to the provided context.
    /// - Parameter context: NSManagedObjectContext (usually backgroundContext)
    init(context: NSManagedObjectContext = PersistentStore.shared.backgroundContext) {
        self.context = context
    }

    // MARK: - Cars (persistent, no TTL)

    /// Save a car to offline store
    func saveCar(_ car: CarItem) {
        CachedCarEntity.upsert(from: car, context: context)
        try? context.save()
    }

    /// Save multiple cars
    func saveCars(_ cars: [CarItem]) {
        for car in cars {
            CachedCarEntity.upsert(from: car, context: context)
        }
        try? context.save()
    }

    /// Get a cached car by ID
    func getCar(id: String) -> CarItem? {
        do {
            if let entity = try CachedCarEntity.fetchByCarId(id, context: context) {
                return toItem(entity)
            }
        } catch {
            #if DEBUG
            print("⚠️ OfflineStore getCar failed: \(error.localizedDescription)")
            #endif
        }
        return nil
    }

    /// Get all cached cars
    func getAllCars() -> [CarItem] {
        do {
            let entities = try CachedCarEntity.fetchAll(context: context)
            return entities.compactMap { toItem($0) }
        } catch {
            return []
        }
    }

    /// Delete a cached car
    func deleteCar(id: String) {
        try? CachedCarEntity.deleteById(id, context: context)
        try? context.save()
    }

    // MARK: - Diagnoses (24h TTL)

    /// Save a diagnosis to offline store
    func saveDiagnosis(id: String, query: String, status: String,
                       confidenceLevel: String?, needsSTC: Bool,
                       summary: String?, causes: String?, carId: String) {
        CachedDiagnosisEntity.upsert(from: id, query: query, status: status,
                                     confidenceLevel: confidenceLevel, needsSTC: needsSTC,
                                     summary: summary, causes: causes, carId: carId,
                                     context: context)
        try? context.save()
    }

    /// Get valid (non-expired) diagnoses for a car
    func getDiagnoses(forCar carId: String? = nil) -> [(id: String, query: String, status: String, confidenceLevel: String?, needsSTC: Bool)] {
        do {
            let entities = try CachedDiagnosisEntity.fetchValid(forCar: carId, context: context)
            return entities.map { entity in
                (entity.diagnosisId, entity.queryText, entity.status,
                 entity.confidenceLevel, entity.needsSTC)
            }
        } catch {
            return []
        }
    }

    /// Purge expired diagnoses
    func purgeExpiredDiagnoses() -> Int {
        do {
            return try CachedDiagnosisEntity.purgeExpired(context: context)
        } catch {
            return 0
        }
    }

    // MARK: - Parts (30min TTL)

    /// Save a part to offline store
    func savePart(_ part: PartItem) {
        CachedPartEntity.upsert(from: part, context: context)
        try? context.save()
    }

    /// Save multiple parts
    func saveParts(_ parts: [PartItem]) {
        for part in parts {
            CachedPartEntity.upsert(from: part, context: context)
        }
        try? context.save()
    }

    /// Get valid (non-expired) parts
    func getValidParts() -> [PartItem] {
        do {
            let entities = try CachedPartEntity.fetchValid(context: context)
            return entities.compactMap { entity -> PartItem? in
                guard let id = UUID(uuidString: entity.partId) else { return nil }
                return PartItem(
                    id: entity.partId,
                    name: entity.name,
                    article: entity.article,
                    isOriginal: false,
                    manufacturer: entity.brand.isEmpty ? nil : entity.brand,
                    priceMin: entity.price,
                    priceMax: entity.originalPrice ?? entity.price,
                    priceRange: nil,
                    compatibility: 1.0,
                    onlineStores: []
                )
            }
        } catch {
            return []
        }
    }

    /// Purge expired parts
    func purgeExpiredParts() -> Int {
        do {
            return try CachedPartEntity.purgeExpired(context: context)
        } catch {
            return 0
        }
    }

    // MARK: - TechCards (24h TTL)

    /// Save a techcard to offline store
    func saveTechcard(id: String, carId: String, diagnosisId: String?,
                      status: String, partsJson: String?, generatedAt: String?) {
        CachedTechCardEntity.upsert(from: id, carId: carId, diagnosisId: diagnosisId,
                                    status: status, partsJson: partsJson,
                                    generatedAt: generatedAt, context: context)
        try? context.save()
    }

    /// Get valid techcards for a car
    func getTechcards(forCar carId: String) -> [(id: String, status: String, partsJson: String?, generatedAt: String?)] {
        do {
            let entities = try CachedTechCardEntity.fetchValid(forCar: carId, context: context)
            return entities.map { entity in
                (entity.techcardId, entity.status, entity.partsListJson, entity.generatedAt)
            }
        } catch {
            return []
        }
    }

    /// Purge expired techcards
    func purgeExpiredTechcards() -> Int {
        do {
            return try CachedTechCardEntity.purgeExpired(context: context)
        } catch {
            return 0
        }
    }

    // MARK: - Collections (1h TTL)

    /// Save a collection to offline store
    func saveCollection(id: String, name: String, description: String?,
                        itemsJson: String, createdAt: String) {
        CachedCollectionEntity.upsert(from: id, name: name, description: description,
                                      itemsJson: itemsJson, createdAt: createdAt,
                                      context: context)
        try? context.save()
    }

    /// Get valid collections
    func getValidCollections() -> [(id: String, name: String, description: String?, itemsJson: String, createdAt: String)] {
        do {
            let entities = try CachedCollectionEntity.fetchValid(context: context)
            return entities.map { entity in
                (entity.collectionId, entity.name, entity.description,
                 entity.itemsJson, entity.createdAt)
            }
        } catch {
            return []
        }
    }

    /// Purge expired collections
    func purgeExpiredCollections() -> Int {
        do {
            return try CachedCollectionEntity.purgeExpired(context: context)
        } catch {
            return 0
        }
    }

    /// Delete a cached collection
    func deleteCollection(id: String) {
        try? CachedCollectionEntity.deleteById(id, context: context)
        try? context.save()
    }

    // MARK: - Bulk purge

    /// Purge all expired entries across all entity types
    func purgeExpired() -> (diagnoses: Int, parts: Int, techcards: Int, collections: Int) {
        (
            purgeExpiredDiagnoses(),
            purgeExpiredParts(),
            purgeExpiredTechcards(),
            purgeExpiredCollections()
        )
    }

    // MARK: - Private helpers

    private func toItem(_ entity: CachedCarEntity) -> CarItem {
        CarItem(
            id: entity.carId,
            make: entity.make,
            model: entity.model,
            year: Int(entity.year),
            vin: entity.vin,
            bodyType: entity.bodyType,
            engine: entity.engine,
            createdAt: entity.createdAt
        )
    }
}
