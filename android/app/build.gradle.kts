import java.net.URI

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
    alias(libs.plugins.ksp)
}

val releaseApiUrl = System.getenv("TRIPWISE_API_BASE_URL").orEmpty()
val validateReleaseConfig = tasks.register("validateReleaseConfig") {
    val signingReady = listOf("TRIPWISE_KEYSTORE_PATH", "TRIPWISE_KEYSTORE_PASSWORD",
        "TRIPWISE_KEY_ALIAS", "TRIPWISE_KEY_PASSWORD").all { !System.getenv(it).isNullOrBlank() }
    doLast {
        val url = URI(releaseApiUrl)
        require(url.scheme == "https" && url.host != null && !url.host.endsWith(".example.com") &&
            url.userInfo == null && url.query == null && url.fragment == null && url.path.endsWith("/v1/")) {
            "Set TRIPWISE_API_BASE_URL to the production HTTPS URL ending in /v1/"
        }
        require(signingReady) { "Set the release keystore path, alias and passwords" }
    }
}
tasks.matching { it.name == "preReleaseBuild" }.configureEach { dependsOn(validateReleaseConfig) }

android {
    namespace = "com.tripwise.ai"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.tripwise.ai"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "1.0.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"

        // Backend Base URL for emulator (10.0.2.2 maps to localhost of host machine)
        buildConfigField("String", "BACKEND_BASE_URL", "\"http://10.0.2.2:8000/v1/\"")
    }

    signingConfigs {
        create("release") {
            val keystorePath = System.getenv("TRIPWISE_KEYSTORE_PATH")
            if (!keystorePath.isNullOrBlank()) {
                storeFile = file(keystorePath)
                storePassword = System.getenv("TRIPWISE_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("TRIPWISE_KEY_ALIAS")
                keyPassword = System.getenv("TRIPWISE_KEY_PASSWORD")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            buildConfigField(
                "String",
                "BACKEND_BASE_URL",
                "\"$releaseApiUrl\""
            )
            val keystorePath = System.getenv("TRIPWISE_KEYSTORE_PATH")
            if (!keystorePath.isNullOrBlank()) {
                signingConfig = signingConfigs.getByName("release")
            }
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
        debug {
            applicationIdSuffix = ".debug"
            isDebuggable = true
            buildConfigField("String", "BACKEND_BASE_URL", "\"http://10.0.2.2:8000/v1/\"")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }
}

dependencies {
    implementation("androidx.security:security-crypto:1.1.0")
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.lifecycle.runtime.ktx)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.activity.compose)

    // Compose BOM & UI
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.ui)
    implementation(libs.androidx.ui.graphics)
    implementation(libs.androidx.ui.tooling.preview)
    implementation(libs.androidx.material3)
    implementation(libs.androidx.material.icons.extended)
    implementation(libs.androidx.navigation.compose)

    // Networking
    implementation(libs.retrofit)
    implementation(libs.retrofit.converter.kotlinx.serialization)
    implementation(libs.okhttp)
    implementation(libs.okhttp.logging)

    // Kotlinx Serialization & Coroutines
    implementation(libs.kotlinx.serialization.json)
    implementation(libs.kotlinx.coroutines.core)
    implementation(libs.kotlinx.coroutines.android)

    // Room Database
    implementation(libs.room.runtime)
    implementation(libs.room.ktx)
    ksp(libs.room.compiler)

    // Image Loading
    implementation(libs.coil.compose)

    // WorkManager (offline background sync)
    implementation(libs.androidx.work.runtime.ktx)

    // Unit & Instrumentation Tests
    testImplementation(libs.junit)
    testImplementation(libs.kotlinx.coroutines.test)
    testImplementation(libs.mockk)
    androidTestImplementation(libs.androidx.junit)
    androidTestImplementation(libs.androidx.espresso.core)
    androidTestImplementation(platform(libs.androidx.compose.bom))
    androidTestImplementation(libs.androidx.ui.test.junit4)

    debugImplementation(libs.androidx.ui.tooling)
    debugImplementation(libs.androidx.ui.test.manifest)
}
