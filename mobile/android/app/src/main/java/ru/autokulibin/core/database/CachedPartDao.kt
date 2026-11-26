//
//  CachedPartDao.kt
//  AutoKulibin
//
//  Room DAO for CachedPartEntity.
//  TTL: 30 minutes (short — parts catalog changes frequently)
//  Operations: insert, get, getValid, deleteById, purgeExpired
//

package ru.autokulibin.core.database

import androidx.room.*
import kotlinx.coroutines.flow.Flow

// MARK: - CachedPartDao

@Dao
interface CachedPartDao {

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(part: CachedPartEntity)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(parts: List<CachedPartEntity>)

    @Query("SELECT * FROM cached_part WHERE part_id = :partId LIMIT 1")
    suspend fun getByPartId(partId: String): CachedPartEntity?

    @Query("""
        SELECT * FROM cached_part 
        WHERE cached_at >= :threshold
        ORDER BY brand ASC
    """)
    fun getValid(threshold: String): Flow<List<CachedPartEntity>>

    @Query("""
        SELECT * FROM cached_part 
        WHERE cached_at >= :threshold
        ORDER BY brand ASC
    """)
    suspend fun getValidBlocking(threshold: String): List<CachedPartEntity>

    @Query("DELETE FROM cached_part WHERE cached_at < :threshold")
    suspend fun purgeExpired(threshold: String): Int

    @Query("DELETE FROM cached_part WHERE part_id = :partId")
    suspend fun deleteById(partId: String)
}
