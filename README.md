# Simple Home

A plain home screen for Google TV and Android TV: a clock, the apps you choose, Live TV, HDMI inputs and settings. No ads, no recommendations, no internet permission.

## Install

1. Copy `SimpleHome.apk` to the TV, for example with the "Send files to TV" app on your phone and the TV, or a USB stick and a file manager app.
2. Open the file on the TV. When asked, allow that app to install unknown apps.
3. Open **Simple Home** from your apps.

With a computer on the same Wi-Fi and debugging turned on for the TV: `adb connect <TV-IP>:5555`, then `adb install SimpleHome.apk`.

## Make the Home button open it

Press Home after installing. If the TV asks which home app to use, pick Simple Home and "Always".

Many Google TV models never ask. From a computer, try:

    adb shell cmd package set-home-activity com.simplehome.tv/.HomeActivity

Some TVs ignore this too. In that case, open Simple Home like any other app.

## Undo

Uninstall Simple Home in the TV's settings. The original home screen is not changed or removed.

## Build

Needs JDK 17 or newer, Gradle 8.9 or newer and the Android SDK (platform 35): `gradle assembleDebug`. The APK is written to `app/build/outputs/apk/debug/`.
