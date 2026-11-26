//
//  CachedCollectionDao.kt
//  AutoKulibin
//
//  Room DAO for CachedCollectionEntity.
//  TTL: 1 hour
//  Operations: insert, get, getValid, deleteById, purgeExpired
//

package ru.autokulibin.core.database

import androidx.room.*
import kotlinx.coroutines.flow.Flow

// MARK: - CachedCollectionDao

@Dao
interface CachedCollectionDao {

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(collection: CachedCollectionEntity)

    @Query("SELECT * FROM cached_collection WHERE collection_id = :collectionId LIMIT 1")
    suspend fun getByCollectionId(collectionId: String): CachedCollectionEntity?

    @Query("""
        SELECT * FROM cached_collection 
        WHERE cached_at >= :threshold
        ORDER BY created_at DESC
    """)
    fun getValid(threshold: String): Flow<List<CachedCollectionEntity>>

    @Query("""
        SELECT * FROM cached_collection 
        WHERE cached_at >= :threshold
        ORDER BY created_at DESC
    """)
    suspend fun getValidBlocking(threshold: String): List<CachedCollectionEntity>

    @Query("DELETE FROM cached_collection WHERE cached_at < :threshold")
    suspend fun purgeExpired(threshold: String): Int

    @Query("DELETE FROM cached_collection WHERE collection_id = :collectionId")
    suspend fun deleteById(collectionId: String)
}
