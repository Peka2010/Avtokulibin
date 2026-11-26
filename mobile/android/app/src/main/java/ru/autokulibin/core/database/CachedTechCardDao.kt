//
//  CachedTechCardDao.kt
//  AutoKulibin
//
//  Room DAO for CachedTechCardEntity.
//  TTL: 24 hours
//  Operations: insert, get, getValidByCar, deleteById, purgeExpired
//

package ru.autokulibin.core.database

import androidx.room.*
import kotlinx.coroutines.flow.Flow

// MARK: - CachedTechCardDao

@Dao
interface CachedTechCardDao {

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(techcard: CachedTechCardEntity)

    @Query("SELECT * FROM cached_techcard WHERE techcard_id = :techcardId LIMIT 1")
    suspend fun getByTechcardId(techcardId: String): CachedTechCardEntity?

    @Query("""
        SELECT * FROM cached_techcard 
        WHERE cached_at >= :threshold
        AND car_id = :carId
        ORDER BY generated_at DESC
    """)
    fun getValid(forCar carId: String, threshold: String): Flow<List<CachedTechCardEntity>>

    @Query("""
        SELECT * FROM cached_techcard 
        WHERE cached_at >= :threshold
        AND car_id = :carId
        ORDER BY generated_at DESC
    """)
    suspend fun getValidBlocking(forCar carId: String, threshold: String): List<CachedTechCardEntity>

    @Query("DELETE FROM cached_techcard WHERE cached_at < :threshold")
    suspend fun purgeExpired(threshold: String): Int

    @Query("DELETE FROM cached_techcard WHERE techcard_id = :techcardId")
    suspend fun deleteById(techcardId: String)
}
