import 'package:firebase_core/firebase_core.dart' show FirebaseOptions;
import 'package:flutter/foundation.dart' show defaultTargetPlatform, kIsWeb, TargetPlatform;

class DefaultFirebaseOptions {
  static FirebaseOptions get currentPlatform {
    if (kIsWeb) {
      return web;
    }
    switch (defaultTargetPlatform) {
      case TargetPlatform.android:
        return android;
      case TargetPlatform.iOS:
        return ios;
      default:
        throw UnsupportedError(
          'DefaultFirebaseOptions are not supported for this platform.',
        );
    }
  }

  static const FirebaseOptions web = FirebaseOptions(
    apiKey: 'AIzaSyCreTqIVYH2t2N9GHqDbRgasLHMR7hPCy0',
    appId: '1:930547284978:web:YOUR_APP_ID',
    messagingSenderId: '930547284978',
    projectId: 'stock-predictor-2025',
  );

  static const FirebaseOptions android = FirebaseOptions(
    apiKey: 'AIzaSyCreTqIVYH2t2N9GHqDbRgasLHMR7hPCy0',
    appId: '1:930547284978:android:YOUR_ANDROID_APP_ID',
    messagingSenderId: '930547284978',
    projectId: 'stock-predictor-2025',
  );

  static const FirebaseOptions ios = FirebaseOptions(
    apiKey: 'AIzaSyCreTqIVYH2t2N9GHqDbRgasLHMR7hPCy0',
    appId: '1:930547284978:ios:YOUR_IOS_APP_ID',
    messagingSenderId: '930547284978',
    projectId: 'stock-predictor-2025',
    iosBundleId: 'com.example.stockPredictor',
  );
}