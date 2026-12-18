# Otto

Otto is a free, offline-first desktop agent that plans first and works one
step at a time. You give it a big project in your own words, it makes a
short plan, and it checks with you before each step. Nothing happens
without you seeing it first.

It is one team of seven bots: **Otto** (in charge), **Wren** (sorts things),
**Flint** (builds things), **Sage** (reads things and tells you how they
work), **Atlas** (plans things out step by step), **Milo** (everyday help),
**Nova** (code, explained first). They share one chat, one memory, one
routine list, and one memory graph.

## Try it right now — no install

Open `app.html` in any browser. That is the whole app: one file, no
server, no account, no sign-up, no key needed. It works offline. Your
chats, memories and routines stay on your own machine (your browser's
local storage). Pick a look in Settings — Jetchat, Mocha, Chunky, Glass
or mdui — and it stays picked.

## What it does

- **Plans first.** Big project → short plan → Otto asks before each step.
  You can say "not yet", skip a step, or change the plan.
- **Memory.** Notes with groups (Memories / Resources / Skills), tiers,
  expiry and archive. Otto offers to save what it learns, and only saves
  it if you say yes. Notes can have tags, and a voice memo saves as a
  note too.
- **Memory graph.** Everything Otto knows, as a map you can drag, pan and
  zoom, with a search box that works.
- **Routines.** Jobs that run on their own while the app is open (morning
  digest, bins reminder). Teach one by describing it once.
- **Skills.** A library of 30 skills (`/` in chat, or the Plugins view),
  including a Socratic tutor (`/tutor`) and a visual explainer
  (`/anatomy`) that draws how things work. Skills never fire on their own.
- **Reverse Engineer.** Paste a repo link and Otto reads it and reports
  what it found, what it guessed, and what it does not know.
- **Dashboard, Library, Search.** Dashboard is home: your crew at a
  glance. Library keeps pages, links and files from your chats. Search
  finds bots, memories, routines, messages and links.
- **Voice (phone only, off by default).** Otto can speak replies and
  listen when you tap the mic. It never speaks or listens unasked, and
  it never speaks on the PC version.
- **Brain.** Three modes in Settings: Offline (default — notes only, no
  network), PC brain (your own PC runs a local model through the nanobot
  gateway), Online (your own key — not set up yet in this version).
  Otto always says plainly which one it is using.

## Safety — the parts that matter

- **Approval cards.** Otto asks before it does a step, saves a learning,
  or runs a PC command. You can always say no.
- **Stop everything.** The Stop button really stops everything — timers,
  queued replies, the brain, speech, listening.
- **Backups and rollback.** Otto saves a copy before it changes its own
  code, falls back to the last good version if a new one fails to start,
  and keeps one frozen copy it can never touch. Your phone only gets a
  new version after it has proven good on the PC.
- **No secrets in the app.** Otto never writes an online key or a PC
  token into your saved notes. The PC brain token lives in your nanobot
  config on your PC — in this repo the app ships with
  `__YOUR_NANOBOT_TOKEN__` as a placeholder. Put your own token in
  `app.html` (line: `var NANOBOT_TOKEN = ...`) and never share that file.

## Phone (Android) and PC (Windows)

- **Android:** `android/` is a thin WebView wrapper. Build it with
  `./android/build.sh` (needs JDK 21 + Android SDK, build-tools 35.0.0,
  platform-34, and your own keystore — the release keystore is never in
  this repo). Package `com.otto.app`, version 0.2-android. See
  `android/README.md`.
- **Windows:** `desktop/` is an Electron shell. `npm install` then
  `npm run package-win` makes the Windows package. It just opens
  `app.html` — fully offline.
- **PC brain:** `pc-daemon/` runs commands on your PC for Otto
  (token-guarded, approval first) and builds the real knowledge graph.
  The brain itself is [nanobot](https://github.com/nanobot-ai/nanobot)
  (MIT) with a local model — see `pc-daemon/README.md`.

## Skills on disk

`skills/` holds the skill packs the app's library is built from:
mattpocock/skills (MIT), janestreet/agent_skills (MIT), anatomy (MIT),
REA (MIT), vovy (MIT), Scientific Agent Skills (MIT), Understand-Anything
(MIT), markitdown (MIT). Full list with links in `ATTRIBUTION.md`. The
phone only carries the short plain-words versions; the full packs live
here for the PC.

## What is NOT in here (honest list)

- Streaming replies (replies appear whole, not bit by bit).
- Custom bots, in-app Calendar / Contacts / Clock, pinned chats,
  @mentions, group creation — the merged app has one shared "All seven"
  log instead of Astra's group system.
- Online mode with a key, PC-exec ask/always/never, notifications —
  waiting on the PC daemon being installed.
- Real storage numbers — the Storage view shows honestly-labelled
  samples until the storage helper is on your PC.
- Screenshots and the built APK — the repo is source only. (They come
  with the first release.)

## Licence

MIT — see `LICENSE`. Parts built on other people's work are listed in
`ATTRIBUTION.md` with their licences. Nothing in here is copied from
Grok Bot or any closed app — the ideas were studied, the code is our own.
