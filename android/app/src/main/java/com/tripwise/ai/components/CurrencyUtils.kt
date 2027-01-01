package com.tripwise.ai.components

import java.text.NumberFormat
import java.util.Locale

fun formatInrFromPaise(paise: Long): String {
    val rupees = paise / 100
    val formatter = NumberFormat.getIntegerInstance(Locale("en", "IN"))
    return "₹${formatter.format(rupees)}"
}

fun formatSignedInrFromPaise(paise: Long): String {
    val prefix = if (paise < 0) "-" else ""
    return "$prefix${formatInrFromPaise(kotlin.math.abs(paise))}"
}
