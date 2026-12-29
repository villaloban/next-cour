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

### Following a recommendation in VS Code

Open the repository root in VS Code. Start with the links below and follow one
request through the server. The entry point is [create_app](server/nextcour/__init__.py).

1. [API](server/nextcour/api/routes.py) handles `POST /api/v1/recommendations`.
   [Validation](server/nextcour/api/validation.py) checks the request fields.
2. [RecommendationService](server/nextcour/services/recommendations.py) prepares
   ratings from a username or favorite IDs. Both paths call `_rank`.
3. [Catalog](server/nextcour/data/catalog.py) provides the eligible shows from
   memory. [MalClient](server/nextcour/data/mal_client.py) talks to MyAnimeList.
4. [Ranking](server/nextcour/domain/recommender.py) builds a taste profile,
   excludes known shows and franchises, and ranks candidates. The service requests
   up to 20 results. The route converts them to JSON.

For future natural language input, keep provider calls in `data/` and coordinate
them in `services/`. Pass validated preferences into `domain/` so manual filters
and automated tests can use the same rules. No LLM is required today.


```
phone screens -> state -> data -> server -> MyAnimeList
```

The app never talks to the MyAnimeList API itself. Anything inside a phone app can be
extracted, so the API key stays on the server. The server uses a person's list to answer
their request and doesn't store it.

**The recommender** ([`recommender.py`](server/nextcour/domain/recommender.py)) learns how much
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

## Optional prompt preview

The server can translate a short anime request into editable filters. This is
a separate, opt-in call. Normal recommendations never contact the model.

1. Set OPENAI_API_KEY and OPENAI_MODEL in the server process environment.
   Choose a Chat Completions model with strict structured outputs. Both
   settings are optional. The server reads exported variables at startup.
   Keep the key out of the mobile app and Git. Provider calls may incur costs.
2. Start the server as above. Request a preview from your terminal.

```sh
curl -sS http://localhost:8000/api/v1/preferences/preview \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"Drama under 25 episodes, preferably mystery, no comedy"}'
```

3. Review the returned preferences. The model may miss nuances. Keep any
   manually chosen restrictions, then pass the confirmed preferences with
   username or favoriteIds to POST /api/v1/recommendations.

The preview accepts only prompt (1–500 characters). Bad input returns 400.
Missing configuration, a timeout or invalid provider output returns 503.
Keep existing manual settings on failure and offer standard recommendations.
The endpoint limits requests to 5 per minute per visitor and 30 per minute
overall per process. Before public use, set a provider spending budget and
review the privacy disclosure. On either mobile input screen, choose Describe what you want, preview the filters, then apply or cancel.

Run the offline tests from server with
`python -m pytest tests/test_prompt_preview.py -q`.
