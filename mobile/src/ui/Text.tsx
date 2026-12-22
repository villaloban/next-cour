import { ReactNode } from 'react';
import { StyleProp, StyleSheet, Text as NativeText, TextStyle } from 'react-native';

import { DISPLAY_FONT, useTheme } from './theme';

type Props = {
  children: ReactNode;
  kind?: 'display' | 'title' | 'heading' | 'body' | 'small';
  muted?: boolean;
  color?: string;
  style?: StyleProp<TextStyle>;
  lines?: number;
  shrink?: boolean;
  largest?: number;
};

export function Text(props: Props) {
  const theme = useTheme();
  const kind = props.kind || 'body';
  let color = theme.text;
  if (props.muted) {
    color = theme.muted;
  }
  if (props.color !== undefined) {
    color = props.color;
  }

  let role: 'header' | undefined = undefined;
  // Text follows the phone's text size setting. Letters that are already
  // huge grow less, so they still fit on the screen.
  let largest = 2.2;
  if (kind !== 'body' && kind !== 'small') {
    role = 'header';
    largest = 1.4;
  }
  if (props.largest !== undefined) {
    largest = props.largest;
  }
  return (
    <NativeText
      accessibilityRole={role}
      numberOfLines={props.lines}
      adjustsFontSizeToFit={props.shrink}
      minimumFontScale={0.6}
      maxFontSizeMultiplier={largest}
      style={[styles[kind], { color: color }, props.style]}>
      {props.children}
    </NativeText>
  );
}

const styles = StyleSheet.create({
  display: { fontFamily: DISPLAY_FONT, fontSize: 38, lineHeight: 44, letterSpacing: -0.8 },
  title: { fontFamily: DISPLAY_FONT, fontSize: 27, lineHeight: 34, letterSpacing: -0.4 },
  heading: { fontSize: 18, lineHeight: 24, fontWeight: '700' },
  body: { fontSize: 16, lineHeight: 23 },
  small: { fontSize: 14, lineHeight: 19 },
});
