//
//  OfflineRepository.kt
//  AutoKulibin
//
//  Unified offline repository over Room DB.
//  Provides save/cache/get/purge operations for all cached entities:
//  - CachedCarEntity (persistent, no TTL)
//  - CachedDiagnosisEntity (24h TTL)
//  - CachedPartEntity (30min TTL)
//  - CachedTechCardEntity (24h TTL)
//  - CachedCollectionEntity (1h TTL)
//
//  Strategy: last-write-wins. Stale entries are purged on access.
//  Background sync is handled by OfflineSyncWorker.
//

package ru.autokulibin.core.repository

import ru.autokulibin.core.database.*
import kotlinx.coroutines.flow.Flow
import java.time.Instant

// MARK: - OfflineRepository

/**
 * Repository for offline cache operations.
 * Wraps all Room DAOs with TTL-aware queries.
 */
class OfflineRepository(
    private val carDao: CachedCarDao,
    private val diagnosisDao: CachedDiagnosisDao,
    private val partDao: CachedPartDao,
    private val techcardDao: CachedTechCardDao,
    private val collectionDao: CachedCollectionDao
) {

    // =====================================================================
    // Cars (persistent, no TTL)
    // =====================================================================

    suspend fun saveCar(car: CachedCarEntity) {
        carDao.upsert(car)
    }

    suspend fun saveCars(cars: List<CachedCarEntity>) {
        carDao.upsertAll(cars)
    }

    suspend fun getCar(id: String): CachedCarEntity? {
        return carDao.getByCarId(id)
    }

    fun getAllCars(): Flow<List<CachedCarEntity>> {
        return carDao.getAll()
    }

    suspend fun getAllCarsBlocking(): List<CachedCarEntity> {
        return carDao.getAllBlocking()
    }

    suspend fun deleteCar(id: String) {
        carDao.deleteById(id)
    }

    // =====================================================================
    // Diagnoses (24h TTL)
    // =====================================================================

    suspend fun saveDiagnosis(diagnosis: CachedDiagnosisEntity) {
        diagnosisDao.upsert(diagnosis)
    }

    fun getValidDiagnoses(forCar carId: String?): Flow<List<CachedDiagnosisEntity>> {
        return diagnosisDao.getValid(carId, CachedDiagnosisEntity.ttlThreshold)
    }

    suspend fun getValidDiagnosesBlocking(forCar carId: String?): List<CachedDiagnosisEntity> {
        return diagnosisDao.getValidBlocking(carId, CachedDiagnosisEntity.ttlThreshold)
    }

    suspend fun purgeExpiredDiagnoses(): Int {
        return diagnosisDao.purgeExpired(CachedDiagnosisEntity.ttlThreshold)
    }

    suspend fun deleteDiagnosis(id: String) {
        diagnosisDao.deleteById(id)
    }

    // =====================================================================
    // Parts (30min TTL)
    // =====================================================================

    suspend fun savePart(part: CachedPartEntity) {
        partDao.upsert(part)
    }

    suspend fun saveParts(parts: List<CachedPartEntity>) {
        partDao.upsertAll(parts)
    }

    fun getValidParts(): Flow<List<CachedPartEntity>> {
        return partDao.getValid(CachedPartEntity.ttlThreshold)
    }

    suspend fun getValidPartsBlocking(): List<CachedPartEntity> {
        return partDao.getValidBlocking(CachedPartEntity.ttlThreshold)
    }

    suspend fun purgeExpiredParts(): Int {
        return partDao.purgeExpired(CachedPartEntity.ttlThreshold)
    }

    suspend fun deletePart(id: String) {
        partDao.deleteById(id)
    }

    // =====================================================================
    // TechCards (24h TTL)
    // =====================================================================

    suspend fun saveTechcard(techcard: CachedTechCardEntity) {
        techcardDao.upsert(techcard)
    }

    fun getValidTechcards(forCar carId: String): Flow<List<CachedTechCardEntity>> {
        return techcardDao.getValid(carId, CachedTechCardEntity.ttlThreshold)
    }

    suspend fun getValidTechcardsBlocking(forCar carId: String): List<CachedTechCardEntity> {
        return techcardDao.getValidBlocking(carId, CachedTechCardEntity.ttlThreshold)
    }

    suspend fun purgeExpiredTechcards(): Int {
        return techcardDao.purgeExpired(CachedTechCardEntity.ttlThreshold)
    }

    suspend fun deleteTechcard(id: String) {
        techcardDao.deleteById(id)
    }

    // =====================================================================
    // Collections (1h TTL)
    // =====================================================================

    suspend fun saveCollection(collection: CachedCollectionEntity) {
        collectionDao.upsert(collection)
    }

    fun getValidCollections(): Flow<List<CachedCollectionEntity>> {
        return collectionDao.getValid(CachedCollectionEntity.ttlThreshold)
    }

    suspend fun getValidCollectionsBlocking(): List<CachedCollectionEntity> {
        return collectionDao.getValidBlocking(CachedCollectionEntity.ttlThreshold)
    }

    suspend fun purgeExpiredCollections(): Int {
        return collectionDao.purgeExpired(CachedCollectionEntity.ttlThreshold)
    }

    suspend fun deleteCollection(id: String) {
        collectionDao.deleteById(id)
    }

    // =====================================================================
    // Bulk purge
    // =====================================================================

    suspend fun purgeAllExpired(): PurgeResult {
        return PurgeResult(
            diagnoses = purgeExpiredDiagnoses(),
            parts = purgeExpiredParts(),
            techcards = purgeExpiredTechcards(),
            collections = purgeExpiredCollections()
        )
    }

    /**
     * Result of a bulk purge operation.
     */
    data class PurgeResult(
        val diagnoses: Int,
        val parts: Int,
        val techcards: Int,
        val collections: Int
    ) {
        val total: Int
            get() = diagnoses + parts + techcards + collections
    }

    // =====================================================================
    // Stale checks
    // =====================================================================

    fun isDiagnosisStale(cachedAt: String): Boolean {
        return isStale(cachedAt, CachedDiagnosisEntity.ttlThreshold)
    }

    fun isPartStale(cachedAt: String): Boolean {
        return isStale(cachedAt, CachedPartEntity.ttlThreshold)
    }

    fun isCollectionStale(cachedAt: String): Boolean {
        return isStale(cachedAt, CachedCollectionEntity.ttlThreshold)
    }

    private fun isStale(cachedAt: String, threshold: String): Boolean {
        return try {
            Instant.parse(cachedAt) < Instant.parse(threshold)
        } catch (e: Exception) {
            true
        }
    }
}
