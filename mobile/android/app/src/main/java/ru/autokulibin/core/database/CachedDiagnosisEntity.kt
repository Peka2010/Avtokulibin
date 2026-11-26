//
//  CachedDiagnosisEntity.kt
//  AutoKulibin
//
//  Room entity for cached Diagnosis data (offline access).
//  TTL: 24 hours (stale indicator after expiry)
//  Storage: Room DB (SQLite)
//  Client cache: query_text, status, confidence_level, result_summary, causes
//

package ru.autokulibin.core.database

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.PrimaryKey
import java.time.Instant
import java.time.Duration

// MARK: - CachedDiagnosisEntity

@Entity(tableName = "cached_diagnosis")
data class CachedDiagnosisEntity(
    @PrimaryKey val diagnosisId: String,
    @ColumnInfo(name = "query_text") val queryText: String,
    val status: String,
    @ColumnInfo(name = "confidence_level") val confidenceLevel: String? = null,
    @ColumnInfo(name = "needs_stc") val needsSTC: Boolean = false,
    @ColumnInfo(name = "result_summary") val resultSummary: String? = null,
    @ColumnInfo(name = "causes_json") val causesJson: String? = null,
    @ColumnInfo(name = "car_id") val carId: String,
    @ColumnInfo(name = "created_at") val createdAt: String = Instant.now().toString(),
    @ColumnInfo(name = "cached_at") val cachedAt: String = Instant.now().toString(),

    companion object {
        /**
         * TTL threshold: 24 hours ago
         */
        val ttlThreshold: String
            get() = Instant.now().minus(Duration.ofHours(24)).toString()
    }
)
