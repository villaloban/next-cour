# Before you submit

Nothing here can be done from code. Rules were checked December 22, 2026.

## Must do first

- [ ] Read MyAnimeList's API agreement: https://myanimelist.net/static/apiagreement.html
- [ ] Tell MyAnimeList you're releasing the app, using their support form:
      https://myanimelist.net/about.php?go=support. Their agreement requires notice, and
      they can review it. Keep the reply: Apple can ask for proof that you're allowed to
      use a service (guideline 5.2.2). Ask whether showing covers in the app is fine.
- [ ] Deploy the server, then test with your real list and with a private one.
- [ ] Test on a real iPhone and a real Android phone: large text, dark mode, airplane
      mode, VoiceOver or TalkBack, and "Erase my data".
- [ ] Move the server to a plan that doesn't sleep. Apple needs it working during review.
- [ ] Check the app name is free in both stores. If you change it, search the project
      for "Next Cour".
- [ ] Settle the app id, `com.villaloban.nextcour`. It can't change after release.
- [ ] Read `/privacy` and make sure that every sentence is true for you and your host.
- [ ] Turn on two-factor sign-in for GitHub, Render, Expo, Apple, Google and MyAnimeList.

## Apple

- [ ] Join the Apple Developer Program (paid yearly).
- [ ] Privacy policy URL: `https://YOUR-SERVER/privacy`
- [ ] Support URL: `https://YOUR-SERVER/support`
- [ ] App Privacy: the design supports "Data Not Collected", because requests are used
      only to answer the person and then dropped. Check your host's logs before you choose.
- [ ] Age rating: answer the questions with Mature shows turned ON, including sexual content
      and nudity in posters and descriptions. Expect 18+. Reread guideline 1.1.4 first.
- [ ] Look through the posters with Mature shows on. If any are too much for Apple, tighten
      `audience.py`, or release without the switch and add it later.
- [ ] Listing text and build commands are ready in `STORE_LISTING.md`.
- [ ] Screenshots: real app screens. Get permission before showing cover art in them,
      and don't show someone's real username.
- [ ] Don't put "MyAnimeList" in the app name, subtitle or keywords.
- [ ] Try it through TestFlight before you submit.

Notes for the reviewer, ready to paste:

> Next Cour recommends anime. No login is needed. To test: tap Agree and continue, tap
> any three posters, then tap Find my next anime. Swipe right to save or left for Not
> for me, or use the buttons. Tap Undo to go back, or Show all for a grid. You can also tap Use my MyAnimeList scores and
> enter a public username: [YOUR TEST USERNAME].
> Settings has a Mature shows switch. It is off by default and asks if the person is 18 or
> older. It adds ecchi titles from MyAnimeList. Explicit adult titles are never included.
> The person types in their own username, and we read only their public list through the
> official MyAnimeList API. We don't store it. To erase local data, open Settings.

## Google

- [ ] Open a Play Console account (one-time fee).
- [ ] New personal accounts must run a closed test with at least 12 people for 14 days in
      a row before release. Line them up early.
- [ ] Content rating and target audience: answer with Mature shows on, and choose 18 and over.
- [ ] Fill in Data safety. Usernames and favorites are sent over https, used only to
      answer the request, and not stored.

## Every release

- [ ] `pytest`, `npm test`, `npm run typecheck`, `npm run lint`
- [ ] `pip-audit -r server/requirements.txt` and `npm audit`
- [ ] Tell MyAnimeList about major changes.

`npm audit` currently lists 26 warnings (16 high). They trace back to four packages in
the build and test tools: glob, minimatch, parse5 and plist. None of the four is in the
finished iOS or Android bundle. Update Expo when fixes arrive. Don't run
`npm audit fix --force`, because it would downgrade Expo by several versions.
