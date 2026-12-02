// Any creature, roughed out in rounded pieces: the game asks for a shape it doesn't know ("an axolotl", "a giant moth"), and
// gets back a couple of dozen ellipsoids it can pour its blocks of text into, with what each piece is (a wing, a leg…) so it
// can move it, how the thing gets about, how big it is and what colour.
import { json, clip, limited, refuse } from './_lib.js';

const ROLES = ['body', 'head', 'neck', 'wingL', 'wingR', 'legFL', 'legFR', 'legBL', 'legBR', 'tail', 'fin', 'other'];
const KINDS = ['walk', 'fly', 'swim'];

// ── A thing called into being. The player has a god's power: "a fighter jet to help me", "a dragon", "a ship". The same kind
//    of answer, from a wider box of parts (boxes, cylinders, cones, wings as well as rounded pieces), with what the thing is
//    like: alive or made, how it gets about, how fast, how tough, what it can do, whether it can be ridden. What it costs him
//    in fire is worked out here from those, never taken from the model.
const FORMS = ['ell', 'box', 'cyl', 'cone', 'wedge'];
const MAKE_ROLES = [...ROLES, 'engine', 'rotor', 'wheel', 'gun', 'sail', 'blade', 'shield', 'seat'];
const MOVES = ['fly', 'hover', 'walk', 'roll', 'swim', 'float', 'still', 'held'];
const CAN = ['ram', 'shoot', 'burn', 'grab', 'shield', 'carry'];
const MAKE = `You build a thing out of simple solids for a game. The player has a god's power: he asked for something to be made, and it will fly, walk or float beside him and do as he says. It may be a creature, a machine from any age, a vehicle, a weapon that moves by itself, anything at all. Give its shape.
Coordinates are metres in the thing's own frame: +y is up, -z is forward (its nose is toward -z), +x is its right.
For something that walks or rolls, the origin is on the ground under its middle (its lowest point at y = 0). For anything else, the origin is the middle of its body.
Each part has "form", one of: ell (an ellipsoid), box, cyl (a cylinder lying along z), cone (its point toward -z), wedge (a flat wing: a slab that narrows toward its tip, away from the body, and sweeps back).
"c" is the part's centre [x, y, z]. "s" is its three half-sizes [x, y, z] (for cyl and cone, s[0] and s[1] are the radii and s[2] is half the length). "pitch" is an optional tilt about the x axis in radians (positive tips the front up; a cyl with pitch 1.5708 stands upright, like a mast or a leg). "yaw" is an optional turn about the y axis in radians (a cyl with yaw 1.5708 lies across, like an axle or a wheel).
"role" is one of: ${MAKE_ROLES.join(', ')}. Mark wings wingL / wingR (left is -x), legs legFL / legFR / legBL / legBR (a two-legged thing uses legBL and legBR), tails "tail", fins and tailplanes "fin", engines and exhausts "engine", anything that spins about a mast or a hub "rotor", wheels "wheel", barrels and launchers "gun", sails "sail", cutting edges and rams "blade", armour plates "shield", where a rider sits "seat".
Use at least 8 parts and at most 28. It is drawn in small blocks and seen from far off, so make the silhouette unmistakable: bold shapes and true proportions; no fine detail.
"alive": true for a creature (its wings beat, its legs walk), false for a machine or an object (it is rigid; rotors and wheels turn).
"moves": how it gets about: fly (it needs speed, like a plane or a bird), hover (it can stand still in the air: a helicopter, a balloon, an airship, a spirit), walk, roll, swim (under the water), float (a boat or a raft, on the surface of the sea; never for something that goes through the air), still (it does not move at all: a wall, a bridge, a tower, a house, a gate, steps; build it standing on the ground at y 0, its length across from side to side), held (he carries it in his hand: a shield, a spear, a sword, a bow, a net, a torch, a lamp; small, two metres at most).
"length": nose to tail in metres, at its real size (wingspan if that is larger). "speed": its real top speed in metres a second. "tough": from 1 (paper) to 10 (a battleship). "seats": how many riders it can carry (0 if none).
"can": up to two of: ${CAN.join(', ')} (carry: it can bear a rider).
"color": its main colour as #rrggbb.
Answer with one JSON object only: {"alive": false, "moves": "...", "length": 0, "speed": 0, "tough": 0, "seats": 0, "can": ["..."], "color": "#......", "parts": [{"form": "...", "role": "...", "c": [0, 0, 0], "s": [0, 0, 0], "pitch": 0, "yaw": 0}]}`;
// what a thing costs to make, as a share of his fire: more for size, speed, toughness and each thing it can do
export const makeCost = d => Math.round(Math.max(0.08, Math.min(0.55, 0.05 + 0.011 * Math.pow(d.length, 0.8) + d.speed / 1400 + d.tough * 0.012 + d.can.length * 0.035)) * 100) / 100;
// the same care as for a shape: every number clamped, every word from the lists (the game runs this again on what other players send it)
export function cleanMake(out, name) {
  const parts = (Array.isArray(out?.parts) ? out.parts : []).slice(0, 32).map(p => ({
    form: FORMS.includes(p?.form) ? p.form : 'ell', role: MAKE_ROLES.includes(p?.role) ? p.role : 'other',
    c: [0, 1, 2].map(i => n(p?.c?.[i], -80, 80)), s: [0, 1, 2].map(i => n(p?.s?.[i], 0.01, 40, 0.1)), pitch: n(p?.pitch, -3.2, 3.2), yaw: n(p?.yaw, -3.2, 3.2),
  }));
  if (parts.length < 3) return null;
  const can = [...new Set((Array.isArray(out.can) ? out.can : []).filter(c => CAN.includes(c)))].slice(0, 2), seats = Math.round(n(out.seats, 0, 4));
  if (seats > 0 && !can.includes('carry')) { if (can.length > 1) can.pop(); can.push('carry'); }
  const d = { name, make: 1, alive: !!out.alive, moves: MOVES.includes(out.moves) ? out.moves : 'hover', length: n(out.length, 0.3, 60, 4), speed: n(out.speed, 3, 400, 30), tough: Math.round(n(out.tough, 1, 10, 3)),
    seats: can.includes('carry') ? Math.max(1, seats) : 0, can, color: /^#[0-9a-f]{6}$/i.test(out.color) ? out.color : '#c8c0b0', parts };
  d.parts = parts.filter(p => Math.hypot(p.c[0], p.c[1], p.c[2]) <= d.length * 0.8 + 2 && Math.max(p.s[0], p.s[1], p.s[2]) <= d.length * 0.75 + 0.5);   // (a part nowhere near the thing, or bigger than it, is not part of it)
  if (d.parts.length < 3) return null;
  d.cost = makeCost(d); return d;
}
const n = (v, lo, hi, d = 0) => { v = +v; return Number.isFinite(v) ? Math.max(lo, Math.min(hi, v)) : d; };

const SYSTEM = `You build the body of a creature out of ellipsoids for a game. The player said the name of something to turn into; give its shape.
Coordinates are metres in the creature's own frame: +y is up, -z is forward (the head is toward -z), +x is the creature's right.
For something that walks, the origin is on the ground under its middle (feet at y = 0). For something that flies or swims, the origin is the middle of its body.
Each part is an ellipsoid: "c" its centre [x, y, z], "s" its three radii [rx, ry, rz], "pitch" an optional tilt about the x axis in radians (positive tips the front up), and "role", one of: ${ROLES.join(', ')}.
Mark wings wingL/wingR (left is -x), legs legFL/legFR/legBL/legBR (front/back, left/right; a two-legged thing uses legBL and legBR), tails and flukes "tail", fins and flippers "fin".
Use 6 to 26 parts. Make the silhouette unmistakable: the proportions, the head, ears, horns, trunk, beak, shell — whatever makes it that thing. Real-world size.
"kind" is how it gets about: walk, fly or swim. "length" is its length nose to tail in metres (wingspan for something that flies, if larger). "color" is its main colour as #rrggbb.
If it is not an animal (a person, a monster, a thing), still give your best shape of it.
Answer with one JSON object only: {"kind": "...", "length": 0, "color": "#......", "parts": [{"role": "...", "c": [0, 0, 0], "s": [0, 0, 0], "pitch": 0}]}`;

export async function POST(req) {
  const key = process.env.OPENAI_API_KEY;
  if (!key) return json({ error: 'OPENAI_API_KEY is not set' }, 501);
  const no = refuse(req, 4096); if (no) return no;
  if (limited(req, 'shape', 12)) return json({ error: 'slow down' }, 429);
  let body;
  try { body = await req.json(); } catch { return json({ error: 'bad json' }, 400); }
  const make = !!body?.make;
  if (make && limited(req, 'make', 10)) return json({ error: 'slow down' }, 429);
  const name = clip(String(body?.name || ''), make ? 48 : 40).toLowerCase().replace(make ? /[^a-z0-9 \-']/g : /[^a-z \-']/g, '').replace(/\s+/g, ' ').trim();
  if (!name) return json({ error: 'no name' }, 400);
  let out;
  try {
    const r = await fetch('https://api.openai.com/v1/chat/completions', { method: 'POST', signal: AbortSignal.timeout(20000),
      headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: process.env.OPENAI_MODEL || 'gpt-4.1-mini', max_completion_tokens: make ? 2200 : 1400, response_format: { type: 'json_object' },
        messages: [{ role: 'system', content: make ? MAKE : SYSTEM }, { role: 'user', content: name }] }) });
    if (!r.ok) { console.error('openai', r.status, (await r.text()).slice(0, 200)); return json({ error: `openai ${r.status}` }, 502); }
    out = JSON.parse((await r.json()).choices?.[0]?.message?.content || '{}');
  } catch (e) { console.error('shape', e?.name); return json({ error: 'no shape' }, 504); }
  if (make) { const d = cleanMake(out, name); return d ? json(d) : json({ error: 'no shape' }, 502); }
  // trust nothing that came back: every number is clamped, every word is from the list
  const parts = (Array.isArray(out.parts) ? out.parts : []).slice(0, 30).map(p => ({
    role: ROLES.includes(p?.role) ? p.role : 'other',
    c: [0, 1, 2].map(i => n(p?.c?.[i], -60, 60)),
    s: [0, 1, 2].map(i => n(p?.s?.[i], 0.01, 30, 0.1)),
    pitch: n(p?.pitch, -3.2, 3.2),
  }));
  if (parts.length < 3) return json({ error: 'no shape' }, 502);
  const color = /^#[0-9a-f]{6}$/i.test(out.color) ? out.color : '#d8cfc0';
  return json({ name, kind: KINDS.includes(out.kind) ? out.kind : 'walk', length: n(out.length, 0.05, 80, 2), color, parts });
}
