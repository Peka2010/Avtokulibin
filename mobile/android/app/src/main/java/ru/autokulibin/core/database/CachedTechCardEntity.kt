//
//  CachedTechCardEntity.kt
//  AutoKulibin
//
//  Room entity for cached TechCard data (offline access).
//  TTL: 24 hours
//  Storage: Room DB (SQLite)
//  Client cache: status, parts_list, generated_at
//

package ru.autokulibin.core.database

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.PrimaryKey
import java.time.Instant
import java.time.Duration

// MARK: - CachedTechCardEntity

@Entity(tableName = "cached_techcard")
data class CachedTechCardEntity(
    @PrimaryKey val techcardId: String,
    @ColumnInfo(name = "car_id") val carId: String,
    @ColumnInfo(name = "diagnosis_id") val diagnosisId: String? = null,
    val status: String,
    @ColumnInfo(name = "parts_list_json") val partsListJson: String? = null,
    @ColumnInfo(name = "generated_at") val generatedAt: String? = null,
    @ColumnInfo(name = "downloaded_at") val downloadedAt: String? = null,
    @ColumnInfo(name = "cached_at") val cachedAt: String = Instant.now().toString(),

    companion object {
        /**
         * TTL threshold: 24 hours ago
         */
        val ttlThreshold: String
            get() = Instant.now().minus(Duration.ofHours(24)).toString()
    }
)
