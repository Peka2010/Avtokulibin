//
//  CachedPartEntity.kt
//  AutoKulibin
//
//  Room entity for cached Parts data (offline access).
//  TTL: 30 minutes (short — parts catalog changes frequently)
//  Storage: Room DB (SQLite)
//  Client cache: name, article, brand, price, availability
//

package ru.autokulibin.core.database

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.PrimaryKey
import java.time.Instant
import java.time.Duration

// MARK: - CachedPartEntity

@Entity(tableName = "cached_part")
data class CachedPartEntity(
    @PrimaryKey val partId: String,
    val name: String,
    val article: String,
    val brand: String,
    val price: Double,
    @ColumnInfo(name = "original_price") val originalPrice: Double? = null,
    @ColumnInfo(name = "availability") val availability: String? = null,
    @ColumnInfo(name = "compatibility_json") val compatibilityJson: String? = null,
    @ColumnInfo(name = "cached_at") val cachedAt: String = Instant.now().toString(),

    companion object {
        /**
         * TTL threshold: 30 minutes ago
         */
        val ttlThreshold: String
            get() = Instant.now().minus(Duration.ofMinutes(30)).toString()
    }
)
