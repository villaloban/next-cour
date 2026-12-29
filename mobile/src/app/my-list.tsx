import { router } from 'expo-router';
import { useState } from 'react';
import { ScrollView, StyleSheet } from 'react-native';

import { cleanUsername, isValidUsername } from '@/domain/username';
import { useRecommendations } from '@/state/RecommendationsProvider';
import { usePreferencePreview } from '@/state/usePreferencePreview';
import { PreferencePreview } from '@/ui/PreferencePreview';
import { Button } from '@/ui/Button';
import { Field } from '@/ui/Field';
import { Text } from '@/ui/Text';
import { space, useTheme } from '@/ui/theme';

export default function MyList() {
  const theme = useTheme();
  const { start } = useRecommendations();
  const preview = usePreferencePreview();
  const [text, setText] = useState('');
  const [problem, setProblem] = useState('');

  function submit() {
    const username = cleanUsername(text);
    if (!isValidUsername(username)) {
      setProblem('Usernames are 2 to 16 letters, numbers, dashes or underscores.');
      return;
    }
    start({ kind: 'username', username, preferences: preview.applied });
    router.replace('/results');
  }

  return (
    // Don't add automaticallyAdjustKeyboardInsets here. The box is already near
    // the top, and iOS would push the heading under the bar.
    <ScrollView contentContainerStyle={styles.page} keyboardShouldPersistTaps="handled">
      <Text kind="title">Use your scores</Text>
      <Text>
        Enter your own MyAnimeList username. We&apos;ll learn from your scores and skip everything on
        your list.
      </Text>
      <Field
        accessibilityLabel="Your MyAnimeList username"
        placeholder="Username"
        value={text}
        onChangeText={setText}
        onSubmitEditing={submit}
        autoCapitalize="none"
        autoCorrect={false}
        autoComplete="off"
        autoFocus
        maxLength={20}
        returnKeyType="go"
      />
      {problem !== '' && (
        <Text kind="small" color={theme.warning}>
          {problem}
        </Text>
      )}
      <PreferencePreview {...preview} />
      <Button label="Find my next anime" onPress={submit} disabled={text.trim() === ''} />
      <Text kind="small" muted>
        Your list has to be public. We read it once and don&apos;t save it.
      </Text>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  page: { padding: space.large, gap: space.medium },
});
