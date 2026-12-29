import { Keyboard, KeyboardAvoidingView, Modal, Platform, ScrollView, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from './Button';
import { Field } from './Field';
import { Text } from './Text';
import { space, useTheme } from './theme';
import { describePreferences, Preferences } from '@/domain/preferences';

type Props = {
  applied?: Preferences;
  draft?: Preferences;
  open: boolean;
  prompt: string;
  busy: boolean;
  error: string;
  edit: (value: string) => void;
  preview: () => void;
  apply: () => void;
  clear: () => void;
  close: () => void;
  show: () => void;
};

export function PreferencePreview(props: Props) {
  const theme = useTheme();
  const { applied, draft, open, prompt, busy, error, close } = props;
  return (
    <View style={{ gap: space.small }}>
      {applied && <Text kind="small">{describePreferences(applied).join(' · ')}</Text>}
      <Button kind="quiet" label={applied ? 'Change filters' : 'Describe what you want (optional)'}
        onPress={props.show} />
      {applied && <Button kind="quiet" label="Clear filters" onPress={props.clear} />}
      <Modal visible={open} animationType="slide" onRequestClose={close}>
        <SafeAreaView style={{ flex: 1, backgroundColor: theme.background }}>
          <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
            <ScrollView keyboardShouldPersistTaps="handled"
              contentContainerStyle={{ padding: space.large, gap: space.medium }}>
              <Text kind="title">What are you in the mood for?</Text>
              <Text>Try “Action under 25 episodes, preferably fantasy, no horror.”</Text>
              <Field multiline maxLength={500} accessibilityLabel="Anime preferences"
                placeholder="Describe your next anime" value={prompt} editable={!busy}
                onChangeText={props.edit} />
              <Text muted kind="small">
                Preview sends this text to OpenAI through Next Cour. Leave out personal details.
              </Text>
              <Button label={busy ? 'Reading your request…' : 'Preview filters'}
                disabled={busy || !prompt.trim()} onPress={() => { Keyboard.dismiss(); props.preview(); }} />
              {!!error && <Text color={theme.warning}>{error}</Text>}
              {draft && (
                <View style={{ backgroundColor: theme.card, borderRadius: 18, padding: space.medium, gap: space.small }}>
                  <Text kind="heading">Review filters</Text>
                  {describePreferences(draft).map(row => <Text key={row}>{row}</Text>)}
                  <Text muted kind="small">Only these filters will apply. Edit your text to try again.</Text>
                  <Button label={applied ? 'Replace filters' : 'Apply filters'}
                    onPress={props.apply} />
                </View>
              )}
              <Button label="Cancel" kind="quiet" onPress={close} />
            </ScrollView>
          </KeyboardAvoidingView>
        </SafeAreaView>
      </Modal>
    </View>
  );
}
