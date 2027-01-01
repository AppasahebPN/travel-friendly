package com.tripwise.ai.theme

import android.app.Activity
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.SideEffect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat

private val LightColorScheme = lightColorScheme(
    primary = ForestGreenPrimary,
    onPrimary = WarmSandSurface,
    primaryContainer = SageLight,
    onPrimaryContainer = ForestGreenDark,
    secondary = SageAccent,
    onSecondary = WarmSandSurface,
    secondaryContainer = ChipBackground,
    onSecondaryContainer = TextPrimaryDark,
    tertiary = GoldAccent,
    background = WarmSandBackground,
    onBackground = TextPrimaryDark,
    surface = WarmSandSurface,
    onSurface = TextPrimaryDark,
    surfaceVariant = WarmSandCard,
    onSurfaceVariant = TextSecondaryMuted,
    outline = BorderSubtle,
    error = ErrorRed,
    onError = WarmSandSurface
)

private val DarkColorScheme = darkColorScheme(
    primary = SageAccent,
    onPrimary = Color(0xFF0A241C),
    primaryContainer = ForestGreenDark,
    onPrimaryContainer = SageLight,
    secondary = SageLight,
    onSecondary = Color(0xFF0A241C),
    secondaryContainer = Color(0xFF23332D),
    onSecondaryContainer = Color(0xFFE2EDE8),
    tertiary = GoldAccent,
    background = Color(0xFF101715),
    onBackground = Color(0xFFE9EEEB),
    surface = Color(0xFF161F1C),
    onSurface = Color(0xFFE9EEEB),
    surfaceVariant = Color(0xFF1F2B27),
    onSurfaceVariant = Color(0xFFB5C4BE),
    outline = Color(0xFF35453F),
    error = Color(0xFFFF8A80),
    onError = Color(0xFF2A0000)
)

@Composable
fun TripWiseTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme
    val view = LocalView.current
    if (!view.isInEditMode) {
        SideEffect {
            val window = (view.context as Activity).window
            window.statusBarColor = if (darkTheme) Color(0xFF0D1412).toArgb() else ForestGreenPrimary.toArgb()
            WindowCompat.getInsetsController(window, view).isAppearanceLightStatusBars = false
        }
    }

    MaterialTheme(
        colorScheme = colorScheme,
        typography = TripWiseTypography,
        content = content
    )
}
