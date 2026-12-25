// Our own top bar. On some iPhones the built-in one covered the top of the
// screen below it. This bar is part of the page, so it can't cover anything.

import { router } from 'expo-router';
import { Pressable, StyleSheet, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Text } from './Text';
import { useTheme } from './theme';

type Props = {
  title?: string;
  // Set both when the bar sits on a colored page.
  background?: string;
  color?: string;
  actionLabel?: string;
  onAction?: () => void;
};

function goBack() {
  if (router.canGoBack()) {
    router.back();
  } else {
    router.replace('/');
  }
}

export function TopBar(props: Props) {
  const theme = useTheme();
  const background = props.background || theme.background;
  const color = props.color || theme.text;
  return (
    <SafeAreaView edges={['top']} style={{ backgroundColor: background }}>
      <View style={styles.bar}>
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Go back"
          onPress={goBack}
          style={styles.button}>
          <Text color={color} largest={1.4} style={styles.label}>
            ‹ Back
          </Text>
        </Pressable>
        <Text color={color} largest={1.4} lines={1} style={styles.title}>
          {props.title || ''}
        </Text>
        {props.actionLabel !== undefined && (
          <Pressable accessibilityRole="button" onPress={props.onAction} style={styles.button}>
            <Text color={color} largest={1.4} style={styles.label}>
              {props.actionLabel}
            </Text>
          </Pressable>
        )}
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  bar: { minHeight: 48, flexDirection: 'row', alignItems: 'center', paddingHorizontal: 4 },
  button: { minHeight: 44, justifyContent: 'center', paddingHorizontal: 12 },
  label: { fontWeight: '700' },
  title: { flex: 1, fontWeight: '600' },
});
