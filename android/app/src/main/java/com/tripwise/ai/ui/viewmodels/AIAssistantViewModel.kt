package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.model.AIQuestionRequest
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class ChatMessage(
    val isUser: Boolean,
    val text: String,
    val keyPoints: List<String> = emptyList(),
    val providerUsed: String? = null,
    val isFallback: Boolean = false,
    val disclaimer: String? = null,
    val isError: Boolean = false
)

data class AIAssistantUiState(
    val destinationName: String = "",
    val messages: List<ChatMessage> = emptyList(),
    val isSending: Boolean = false,
    val lastFailedQuestion: String? = null,
    val suggestedQuestions: List<String> = listOf(
        "What should I pack for this trip?",
        "How can I reduce my trip budget?",
        "What is the best time & permit advice?",
        "Suggest morning vs evening sightseeing tips"
    )
)

class AIAssistantViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(AIAssistantUiState())
    val uiState: StateFlow<AIAssistantUiState> = _uiState.asStateFlow()

    private var activeDestinationId: Int = 1

    fun initialize(destinationId: Int) {
        if (activeDestinationId == destinationId && _uiState.value.messages.isNotEmpty()) return
        activeDestinationId = destinationId
        viewModelScope.launch {
            val detail = repository.getDestinationDetail(destinationId).getOrNull()
            val name = detail?.name ?: "your destination"
            _uiState.value = _uiState.value.copy(
                destinationName = name,
                messages = listOf(
                    ChatMessage(
                        isUser = false,
                        text = "Hi! Ask me about packing, budget trade-offs, crowd timing, permits, or itinerary tips for $name.",
                        disclaimer = "AI suggestions are informational. All monetary totals come strictly from the deterministic budget engine."
                    )
                ),
                lastFailedQuestion = null
            )
        }
    }

    fun askQuestion(
        destinationId: Int,
        question: String,
        preferences: TripPreferencesRequest
    ) {
        val trimmed = question.trim()
        if (trimmed.length < 3 || _uiState.value.isSending) return

        val updatedMessages = _uiState.value.messages + ChatMessage(isUser = true, text = trimmed)
        _uiState.value = _uiState.value.copy(
            messages = updatedMessages,
            isSending = true,
            lastFailedQuestion = null
        )

        viewModelScope.launch {
            val result = repository.askAiAssistant(
                destinationId = destinationId,
                request = AIQuestionRequest(
                    question = trimmed,
                    originCity = preferences.originCity,
                    durationDays = preferences.durationDays,
                    budgetAmount = preferences.budgetAmount,
                    budgetBasis = preferences.budgetBasis,
                    travelerCount = preferences.travelerCount
                )
            )
            if (result.isSuccess) {
                val resp = result.getOrThrow()
                _uiState.value = _uiState.value.copy(
                    isSending = false,
                    messages = _uiState.value.messages + ChatMessage(
                        isUser = false,
                        text = resp.answer,
                        keyPoints = resp.keyPoints,
                        providerUsed = resp.providerUsed,
                        isFallback = resp.fallbackUsed,
                        disclaimer = resp.budgetDisclaimer
                    )
                )
            } else {
                _uiState.value = _uiState.value.copy(
                    isSending = false,
                    lastFailedQuestion = trimmed,
                    messages = _uiState.value.messages + ChatMessage(
                        isUser = false,
                        text = result.exceptionOrNull()?.localizedMessage
                            ?: "AI assistant is temporarily unavailable. Check your connection and retry.",
                        isError = true
                    )
                )
            }
        }
    }
}
