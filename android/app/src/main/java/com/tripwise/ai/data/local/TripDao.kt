package com.tripwise.ai.data.local

import androidx.room.*
import kotlinx.coroutines.flow.Flow

@Dao
interface TripDao {

    // Saved Trips
    @Query("SELECT * FROM saved_trips ORDER BY createdAt DESC")
    fun getAllSavedTrips(): Flow<List<SavedTripEntity>>

    @Query("SELECT * FROM saved_trips WHERE id = :tripId")
    suspend fun getTripById(tripId: Long): SavedTripEntity?

    @Query("SELECT * FROM saved_trips WHERE destinationId = :destinationId ORDER BY createdAt DESC LIMIT 1")
    suspend fun getLatestTripForDestination(destinationId: Int): SavedTripEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertTrip(trip: SavedTripEntity): Long

    @Update
    suspend fun updateTrip(trip: SavedTripEntity)

    @Delete
    suspend fun deleteTrip(trip: SavedTripEntity)

    @Query("DELETE FROM saved_trips WHERE id = :tripId")
    suspend fun deleteTripById(tripId: Long)

    @Query("UPDATE saved_trips SET syncStatus = :status WHERE clientTripId = :clientTripId")
    suspend fun updateSyncStatus(clientTripId: String, status: String)

    // Cached Destinations & Attractions (Offline browsing)
    @Query("SELECT * FROM cached_destinations ORDER BY name ASC")
    suspend fun getAllCachedDestinations(): List<CachedDestinationEntity>

    @Query("SELECT COUNT(*) FROM cached_destinations")
    suspend fun getCachedDestinationCount(): Int

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertDestinations(destinations: List<CachedDestinationEntity>)

    @Query("DELETE FROM cached_destinations")
    suspend fun clearCachedDestinations()

    @Query("SELECT * FROM cached_attractions WHERE destinationId = :destinationId")
    suspend fun getCachedAttractions(destinationId: Int): List<CachedAttractionEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertAttractions(attractions: List<CachedAttractionEntity>)

    @Query("DELETE FROM cached_attractions")
    suspend fun clearCachedAttractions()

    @Query("SELECT * FROM saved_trips WHERE clientTripId = :key LIMIT 1")
    suspend fun findByClientId(key: String): SavedTripEntity?

    @Query("DELETE FROM pending_sync_ops WHERE id = :id")
    suspend fun acknowledge(id: Long): Int

    // Pending Offline Sync Queue
    @Query("SELECT * FROM pending_sync_ops ORDER BY createdAt ASC")
    suspend fun getPendingSyncOps(): List<PendingSyncEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun enqueueSyncOp(op: PendingSyncEntity): Long

    @Query("DELETE FROM pending_sync_ops WHERE clientTripId = :clientTripId")
    suspend fun clearSyncOp(clientTripId: String)

    @Query("UPDATE pending_sync_ops SET retryCount = retryCount + 1 WHERE id = :opId")
    suspend fun incrementRetry(opId: Long)

    // Local Expense Tracker
    @Query("SELECT * FROM local_expenses WHERE tripLocalId = :tripLocalId ORDER BY incurredAt DESC")
    fun getExpensesForTrip(tripLocalId: Long): Flow<List<LocalExpenseEntity>>

    @Query("SELECT * FROM local_expenses WHERE syncStatus = 'pending'")
    suspend fun getPendingExpenses(): List<LocalExpenseEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertExpense(expense: LocalExpenseEntity): Long

    @Update
    suspend fun updateExpense(expense: LocalExpenseEntity)

    @Query("DELETE FROM local_expenses WHERE id = :expenseId")
    suspend fun deleteExpense(expenseId: Long)

    // Local Packing & Travel Preparation Checklists
    @Query("SELECT * FROM local_checklists WHERE tripLocalId = :tripLocalId ORDER BY id ASC")
    fun getChecklistForTrip(tripLocalId: Long): Flow<List<LocalChecklistEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertChecklistItem(item: LocalChecklistEntity): Long

    @Query("UPDATE local_checklists SET isChecked = :isChecked WHERE id = :itemId")
    suspend fun toggleChecklistItem(itemId: Long, isChecked: Boolean)

    @Query("DELETE FROM local_checklists WHERE id = :itemId")
    suspend fun deleteChecklistItem(itemId: Long)
}
