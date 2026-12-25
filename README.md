# Next Cour

A mobile app that recommends anime. Pick three shows you love, or use the scores on your
public MyAnimeList, then swipe through what to watch next. Every pick tells you why it fits.

![Four screens: picking favorites, swiping a recommendation, browsing by genre, and show details](docs/screens.png)

*The posters and shows in this picture are invented stand-ins.*

**Status:** in testing. The server runs on Render, and testers have an Android build. It
isn't in the app stores yet.

## What it does

- Recommends from your own scores or just three favorites, with a reason for every pick
- Swipe right to save, left to skip, and undo either one
- Counts a series once, so nine seasons of one show don't take over your taste
- Mixes in some luck and remembers recent picks, so results don't repeat
- Keeps saved shows on your phone, with no account, ads or tracking

## Built with

| Part | Tools |
|---|---|
| App | React Native, Expo, TypeScript |
| Server | Python, Flask, Gunicorn |
| Data | MyAnimeList API |
| Hosting and builds | Render, Expo Application Services |
| Tests | pytest, Jest, ESLint, TypeScript |

## How it works

```
phone screens -> state -> data -> server -> MyAnimeList
```

The app never talks to the MyAnimeList API itself. Anything inside a phone app can be
extracted, so the API key stays on the server. The server uses a person's list to answer
their request and doesn't store it.

**The recommender** ([`recommender.py`](server/nextcour/recommender.py)) learns how much
someone likes each genre by comparing their scores with their own average. Rare genres
count for more than common ones. It ranks shows by taste (75%) and MyAnimeList score (25%),
then adds a little luck so the results stay fresh.

**A bug worth reading about:** the server worked on a laptop but never loaded any shows on
Render. Render starts Gunicorn with `--preload`, which creates the app and then copies the
process. Threads don't survive that copy, so the one loading the shows was gone. It now
starts [inside the worker process](server/gunicorn.conf.py), and
[a test](server/tests/test_catalog.py) runs the real server both ways.

[`docs/decisions.md`](docs/decisions.md) explains the other choices, what else was
considered, and what each one costs.

## Run it yourself

You need [Python 3.12 or newer](https://www.python.org/downloads/),
[Node.js 22 or newer](https://nodejs.org), and a free MyAnimeList API key. To get the key,
open Account Settings on MyAnimeList, then API, then Create ID. Keep the Client ID private.

**1. Start the server** (Mac or Linux)

```bash
git clone https://github.com/villaloban/next-cour.git
cd next-cour/server
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt

export MAL_CLIENT_ID="your client id"
export SUPPORT_EMAIL="your email"
export OPERATOR_NAME="your name"
gunicorn "nextcour:create_app()" --workers 1 --threads 8 --bind 0.0.0.0:8000
```

Open http://localhost:8000/api/v1/shows. If you see a list of anime, it works.

**2. Start the app** in a second terminal, from the `next-cour` folder

```bash
cd mobile
npm install
cp .env.example .env
npx expo start
```

- **iPhone simulator:** press `i`. This needs a Mac with Xcode.
- **Android emulator:** press `a`. In `.env`, use `http://10.0.2.2:8000`.
- **Your own phone:** in `.env`, replace `localhost` with your computer's Wi-Fi address,
  then scan the QR code with Expo Go. Both need to be on the same Wi-Fi.

Restart Expo after you change `.env`.

| Problem | Fix |
|---|---|
| "Missing environment variable" | Run the three `export` lines again in that terminal |
| "The anime database isn't responding" | Check your Client ID, then wait a minute |
| "We couldn't reach the server" | Check the address in `.env`, and that the server is running |
| "We couldn't open that list" | Check the spelling, and make the list public |

## Run the tests

```bash
cd server && pytest
cd ../mobile && npm test && npm run typecheck && npm run lint
```

## Where things are

| Folder | What's in it |
|---|---|
| `mobile/src/app`, `ui` | Screens, and the pieces they're made of |
| `mobile/src/state`, `data` | What the app remembers, and how it loads and saves |
| `mobile/src/domain` | Plain rules, with no screens and no internet |
| `server/nextcour` | The API, the recommender and the MyAnimeList client |
| `docs` | Design decisions and app store preparation |

To put it online, create a Blueprint on [Render](https://render.com) from `render.yaml`. To
build the phone apps, see [`docs/store/listing.md`](docs/store/listing.md).

## Known limits

- It compares genres, so it doesn't know about art style, pacing or studios.
- Sequels are matched by title, so an oddly named one can slip through.
- The free server sleeps when nobody uses it, so the first load can take about a minute.
- Mature shows are off by default behind an 18+ question, which takes people at their word.
  Explicit shows are never included.

## Credits

Made by Anthony Villalobos.

Anime information and posters come from MyAnimeList. Next Cour is not affiliated with or
endorsed by MyAnimeList. The title font is Dela Gothic One, under the
[Open Font License](mobile/assets/fonts/OFL.txt).

There's no open-source license yet. You're welcome to read the code, but please ask before
reusing it.
