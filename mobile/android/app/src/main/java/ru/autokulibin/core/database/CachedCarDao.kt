//
//  CachedCarDao.kt
//  AutoKulibin
//
//  Room DAO for CachedCarEntity.
//  Operations: insert, get, getAll, deleteById, purgeAll
//  TTL: persistent (no expiry — cars are core user data)
//

package ru.autokulibin.core.database

import androidx.room.*
import kotlinx.coroutines.flow.Flow

// MARK: - CachedCarDao

@Dao
interface CachedCarDao {

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(car: CachedCarEntity)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(cars: List<CachedCarEntity>)

    @Query("SELECT * FROM cached_car WHERE car_id = :carId LIMIT 1")
    suspend fun getByCarId(carId: String): CachedCarEntity?

    @Query("SELECT * FROM cached_car ORDER BY is_primary DESC")
    fun getAll(): Flow<List<CachedCarEntity>>

    @Query("SELECT * FROM cached_car ORDER BY is_primary DESC")
    suspend fun getAllBlocking(): List<CachedCarEntity>

    @Delete
    suspend fun delete(car: CachedCarEntity)

    @Query("DELETE FROM cached_car WHERE car_id = :carId")
    suspend fun deleteById(carId: String)

    @Query("DELETE FROM cached_car")
    suspend fun purgeAll()
}
