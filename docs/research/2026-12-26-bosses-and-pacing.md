# Bosses and pacing: what the best games do, and rules for ours

26 December 2026. Web research and reading of the code; nothing was run or play-tested.

How to read it: **a claim with a link is sourced. Anything marked OURS is my recommendation**, worked out from the
sourced numbers, and needs tuning by hand. A dagger (†) means I saw the source only as a search extract, not the full
page. What I could not find is listed at the end, so nobody quotes it as fact.

## 0. Where the game stands (read in `index.html`, the saga sections, today's copy)

| Found | Why it matters |
|---|---|
| `sgBeastTick`: the bite fires when he is near, every 1.3 s, with **no wind-up** | he cannot learn it or answer it; it reads as random loss |
| The glowing place is **always open**, always in the same spot on the body, and counts again every **0.7 s without leaving it** (on foot, standing in it is enough) | on paper a 5-hit boss can fall in about 3 s to someone who stays in the glow |
| Every beast does the same: turn toward him, close in, bite; some throw rocks; Medusa has eyes, the Hydra regrows | 17 beasts, about 3 different fights |
| No phases: nothing changes between the first hit and the last | no middle, no peak |
| In a memory, a failed step says "IT WENT ANOTHER WAY" and **goes on to the next step** (`sgStepEnd`) | losing costs nothing and teaches nothing |
| Across the chapters the steps used are about 26 choices, 17 beasts, 5 each of rings, hold and carry, 1 to 3 of the rest | the verbs exist (15 of them); they are hardly combined |

The first four rows are cheap to fix and would change every fight at once.

---

## 1. What the best boss fights do

### Rules, with the evidence

1. **Each boss has its own way to be beaten.** Shadow of the Colossus planned 48 colossi, went to 24, then 16, and dropped
   those beaten by similar means; arena and creature were changed together when tests failed
   (https://glitterberri.com/extended-developer-interview/making-of-the-colossi/).
   *OURS: if two of our bosses can be described by the same sentence, merge them or change one.*
2. **Ask what the boss makes the player do**, not what the boss can do. That was the key question for God of War's Valkyries;
   every attack has an answer, and the first Valkyrie has only 3 damaging attacks where the last has over 25
   (https://blog.playstation.com/2019/02/01/how-santa-monica-studio-created-god-of-wars-greatest-challenge/).
3. **One attack, one pose, one answer.** Arms held level means block, arms raised means dodge (same source). In the first Baldur
   fight a ground shockwave is sidestepped, a punch combo blocked, a leap rolled away from
   (https://blog.playstation.com/2018/08/16/fighting-a-god-behind-the-scenes-of-god-of-wars-first-boss-battle/).
4. **Code by the reaction it asks for.** Returnal's Hyperion: green shots are scattered (low demand), orange are slow and take up
   space (medium), blue are aimed at you (high); every pattern had to be proved beatable without damage
   (https://blog.playstation.com/2021/05/28/returnal-the-making-of-that-unforgettable-hyperion-fight/).
5. **Music is part of the fight.** In the same fight the tune is heard far off and leads him there, each phase adds percussion and
   harmony, and near the end of a phase the boss plays the organ to launch new attacks (same source).
6. **Test one thing at a time; put a rest between phases; let the last stretch be easier than the peak.** Itay Keren's GDC talk
   "Boss Up": random attacks feel helpless, always leave a safe place, show progress even after failure, never pad
   (Chinese write-up of the talk: https://www.gcores.com/articles/103804). Studio MDHR likewise makes a Cuphead boss's final
   phase neither the longest nor the hardest (https://gameinformer.com/feature/2022/12/27/how-studio-mdhr-builds-a-cuphead-boss).
7. **Eight beats:** build-up, reveal, business as usual, escalation, midpoint turn, all-out, kill, victory
   (https://www.gamedeveloper.com/design/boss-battle-design-and-structure).
8. **Safe to survive, hard to win.** Titan Souls: easy to survive if you only survive, hard to land the kill, most danger during
   the kill window; very little randomness
   (https://gamedeveloper.com/design/game-design-deep-dive-one-hit-kills-in-i-titan-souls-i-).
9. **Show its state in its body.** Monster Hunter shows no health bar; a badly hurt monster limps home
   (https://www.gamesradar.com/we-were-beginners-when-it-came-to-online-games-the-making-of-monster-hunter †).
10. **It must come for him.** A giant that waits, or is only scenery to dodge, stops being frightening
    (https://www.gamedeveloper.com/design/big-and-scary).
11. **Pressure can be a second meter.** Sekiro's posture fills until it breaks, whatever health is left; two words led the
    design, "intensity" and "dynamism" (https://www.redbull.com/in-en/sekiro-shadows-die-twice-interview †).
12. **Bosses that move as well as attack.** Team Cherry say Hollow Knight's bosses chose attacks by where you stood; Silksong's
    choose attack *and* movement
    (https://www.gamesradar.com/games/platformer/compared-to-hollow-knight-silksong-reworked-how-the-bosses-pick-their-attacks-and-suddenly-i-realize-why-i-got-crushed-so-often †).
13. **The run-up is part of it.** Furi puts a walk of 3 to 4 minutes with no enemies between fights, for story and tension
    (https://www.gamedeveloper.com/design/furi-some-tough-design-decisions-striving-to-make-a-memorable-game).
14. **Escapes are fights too, and can be too hard.** Ori's flood escape from the Ginso Tree stopped some players for good
    (https://www.pressreader.com/australia/edge/20161013/283407716237477 †). Checkpoint them.
15. **Few people can build many bosses** if attacks are modules of telegraph, attack, recovery that chain and are retuned per boss
    and phase. Psychonauts 2 did this late, with a very small team
    (https://www.gamedeveloper.com/marketing/using-a-modular-system-of-maneuvers-to-design-i-psychonauts-2-i-s-boss-fights-in-a-hurry).

### Numbers

| Thing | What designers or measurements give | OURS |
|---|---|---|
| Reaction | about 100 ms to see, 70 to decide, 70 to act (https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3); 400 to 500 ms when choosing between 2 or 3 things (https://www.engadget.com/2013/09/11/the-art-of-wushu-the-limits-of-human-reaction-time/) | plan for 0.5 s + 0.1 s of browser delay |
| Telegraph | Dark Souls 3 gives at least 340 ms from signal to end of attack (same Dark Souls article); a combat designer puts the best wind-up at **1 to 1.5 s**, and past 2 s people count instead of feel (https://gamedeveloper.com/design/opinion-boss-design---tips-from-a-combat-designer) | **0.6 s + (danger radius ÷ his sideways speed)**, never under 0.9 s or over 2 s; +0.2 s on touch |
| Window to hurt it | at least one full combo, plus the time to get there (same combat designer) | **(distance ÷ his speed) + 1 s**: from 150 units at 60 a second, 3.5 s |
| Attacks at once | Dark Souls bosses have at least 5 available, more in later phases (https://gamedeveloper.com/design/the-impact-of-dark-souls-on-boss-design) | 3 in phase 1, 4 to 5 in phase 2, 5 to 6 in phase 3; one new one per phase, shown alone first |
| Phases | Baldur 3 (link above); that Cuphead boss 3 (link above) | 2 for a chapter boss, 3 for the great ones |
| Length | that Cuphead boss, under 2 minutes (link above); a good player should take about half the expected time and a struggling one not four times it (https://gamedeveloper.com/design/video-game-boss-design-for-shmups); Kid Icarus: Uprising's air battles run 5 minutes with the scene always changing (https://iwataasks.nintendo.com/interviews/3ds/kidicarus/0/5) | chapter boss 2 to 4 min; Typhon and Kronos 6 to 8, with a checkpoint at each phase |
| Hit-stop | Celeste freezes 50 ms on a dash, 100 ms on a blast (`Celeste.Freeze`: https://raw.githubusercontent.com/NoelFB/Celeste/master/Source/Player/Player.cs); Street Fighter gives 8, 12, 16 frames for light, medium, heavy, about 130, 200, 270 ms (https://game.capcom.com/cfn/sfv/column/131545?lang=en †) | graze 0; hit 60 to 80 ms; weak place 100 to 120; phase break 200; never over 250 |
| Hit-stop with others about | Sakurai keeps it shorter when a third player can act, freezes both sides equally, and caps it (https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/); shake the one who was hit, less and less (https://www.gonintendo.com/contents/13581-sakurai-s-latest-game-dev-video-features-8-hit-stop-techniques †) | freeze only the picture of him and the boss on his own screen; never the world, the network or the music |
| Help without insult | Hades' God Mode: 20% less damage, +2% for each death, up to 80%; to buy "more time to study" (https://inverse.com/gaming/hades-god-mode-interview †) | after each loss on the same boss: +0.1 s telegraph and +8% guard, three times at most; say so in the settings, not in the fight |
| Losing | The Pathless throws you out of the arena on the third hit and gives the boss some health back; time is never reset (https://www.pcgamer.com/the-pathless-is-a-gorgeous-game-of-exploration-in-a-world-of-myth-and-corruption †) | fire out: he falls, relights at the arena's edge within 5 s; the boss keeps its phase and regains a third of that phase |

---

## 2. A flying player against a giant

**What works, from the few games that do it**

- **Position is the fight.** Panzer Dragoon Saga cuts the space round an enemy into four quarters; a radar shows safe, neutral and
  dangerous; weak points are often in the dangerous one, and enemies change their pattern several times a fight
  (https://www.hardcoregaming101.net/panzer-dragoon-saga/).
- **The body is the weapon.** Tears of the Kingdom's Colgera can be beaten with no weapon at all, by diving through its three weak
  places; in the second phase they grow back and tornadoes appear (https://www.pcinvasion.com/?p=365959 †,
  https://zelda.fandom.com/wiki/Colgera †). This is the nearest thing to our "fly through it", and it works because reaching the
  place is the task.
- **Air, then ground, then boss** is Kid Icarus: Uprising's chapter, about one part air to three parts ground; flight lasts at most
  five minutes (https://www.zeldadungeon.net/?p=2527 †). A bird that becomes a man in the middle of a fight is our own version.
- **A giant on a path is cheap and strong.** Fe's deer colossus is one long walking loop with the level shaped round its feet;
  using existing climbing was better than new mechanics
  (https://gamedeveloper.com/design/building-a-set-piece-on-a-budget-designing-i-fe-i-s-deer-colossus).
- **Slow after-motion says size.** Weta: the ripple after a giant stops should unfold slowly
  (https://www.vfxvoice.com/weta-digital-gives-weight-to-the-giant-monsters-of-rampage/ †).

**Keeping it in frame**

- Flight needs its own camera; the player's hand always beats the automatic camera; if the point of interest is far, turn toward it
  rather than pulling back; cap how far he can drift from the centre; sudden FOV changes and shake make people sick (John Nesky's
  50 camera mistakes, Russian summary: https://skillbox.ru/media/gamedev/50-principov-vazhnyh-dlya-sozdaniya-horoshey-igrovoy-kamery/).
- Shadow of the Colossus looks at the colossus for as long as a button is held
  (https://kotaku.com/the-first-shadow-of-the-colossus-fight-is-a-masterpiece-1746770936 †).
- A camera too high flattens a boss, too low hides distance
  (https://subscription.packtpub.com/book/game-development/9781118877166/27/ch27lvl1sec22/size-matters †).
- *OURS:* aim at a point 35% of the way from him to its chest. Far off, its whole body fills 50 to 70% of the height. Close in, let it
  overflow: that is where size is felt. Hold a key (or a second thumb) to look at it. The camera sits a little below him when it
  towers, above him when it is in the sea. When it is off screen: an arrow at the edge in the attack's own shape, and its sound from
  that side. Two seconds without his hand on the camera before it helps.

**Ending the orbit** *(circling works because a boss turns too slowly and the room is an open circle:
https://giantbomb.com/wiki/Concepts/Circle_Strafing †. The remedies are OURS)*

1. The weak place is **shut** until an attack is answered, and which side opens depends on which attack it was.
2. **Throws lead him.** A rock goes where he will be if he keeps turning; changing direction is the answer.
3. **The tail holds the rear**, as in the Panzer Dragoon quarters: each quarter has its own danger.
4. **Height counts.** Sweeps are passed over or under, shockwaves from above, breath from behind the head.
5. **It notices.** After 4 s of circling one way, the next attack is a sweep against that direction.
6. **It travels.** At least one phase is a chase or an escape, with a front and a back.
7. **One phase takes the wings away** (wet, dark, cave, no fire allowed) and makes him a man.

---

## 3. The monsters

### The shared kit (OURS)

Nine attacks, each with one shape drawn in the air, one sound, one answer. Shape, not colour, carries the meaning. Build them once,
retune per boss. Times are the wind-up.

| Code | Attack | Drawn as | Wind-up | Answer |
|---|---|---|---|---|
| SWEEP | a limb across the sky | an arc, filling along its path; the body leans the other way first | 1.2 s | over or under |
| SLAM | from above | a disc on the ground, filling inward | 1.4 s | leave the disc |
| RING | the wave after a slam | an expanding circle | follows a slam | climb, or jump |
| THROW | rock or tree | it tears it loose (1 s), then a cross where it will land | 1.2 s + 1.5 s in the air | change direction |
| BREATH | cone from a mouth | light climbs belly to throat | 1.5 s, lasts 2.5 | get behind the head |
| LUNGE | bite or charge | a straight line from its eyes; the head coils back | 1.0 s | hold, then sidestep: it hits the land |
| PULL | sucking in | a spiral | 1.5 s | boost out, or let go and glide |
| GAZE | a look | an eye outline opening | 1.5 s | turn the camera, or go still |
| BROOD | small ones | dots breaking off | 1.0 s | nova clears them |

An answered LUNGE, SLAM or THROW opens the weak place. An ignored one does not.

### Each monster

Myth lines were checked against the translations linked. Phases and attacks are OURS.

**Typhon.** *Myth:* a hundred snake heads, fire from the eyes, and voices: speech of gods, bull, lion, whelps, hissing (Hesiod,
Theogony 820-880, https://www.theoi.com/Text/HesiodTheogony.html). He cuts out Zeus's sinews and hides them in the Corycian cave
guarded by Delphyne; Hermes and Aegipan steal them back; the mountains he throws are turned on him by thunder; Etna is dropped on
him (Apollodorus 1.6.3, https://www.theoi.com/Text/Apollodorus1.html).
*Mechanic:* **each voice is an attack**; learn the voices and you can fight him in the dark.
- P1, the voices: bull = LUNGE, lion = BREATH, whelps = three quick bites, hiss = SWEEP low over the sea. Burn three heads.
- P2, the sinews: he tears the fire out of the bird. On foot, in the cave, past Delphyne (GAZE; go still), and carry it out.
- P3, the mountains: he lifts a peak (THROW, 2 s). Nova as it leaves his hands sends it back. Three; the third is Etna.

**Python.** *Myth:* one strong arrow, long writhing, then the sun rots her (Homeric Hymn to Apollo 300-374,
https://www.theoi.com/Text/HomericHymns1.html); in Ovid, countless arrows, the quiver nearly empty (Metamorphoses 1.438-451,
https://www.theoi.com/Text/OvidMetamorphoses1.html).
*Mechanic:* **the sun is the weapon**; only what lies in sunlight can be hurt.
- P1, the chasm: she strikes out of the smoke; the smoke bulges first (LUNGE). Survive, and draw her out.
- P2, the light: fly the sunlit slope so her length follows; lit coils crack and glow. SWEEP by the tail, SLAM by a coil.
- P3, the writhing: one run along the whole body, tail to head, while it thrashes.

**The dragon of Ares.** *Myth:* a boulder bounces off the scales, a javelin finds the spine, a lance in the jaws drives it back until
it is pinned to an oak; then the teeth are sown (Ovid, Met. 3.28-130, https://www.theoi.com/Text/OvidMetamorphoses3.html). Stones
thrown among the sown men make them fight each other; five live (Apollodorus 3.4.1, https://www.theoi.com/Text/Apollodorus3.html).
*Mechanic:* **a pushing match**, not a hit count.
- P1, the scales: nothing works but the spine, bared after a missed LUNGE. BREATH here is a low cloud: go above it.
- P2, the push: when the mouth opens (BREATH wind-up) boost into it and hold; it gives ground toward the oak. Turn away and it takes it back.
- P3, the sown men, on foot: too many to fight. Throw one stone into the middle and stay out of it.

**Argus.** *Myth:* a hundred eyes, two resting at a time; Hermes lulls him with reed pipes and a story, seals the sleep with his wand,
then strikes (Ovid, Met. 1.622-723, link above). Apollodorus 2.1.3 has him killed with a stone
(https://www.theoi.com/Text/Apollodorus2.html).
*Mechanic:* **lull, not hurt**. Speed wakes him.
- P1, the watch: GAZE beams from the open eyes; the two shut ones drift, and make a blind lane.
- P2, the pipes: glide slowly along each row, in time with the tune; a finished row closes. A boost or nova reopens one.
- P3, the last eye: one left open, following him. Go behind, land, walk, strike once. His hand SLAMs if he hears running.

**Medusa.** *Myth:* taken asleep, looked at only in a bronze shield; afterwards the other Gorgons chase, and the cap of Hades hides him
(Apollodorus 2.4.2-3, link above; Ovid, Met. 4.765-803, https://www.theoi.com/Text/OvidMetamorphoses4.html).
*Mechanic:* **fight what you may only see mirrored.** Still water and the shield show her; the straight look turns him to stone.
- P1, the garden of statues, on foot: three sleepers breathing; stop when a breath stops.
- P2, the mirror: she wakes. GAZE on a rhythm; snakes LUNGE at sound. Find her in the reflection and strike with the camera turned away.
- P3, the sisters: an escape. Gliding, the cap hides him; boosting shows him. SWEEP and LUNGE from behind, heard before seen.

**Cetus.** *Myth:* it attacks Perseus's shadow on the water; he stabs the right shoulder, back and ribs; spray soaks his wings; he
stands on a rock to finish it (Ovid, Met. 4.706-739, link above).
*Mechanic:* **his shadow is the bait.**
- P1, the shadow: it LUNGEs at the shadow, not at him. Lay it on the rocks; it beaches and the shoulder opens.
- P2, wet wings: breaches (the sea domes for 1.5 s) and tail SLAMs throw spray; each soaking makes him heavier until sun or nova dries him.
- P3, the rock: wings gone, on foot on a rock that waves cover. Three thrusts between waves, with Andromeda calling them.

**The Nemean Lion.** *Myth:* the arrow fails; he follows it to a cave with two mouths, blocks one, goes in by the other and throttles it
(Apollodorus 2.5.1, link above). It lashes its tail, arches and springs; the club breaks on its head and stuns it (Theocritus,
Idyll 25, https://theoi.com/Text/TheocritusIdylls4.html).
*Mechanic:* **nothing cuts it, so take away its room.**
- P1, the plain: every hit rings off; the tail counts three lashes, then LUNGE. A dodge onto rock stuns it.
- P2, the two mouths: drive it in with fire, bring a boulder down on one mouth, on a clock.
- P3, inside, on foot, dark: get behind and hold on; steer against its throws. Holding is one button held, never mashing.

**The Hydra.** *Myth:* burning arrows force it out; two heads grow for each one smashed; a crab bites; Iolaus burns the stumps; the
deathless middle head goes under a rock (Apollodorus 2.5.2, link above).
*Mechanic:* **he sets his own difficulty**: every head is an attack, so careless cuts make it worse.
- P1, the marsh: burn the reeds to bring it out. Three heads, three attacks, one after another.
- P2, cut and burn: after a cut, 4 s to burn; a friend (or Iolaus) can do it. Missed: two heads, up to nine. The crab (SLAM) goes for him if he stands.
- P3, the deathless head: it cannot die. Pin the neck, drop the rock.

**The Cretan Bull.** *Myth:* Heracles catches it (Apollodorus 2.5.7, link above) and crosses the sea on its back (Diodorus 4.13.4,
https://www.theoi.com/Text/DiodorusSiculus4A.html).
*Mechanic:* **not a kill, a ride.**
- P1, the ring at Knossos: it paws three times, then LUNGE; make it hit a wall (three walls; each fall opens a new part of the court).
- P2, the back: land on it and stay on; lean against each buck, shown by which shoulder drops.
- P3, the crossing: steer it over the waves to the mainland; jump swells, dodge rocks. No danger of dying: this is the release.

**Cerberus.** *Myth:* Hades allows it only without weapons; Heracles holds the neck while the dragon tail bites (Apollodorus 2.5.12, link
above). Orpheus's song leaves the three mouths open (Virgil, Georgics 4.483, https://www.theoi.com/Text/VirgilGeorgics2.html); the
Sibyl throws a drugged honey cake (Aeneid 6.417-425, https://www.theoi.com/Text/VirgilAeneid6.html).
*Mechanic:* **no fire at all.** Three heads, three needs.
- P1, three heads: one listens (sing or glide in time), one is hungry (carry the cake), one only watches (GAZE; go still). While one is calm the others are not.
- P2, the grip, on foot: hold on; the tail strikes (LUNGE from behind, heard). Letting go loses ground, not life.
- P3, the way up: lead him; he pulls toward every shade he smells. The only leash is walking slowly.

**The Calydonian Boar.** *Myth:* it breaks trees and scatters dogs; spears strike trees and miss; Nestor vaults into a tree; Atalanta
draws first blood; Ancaeus boasts and dies; Meleager kills it, and the hide starts a feud (Ovid, Met. 8.260-444,
https://www.theoi.com/Text/OvidMetamorphoses8.html; Apollodorus 1.8.2-3, link above).
*Mechanic:* **a hunt with others**; he drives, they strike.
- P1, the marsh: find it by moving reeds; drive it into the nets by flying the open side.
- P2, the wood: LUNGE fells trees and changes the arena; lure it so a named hunter gets a clear throw. Pull Ancaeus out, or don't.
- P3, at bay: the marked place under the ear; he keeps it turning, Meleager throws. Choice: who drew first blood.

**The Chimera.** *Myth:* lion before, serpent behind, goat in the middle breathing fire (Iliad 6.179-183,
https://www.theoi.com/Text/HomerIliad6.html); shot from above on Pegasus (Apollodorus 2.3.1-2, link above). A lead-tipped lance
melting in its throat is a later version (told on https://www.theoi.com/Ther/Khimaira.html; I did not find the ancient passage).
*Mechanic:* **three animals, three heights.**
- P1, the heights: lion LUNGEs low, goat BREATHes in the middle, serpent SWEEPs behind and above. The free height moves.
- P2, the lead: fetch it, and fly it in as the goat breathes *in*. Early or late, he must circle back.
- P3, choking: fire goes everywhere in bursts with gaps; one dive from straight above.

**Talos.** *Myth:* strides round Crete three times a day; breaks rocks off the cliffs to keep ships away; one vein at the ankle; Medea
bewitches him, he grazes it, and the ichor runs out like melted lead (Apollonius, Argonautica 4.1638-1688,
https://www.theoi.com/Text/ApolloniusRhodius4.html); in another version she draws the nail (Apollodorus 1.9.26, link above).
*Mechanic:* **a giant who never stops walking.** The fight follows his route, not him.
- P1, the ship: THROWs at the Argo; knock them down, or lead them wide.
- P2, the stride: low along the shore, in at the ankle as the foot lands (SLAM, then RING). Each good pass turns the nail once. Three.
- P3, the fall: he sways, slowly. Fly out from under him along the shadow, 8 s.

**The Minotaur.** *Myth:* the thread is tied to the door; he is in the innermost part and is killed with bare fists (Apollodorus,
Epitome 1.7-9, https://www.theoi.com/Text/ApollodorusE.html; the maze that nearly beat its maker, Ovid, Met. 8.152-182, link above).
*Mechanic:* **no sky.** On foot, by ear and thread.
- P1, the way in: a set length of thread; his breathing tells the direction; dead ends cost thread.
- P2, the middle: LUNGE into pillars; every pillar broken darkens the room. He opens when he has hit stone. Fists.
- P3, the way out: his light is nearly gone; follow the thread with the young people behind him, at their pace.

**The Sphinx.** *Myth:* one riddle; each failure is a Theban eaten; answered, she throws herself from the citadel (Apollodorus 3.5.8,
link above).
*Mechanic:* **the answer is the attack.**
- P1, the wall: she asks from the air; wing-wind (PULL) and claws (SWEEP) while he looks for the thing the riddle means and flies to it.
- P2, faster: two riddles, a wrong object for each; every wrong one costs a Theban, whose name is said.
- P3, the last riddle, landed, in silence, aloud or typed. Then she falls. Choice: catch her, or not.

**Polyphemus.** *Myth:* a door stone 22 wagons could not move; strong wine; "Nobody"; the heated olive stake; men under the rams while he
feels the backs; rocks thrown at a voice (Odyssey 9.231-542, https://www.theoi.com/Text/HomerOdyssey9.html).
*Mechanic:* **seen, then heard.** First hide from his eye; after the stake, from his ears.
- P1, the cave: GAZE; keep behind the flock. Fill his cup three times when he looks away.
- P2, the stake: heat it until it glows, then line it up with the men on his breathing. One try per breath.
- P3, blind: he SLAMs at any noise. Hang under the ram, silent. At sea, boost and speech draw THROWs. Choice: shout the name.

**Scylla and Charybdis.** *Myth:* six necks, one man each; Circe says do not arm, row past, call on Crataiis; Charybdis sucks down three
times a day; he hangs from the fig tree until the timbers come up (Odyssey 12.73-126, 222-259, 426-446,
https://www.theoi.com/Text/HomerOdyssey12.html).
*Mechanic:* **a passage, not a fight.** Stopping to fight is the trap.
- P1, the choice of side, seen from above before the ship enters.
- P2, Scylla: six LUNGEs from the cliff, one after another, each with a name on it. He can save those he reaches. Turn to fight and she comes a second time.
- P3, Charybdis: PULL with the whole sea tilting; as a man, hold the fig branch; let go when the mast comes up.

**Kronos.** *Myth:* the sickle from ambush (Theogony 154-182); he swallows his children, and a stone in place of Zeus (453-500); the
Hundred-Handed throw three hundred rocks (713-717), all at the Hesiod link above; a drug makes him give them back, and the war lasts ten
years (Apollodorus 1.2.1, link above).
*Mechanic:* **he swallows, and what he swallows makes him stronger.** So choose what he swallows.
- P1, the sickle: SWEEPs that cross the whole sky; the safe side is inside the arc, near him. The blade sticks in the mountain: open.
- P2, the swallowing: PULL. A god-bird is taken and he uses its element. Fly the wrapped stone in, or be swallowed and free them from inside. Gods he helped in the war come out first.
- P3, dawn: he marks targets by flying to them; the Hundred-Handed throw where he marked. Last bolt, sunrise, stone.

---

## 4. Chapters and tasks

**The shape.** Nintendo's Hayashida teaches one mechanic a level in four steps: learn it, use it in a harder place, be surprised by it, show
mastery (https://www.nintendolife.com/news/2012/04/super_mario_3d_land_director_shares_level_design_inspirations).
Left 4 Dead builds until a peak, holds it 3 to 5 seconds, then gives 30 to 45 seconds of quiet
(https://www.readkong.com/page/the-ai-systems-of-left-4-dead-michael-booth-valve-9664541).

*OURS, a chapter of 6 to 10 minutes:*

| Beat | Length | What |
|---|---|---|
| Arrive | 30-45 s | fly in; the place, the sound, the giant far off |
| 1 Learn | 45-90 s | one verb, nobody hunting him |
| 2 Develop | 60-120 s | the same verb with one pressure |
| Rest | 30-45 s | talk, glide, walk; no timer |
| 3 Twist | 60-120 s | the verb turned round, or joined to a second |
| 4 Peak | 2-4 min | the boss, the race, the escape; uses the verb of step 1 |
| 5 Choice and answer | 30-60 s | the choice, then its first consequence **shown** before the chapter ends |

**Not repeating with fifteen verbs.** We have: go, touch, carry, rescue, hold, bring down, rings, put out, beast, keep still, don't look, race,
riddle, ask, watch. Cross each with a twist and there are over a hundred tasks:

- *weight* (what he carries slows him) · *hunted* · *dark* · *silent* · *backwards* · *the target moves* · *shared* (needs a second person or a god) ·
  *only on foot* · *only one try* · *he is the bait*

Rules: no verb is the main one twice in three chapters; never two tasks running in the same posture (air, foot, still, talk); at least one on
foot and one in the air; one task a chapter that could only be in that myth.

| Chapter | Five tasks |
|---|---|
| The King Who Swallowed | carry the child low, *silent* → keep still → bring the Kouretes to clash shields (*shared*, covers the cry) → wrap the stone, fly it into his hands → Dikte or Ida |
| The Singer at the Door | sing past Cerberus → walk through shades who ask for news → plead, in his own words → don't look back, her steps stopping twice → the last ten paces |
| The Child in the Chest | steal the eye *as it passes between hands* → garden of statues → Medusa → escape under the cap → Andromeda's shadow fight |
| Twelve Doors | drive the birds → turn the river → the bull ride → hold up the sky (*one try*) → Cerberus |
| The House of the Labyrinth | thread in → Minotaur → lead them out → change the sail → his own fall, played |
| The Man Who Wanted Home | Nobody → keep the bag of winds shut, *hands off* → the Sirens (tied: he can only turn his head) → Scylla or Charybdis → don't touch the cattle |

**Choices that mean something**

- Until Dawn: hundreds of choices, no telling which one matters; the marker tells you *that* it did; death stays
  (https://adventuregamers.com/article/will_byles_until_dawn). Its makers wanted effects that reach far, not ones quickly settled
  (https://gameinformer.com/b/features/archive/2015/10/18/afterwords-until-dawn).
- CD Projekt: dilemmas, not right answers; set the stake before the choice; make the later effect noticeable; never repeat information
  (https://www.gamedeveloper.com/marketing/10-key-takeaways-from-the-quest-design-of-cyberpunk-2077-and-the-witcher-3).
- Telltale: branches mostly rejoin; what lasts is who you were (https://pcgamer.com/telltales-choices-arent-about-plot-but-something-more-significant).
- *OURS:* each choice pays three times: at once (a face, a line), later in the same chapter (something looks different), and chapters later
  (someone says it aloud). Two options a decent person could argue about. Not doing something in the field also counts as a choice.

**How much text**

- Subtitles: 38 letters a line, two lines, 2 to 2.5 s a line, a stroke round the letters
  (https://www.gamedeveloper.com/audio/how-to-do-subtitles-well-basics-and-good-practices); 160 to 180 words a minute
  (https://clevercast.com/bbc-subtitling-guidelines †). Web players who must read instructions leave
  (https://poki.com/blog/building-web-browser-games-2026).
- *OURS:* 25 words at most between two things he does; a scene under 45 s and skippable; an option of 8 words or fewer; choice clock = words on the
  panel × 0.35 s + 5 s, at least 10 s, and a setting that stops the clock. Nothing that matters is said while he is dodging.

---

## 5. Polish: the first minute and the tenth

**Under his hands**

- 50 to 100 ms from press to picture feels tight; about 200 ms feels sluggish (the Dark Souls 3 article above, quoting Mick West).
  *OURS: answer the press on the next frame with something (wing, sound), even if the move takes longer.*
- Celeste allows a jump for 0.1 s after leaving the edge (`JumpGraceTime`, link above), and one pressed just before landing still counts
  (https://threadreaderapp.com/thread/1238338574220546049.html). *OURS: 0.1 s grace, 0.12 s buffer; the same for grab, boost and nova, and a
  weak place that counts 15% larger than it looks.*
- Returnal gave up animation realism before it gave up response
  (https://www.gamedeveloper.com/marketing/a-third-person-action-roguelike-bullet-hell-arcade-thriller-the-making-of-returnal).

**One hit, in layers (OURS):** 0 ms the crack and the shape flashing once; 0 to 100 ms the freeze; 50 ms the boss's body recoils, seen in the
silhouette; 100 ms sparks and a small camera push; 300 ms its voice; 1 s music gains or loses a layer. In letters the recoil and the
glow read; sparks alone do not.

**Phone**

- Targets at least 44 to 48 px (https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html sets 24 as the floor; the platform figures:
  https://shopify.dev/docs/storefronts/themes/best-practices/performance/increase-tap-target-size †). Text at least 11 px on an 800 × 450 frame
  (https://docs.crazygames.com/requirements/gameplay/). Portrait should work (Poki, above).
- *OURS:* nothing important in the bottom corners, where thumbs are; a boss at least a quarter of the screen's height; attack shapes at least
  3 letters thick.

**First minute**

- A 40 MB build loaded in 29.5 s and half the visitors played; a 6 MB one in 3.7 s and 72% did
  (https://poki.com/blog/what-makes-high-quality-browser-game). New players should be playing at once, one click at most (CrazyGames, above).
- *OURS:* flying within 10 s of the picture; first fire within 30 s; something enormous seen within 60 s. Teach one control at a time by needing it.

**Tenth minute.** *OURS:* he has met one boss, lost nothing he had earned, made one choice whose effect he has seen, and has a named next thing.
Save after every task, not every chapter. On return: one line of where he was and what he was doing (objective reminders and autosave are
both in https://gameaccessibilityguidelines.com/full-list/).

**Safety and access**

- **Flashes: never more than 3 in any second**, unless small: under 25% of any 10° of view (the page takes
  341 × 256 px as 10°; hold to a quarter of that, about 21,800 px, though it also gives 87,296 px as the limit for scalable pages). A flash is a 10% change in
  brightness with the darker side under 0.8; saturated red counts sooner
  (https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html). Microsoft uses about 20% of the screen and warns of
  high-contrast stripes (https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/118).
  *OURS: lightning is one flash and a slow fade; no strobing in phase changes; thunderbolts at least 0.4 s apart. Our picture is a pattern of
  high-contrast letters, so test it with a flash analyser before calling it safe.*
- **Colour alone never carries meaning** (https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103): the kit's shapes and
  sounds do.
- **Shake, blur and camera motion: a slider down to zero**, and no automatic camera if he turns it off
  (https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117). Obey `prefers-reduced-motion` in the 3D picture too,
  not only in the page's CSS.
- Remappable keys, hold *or* toggle, difficulty that can change mid-game, game speed (full list, above).

---

## 6. The checklist

**Every boss**
1. One sentence says how it is beaten, and no other boss shares it.
2. The rule comes from the myth, with the passage named.
3. Heard and seen far off before the fight, at least 20 s.
4. It comes for him; it is never waiting.
5. Two phases (three for the great ones); each changes the arena, the rule or his body.
6. Three attacks at first; one new one per phase, shown alone once.
7. Every attack: one shape, one sound, one answer; readable with no colour and with no sound.
8. Wind-up 0.9 to 2 s, from the formula; 0.2 s more on touch.
9. The weak place is shut until an attack is answered; open long enough to reach, plus 1 s.
10. One hit per pass; he must leave and come back.
11. Circling one way for 4 s stops working.
12. Its state shows in its body: limping, dark heads, broken bronze.
13. Can be beaten without being hit; someone has done it.
14. Two to four minutes; six to eight for Typhon and Kronos.
15. A loss costs under 30 s; the phase is kept; quiet help after each loss.
16. 5 to 10 s of rest between phases; the last stretch is shorter than the peak.
17. Music gains a layer per phase; the kill has a silence before it.

**Every chapter**
18. Three to five tasks, one main verb, learned, developed, turned, mastered.
19. No two tasks running in the same posture; air and foot both used.
20. One task that could only belong to this myth.
21. A 30 to 45 s rest before the peak.
22. A choice with two defensible sides, and its first effect seen before the chapter ends.
23. Someone mentions an earlier choice.
24. 25 words at most between actions; scenes under 45 s, skippable.
25. Failing a task tries it again or changes the story; it never just moves on.
26. Saved after every task.

**Every screen**
27. Never more than 3 flashes a second; one bright flash per phase break.
28. Shake and automatic camera go to zero in the settings; reduced motion obeyed.
29. Read at phone size, in letters: the boss's outline names it in one second.
30. A press is answered on the next frame; hit-stop never over 250 ms, never for anyone else.

---

## What I could not find or confirm

- Exact telegraph or hit-stop figures from FromSoftware, Capcom's Monster Hunter team, Supergiant or Team Cherry. The Street Fighter frames come
  from a search extract of Capcom's column; the page refused a direct read.
- Any developer account of Colgera, of Star Fox's all-range bosses, or of Shadow of the Colossus's camera. Section 2 leans on players' descriptions there.
- Whether Resident Evil 4's hidden difficulty works as often told: Capcom has never confirmed it (https://www.engadget.com/2015-06-03-resident-evil-4-difficulty.html). Not used above.
- The ancient source of the Chimera's lead lance.
- How long our fights last today, and the bird's real sideways speed. Both are needed to set the formula's numbers.
