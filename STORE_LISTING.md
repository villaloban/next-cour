# App Store listing

Paste these into App Store Connect. Character limits are in brackets.

**Name** [30]: Next Cour

**Subtitle** [30]: Find your next anime

**Category:** Entertainment

**Price:** Free

**Promotional text** [170]: Pick three anime you love and swipe through what to watch next. Every pick tells you why it fits.

**Keywords** [100]: recommendation,watchlist,shows,series,discover,swipe,shounen,romance,isekai,slice of life

**Description** [4000]:

> Not sure what to watch next? Pick three anime you love, and Next Cour finds shows with the same feel.
>
> SWIPE TO CHOOSE
> Swipe right to save a show for later. Swipe left if it isn't for you. Changed your mind? Tap Undo.
>
> KNOW WHY
> Every pick names the show you liked and what the two have in common.
>
> USE YOUR OWN SCORES
> Have a public MyAnimeList list? Type your username to get picks based on the scores you've already given.
>
> PRIVATE BY DESIGN
> No account, no ads and no tracking. Your saved shows stay on your phone.
>
> Show information and covers come from MyAnimeList. Next Cour is an independent app and isn't made by MyAnimeList.

**Support URL:** `https://YOUR-SERVER/support`

**Privacy policy URL:** `https://YOUR-SERVER/privacy`

**Copyright:** 2026 followed by your legal name

**Reviewer notes:** in `STORE_CHECKLIST.md`

## Screenshots, in this order
Take these on your iPhone (side button and volume up). Wait until MyAnimeList says covers
may appear in store screenshots. App Store Connect shows which sizes it accepts.

1. A swipe card with its reason showing
2. Discover with three shows picked
3. The details page
4. The Saved tab

## Build commands
Run these in `mobile`. `YOUR-SERVER` is the Render address.

```bash
npx eas-cli@latest login
npx eas-cli@latest init
npx eas-cli@latest env:create --name EXPO_PUBLIC_API_URL --value https://YOUR-SERVER --environment preview --visibility plaintext
npx eas-cli@latest env:create --name EXPO_PUBLIC_API_URL --value https://YOUR-SERVER --environment production --visibility plaintext
```

`init` prints a project id. Because our settings file is code, Expo can't add it for you: put
`extra: { eas: { projectId: 'THE-ID' } },` in `mobile/app.config.js`, right after `scheme`.
The id isn't secret.

**Android file for friends.** This needs no store account. It gives you a link that installs the app:

```bash
npx eas-cli@latest build --platform android --profile preview
```

**iPhone build for TestFlight and the App Store.** This needs the paid Apple account:

```bash
npx eas-cli@latest build --platform ios --profile production
npx eas-cli@latest submit --platform ios
```
