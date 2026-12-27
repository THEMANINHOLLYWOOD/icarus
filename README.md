# Icarus

Icarus fell. He woke on Olympus. A story game in endless ASCII country: fly as the
phoenix, walk as the man, meet the gods (who are not always what they seem), and
share the world with everyone else who is playing.

**Play it:** https://justkeepflying.com

## Run it yourself

The whole game is one page, `index.html` (Three.js from a CDN, nothing to build to
run it), plus `audio.js`, `xr.js` and a few serverless routes in `api/`.

```bash
node dev-server.mjs
```

Then open http://localhost:8123. Without any keys the game plays fully, with
scripted gods and no shared world. To turn the rest on, put keys in `.env.local`
(it is git-ignored, never commit it):

| Variable | What it enables |
|---|---|
| `OPENAI_API_KEY` | gods who answer what you say; speech to text |
| `ELEVENLABS_API_KEY` | gods' voices |
| `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` | the shared world: other players, voice chat |
| `SUPABASE_SECRET_KEY` | saving marks in the shared world (server only) |
| `POSTHOG_KEY` | counting what people do (a PostHog project's public key; see below) |

The database schema is in `supabase/world.sql`.

What is deployed is the same code with its comments and spacing taken out, which is
about a quarter less to download: `node tools/build.mjs <folder>` does that to a copy
(it needs `esbuild`; nothing is renamed or rewritten, and the files here stay as written).

### The new world (being built)

All of Greece from real elevation, at mixed scales, beside the first world. The title screen has a door to it
(THE NEW WORLD) and a door back; so does the menu, and `?world=greece` on the address goes straight there. Inside it,
`/doors` (or "all the doors" in the menu) lists everything it holds and goes to any of it. It keeps a save of its own,
begun as a copy of the first world's, which is never written from there. It holds Crete and the
islands, the mainland with Athens and Olympus on Parnitha, Knossos built full size, the places of the myths,
the opening war, the waves of the dead, Talos, and the way out to the worlds of the faiths (see PLAYTEST.md).

- Its ground is height tiles under `world/greece/<build>/`, read by `world/greece.js`. The tiles are build
  output and are not in git: `python3 tools/terrain/build.py greece` makes the whole map (about 16 to 23 minutes;
  `slice` makes only Crete and the sea to Ikaria, about three). Python 3.9 or later with
  `tools/terrain/requirements.txt`; the first run downloads about 350 MB of elevation into
  `~/.cache/icarus-terrain`. A build is used once `world/greece/latest.json` names it (`--keep-latest`
  leaves that alone; `&gbuild=<name>` on the address tries another). The build tests the map and draws it
  into `world/greece/<build>/pictures/`. Every scale is a constant in `tools/terrain/config.py`.
- From the first world it has the flight with his father (first of all for a new player; `&flight=off` leaves it out), the
  Underworld under its sea, and the islands in the sky (their places are a list, `GR_ISLES`).
- It opens on a war he plays (the Titans out of Tartarus, the gods as great birds, six fronts over ten hours of
  night) and goes on into the book *The Age of Gods and Heroes* played chapter by chapter, with choices that change
  the story (the saga: design in `docs/superpowers/specs/2026-12-02-saga-design.md`, what the characters say back in
  `api/_saga.js`). `&saga=reset` starts it again, `&saga=off` leaves it out, `/threads` shows what was chosen,
  `/memory` the chapters.
- Its own files, loaded only there: `world/beasts.js` (the monsters' fights; `world/bodies.js` their bodies),
  `world/book.js` (the 57 chapters), `world/faiths.js` (the fourteen living worlds: their days, their people and what they say), `world/score.js` (the music; the pieces are in
  `music/score/`, made by `tools/score/`: `render.py all`, `render.py index`, then `check.py`). `index.html` hands them what
  they need in one place (section: the new world's own files) and goes on without any that is missing.
- The worlds of the faiths, out in space, are open to everyone since 26 December 2026; `&faiths=off` shuts the ten living ones.
- A deployed copy must carry `world/` (the module and the built tiles) or the switch does nothing.
- What the map is made from, and the credit that must ship with it, is in `DATA_SOURCES.md`.

### What is counted

With `POSTHOG_KEY` set, the live site sends events to PostHog through its own address (`/ph`): came in, started, first
flight, how far into the story, that a god was talked to (never what was said), joined others, left and after how long,
frames per second, errors. Never sent: anything said or typed, names, the travel code, pairing codes, what is in an
address after the question mark. No visit is recorded, nobody is identified or made a profile of, Do Not Track is kept
to, and in Europe nothing is kept on the device. Nothing is counted on localhost or a preview. It is one section of
`index.html` ("counting (PostHog)"); `ph-lib.js` is posthog-js 1.467.13 exactly as published (Apache 2.0).

## Controls

Space to jump and to beat your wings, hold to climb · WASD / mouse to steer ·
C cinematic camera · + photo camera (copies and downloads) · T chat · M map ·
Tab who's playing · B (or say "become a whale")
to take any shape · say "a fighter jet to help me" (or type `/conjure` anything) to call something into being that follows, fights and carries you · R (or blow into the mic, or say "blow") to leave a river of wind anyone can ride ·
Delete to respawn on Olympus. In the Underworld, Space burns back the dead. Almost everything can also be said out loud.
On phones: touch and tilt, two fingers to blow wind. Vision Pro: hand gestures and voice.

## Your agents live here too

Your coding agents can have a cabin by the water in your hamlet and build there while they work for you.

Claude Code and Codex, every session, with nothing asked of the agent itself:

```bash
curl -fsSL https://justkeepflying.com/connect.sh | sh
```

It asks your permission in the browser you play in, then adds background hooks that send one word for the kind
of work going on (writing, running, reading) and the name of the project folder, or only a number if you choose.
It never reads prompts, code or file names: [connect/hook.sh](connect/hook.sh) is the whole of it.
`sh ~/.icarus/install.sh remove` undoes it.

Any other agent that speaks MCP (the Claude apps, Cursor, and so on): add `https://justkeepflying.com/mcp` as a
connector and sign in when it asks. In the game, `/hamlet` lists your agents and marks the way to them.
The server side is [api/_mcp.js](api/_mcp.js) and [api/_oauth.js](api/_oauth.js).

## Contributing

Ideas, fixes and new things are welcome: open an issue, or fork the repo and send
a pull request. Keep changes small and focused, test them in the browser, and
describe what you changed and how you checked it.

## Licence

Code: MIT. Music, voices, sound effects, video and icons: all rights reserved,
included so the game runs. See [LICENSE](LICENSE) and [MEDIA-LICENSE.md](MEDIA-LICENSE.md).
