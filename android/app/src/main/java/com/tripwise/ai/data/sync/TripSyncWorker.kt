package com.tripwise.ai.data.sync

import android.content.Context
import androidx.work.*
import com.tripwise.ai.data.local.AppDatabase
import androidx.room.withTransaction
import com.tripwise.ai.TripWiseApplication
import com.tripwise.ai.data.local.PendingSyncEntity
import com.tripwise.ai.data.model.TripSavePayload
import com.tripwise.ai.data.model.TripSyncBatchRequest
import com.tripwise.ai.data.model.TripSyncOperationDto
import com.tripwise.ai.data.remote.NetworkClient
import kotlinx.serialization.json.Json
import java.util.concurrent.TimeUnit

/**
 * WorkManager worker that drains queued offline trip changes to POST /v1/trips/sync
 * whenever network connectivity is available.
 */
class TripSyncWorker(
    appContext: Context,
    workerParams: WorkerParameters
) : CoroutineWorker(appContext, workerParams) {

    private val json = Json { ignoreUnknownKeys = true }

    override suspend fun doWork(): Result {
        val owner = inputData.getString("owner") ?: return Result.success()
        val session = (applicationContext as TripWiseApplication).tokenManager
        if (owner != session.owner) return Result.success()
        val db = AppDatabase.getDatabase(applicationContext, owner)
        val dao = db.tripDao()
        val api = NetworkClient(session, owner).apiService
        var retry = false
        for (op in dao.getPendingSyncOps()) {
            if (owner != session.owner) return Result.success()
            val local = dao.findByClientId(op.clientTripId)
            if (op.operation == "upsert" && (local == null || local.syncStatus == "conflict")) continue
            try {
                val request = TripSyncOperationDto(
                    clientTripId = op.clientTripId,
                    operation = op.operation,
                    tripId = local?.serverTripId ?: op.serverTripId,
                    expectedSyncVersion = local?.syncVersion?.takeIf { local.serverTripId != null },
                    payload = if (op.operation == "upsert")
                        json.decodeFromString(TripSavePayload.serializer(), op.payloadJson) else null
                )
                val res = api.syncTripsBatch(TripSyncBatchRequest(listOf(request)))
                    .results.single { it.clientTripId == op.clientTripId }
                db.withTransaction {
                    when (res.status) {
                        "synced", "updated" -> {
                            val remote = checkNotNull(res.trip)
                            val current = dao.findByClientId(op.clientTripId)
                            val active = dao.acknowledge(op.id) == 1
                            if (current == null) {
                                // Deleted while the create request was in flight.
                                dao.enqueueSyncOp(PendingSyncEntity(clientTripId = op.clientTripId,
                                    operation = "delete", serverTripId = remote.id, payloadJson = "{}"))
                                retry = true
                            } else {
                                dao.updateTrip(current.copy(serverTripId = remote.id,
                                    syncVersion = remote.syncVersion,
                                    syncStatus = if (active) "synced" else "pending"))
                            }
                        }
                        "deleted", "skipped" -> if (op.operation == "delete") dao.acknowledge(op.id)
                        "conflict" -> dao.updateSyncStatus(op.clientTripId, "conflict")
                        else -> retry = true
                    }
                    Unit
                }
            } catch (cancel: kotlinx.coroutines.CancellationException) {
                throw cancel
            } catch (_: Exception) {
                dao.incrementRetry(op.id)
                retry = true
            }
        }
        return when {
            !retry -> Result.success()
            runAttemptCount < 3 -> Result.retry()
            else -> Result.failure()
        }
    }

    companion object {
        private const val UNIQUE_WORK_NAME = "tripwise_offline_sync"

        fun enqueue(context: Context, owner: String) {
            val constraints = Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build()
            val request = OneTimeWorkRequestBuilder<TripSyncWorker>()
                .setInputData(workDataOf("owner" to owner))
                .setConstraints(constraints)
                .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS)
                .build()
            WorkManager.getInstance(context.applicationContext)
                .enqueueUniqueWork("${UNIQUE_WORK_NAME}_$owner", ExistingWorkPolicy.APPEND_OR_REPLACE, request)
        }
    }
}
