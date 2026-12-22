import { useColorScheme } from 'react-native';

// Ink is used for text on every genre color, in light and dark mode.
export const INK = '#14152B';
export const DISPLAY_FONT = 'DelaGothicOne_400Regular';

const light = {
  background: '#FFFFFF',
  card: '#EEF0FA',
  border: '#D5D9EC',
  text: INK,
  muted: '#565A78',
  primary: INK,
  onPrimary: '#FFFFFF',
  warning: '#B3203A',
};

const dark = {
  background: INK,
  card: '#24264A',
  border: '#3A3D68',
  text: '#FFFFFF',
  muted: '#B4B8DA',
  primary: '#FFD23F',
  onPrimary: INK,
  warning: '#FF9DAE',
};

export type Theme = typeof light;

export function useTheme(): Theme {
  const scheme = useColorScheme();
  if (scheme === 'dark') {
    return dark;
  }
  return light;
}

export const space = { small: 8, medium: 16, large: 24, huge: 40 };
