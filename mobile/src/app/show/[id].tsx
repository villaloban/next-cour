import { router, useLocalSearchParams } from 'expo-router';
import { ScrollView, StyleSheet, View } from 'react-native';

import { genreColor } from '@/domain/genreColor';
import { isSaved } from '@/domain/library';
import { Recommendation, Show } from '@/domain/types';
import { useLibrary } from '@/state/LibraryProvider';
import { useRecommendations } from '@/state/RecommendationsProvider';
import { Button } from '@/ui/Button';
import { describe } from '@/ui/describe';
import { openShowPage } from '@/ui/links';
import { Message } from '@/ui/Message';
import { Poster } from '@/ui/Poster';
import { Text } from '@/ui/Text';
import { INK, space } from '@/ui/theme';
import { joinWords } from '@/ui/TitleCard';
import { TopBar } from '@/ui/TopBar';

function findResult(results: Recommendation[], id: number): Recommendation | null {
  for (const item of results) {
    if (item.show.id === id) {
      return item;
    }
  }
  return null;
}

function findSaved(saved: Show[], id: number): Show | null {
  for (const show of saved) {
    if (show.id === id) {
      return show;
    }
  }
  return null;
}

export default function ShowDetails() {
  const params = useLocalSearchParams<{ id: string }>();
  const id = Number(params.id);
  const { library, toggleSaved, hide } = useLibrary();
  const { results } = useRecommendations();

  const result = findResult(results, id);
  let found = findSaved(library.saved, id);
  if (result !== null) {
    found = result.show;
  }
  if (found === null) {
    return (
      <View style={styles.screen}>
        <TopBar />
        <Message
          title="This show isn't loaded"
          body="Open it again from your results."
          buttonLabel="Go to Discover"
          onPress={() => router.replace('/')}
        />
      </View>
    );
  }

  const show: Show = found;
  const color = genreColor(show.genres);
  let saveLabel = 'Save';
  if (isSaved(library, id)) {
    saveLabel = 'Saved ✓';
  }

  function notForMe() {
    router.back();
    hide(show);
  }

  return (
    <View style={styles.screen}>
      <TopBar background={color} color={INK} />
      <ScrollView contentContainerStyle={styles.page}>
        <View style={[styles.top, { backgroundColor: color }]}>
          <View style={styles.titles}>
            <Text kind="title" color={INK}>
              {show.title}
            </Text>
            <Text kind="small" color={INK} style={styles.facts}>
              {describe(show)}
            </Text>
            {show.mean !== null && (
              <Text kind="small" color={INK} style={styles.facts}>
                Average score {show.mean.toFixed(1)}
              </Text>
            )}
          </View>
          <View style={styles.poster}>
            <Poster title={show.title} imageUrl={show.imageUrl} color="#FFFFFF" titleSize={17} />
          </View>
        </View>

        <View style={styles.body}>
          <View style={styles.buttons}>
            <Button label={saveLabel} wide onPress={() => toggleSaved(show)} />
            {result !== null && <Button label="Not for me" kind="quiet" wide onPress={notForMe} />}
          </View>
          {result !== null && (
            <View style={styles.section}>
              <Text kind="heading">Why it fits you</Text>
              <Text>
                You liked {result.reason.showTitle}, and both have{' '}
                {joinWords(result.reason.sharedGenres)}.
              </Text>
            </View>
          )}
          {show.synopsis !== '' && (
            <View style={styles.section}>
              <Text kind="heading">Story</Text>
              <Text>{show.synopsis}</Text>
            </View>
          )}
          <View style={styles.section}>
            <Text kind="heading">Genres</Text>
            <Text>{show.genres.join(', ')}</Text>
          </View>
          <Button label="View on MyAnimeList" kind="quiet" onPress={() => openShowPage(show.id)} />
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1 },
  page: { paddingBottom: space.huge },
  top: { flexDirection: 'row', gap: space.medium, padding: space.large, paddingTop: space.small },
  titles: { flex: 1, justifyContent: 'flex-end' },
  facts: { fontWeight: '600', marginTop: 4 },
  poster: { width: 140, height: 199, marginBottom: -52, transform: [{ rotate: '3deg' }] },
  body: { padding: space.large, paddingTop: 52, gap: space.large },
  buttons: { flexDirection: 'row', gap: 10 },
  section: { gap: 6 },
});
