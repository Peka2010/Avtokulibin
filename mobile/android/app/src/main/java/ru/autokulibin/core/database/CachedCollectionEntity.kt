//
//  CachedCollectionEntity.kt
//  AutoKulibin
//
//  Room entity for cached Collection data (offline access).
//  TTL: 1 hour
//  Storage: Room DB (SQLite)
//  Client cache: name, description, items, created_at
//

package ru.autokulibin.core.database

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.PrimaryKey
import java.time.Instant
import java.time.Duration

// MARK: - CachedCollectionEntity

@Entity(tableName = "cached_collection")
data class CachedCollectionEntity(
    @PrimaryKey val collectionId: String,
    val name: String,
    @ColumnInfo(name = "description") val description: String? = null,
    @ColumnInfo(name = "items_json") val itemsJson: String,
    @ColumnInfo(name = "created_at") val createdAt: String = Instant.now().toString(),
    @ColumnInfo(name = "cached_at") val cachedAt: String = Instant.now().toString(),

    companion object {
        /**
         * TTL threshold: 1 hour ago
         */
        val ttlThreshold: String
            get() = Instant.now().minus(Duration.ofHours(1)).toString()
    }
)
