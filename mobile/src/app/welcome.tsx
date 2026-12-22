import { ScrollView, StyleSheet, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { useLibrary } from '@/state/LibraryProvider';
import { Button } from '@/ui/Button';
import { openLink, PRIVACY_URL } from '@/ui/links';
import { Poster } from '@/ui/Poster';
import { Text } from '@/ui/Text';
import { INK, space } from '@/ui/theme';

export default function Welcome() {
  const { agree } = useLibrary();
  return (
    <SafeAreaView style={styles.screen}>
      <ScrollView contentContainerStyle={styles.page}>
        <View style={styles.stack}>
          <View style={[styles.card, { transform: [{ rotate: '-11deg' }, { translateX: -62 }] }]}>
            <Poster title="" imageUrl={null} color="#5CC8FF" />
          </View>
          <View style={[styles.card, { transform: [{ rotate: '9deg' }, { translateX: 62 }] }]}>
            <Poster title="" imageUrl={null} color="#FF8FC0" />
          </View>
          <View style={[styles.card, { transform: [{ rotate: '-2deg' }] }]}>
            <Poster title="Your next favorite" imageUrl={null} color="#FFFFFF" titleSize={25} />
          </View>
        </View>

        <View style={styles.words}>
          <Text kind="display" color={INK}>
            What do you watch next?
          </Text>
          <Text color={INK}>
            Pick three anime you love and we&apos;ll find more, with a reason for every one.
          </Text>
          <Text kind="small" color={INK}>
            If you use your MyAnimeList username, we send it to our server and to MyAnimeList to read
            your public list. We don&apos;t save it. There are no accounts, ads or tracking.
          </Text>
          <Button label="Agree and continue" kind="onColor" onPress={agree} />
          <Button
            label="Read the privacy policy"
            kind="quietOnColor"
            onPress={() => openLink(PRIVACY_URL)}
          />
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: '#FFD23F' },
  page: { flexGrow: 1, justifyContent: 'space-between', padding: space.large, gap: space.large },
  stack: { height: 270, alignItems: 'center', justifyContent: 'center', marginTop: space.large },
  card: { position: 'absolute', width: 158, height: 224 },
  words: { gap: 12 },
});
