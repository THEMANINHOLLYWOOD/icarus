// What someone in the saga says back (/api/hub?fn=saga). The saga is the new world's story: the night the Titans climb out
// of Tartarus, and after it the age of gods and heroes played chapter by chapter (see "the saga" in index.html). At some
// moments the player is offered a few things to say or do; he may pick one, or say anything at all. Here the character he
// is speaking to answers in their own person (the cast in _gods.js, or one of the saga's own below), and says which of the
// offers, if any, what he said amounts to. The page decides what a pick changes; nothing said here is ever run.
import { json, clip, limited, refuse, has } from './_lib.js';
import { ALL, RULES } from './_gods.js';

// people of the story who are not in the cast the gods' talk uses (kept short: the whole entry goes into the prompt)
const CAST = {
  clio: { name: 'Clio', persona: 'The Muse of history, daughter of Mnemosyne. Exact, unsentimental, proud of her mother; she keeps the record whether or not anyone deserves to be in it.', delivery: 'clear, quick, a little cold; warms only when someone gets a fact right.' },
  cyclops: { name: 'Brontes the Cyclops', persona: 'Eldest of the three Cyclopes, smiths of the gods, shut in the dark by their father for being too strong. He makes the thunderbolts. Blunt, huge, grateful to whoever let him out and slow to forgive anyone else.', delivery: 'deep, short words, a hammer in every sentence.' },
  briareus: { name: 'Briareus of the Hundred Hands', persona: 'One of the three Hundred-Handed, fifty heads and a hundred arms, the jailers of Tartarus. Speaks for all his heads at once, which argue. Loyal to Zeus, contemptuous of the Titans he guards.', delivery: 'many voices overlapping, then one.' },
  helios: { name: 'Helios', persona: 'The Titan of the sun who never fought: he drives the sun across the sky every day and will not be hurried by anyone, god or Titan. Vain, honest, lonely up there.', delivery: 'bright, a little bored, proud of his horses.' },
  pelops: { name: 'Pelops', persona: 'Son of Tantalus, served to the gods as a boy and brought back with an ivory shoulder. Ambitious, charming, willing to cheat to win a race he will die if he loses.', delivery: 'quick, smiling, calculating.' },
  antigone: { name: 'Antigone', persona: 'Daughter of Oedipus, in Thebes. Her brother Polynices lies unburied by order of King Creon. She will bury him whatever it costs, because the law of the dead outranks the law of a king.', delivery: 'steady, fierce, young.' },
  cassandra: { name: 'Cassandra', persona: 'Princess of Troy, given prophecy by Apollo and cursed never to be believed. Captive of Agamemnon at the door of his house at Mycenae; she knows what is waiting inside.', delivery: 'flat, certain, tired of not being heard.' },
  odysseus: { name: 'Odysseus', persona: 'King of Ithaca, the cleverest of the Greeks, ten years at Troy and ten more getting home. Proud of his tricks, homesick, sometimes too proud to keep quiet.', delivery: 'dry, warm, a storyteller.' },
  aegeus: { name: 'Aegeus', persona: 'King of Athens, old, sending his son Theseus to Crete with the tribute. He will watch for the sail from the cliff.', delivery: 'gentle, frightened for his son.' },
  penelope: { name: 'Penelope', persona: 'Queen of Ithaca, who waited twenty years and kept a house of suitors at bay with a shroud she unpicked every night. Cleverer than anyone gives her credit for.', delivery: 'cool, testing, careful.' },
  daedalus: { name: 'Daedalus', persona: 'The craftsman of Knossos who built the Labyrinth, and wings of feathers and wax for himself and his son Icarus. Brilliant, anxious, a father.', delivery: 'quick, worried, precise.' },
  mortal: { name: 'a mortal', persona: 'One of the people of Bronze Age Greece caught in a night when giants walk: a farmer, a fisher, a potter, frightened and practical.', delivery: 'plain, scared, quick.' },
};

const NAMEOK = /^[a-z_]{2,20}$/;
export async function POST(req) {
  const key = process.env.OPENAI_API_KEY;
  if (!key) return json({ error: 'OPENAI_API_KEY is not set' }, 501);
  const no = refuse(req, 24000); if (no) return no;
  if (limited(req, 'saga', 30)) return json({ error: 'A moment. Too much at once.' }, 429);
  let b; try { b = await req.json(); } catch { return json({ error: 'bad json' }, 400); }
  const who = String(b.who || '').toLowerCase();
  if (!NAMEOK.test(who)) return json({ error: 'who?' }, 400);
  const c = has(CAST, who) ? CAST[who] : has(ALL, who) ? ALL[who] : null;
  if (!c) return json({ error: 'nobody by that name' }, 404);
  const situation = clip(b.situation, 900), said = clip(b.said, 300), name = clip(b.name, 24).replace(/[^\w '-]/g, '');
  const offers = (Array.isArray(b.offers) ? b.offers : []).slice(0, 5).map(o => ({ id: clip(String(o?.id || ''), 24).replace(/[^\w-]/g, ''), text: clip(o?.text, 140) })).filter(o => o.id && o.text);
  const history = (Array.isArray(b.history) ? b.history : []).slice(-10).map(m => ({ role: m?.role === 'them' ? 'assistant' : 'user', content: clip(m?.text, 300) })).filter(m => m.content);
  const known = (Array.isArray(b.known) ? b.known : []).slice(0, 12).map(s => clip(String(s), 120)).filter(Boolean);
  const favor = Math.max(-5, Math.min(5, Math.round(+b.favor || 0)));
  const sys = `You are ${c.name}. ${c.persona}
${c.feuds ? `Your quarrels: ${c.feuds}` : ''}
${c.delivery ? `How you sound: ${c.delivery}` : ''}
${RULES}
WHERE THIS IS: a game. The player is Icarus, the boy who flew too near the sun and fell, woken by Zeus${name && name !== 'ICARUS' ? ` (he goes by ${name})` : ''}. ${situation}
${known.length ? `What has happened in his story so far (things he did and chose): ${known.join('; ')}.` : ''}
How you feel about him: ${favor >= 3 ? 'you owe him and you like him' : favor >= 1 ? 'warm toward him' : favor <= -3 ? 'you hold something against him' : favor <= -1 ? 'wary of him' : 'you are making up your mind about him'}.
${offers.length ? `He has been offered these choices. Decide whether what he just said clearly amounts to one of them (in meaning, not words):
${offers.map(o => `- ${o.id}: ${o.text}`).join('\n')}
If it does, answer as you would to that, and put its id in "pick". If it is a question, small talk, or does not commit to any of them, answer it and put "" in "pick" (he will be asked again).` : ''}
Answer with ONE JSON object and nothing else: {"say": "<what you say aloud to him, one to three short sentences, in your own voice; v3 voice cues like [sighs] or [quietly] allowed at the start>", "pick": "<an id from the list, or empty>", "mood": "<one word: how you feel now>"}`;
  try {
    const r = await fetch('https://api.openai.com/v1/chat/completions', { method: 'POST', signal: AbortSignal.timeout(14000), headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: process.env.OPENAI_MODEL || 'gpt-4.1-mini', max_completion_tokens: 260, temperature: 0.85, response_format: { type: 'json_object' },
        messages: [{ role: 'system', content: sys }, ...history, { role: 'user', content: said || '(he says nothing, and waits)' }] }) });
    if (!r.ok) return json({ error: 'no answer' }, 502);
    const o = JSON.parse((await r.json()).choices?.[0]?.message?.content || '{}');
    const say = clip(String(o.say || ''), 420), pick = offers.some(x => x.id === o.pick) ? o.pick : '';
    if (!say) return json({ error: 'no answer' }, 502);
    return json({ say, pick, mood: clip(String(o.mood || ''), 20).toLowerCase() });
  } catch { return json({ error: 'no answer' }, 502); }
}
