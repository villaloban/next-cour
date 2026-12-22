import Constants from 'expo-constants';
import { Alert, ScrollView, StyleSheet, Switch, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { HiddenShow } from '@/domain/types';
import { useLibrary } from '@/state/LibraryProvider';
import { useRecommendations } from '@/state/RecommendationsProvider';
import { Button } from '@/ui/Button';
import { LinkRow } from '@/ui/LinkRow';
import { openLink, PRIVACY_URL, SUPPORT_URL } from '@/ui/links';
import { Text } from '@/ui/Text';
import { space, useTheme } from '@/ui/theme';

export default function Settings() {
  const theme = useTheme();
  const { library, unhide, setMature, eraseAll } = useLibrary();
  const { clear } = useRecommendations();

  function erase() {
    clear();
    eraseAll();
  }

  function confirmErase() {
    Alert.alert(
      'Erase my data?',
      'This removes your saved shows, hidden shows, settings and privacy agreement from this phone. It cannot be undone.',
      [
        { text: 'Cancel', style: 'cancel' },
        { text: 'Erase', style: 'destructive', onPress: erase },
      ],
    );
  }

  function changeMature(turnOn: boolean) {
    if (!turnOn) {
      clear();
      setMature(false);
      return;
    }
    Alert.alert(
      'Are you 18 or older?',
      'Mature shows can include ecchi, some nudity and sexual humor.',
      [
        { text: 'No', style: 'cancel' },
        {
          text: "Yes, I'm 18 or older",
          onPress: () => {
            clear();
            setMature(true);
          },
        },
      ],
    );
  }

  function renderHidden(item: HiddenShow) {
    return (
      <View key={item.id} style={styles.hidden}>
        <Text style={styles.hiddenName}>{item.title}</Text>
        <Button label="Show again" kind="quiet" onPress={() => unhide(item.id)} />
      </View>
    );
  }

  return (
    <SafeAreaView edges={['top']} style={{ flex: 1, backgroundColor: theme.background }}>
      <ScrollView contentContainerStyle={styles.page}>
        <Text kind="display">Settings</Text>

        <View style={styles.section}>
          <View style={styles.hidden}>
            <Text kind="heading" style={styles.hiddenName}>
              Mature shows
            </Text>
            <Switch
              accessibilityLabel="Mature shows"
              value={library.mature}
              onValueChange={changeMature}
              trackColor={{ true: '#7A5CF0', false: theme.border }}
            />
          </View>
          <Text muted>
            For adults. Adds ecchi and shows with some nudity. Explicit adult shows are never included.
          </Text>
        </View>

        <View style={styles.section}>
          <Text kind="heading">Hidden shows</Text>
          {library.hidden.length === 0 && (
            <Text muted>Shows you mark &quot;Not for me&quot; will be listed here.</Text>
          )}
          {library.hidden.map(renderHidden)}
        </View>

        <View style={styles.section}>
          <Text kind="heading">Privacy</Text>
          <Text muted>
            Saved and hidden shows are stored on this phone. We don&apos;t save your username or list.
          </Text>
          <LinkRow label="Privacy policy" onPress={() => openLink(PRIVACY_URL)} />
          <LinkRow label="Erase my data" warning onPress={confirmErase} />
        </View>

        <View style={styles.section}>
          <Text kind="heading">Help</Text>
          <LinkRow label="Contact support" onPress={() => openLink(SUPPORT_URL)} />
        </View>

        <Text kind="small" muted>
          Anime information and posters from MyAnimeList. Next Cour is not affiliated with or endorsed
          by MyAnimeList. Version {Constants.expoConfig?.version}
        </Text>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  page: { padding: space.large, paddingBottom: 120, gap: 28 },
  section: { gap: 10 },
  hidden: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  hiddenName: { flex: 1 },
});
