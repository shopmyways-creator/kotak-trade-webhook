Android folder instructions (skeleton provided):

This folder contains a minimal Android skeleton with MainActivity.kt and adapter samples.
It is NOT a full Android Studio project; you can copy the Kotlin files into a new Android project:

- MainActivity.kt -> app/src/main/java/<your_package>/MainActivity.kt
- SimpleAdapter.kt -> app/src/main/java/<your_package>/SimpleAdapter.kt
- AndroidManifest.xml -> app/src/main/AndroidManifest.xml
- activity_main.xml -> app/src/main/res/layout/activity_main.xml

In MainActivity.kt, change the `backend` URL to your Render /recent endpoint.

For push notifications (FCM):
- Create Firebase project and download google-services.json
- Add firebase dependencies and setup per Firebase docs
