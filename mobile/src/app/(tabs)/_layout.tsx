// This tab bar has its own space at the bottom, so it never covers a screen.

import { Tabs } from 'expo-router/js-tabs';
import { Image } from 'react-native';

import { useTheme } from '@/ui/theme';

const discover = require('../../../assets/tab-discover.png');
const saved = require('../../../assets/tab-saved.png');
const settings = require('../../../assets/tab-settings.png');

export default function TabsLayout() {
  const theme = useTheme();

  function options(title: string, picture: number) {
    return {
      title: title,
      tabBarIcon: (icon: { color: unknown }) => (
        <Image source={picture} style={{ width: 26, height: 26 }} tintColor={String(icon.color)} />
      ),
    };
  }

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarHideOnKeyboard: true,
        tabBarActiveTintColor: theme.primary,
        tabBarInactiveTintColor: theme.muted,
        tabBarStyle: { backgroundColor: theme.background, borderTopColor: theme.border },
      }}>
      <Tabs.Screen name="index" options={options('Discover', discover)} />
      <Tabs.Screen name="saved" options={options('Saved', saved)} />
      <Tabs.Screen name="settings" options={options('Settings', settings)} />
    </Tabs>
  );
}
