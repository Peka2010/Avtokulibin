//
//  CachedDiagnosisDao.kt
//  AutoKulibin
//
//  Room DAO for CachedDiagnosisEntity.
//  TTL: 24 hours (stale indicator after expiry)
//  Operations: insert, get, getValid, deleteById, purgeExpired
//

package ru.autokulibin.core.database

import androidx.room.*
import kotlinx.coroutines.flow.Flow
import java.time.Instant

// MARK: - CachedDiagnosisDao

@Dao
interface CachedDiagnosisDao {

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(diagnosis: CachedDiagnosisEntity)

    @Query("SELECT * FROM cached_diagnosis WHERE diagnosis_id = :diagnosisId LIMIT 1")
    suspend fun getByDiagnosisId(diagnosisId: String): CachedDiagnosisEntity?

    @Query("""
        SELECT * FROM cached_diagnosis 
        WHERE cached_at >= :threshold
        AND (:carId IS NULL OR car_id = :carId)
        ORDER BY created_at DESC
    """)
    fun getValid(forCar carId: String?, threshold: String): Flow<List<CachedDiagnosisEntity>>

    @Query("""
        SELECT * FROM cached_diagnosis 
        WHERE cached_at >= :threshold
        AND (:carId IS NULL OR car_id = :carId)
        ORDER BY created_at DESC
    """)
    suspend fun getValidBlocking(carId: String?, threshold: String): List<CachedDiagnosisEntity>

    @Query("DELETE FROM cached_diagnosis WHERE cached_at < :threshold")
    suspend fun purgeExpired(threshold: String): Int

    @Query("DELETE FROM cached_diagnosis WHERE diagnosis_id = :diagnosisId")
    suspend fun deleteById(diagnosisId: String)
}
