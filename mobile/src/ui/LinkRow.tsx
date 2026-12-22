import { Pressable, StyleSheet } from 'react-native';

import { Text } from './Text';
import { useTheme } from './theme';

type Props = { label: string; onPress: () => void; warning?: boolean };

export function LinkRow(props: Props) {
  const theme = useTheme();
  let color = theme.text;
  if (props.warning) {
    color = theme.warning;
  }
  return (
    <Pressable
      accessibilityRole="button"
      onPress={props.onPress}
      style={(state) => [
        styles.row,
        { borderColor: theme.border },
        state.pressed && { backgroundColor: theme.card },
      ]}>
      <Text color={color} style={styles.label}>
        {props.label}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  row: { minHeight: 54, justifyContent: 'center', borderBottomWidth: 1, paddingVertical: 12 },
  label: { fontWeight: '600' },
});
