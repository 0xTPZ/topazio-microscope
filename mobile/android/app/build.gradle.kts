plugins {
    id("com.android.application")
}

android {
    namespace = "com.topaziolabs.microscope.mobile"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.topaziolabs.microscope.mobile"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0-spike"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }
}
