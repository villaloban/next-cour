import { DelaGothicOne_400Regular } from '@expo-google-fonts/dela-gothic-one/400Regular';
import { useFonts } from 'expo-font';
import { DarkTheme, DefaultTheme, Stack, ThemeProvider } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { StatusBar } from 'expo-status-bar';
import { useEffect } from 'react';
import { useColorScheme } from 'react-native';

import { LibraryProvider, useLibrary } from '@/state/LibraryProvider';
import { RecommendationsProvider } from '@/state/RecommendationsProvider';
import { INK, useTheme } from '@/ui/theme';

SplashScreen.preventAutoHideAsync();

function Screens() {
  const { ready: libraryReady, library } = useLibrary();
  const [fontLoaded, fontError] = useFonts({ DelaGothicOne_400Regular });
  const theme = useTheme();
  const scheme = useColorScheme();
  // If the font can't load, carry on with the phone's own font.
  const ready = libraryReady && (fontLoaded || fontError !== null);

  useEffect(() => {
    if (ready) {
      SplashScreen.hideAsync();
    }
  }, [ready]);

  if (!ready) {
    return null;
  }

  let base = DefaultTheme;
  if (scheme === 'dark') {
    base = DarkTheme;
  }
  const navigationTheme = {
    ...base,
    colors: {
      ...base.colors,
      background: theme.background,
      card: theme.background,
      text: theme.text,
      primary: theme.primary,
      border: theme.border,
    },
  };

  return (
    <ThemeProvider value={navigationTheme}>
      <StatusBar style="auto" />
      <Stack
        screenOptions={{
          title: '',
          headerShadowVisible: false,
          headerBackButtonDisplayMode: 'minimal',
        }}>
        {/* Nothing is sent anywhere until the person has agreed. */}
        <Stack.Protected guard={!library.agreed}>
          <Stack.Screen name="welcome" options={{ headerShown: false }} />
        </Stack.Protected>
        <Stack.Protected guard={library.agreed}>
          <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
          <Stack.Screen name="my-list" options={{ presentation: 'modal', title: 'Use my list' }} />
          <Stack.Screen name="results" />
          <Stack.Screen name="show/[id]" options={{ headerTintColor: INK }} />
        </Stack.Protected>
      </Stack>
    </ThemeProvider>
  );
}

export default function RootLayout() {
  return (
    <LibraryProvider>
      <RecommendationsProvider>
        <Screens />
      </RecommendationsProvider>
    </LibraryProvider>
  );
}
