import * as Linking from 'expo-linking';
import { Alert } from 'react-native';

import { API_URL } from '@/config';

export const PRIVACY_URL = API_URL + '/privacy';
export const SUPPORT_URL = API_URL + '/support';

export async function openLink(url: string) {
  try {
    await Linking.openURL(url);
  } catch {
    Alert.alert("Couldn't open that page", url);
  }
}

export function openShowPage(id: number) {
  openLink('https://myanimelist.net/anime/' + id);
}
