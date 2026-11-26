# AutoKulibin ProGuard / R8 rules
# Generated for Sprint 8 project scaffolding.

# ---- Coroutines ----
-keepclassmembers class coroutines.* { *; }
-keepclassmembers class * implements kotlin.coroutines.intrinsics.IntrinsicsKt IntrinsicsImpl { *; }

# ---- Kotlin stdlib ----
-keep class kotlin.** { *; }
-keep class kotlin.Metadata { *; }

# ---- Room ----
-keep class * extends androidx.room.RoomDatabase
-keep class * implements androidx.room.RoomDatabase
-keep class * extends androidx.room.Entity
-keep class * implements androidx.room.Dao
-dontwarn androidx.room.RoomDatabase
-keep class **/databases/*
-keep class **/daos/*

# ---- Hilt / Dagger ----
-keepclassmembers,allowobfuscation class * {
    @dagger.hilt.* <members>;
}
-dontwarn dagger.hilt.**
-keep class dagger.hilt.** { *; }
-keep class javax.inject.** { *; }

# ---- OkHttp / Retrofit (SSE streaming) ----
-keep class okhttp3.** { *; }
-keep class okio.** { *; }
-dontwarn okhttp3.**
-dontwarn okio.**
-keepattributes SourceFile,LineNumberTable

# ---- Kotlinx Serialization ----
-keep class kotlinx.serialization.** { *; }
-keep class * @kotlinx.serialization.Serializable *
-keepclassmembers class ** {
    @kotlinx.serialization.* <fields>;
}

# ---- Coil (Image loading) ----
-keep class coil.** { *; }
-dontwarn coil.**

# ---- AndroidX Security (Keystore) ----
-keep class androidx.security.crypto.** { *; }
-dontwarn androidx.security.crypto.**

# ---- Keep data classes used in serialization ----
-keep class ru.autokulibin.core.models.** { *; }
-keep class ru.autokulibin.core.database.** { *; }
-keep class ru.autokulibin.core.network.** { *; }
-keep class ru.autokulibin.core.sync.** { *; }
-keep class ru.autokulibin.screens.** { *; }

# ---- ProGuard warning suppressions ----
# Suppress harmless warnings
-dontwarn kotlin.Unit
-dontwarn javax.annotation.**
-dontwarn java.lang.invoke.*
