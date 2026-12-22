# Next Cour

An anime recommender for iOS and Android. Pick three anime you love, or use your public
MyAnimeList scores, and it finds more like them with a reason for every pick.

![Four screens: picking favorites, two recommendations, and show details](docs/screens.png)

*Posters in this picture are stand-in art, and the shows are invented.*

**Status:** not released. It still needs testing on real phones and with live
MyAnimeList data.

- `server/` Python and Flask. Keeps the API key private and makes the recommendations.
- `mobile/` React Native with Expo. One codebase for both phones.
- `DECISIONS.md` Why it's built this way, and what else was considered.
- `STORE_CHECKLIST.md` What is left before Apple and Google review.

## Launch it on your computer

You need [Python 3.12 or newer](https://www.python.org/downloads/),
[Node.js 22 or newer](https://nodejs.org), and a free MyAnimeList API key.

### 1. Get a MyAnimeList API key

On MyAnimeList, go to Account Settings, then API, then Create ID. Copy the Client ID.
Never commit it or paste it into a chat.

### 2. Start the server

These commands are for Mac and Linux.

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

### 3. Start the app

Leave the server running and open a second terminal in the `next-cour` folder:

```bash
cd mobile
npm install
cp .env.example .env
npx expo start
```

Then choose where to open it:

- **iPhone simulator:** press `i`. Needs a Mac with Xcode.
- **Android emulator:** press `a`. Needs Android Studio. In `.env`, change the address to
  `http://10.0.2.2:8000`, which is how the emulator reaches your computer.
- **Your own phone:** in `.env`, replace `localhost` with your computer's Wi-Fi address,
  such as `http://192.168.1.20:8000`. Install Expo Go and scan the QR code. The phone and
  computer need the same Wi-Fi.

Restart `npx expo start` after you change `.env`.

### If something goes wrong

| Problem | Fix |
|---|---|
| "Missing environment variable" | Run the three `export` lines again in that terminal |
| "The anime database isn't responding" | Check your Client ID, then wait a minute |
| "We couldn't reach the server" | Check the address in `.env`, and that the server is running |
| "We couldn't open that list" | Check the spelling, and make the list public |
| Expo Go says the project isn't supported | Update Expo Go, or use a simulator or a preview build |

## Put the server online

1. In [Render](https://render.com), choose New, then Blueprint, and select this repo. It
   reads `render.yaml`.
2. Enter `MAL_CLIENT_ID`, `SUPPORT_EMAIL` and `OPERATOR_NAME` when asked.
3. On your new address, open `/health`, `/privacy`, `/support` and `/api/v1/shows`.

Keep it at one worker, because the catalog and rate limits live in that process's memory.
On a host other than Render, change `CLIENT_IP_HEADER` to a header that the host always
overwrites. Otherwise visitors could fake it to dodge the limits.

## Build the phone apps

```bash
cd mobile
npx eas-cli@latest login
npx eas-cli@latest init
npx eas-cli@latest env:create
```

`init` prints a project id. If it can't save it, add this inside `expo` in `app.config.js`:

```js
extra: { eas: { projectId: 'the id it printed' } },
```

With `env:create`, add `EXPO_PUBLIC_API_URL` with your server's https address, for both
preview and production. Then build:

```bash
npx eas-cli@latest build --platform android --profile preview
npx eas-cli@latest build --platform all --profile production
```

The first makes an app you can install on an Android phone. The second makes the store
versions. iPhone builds need a paid Apple Developer account. Work through
`STORE_CHECKLIST.md` before you submit anything.

## Run the tests

```bash
cd server && pytest
cd ../mobile && npm test && npm run typecheck && npm run lint
```

## How it fits together

    phone screens -> state -> data -> your server -> MyAnimeList
       (app, ui)            (parse)   (service, recommender)

Each part has one job and only knows about the next one:

| Folder | Job |
|---|---|
| `mobile/src/app` | Screens and navigation |
| `mobile/src/ui` | Buttons, text, colors |
| `mobile/src/state` | What the app remembers while open |
| `mobile/src/data` | Internet, phone storage, checking incoming data |
| `mobile/src/domain` | Plain rules, with no screens and no internet |
| `server/nextcour/routes.py` | The web addresses the app calls |
| `server/nextcour/security.py` | Rate limits, safe errors, security headers |
| `server/nextcour/validation.py` | Checks everything people send |
| `server/nextcour/service.py` | Connects the pieces |
| `server/nextcour/audience.py` | Who each show is suitable for |
| `server/nextcour/recommender.py` | The recommendation math |
| `server/nextcour/mal_client.py` | The only file that calls MyAnimeList |

Why a server at all? Anything inside a phone app can be extracted, so the
MyAnimeList key has to live somewhere else.

Why is nobody's list saved? MyAnimeList's API agreement doesn't allow storing
its users' data on a server, and data you never keep can't leak.

## Known limits

- Sequels are grouped by title, so an oddly named one can slip through.
- It compares genres. It doesn't know about art style, pacing or studios.
- Mature shows (ecchi and R+) are off until an adult turns them on in Settings. Explicit
  shows (Rx) are never included.
- The 18+ check takes people at their word.

Anime information and posters come from MyAnimeList. Next Cour is not affiliated with or
endorsed by MyAnimeList.
