package com.tripwise.ai.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey
import java.util.UUID

@Entity(tableName = "saved_trips")
data class SavedTripEntity(
    @PrimaryKey(autoGenerate = true)
    val id: Long = 0,
    val title: String,
    val originName: String,
    val destinationId: Int,
    val destinationName: String,
    val durationDays: Int,
    val travelerCount: Int,
    val budgetAmountPaise: Long,
    val budgetBasis: String,
    val pace: String,
    val status: String,
    val itineraryJson: String,
    val createdAt: Long = System.currentTimeMillis(),
    val clientTripId: String = UUID.randomUUID().toString(),
    val serverTripId: Int? = null,
    val syncStatus: String = "pending", // pending | synced | conflict
    val syncVersion: Int = 1
)

@Entity(tableName = "cached_destinations")
data class CachedDestinationEntity(
    @PrimaryKey
    val id: Int,
    val name: String,
    val state: String,
    val region: String?,
    val destinationType: String,
    val description: String,
    val averageDays: Int,
    val isHiddenGem: Boolean,
    val tagsJson: String,
    val cachedAt: Long = System.currentTimeMillis(),
    val latitude: Double = 0.0,
    val longitude: Double = 0.0,
    val dailyBudgetPaise: Long = 200000L,
    val difficultyLevel: String = "easy"
)

@Entity(tableName = "cached_attractions")
data class CachedAttractionEntity(
    @PrimaryKey
    val id: Int,
    val destinationId: Int,
    val name: String,
    val category: String,
    val description: String,
    val latitude: Double,
    val longitude: Double,
    val durationMinutes: Int,
    val cachedAt: Long = System.currentTimeMillis()
)

@Entity(tableName = "pending_sync_ops")
data class PendingSyncEntity(
    @PrimaryKey(autoGenerate = true)
    val id: Long = 0,
    val clientTripId: String,
    val operation: String, // upsert | delete
    val serverTripId: Int? = null,
    val payloadJson: String,
    val createdAt: Long = System.currentTimeMillis(),
    val retryCount: Int = 0
)

@Entity(tableName = "local_expenses")
data class LocalExpenseEntity(
    @PrimaryKey(autoGenerate = true)
    val id: Long = 0,
    val tripLocalId: Long,
    val category: String,
    val title: String,
    val amountPaise: Long,
    val paidBy: String = "Self",
    val splitAmongCount: Int = 1,
    val isShared: Boolean = true,
    val incurredAt: Long = System.currentTimeMillis(),
    val serverExpenseId: Int? = null,
    val syncStatus: String = "pending" // pending | synced
)

@Entity(tableName = "local_checklists")
data class LocalChecklistEntity(
    @PrimaryKey(autoGenerate = true)
    val id: Long = 0,
    val tripLocalId: Long,
    val checklistType: String = "packing", // packing | preparation
    val title: String,
    val category: String = "general",
    val isChecked: Boolean = false
)
