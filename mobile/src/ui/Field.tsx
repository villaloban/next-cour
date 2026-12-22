import { StyleSheet, TextInput, TextInputProps } from 'react-native';

import { useTheme } from './theme';

export function Field(props: TextInputProps) {
  const theme = useTheme();
  return (
    <TextInput
      {...props}
      placeholderTextColor={theme.muted}
      maxFontSizeMultiplier={1.6}
      style={[
        styles.field,
        { color: theme.text, backgroundColor: theme.card, borderColor: theme.muted },
      ]}
    />
  );
}

const styles = StyleSheet.create({
  field: { minHeight: 50, borderRadius: 25, borderWidth: 1, paddingHorizontal: 20, fontSize: 17 },
});
