# Why it's built this way

Each choice lists what else was possible, why this one won, and what it costs.

## 1. React Native with Expo
- **Swift and Kotlin:** the best native feel, but two apps to write and maintain.
- **Flutter:** one codebase, but a new language (Dart).
- **Website in a wrapper:** the fastest, but Apple can reject repackaged websites.
- **Chosen:** Expo. One codebase in React, and it can build for iOS and Android in the cloud.
- **Cost:** the project depends on Expo's updates.

## 2. A server between the app and MyAnimeList
- **App calls MyAnimeList directly:** nothing to host, but the key could be pulled
  out of the app.
- **Chosen:** our own server. It keeps the key private, and the recommender can
  improve without a new app release.
- **Cost:** hosting, and the app can't get new results when the server is down.

## 3. Python and Flask
- **FastAPI:** checks input automatically and is a strong choice. It adds typing and
  async ideas to learn, and this server only has two data routes.
- **Django:** comes with accounts, a database and admin pages that we don't need.
- **Node:** one language across the project, but Python suits the data work better.
- **Chosen:** Flask, because it's small enough to understand completely.
- **Cost:** we wrote the input checks ourselves, in `validation.py`.

## 4. No database and no accounts
- **Postgres with accounts:** would sync saved shows between phones. It would also mean
  passwords, account deletion and personal data to protect.
- **Chosen:** saved shows stay on the phone, and lists are forgotten after each request.
  MyAnimeList's agreement also rules out storing its users' data on a server.
- **Cost:** no syncing, and a deleted app loses its saved shows.

## 5. Comparing genres
- **"People like you also liked":** often stronger, but it needs lots of users' ratings,
  which we don't have and couldn't store.
- **Asking an AI model:** flexible, but it costs money per request, can invent shows, and
  would send people's lists to another company.
- **Chosen:** genre weights based on the person's own scores. It works for the first user, is free
  to run, and can explain every result.
- **Cost:** it can't judge art style, pacing or writing.
- **Series count once.** A list can hold nine Gintama entries. Counting each would drown
  out everything else, and counting only the best season would hide a bad one. So we
  average the scored seasons. Seasons are matched by title, which can miss odd names.

## 6. Different picks each time
- **Same input, same picks:** easy to test, but boring by the second visit.
- **Fully random:** always different, but often a bad match.
- **Chosen:** good matches with a little luck added. The phone remembers the last 100
  suggestions, and those wait their turn. Reasons also rotate between the shows the person liked.
- **Cost:** the very best match may not come first every time.

## 7. Memory instead of Redis
- **Redis:** lets several servers share the catalog and rate limits.
- **Chosen:** plain memory with one server process, because there's no traffic yet.
- **Cost:** a restart clears it, and Redis is needed before adding a second process.

## 8. React's own state tools
- **Redux or Zustand:** useful when many screens share a lot of changing data.
- **Chosen:** two small providers, for the library and the current results.
- **Cost:** a much bigger app might outgrow them.

## 9. AsyncStorage for saved shows
- **SQLite:** better for thousands of items or searching.
- **Encrypted storage:** right for passwords and tokens. The app has none.
- **Chosen:** AsyncStorage, for one small list that isn't secret.

## 10. Design
- **Streaming style, like Crunchyroll:** dark, a big banner and scrolling rows. Familiar,
  but it would look like a copy, and rows suit browsing thousands of shows.
- **Tracker style, like AniList:** compact lists and stats. Good for logging episodes, but
  it buries the art.
- **Chosen:** title cards to swipe. Each pick fills the screen with a big poster, chunky
  lettering and a bold color, like the title cards around an anime's ad breaks.
- **Swiping:** right saves, left means "not for me". Flipping through pages felt stale in
  testing on a phone. Undo fixes accidental swipes, and the buttons do the same thing for
  people who can't swipe.
- **Tab bar:** the floating iOS bar covered the main button. Adding padding under every
  screen would work until a phone with a different size, so the bar now has its own space.
- **English titles** are the ones MyAnimeList lists, never our own translation. Shows
  without one keep their original title. Search finds both.
- **More shows as you scroll.** Loading everything at once would be slow, and page numbers
  interrupt browsing. The next 60 load just before you reach the end.
- **Our own top bar** (`TopBar.tsx`) on results and details. The built-in one covered the top
  of the list on a real iPhone. Adding space by hand would leave a gap on phones where it
  works. The cost is losing the built-in glass look.
- **Genre buttons wrap onto new lines.** One sideways row saves space, but in testing on a
  phone it looked cut off. The 8 most common show first, and More opens the rest.
- **Home is the poster wall.** People start picking right away, with no menu first.
- **Color means genre** (`genreColor.ts`), so it isn't only decoration.
- **Lettering:** Dela Gothic One, a heavy Japanese poster typeface with an open license.
  Everything small uses the phone's own font, which is easier to read.
- **Cost:** it depends on good posters, and one card at a time is slow to scan. "Show all"
  gives a grid with genre filters.

## 11. Mature shows
- **On for everyone:** covers what many fans watch, but surprises others and risks rejection.
- **Left out:** the safest for app review, but it ignores a real part of people's lists.
- **Chosen:** a switch in Settings, off by default, with an 18+ question. The server treats
  a missing or odd value as off or an error, never as on.
- **Explicit shows are always blocked.** Apple doesn't allow them.
- **Cost:** the app will probably need an 18+ age rating.

## 12. Opening quickly
- **A loading screen or animation:** hides the wait but doesn't shorten it.
- **Saving MyAnimeList's shows in a file on the server:** fast, but a second copy that can
  get out of date, and the free host erases files anyway.
- **Letting each visitor load the shows if they're missing:** simple, but when MyAnimeList
  was slow, waiting visitors filled the whole server and it stopped answering.
- **Chosen on the server:** one background worker loads the shows, all three pages at once.
  Visitors only read them. A few may wait 8 seconds, and the rest are asked to try again.
- **Chosen on the phone:** keep the first page of posters for up to a week. Show it at once,
  then swap in fresh ones. Grids use MyAnimeList's smaller pictures, and the title font
  holds only the letters we need.
- **The worker starts from `gunicorn.conf.py`,** not when the app is created. Render makes the
  app first and then copies the process, and threads don't survive that.
- **Matching a series** uses sets instead of comparing every title with every other one.
- **Cost:** grid posters are a little softer than before, and the first page can be a few
  days old for a moment. A free server that has fallen asleep still takes about a minute.

## The layer rules
`app` uses `state` and `ui`. `state` uses `data`. Everything may use `domain`, and `domain`
uses nothing. `npm run lint` and `pytest` fail if someone breaks these rules.
