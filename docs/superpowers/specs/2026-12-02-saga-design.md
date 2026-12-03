# The saga: a playable campaign through Greek mythology (design)

2 December 2026. Source: Andres's book *The Age of Gods and Heroes* (36 chapters, Chaos to Ithaca) and his words:

> "i want the war to be a 2 hour long mission like titans are rising from the tartarus and you see gods ... fighting
> like massive beings ... the gods can be birds fighting the titans ... using their elements poseidon water zeus thunder
> etc, and the user just has to help out and can choose who to help. i want all these games to feel like until dawn
> their choices should affect the story, build out an entire campaign all walking them through mythology and can
> interact with everyone and talk and either just use the dialogue options we give them or talk and have interactive
> and new talks using eleven / ai so it can feel real and lived in."

## Why

Today the new world (`?world=greece`) opens with a one-minute film and then leaves the player flying with nothing to
do but find places. He wants a story the player is walked through, a war that feels like a war, and choices that
change what happens, the way they do in *Until Dawn*.

## Goals

- **The war:** a mission of about two hours. The Titans climb out of Tartarus and march on Olympus; the Twelve and
  Hades fight them as enormous birds, each with its element; the player helps where he chooses and cannot be
  everywhere.
- **The campaign:** after the war, the book played chapter by chapter at the real places on the map.
- **Choices that matter:** who he helps, what he says and what he decides change who lives, which god stands by him,
  which places burn, which version of a myth becomes true, and how it ends.
- **Talk to everyone:** every character in the story can be talked to, by picking one of the lines offered or by
  saying or typing anything; they answer in their own voice (the AI the gods already use, and ElevenLabs).

## Non-goals and anti-goals

- No change to the live world. Everything is in the new world (`?world=greece`) until Andres says switch.
- The hard parts of the myths (children killed, assaults, suicides, cannibal feasts) are told in captions, never
  played and never shown.
- A choice must never be fake: if two options lead to the same thing, one of them goes.
- The free flight, conjuring and the shared world stay as they are; the saga is a thread through them, not a cage.

## How it fits the game (my calls)

- **Who he is:** Icarus, woken on Olympus (the game's premise). The war is *now*: the morning after it is the world the
  map already shows (stone Titans, burnt country). The game's own lore says the Titans rise every age; this is the
  night they do.
- **The campaign is memory.** At dawn the Titans are turned to stone. One of them, Mnemosyne (Memory), asks for mercy.
  Spared, she becomes his guide and gives him the age before and after him; refused, her daughter Clio guides him
  instead, and holds it against him. In each memory he takes the part of the one the chapter is about.
- **Branches come from the myths themselves.** The book's own notes list where the old tellings disagree (Iphigenia
  sacrificed or saved, Helen at Troy or in Egypt, why Ariadne was left, how many pomegranate seeds). His choices
  decide which telling becomes true. A few choices go further than any ancient telling (Orpheus can bring Eurydice
  out if he never looks back); the Fates mark those threads as "a story the Greeks never told".
- **The threads.** Like *Until Dawn*'s butterfly effect: the Fates keep every choice that changed something. A screen
  (`/threads`, and in the menu) shows each thread, what it changed, and what is still to come of it.
- **Voices.** Story lines are spoken through the existing live path (`/api/tts`, ElevenLabs, two at a time). The
  monthly allowance is the limit: when it runs out, words show as text. Nothing is pre-recorded without his yes,
  since that spends credits.
- **Who fights in the war:** all Twelve and Hades, because in the game's present they all exist (the book's first war
  had only six; that one is a memory, told briefly in chapter 3).

## The war: "The night the Titans rose" (about two hours)

**Shape.** The night has ten hours. Each mission takes an hour. There are eighteen missions on six fronts plus three
Titans who can be talked to, so he can do about half of it: wherever he does not go, the front fights on without him
and loses ground. That is the choice: whom to help.

**Act I, the rising (about 15 min).** Night. The ground opens at the gates of the dead and the Titans climb out of
Tartarus, burning. Hermes finds him and takes him up to the House of the Twelve. The gods leave their bodies and rise
as great birds of their elements. Zeus asks where he will stand. The board of the fronts opens.

**Act II, the long night (about 90 min).** Each hour: the board (an ASCII map of the six fronts, each with its strength,
its gods and its Titans), he picks a front (tap, key or say it), a river of wind carries him there, and he plays one
of its missions while the gods fight around him. Then the hour turns and every front he left loses ground.

| Front | Gods (birds of) | Titans | Place | Missions |
|---|---|---|---|---|
| The sea | Poseidon (water), Aphrodite (foam, charm) | Oceanus, Tethys | Crete's north shore, Amnisos | turn the wave from Knossos; the serpents of the deep; Oceanus |
| The sky | Zeus (thunder), Apollo (sun) | Hyperion, Theia | over Olympus | carry the Cyclopes' bolts to Zeus; the blinding light; Hyperion |
| The forge | Hephaestus (fire), Hermes (wind) | Crius | Lemnos | hold the forge; arm the other fronts; Crius |
| The wilds | Demeter (growth), Artemis (moon), Dionysus (vine) | Coeus, Phoebe | the forests of the Peloponnese | put out the forests; bring the villages out; Phoebe's hounds |
| The city | Athena (owls, spear), Ares (war), Hera (sky, eyes) | Iapetus | Athens | hold the walls; take the people up the rock; Iapetus |
| The dead | Hades (darkness) | Kronos's vanguard | the gates of the dead | wake the Hundred-Handed; seal the chasm; hold the gate |

Three Titans do not fight; he can find them and talk: **Rhea** (the gods' mother, grieving at the Dikte cave),
**Themis** (justice, at Delphi), **Mnemosyne** (memory, at a spring). What he says changes what they do at dawn.

**What the fronts change.** A front that falls stays fallen: the sea → Knossos flooded and Poseidon resents him; the
sky → Zeus wounded, fewer bolts at dawn; the forge → no weapons for the others; the wilds → the forests stay burnt
across Greece; the city → Athens burns; the dead → more Titans rise at dawn. Each god he helps favours him (help,
gifts, how they talk to him for the rest of the game); each he leaves remembers.

**Act III, dawn (about 15 min).** Kronos climbs out last with whoever of the Titans still stands. The gods who can
still fight gather on Olympus (the ones he left may not come). He carries the last bolt; at sunrise Zeus's lightning
turns every Titan to stone where it stands. Mnemosyne asks for mercy. His answer opens the campaign.

## The campaign (each chapter: a scene, a task, a choice)

Every chapter opens with a short scene (camera, captions, voices; skippable), then he plays it at its place on the
map, then the next chapter is marked. Progress saves; any chapter can be replayed to pull a different thread.

| Ch | Chapter | He plays | The choice (a thread) |
|---|---|---|---|
| 1 | The First Silence | the light over the first dark, as the land comes up | — |
| 2 | The King Who Swallowed Tomorrow | carries the infant Zeus to the cave while Kronos hunts; the stone | Dikte or Ida |
| 3 | The War for Heaven | frees the Cyclopes and the Hundred-Handed; Typhon | plead for Atlas or not |
| 4 | The Houses of Olympus | as Hermes, drives Apollo's cattle backwards; finds Leto a place; the Python | confess or bluff Apollo |
| 5 | Fire in the Hands of Men | Mecone; flies the fire down in a fennel stalk; catches what flies out of the jar | which portion Zeus is shown |
| 6 | The Waters That Remembered | the flood: brings people to Deucalion's chest; the bones of the mother | (a riddle) |
| 7 | The Daughter Beneath the Earth | the torch search; Eleusis | how many seeds (the seasons) |
| 8 | The Bright and the Broken | Daphne's race; the discus | — |
| I | The Sun's Unsteady Course | drives the sun as Phaethon: too high freezes, too low burns | give the reins back (he lives) |
| 9 | The Eyes of Hera | as Hermes, past Argus's hundred eyes | — |
| 10 | The Bull and the Serpent | Cadmus: the cow, the dragon, the sown men | — |
| 11 | The Stranger in the Vines | the pirates' ship; Midas | Midas's wish |
| 12 | The Price of Looking Up | Arachne's contest; Sisyphus's stone | what Arachne weaves |
| 13 | The Singer at the Door of Death | the lyre for the hound; the climb out without looking back | (if he never looks: Eurydice lives) |
| 14 | The Child in the Chest | Perseus: the Graeae's eye, Medusa in the shield, Andromeda | — |
| 15 | The Lion's Son | the Nemean lion; the Hydra (burn the necks) | — |
| 16 | Twelve Doors | the birds, the stables, the Cretan bull, holding the sky, Cerberus | trick Atlas or not |
| 17 | The Shirt of Blood | Nessus at the river; the pyre | warn Deianira |
| 18 | The Boar, the Horse, and the Race | the hunt; Atalanta's race; Pegasus and the Chimera | fly Pegasus at Olympus |
| 19 | The One-Sandaled Man | carries Hera over the river; the Argo; the Harpies; the Clashing Rocks | — |
| 20 | The Golden Fleece | the bulls and sown men; the serpent; Talos | (told: Medea) |
| I | The City of the Olive | judges Athena and Poseidon | olive or spring (Athens's god) |
| 21 | The House of the Labyrinth | the thread and the Minotaur; the sail; his own fall | change the sail (Aegeus lives) |
| 22 | Athens and the Cost of Victory | the centaurs; the chairs in Hades | — |
| 23 | The Feast of Kings | Pelops's chariot race | bribe Myrtilus or race fair |
| 24 | The Man Who Solved the Riddle | the crossroads; the Sphinx (answer aloud); the witnesses | step aside at the crossroads |
| 25 | The Brothers at the Gate | the seven gates; Antigone | help bury Polynices |
| 26 | The Woman Everyone Claimed | the suitors' oath; the judgment of Paris | who gets the apple |
| 27 | The Wind at Aulis | the becalmed fleet; Philoctetes | Iphigenia saved or not (Artemis's favour) |
| 28 | Nine Years Under the Walls | the plain of Troy; Hector and Andromache | — |
| 29 | The Wrath of Achilles | the embassy; Patroclus in the armour | stop Patroclus at the walls |
| 30 | The Father at the Gates | Achilles and Hector; Priam through the camp | — |
| 31 | The Last Champions | Penthesilea, Memnon; the armour | Ajax or Odysseus |
| 32 | The Wooden Horse | Sinon's tale; Cassandra; the night | Helen at Troy or in Egypt |
| 33 | The Sea of Returns | the storms; Agamemnon comes home | warn him |
| 34 | The Trial of Blood | he sits on Athena's court | his vote |
| 35 | The Man Who Wanted Home | Nobody; the winds; Circe; the dead; the Sirens; Scylla or Charybdis; the cattle | shout his name; let the men eat |
| 36 | The Bow and the Olive Tree | the beggar; the bow; the bed | — |
| E | What Remains | the Fates read his threads back; the sky opens to the other worlds | — |

## The engine (what gets built once and used by every chapter)

- **Saga state** (`SAGA` in `index.html`, saved as `icarus.saga.v1`): where he is (act, hour, chapter, step), flags,
  favour per god, the threads.
- **Steps**: go, carry, defend, kill, rescue, talk, choose, survive, escort, keep still, don't look; each a small
  object with `start`, `tick`, `done`, `fail`.
- **Scenes**: the war film's shot system made general (camera from a to b, captions, lines spoken in a voice, events
  on cue), skippable.
- **Choices**: lines offered on screen with a timer, *Until Dawn* style (saying nothing is also an answer), or anything
  said or typed: the character answers in voice and the server says which offer (if any) it meant. Uses `/api/god`
  with a `scene` field; characters who are not gods get personas beside the others in `api/_gods.js`.
- **War pieces**: the Titans as fighting giants (rising, walking, hurling, sweeping, falling; health over their heads);
  the gods as enormous birds of their elements (thunder, water, sun, moon arrows, owls and spears, molten fire, wind,
  vines, charm, darkness); the board of fronts; the night clock.

## Order of work

1. Engine (state, steps, scenes, choices, threads), then the war, then a preview for him.
2. Books I to V in order, a preview after each book.
3. Each piece is tested silently (headless, muted) at desktop and phone size before it is pushed.

## Left to the builder

Exact numbers (health, damage, how fast fronts fall), camera shots, the words of captions and lines (drawn from the
book, shortened), which missions are cut if one does not play well.
