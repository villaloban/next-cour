import { Pressable, StyleSheet } from 'react-native';

import { Text } from './Text';
import { INK, useTheme } from './theme';

type Props = {
  label: string;
  onPress: () => void;
  // "onColor" buttons sit on top of a genre color.
  kind?: 'main' | 'quiet' | 'onColor' | 'quietOnColor';
  disabled?: boolean;
  wide?: boolean;
};

export function Button(props: Props) {
  const theme = useTheme();
  const kind = props.kind || 'main';
  let background = theme.primary;
  let color = theme.onPrimary;
  let border = 'transparent';
  if (kind === 'quiet') {
    background = theme.card;
    color = theme.text;
  } else if (kind === 'onColor') {
    background = INK;
    color = '#FFFFFF';
  } else if (kind === 'quietOnColor') {
    background = 'transparent';
    color = INK;
    border = INK;
  }

  function opacity(pressed: boolean): number {
    if (props.disabled) {
      return 0.5;
    }
    if (pressed) {
      return 0.7;
    }
    return 1;
  }

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ disabled: props.disabled === true }}
      disabled={props.disabled}
      onPress={props.onPress}
      style={(state) => [
        styles.button,
        props.wide && styles.wide,
        { backgroundColor: background, borderColor: border, opacity: opacity(state.pressed) },
      ]}>
      <Text color={color} style={styles.label}>
        {props.label}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  button: {
    minHeight: 50,
    borderRadius: 25,
    borderWidth: 2,
    paddingHorizontal: 20,
    paddingVertical: 10,
    alignItems: 'center',
    justifyContent: 'center',
  },
  wide: { flex: 1 },
  label: { fontWeight: '700', textAlign: 'center' },
});
