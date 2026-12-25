// Settings for the iOS and Android builds.
const profile = process.env.EAS_BUILD_PROFILE;
const apiUrl = process.env.EXPO_PUBLIC_API_URL || '';

// Stop a store build that would point at your laptop or send data unencrypted.
if (profile === 'production' || profile === 'preview') {
  if (!apiUrl.startsWith('https://')) {
    throw new Error('Set EXPO_PUBLIC_API_URL to your https server address.');
  }
}

module.exports = {
  expo: {
    name: 'Next Cour',
    slug: 'next-cour',
    version: '1.0.0',
    scheme: 'nextcour',
    // Tells Expo's build service which project this is. Not a secret.
    extra: { eas: { projectId: 'b8af529a-6752-4caf-ad61-115ee79fb050' } },
    orientation: 'portrait',
    icon: './assets/icon.png',
    userInterfaceStyle: 'automatic',
    ios: {
      bundleIdentifier: 'com.villaloban.nextcour',
      supportsTablet: false,
      infoPlist: {
        // The app only uses standard https, so no export paperwork is needed.
        ITSAppUsesNonExemptEncryption: false,
      },
      privacyManifests: {
        NSPrivacyTracking: false,
        NSPrivacyTrackingDomains: [],
        NSPrivacyAccessedAPITypes: [
          {
            NSPrivacyAccessedAPIType: 'NSPrivacyAccessedAPICategoryUserDefaults',
            NSPrivacyAccessedAPITypeReasons: ['CA92.1'],
          },
          {
            NSPrivacyAccessedAPIType: 'NSPrivacyAccessedAPICategoryFileTimestamp',
            NSPrivacyAccessedAPITypeReasons: ['C617.1'],
          },
        ],
      },
    },
    android: {
      package: 'com.villaloban.nextcour',
      allowBackup: false,
      permissions: [],
      blockedPermissions: [
        'android.permission.SYSTEM_ALERT_WINDOW',
        'android.permission.READ_EXTERNAL_STORAGE',
        'android.permission.WRITE_EXTERNAL_STORAGE',
        'android.permission.VIBRATE',
      ],
      adaptiveIcon: {
        backgroundColor: '#14152B',
        foregroundImage: './assets/adaptive.png',
        monochromeImage: './assets/monochrome.png',
      },
    },
    web: { output: 'single' },
    plugins: [
      'expo-router',
      [
        'expo-splash-screen',
        { backgroundColor: '#14152B', image: './assets/splash.png', imageWidth: 140 },
      ],
    ],
    experiments: { typedRoutes: true },
  },
};
