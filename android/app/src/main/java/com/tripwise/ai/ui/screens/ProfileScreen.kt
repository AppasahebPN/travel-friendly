package com.tripwise.ai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import com.tripwise.ai.components.TripWiseTopBar
import com.tripwise.ai.data.repository.TripRepository
import com.tripwise.ai.theme.*
import kotlinx.coroutines.launch

@Composable
fun ProfileScreen(
    repository: TripRepository,
    onNavigateBack: () -> Unit
) {
    val scope = rememberCoroutineScope()
    var cachedCount by remember { mutableIntStateOf(0) }
    var isLoggedIn by remember { mutableStateOf(repository.isLoggedIn) }
    var displayName by remember { mutableStateOf(repository.currentUserDisplayName ?: "Budget Explorer") }
    var emailLabel by remember { mutableStateOf(repository.currentUserEmail ?: "Guest Account • Offline Ready") }
    var statusMessage by remember { mutableStateOf<String?>(null) }
    var showAuthDialog by remember { mutableStateOf(false) }

    LaunchedEffect(Unit) {
        cachedCount = repository.getCachedDestinationCount()
    }

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Profile & Settings",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(Dimens.SpaceMedium),
            verticalArrangement = Arrangement.spacedBy(Dimens.SpaceLarge)
        ) {
            Card(
                shape = RoundedCornerShape(Dimens.CardCornerRadius),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
                modifier = Modifier.fillMaxWidth()
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(Dimens.SpaceLarge),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Box(
                        modifier = Modifier
                            .size(64.dp)
                            .background(MaterialTheme.colorScheme.primary, CircleShape),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(
                            imageVector = Icons.Default.Person,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.onPrimary,
                            modifier = Modifier.size(36.dp)
                        )
                    }
                    Spacer(modifier = Modifier.width(Dimens.SpaceMedium))
                    Column {
                        Text(
                            text = displayName,
                            style = MaterialTheme.typography.titleLarge.copy(
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme.colorScheme.primary
                            )
                        )
                        Text(
                            text = emailLabel,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            if (statusMessage != null) {
                AssistChip(
                    onClick = { statusMessage = null },
                    label = { Text(statusMessage!!) },
                    leadingIcon = { Icon(Icons.Default.CheckCircle, contentDescription = null, modifier = Modifier.size(16.dp)) }
                )
            }

            Card(
                shape = RoundedCornerShape(Dimens.CardCornerRadius),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
                    Text("Account & Offline Cache", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                    Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                    ProfileSettingRow(Icons.Default.CloudOff, "Cached Destinations", "$cachedCount places")
                    HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                    ProfileSettingRow(Icons.Default.LocationOn, "Default Starting City", "New Delhi")
                    HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                    ProfileSettingRow(Icons.Default.Language, "Currency", "INR (₹)")
                }
            }

            if (isLoggedIn) {
                OutlinedButton(
                    onClick = {
                        scope.launch {
                            repository.logout()
                            isLoggedIn = false
                            displayName = "Budget Explorer"
                            emailLabel = "Guest Account • Offline Ready"
                            statusMessage = "Signed out cleanly."
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius)
                ) {
                    Text("Sign Out")
                }
            } else {
                Button(
                    onClick = { showAuthDialog = true },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius),
                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary)
                ) {
                    Text("Sign In / Create Account")
                }
            }

            OutlinedButton(
                onClick = {
                    scope.launch {
                        repository.clearOfflineCache()
                        cachedCount = repository.getCachedDestinationCount()
                        statusMessage = "Offline destination cache cleared."
                    }
                },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(Dimens.ButtonCornerRadius)
            ) {
                Text("Reset Local Offline Cache")
            }

            Card(
                shape = RoundedCornerShape(Dimens.CardCornerRadius),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
                    Text("About TripWise AI", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                    Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                    Text(
                        text = "Version 1.0.0\nBuilt for budget travelers across India.\nAll prices are clearly marked estimated vs verified, computed deterministically in integer paise.",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
        }
    }

    if (showAuthDialog) {
        AuthDialog(
            onDismiss = { showAuthDialog = false },
            onAuth = { isRegister, email, password, name ->
                scope.launch {
                    val result = if (isRegister) {
                        repository.register(email, password, name)
                    } else {
                        repository.login(email, password)
                    }
                    if (result.isSuccess) {
                        val tok = result.getOrThrow()
                        isLoggedIn = true
                        displayName = tok.displayName
                        emailLabel = tok.email
                        statusMessage = "Signed in as ${tok.displayName}"
                        showAuthDialog = false
                    } else {
                        statusMessage = result.exceptionOrNull()?.localizedMessage ?: "Authentication failed."
                    }
                }
            }
        )
    }
}

@Composable
private fun AuthDialog(
    onDismiss: () -> Unit,
    onAuth: (Boolean, String, String, String) -> Unit
) {
    var isRegister by remember { mutableStateOf(false) }
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var name by remember { mutableStateOf("") }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(if (isRegister) "Create Account" else "Sign In") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                if (isRegister) {
                    OutlinedTextField(value = name, onValueChange = { name = it }, label = { Text("Display Name") }, singleLine = true)
                }
                OutlinedTextField(value = email, onValueChange = { email = it }, label = { Text("Email") }, singleLine = true)
                OutlinedTextField(
                    value = password,
                    onValueChange = { password = it },
                    label = { Text("Password (min 8 chars)") },
                    visualTransformation = PasswordVisualTransformation(),
                    singleLine = true
                )
                TextButton(onClick = { isRegister = !isRegister }) {
                    Text(if (isRegister) "Already have an account? Sign in" else "New here? Create an account")
                }
            }
        },
        confirmButton = {
            Button(onClick = {
                onAuth(isRegister, email.trim(), password, name.trim().ifBlank { "Traveler" })
            }) { Text(if (isRegister) "Register" else "Sign In") }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } }
    )
}

@Composable
fun ProfileSettingRow(
    icon: ImageVector,
    title: String,
    value: String
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = Dimens.SpaceMedium),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(
                imageVector = icon,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.primary,
                modifier = Modifier.size(20.dp)
            )
            Spacer(modifier = Modifier.width(Dimens.SpaceSmall))
            Text(text = title, style = MaterialTheme.typography.bodyMedium)
        }
        Text(
            text = value,
            style = MaterialTheme.typography.bodyMedium.copy(
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.primary
            )
        )
    }
}
