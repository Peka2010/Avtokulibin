//
//  CachedCarEntity.kt
//  AutoKulibin
//
//  Room entity for cached Car data (offline access).
//  TTL: persistent (no expiry — cars are core user data)
//  Storage: Room DB (SQLite)
//  Client cache: make, model, year, color — no VIN plaintext in UI
//

package ru.autokulibin.core.database

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.PrimaryKey
import java.time.Instant

// MARK: - CachedCarEntity

@Entity(tableName = "cached_car")
data class CachedCarEntity(
    @PrimaryKey val carId: String,
    val make: String,
    val model: String,
    val year: Int,
    @ColumnInfo(name = "vin") val vin: String? = null,
    @ColumnInfo(name = "color") val color: String? = null,
    @ColumnInfo(name = "body_type") val bodyType: String? = null,
    @ColumnInfo(name = "engine") val engine: String? = null,
    @ColumnInfo(name = "is_primary") val isPrimary: Boolean = false,
    @ColumnInfo(name = "created_at") val createdAt: String,
    @ColumnInfo(name = "cached_at") val cachedAt: String = Instant.now().toString(),

    // Companion for factory methods
    companion object {
        /**
         * Calculate TTL threshold (persistent = always valid)
         */
        val ttlThreshold: String
            get() = "1970-01-01T00:00:00Z" // always valid
    }
)
