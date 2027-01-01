package com.tripwise.ai.data.local

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase

@Database(
    entities = [
        SavedTripEntity::class,
        CachedDestinationEntity::class,
        CachedAttractionEntity::class,
        PendingSyncEntity::class,
        LocalExpenseEntity::class,
        LocalChecklistEntity::class
    ],
    version = 3,
    exportSchema = false
)
abstract class AppDatabase : RoomDatabase() {

    abstract fun tripDao(): TripDao

    companion object {
        private val databases = mutableMapOf<String, AppDatabase>()

        val MIGRATION_1_2 = object : Migration(1, 2) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE saved_trips ADD COLUMN clientTripId TEXT NOT NULL DEFAULT ''")
                db.execSQL("ALTER TABLE saved_trips ADD COLUMN serverTripId INTEGER")
                db.execSQL("ALTER TABLE saved_trips ADD COLUMN syncStatus TEXT NOT NULL DEFAULT 'pending'")
                db.execSQL("ALTER TABLE saved_trips ADD COLUMN syncVersion INTEGER NOT NULL DEFAULT 1")
                db.execSQL(
                    """CREATE TABLE IF NOT EXISTS cached_attractions (
                        id INTEGER PRIMARY KEY NOT NULL,
                        destinationId INTEGER NOT NULL,
                        name TEXT NOT NULL,
                        category TEXT NOT NULL,
                        description TEXT NOT NULL,
                        latitude REAL NOT NULL,
                        longitude REAL NOT NULL,
                        durationMinutes INTEGER NOT NULL,
                        cachedAt INTEGER NOT NULL
                    )"""
                )
                db.execSQL(
                    """CREATE TABLE IF NOT EXISTS pending_sync_ops (
                        id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                        clientTripId TEXT NOT NULL,
                        operation TEXT NOT NULL,
                        serverTripId INTEGER,
                        payloadJson TEXT NOT NULL,
                        createdAt INTEGER NOT NULL,
                        retryCount INTEGER NOT NULL
                    )"""
                )
                db.execSQL(
                    """CREATE TABLE IF NOT EXISTS local_expenses (
                        id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                        tripLocalId INTEGER NOT NULL,
                        category TEXT NOT NULL,
                        title TEXT NOT NULL,
                        amountPaise INTEGER NOT NULL,
                        paidBy TEXT NOT NULL,
                        splitAmongCount INTEGER NOT NULL,
                        isShared INTEGER NOT NULL,
                        incurredAt INTEGER NOT NULL
                    )"""
                )
                db.execSQL(
                    """CREATE TABLE IF NOT EXISTS local_checklists (
                        id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                        tripLocalId INTEGER NOT NULL,
                        checklistType TEXT NOT NULL,
                        title TEXT NOT NULL,
                        category TEXT NOT NULL,
                        isChecked INTEGER NOT NULL
                    )"""
                )
            }
        }

        val MIGRATION_2_3 = object : Migration(2, 3) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE cached_destinations ADD COLUMN latitude REAL NOT NULL DEFAULT 0.0")
                db.execSQL("ALTER TABLE cached_destinations ADD COLUMN longitude REAL NOT NULL DEFAULT 0.0")
                db.execSQL("ALTER TABLE cached_destinations ADD COLUMN dailyBudgetPaise INTEGER NOT NULL DEFAULT 200000")
                db.execSQL("ALTER TABLE cached_destinations ADD COLUMN difficultyLevel TEXT NOT NULL DEFAULT 'easy'")
                db.execSQL("ALTER TABLE local_expenses ADD COLUMN serverExpenseId INTEGER")
                db.execSQL("ALTER TABLE local_expenses ADD COLUMN syncStatus TEXT NOT NULL DEFAULT 'pending'")
            }
        }

        @Synchronized fun getDatabase(context: Context, owner: String): AppDatabase =
            databases.getOrPut(owner) {
                Room.databaseBuilder(context.applicationContext, AppDatabase::class.java,
                    "tripwise_local_db_$owner")
                    .addMigrations(MIGRATION_1_2, MIGRATION_2_3)
                    .build()
            }
    }
}
