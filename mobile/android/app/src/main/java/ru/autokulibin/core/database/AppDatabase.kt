//
//  AppDatabase.kt
//  AutoKulibin
//
//  Room database with all cached entity tables.
//  Singleton pattern via Room.databaseBuilder().
//  Provides DAOs for offline cache access.
//

package ru.autokulibin.core.database

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

// MARK: - AppDatabase

@Database(
    entities = [
        CachedCarEntity::class,
        CachedDiagnosisEntity::class,
        CachedPartEntity::class,
        CachedTechCardEntity::class,
        CachedCollectionEntity::class
    ],
    version = 1,
    exportSchema = false
)
abstract class AppDatabase : RoomDatabase() {

    abstract fun cachedCarDao(): CachedCarDao
    abstract fun cachedDiagnosisDao(): CachedDiagnosisDao
    abstract fun cachedPartDao(): CachedPartDao
    abstract fun cachedTechCardDao(): CachedTechCardDao
    abstract fun cachedCollectionDao(): CachedCollectionDao

    companion object {
        private const val DATABASE_NAME = "autokulibin_offline.db"

        @Volatile
        private var INSTANCE: AppDatabase? = null

        /**
         * Get the singleton database instance.
         * Thread-safe lazy initialization.
         */
        fun getInstance(context: Context): AppDatabase {
            return INSTANCE ?: synchronized(this) {
                INSTANCE ?: buildDatabase(context).also { INSTANCE = it }
            }
        }

        private fun buildDatabase(context: Context): AppDatabase {
            return Room.databaseBuilder(
                context.applicationContext,
                AppDatabase::class.java,
                DATABASE_NAME
            )
                .fallbackToDestructiveMigration() // For MVP — no schema migration yet
                .build()
        }
    }
}
