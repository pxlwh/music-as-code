"""What the five songs share: the drummer, the lead guitar's phrases, the singer's parts and the mix. A song sets itself up with song(), fills in RIFFS, BASS and lead(), adds her lines, and calls record()."""
import sys, json; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "engine")]; sys.dont_write_bytecode = True
import sounds; sounds.fetch()
import hashlib, numpy as np, band, girl, hands, scream; from multiprocessing import Pool; from types import SimpleNamespace
from bank import note; from band import S, ease, hp, lp, peq, real, room, sec; from mix import Track, loud, mix; from play import Part; from riffs import *
NORMAL = (40, 45, 50, 55, 59, 64); HERE = SimpleNamespace(); BUILD = H / "build"; TAKES = json.loads((H / "takes.json").read_text())      # which recording of each sound to use, chosen for the private singer
def song(name, bpm, up, form, seed, strings=NORMAL, rigs="main in thick bite", dirt={}):
    """up: semitones from the page, where the lowest string is an A, to the guitar. Returns the bar each section starts on, and how many bars there are. strings: how the guitar is tuned."""
    at, n = {}, 0
    for k, z in form: at[k] = n; n += z
    HERE.__dict__.update(name=name, bpm=bpm, up=up, form=form, seed=seed, strings=strings, rigs=rigs.split(), dirt=dirt, at=at, n=n, takes=TAKES[name], parts=[]); setup(); return at, n
def setup(): band.tune(HERE.bpm, HERE.up, HERE.strings)

# ---- the drummer
#         level, rank, reverb, duck, low cut, body
SET = dict(gtr=(7.5, 2, .07, .05, 90, 3.), lead=(3., 2, .12, 0, 200, 0.), low=(-1., 2, 0., .3, 28, 5., -2.), kick=(2.5, 1, .02, 0, 30), snare=(6., 2, .14, 0, 110), cym=(-7., 2, .1, .1, 350, 4.), syn=(-2., 3, .2, .2, 200, 4.), fx=(0., 1, .1, 0, 250))
class Session:
    def __init__(s): s.R = np.random.default_rng([ord(c) for c in "E speed metal"]); s.U = 15 / HERE.bpm; s.p = {k: Part(HERE.bpm, HERE.n * 4 + 8, k, loose=0.) for k in SET}; s.hits, s.ev = [], []; hands.SEEN.clear()
    def drums(s, b, text, g=1.):
        """Bar b: 'K 0 3 6 | S 8 12:.4 | hat 0 2 4'. Without a number the drummer decides: feet get lighter between beats, rolls grow, cymbals lean on the beat."""
        for row in text.split("|"):
            w, *steps = row.split(); st = [(float(q.partition(":")[0]), q.partition(":")[2]) for q in steps]; roll = w in "Sg" and len(st) >= 10
            for i, (a, v) in enumerate(st):
                v = float(v) if v else .3 if w == "g" else (.4 + .6 * i / (len(st) - 1)) if roll else (1. if a % 4 == 0 else .8 if a % 2 == 0 else .7) if w == "K" and len(st) > 6 else (1. if a % 4 == 0 else .62) if w in ("hat", "ride", "bow", "open") and len(st) > 4 else 1.
                s.ev.append((max(0, sec(b, a) + s.R.normal(0, .002)), "S" if w == "g" else w, v * g * s.R.uniform(.92, 1)))
    def play_drums(s):
        """Every stroke is a recording really hit that hard. Closed hats shut open ones, and a new crash hushes the last."""
        ev = sorted(s.ev)
        for i, (q, w, v) in enumerate(ev):
            v = min(1.1, v); k = v ** 1.35
            if w in "KS": n = dict(K="kick", S="snare")[w]; s.p[n].put(q, hands.hit(n, v), k); s.p[n].put(q, band.drum(n, i % 3 if w == "K" else i % 4), (.45 if w == "K" else .4) * k * v); w == "K" and s.hits.append((q, .5 * v))
            elif w[:3] == "tom": s.p["snare"].put(q, hands.hit(w, v), .85 * k, dict(toml=.35, tomm=0.).get(w, -.3))
            else:
                x = hands.hit(w, v); hush = next((z - q for z, u, _ in ev[i + 1:i + 60] if (w == "open" and u in ("hat", "open")) or (w == "crash" and u in ("crash", "china"))), 9.); n = int((hush + .01) * S)
                if n < len(x): x = x.copy(); f = int((.03 if w == "open" else .25) * S); e = np.exp(-np.arange(len(x) - n) / f * 3); x[n:] *= e[:, None].astype("f4")
                s.p["cym"].put(q, x, hands.LOUD[w] * k, hands.PAN[w])
H4, H8, R16 = "0 4 8 12", "0 2 4 6 8 10 12 14", " ".join(map(str, range(16)))
RUN16 = f"K {R16}"; GALLOP = "K 0 2 3 4 6 7 8 10 11 12 14 15"; ROLL = f"S {R16} | K {H4}"; GROW = "S 4 8:.5 10:.6 12:.7 13:.8 14:.9 15"; FILL = "K 0 2 3 4 6 7 | S 4 8:.6 9:.7 | tomh 10 11 | tomm 12 13 | toml 14 15"; THREE = "K 0 4 8 | S 0 4 8 | tomh 12 | tomm 13 | toml 14 15 | crash 0 4 8"
BOW = "K 0 | crash 0 | bow 4 6:.5 8 10:.5 12 14:.5"; TOM4 = " | toml 12:.6 13:.7 14:.9 15"; TOMS = "toml 8:.4 10:.5 12:.6 13:.7 | tomm 14:.8 15:.9"
crash = lambda i, every: " | crash 0" if i % every == 0 else ""

# ---- the lead guitars, in A minor. k: steps of the scale above the tune, for the second one. sh: a key change
NAT, HARM = ([57 + 12 * o + k for o in range(4) for k in (0, 2, 3, 5, 7, 8, z)] for z in (10, 11))
def scale(r, qs=()): return HARM if r == 40 or (r % 12 == 9 and any(q % 12 == 8 for q in qs)) else NAT      # the 7th is sharp over the E chord, and over A where the tune asks for it
def nn(q, k, r, sh=0, qs=()): z = scale(r, qs); return z[max(0, min(27, min(range(28), key=lambda i: abs(z[i] - q)) + k))] - 12 + sh
def eighths(b, k, r, sh=0): return [(2 * i, nn(q, k, r, sh, b), 1.9, "pick" if i % 2 == 0 else "", .92) for i, q in enumerate(b)]      # every second note is a finger, not the pick
def tunes(bars, roots, k, sh=0): return [eighths(b, k, r, sh) for b, r in zip(bars, roots)]
def long2(q, z, k, r, push=False, sh=0, r2=None): return [(0, nn(q, k, r, sh), 7.8, "pick bend:2 > ~" if push else "pick > ~", .92), (8, nn(z, k, r2 or r, sh), 7.8, "slide ~", .92)]
def longs(pairs, roots, k, sh=0): return [long2(q, z, k, r, i % 4 == 0, sh) for i, ((q, z), r) in enumerate(zip(pairs, roots))]
def into(qs, k, r): return [(8 + 2 * i, nn(q, k, r), 1.9, "pick" if i % 2 == 0 else "", .92) for i, q in enumerate(qs)]
def flow(q, d, r, k=0): return [(a, nn(q, k + d * (a - 2 * (a // 4)), r), .98, "pick >" if a % 4 == 0 else "", .95) for a in range(16)]      # one stroke, four notes: four steps on, two back
def pedal(top, row, r): return [(a, nn(top if a % 2 == 0 else row[a // 4], 0, r), .98, "pick" + (" >" if a % 4 == 0 else ""), .9) for a in range(16)]
def cry(q, r): return [(0, nn(q, 0, r), 7.8, "pick bend:2 > ~", .95), (8, nn(q, -1, r), 1.9, "", .92), (10, nn(q, -2, r), 1.9, "", .92), (12, nn(q, -4, r), 3.8, "~", .92)]
def sweep(r, up):
    """Through the chord and back."""
    pcs = {(r + q) % 12 for q in ((0, 4, 7) if r % 12 in (0, 4, 5, 7) else (0, 3, 7))}; t = [q for q in range(57, 82) if q % 12 in pcs]; q = (t + t[-2:0:-1]) * 3; q = q if up else q[len(t) - 1:]; return [(a, q[a], .98, "pick >" if a % 4 == 0 else "", .9) for a in range(16)]
def bye(q, k=0): return [(0, nn(q, k, 40), 15.6, "pick bend:1 > ~ dive:-12", .95)]
def last3(k, r, d, how, sh=0): return [(0, nn(81, k, r, sh), 3.8, "pick >", .92), (4, nn(84, k, r, sh), 3.8, "pick >", .92), (8, nn(88, k, r, sh), d, how, .92)]

# ---- the bass
def walk(roots, style, late, sh=0):
    """Bars of hands.line. late: the root that comes after the last one."""
    out = []
    for i, r in enumerate(roots): out += hands.line([r + sh], style if isinstance(style, str) else style[i % len(style)], [q - 24 + sh for q in scale(r) if q < 82], (roots[i + 1] if i + 1 < len(roots) else late) + sh)
    return out
def same(bars): return [[(a, 33 if q == 57 else min(q) if isinstance(q, tuple) else q, d, " ".join(w for w in h[0].split() if w[:4] not in ("harm", "mute")) if h and "pick" in h[0] else "pick") for a, q, d, *h in b] for b in bars]      # along with the guitars
WD, DW = ("walk", "drive"), ("drive", "walk")

# ---- everybody plays
def playing(j):
    i, name, what = j; up = lambda bars: [(b * 16 + a, r + HERE.up, *q) for b, bar in enumerate(bars) for a, r, *q in bar]
    if what in (0, 1): x = HERE.lead(name, what); return perform(HERE.seed + 100 + i, x, f"lead{what}", lambda seed: real(up(x), HERE.bpm, "bite", seed + what, True, (what,)))
    if what == "bass": x = HERE.bass[name]; return perform(HERE.seed + 200 + i, x, "bass", lambda seed: hands.bass(up(x), HERE.bpm, seed, HERE.dirt.get(name, .6)))
    return perform(HERE.seed + i, HERE.riffs[name], what)
def players(): return [(i, k, w) for i, (k, _) in enumerate(HERE.form) for w in (*HERE.rigs * (k in HERE.riffs), *["bass"] * (k in HERE.bass), *(h for h in (0, 1) if HERE.lead(k, h)))]

# ---- her
def L_(steps, ms, last=7): return tuple((a, q, (b - a) * .95 if b else last) for a, b, q in zip(steps, (*steps[1:], 0), ms))
Q = (0, 4, 8, 12, 16, 20, 24, 28); S5, S6, S7 = (0, 4, 8, 16, 20), Q[:6], Q[:7]
STYLE = dict(verse=dict(glide=.03, scoop=.8, vib=.3, breath=.9, bright=2.4, flat=.3, growl=.45), chorus=dict(glide=.05, scoop=.8, vib=.55, breath=.8, bright=2.4, flat=.3, alive=.6, growl=0.), soft=dict(glide=.05, scoop=.8, vib=.3, breath=1.6, bright=1.7, flat=.25, alive=.5))
def add(kind, w, e, b, part, g=1., pan=0., late=0., **st): assert len(w.split()) == len(e), w; HERE.parts.append((kind, w, tuple(e), tuple(sorted(st.items())), b, part, g, pan, late))
def three(kind, w, e, b, part, side, gap, g=1.):
    """Her, and two more of her at the sides."""
    add(kind, w, e, b, part, g)
    for q in (-1, 1): add(kind, w, e, b, part, g * side, .85 * q, gap[0] + gap[1] * q, **(dict(s=q) if kind == "yell" else dict(cents=11 * q, seed=5 + q)))
def verse(b, lines): [three("verse", w, e, b + 2 * i, "song", .2, (.013, .005)) for i, (w, e) in enumerate(lines)]
def chorus(b, w, e, low, full): three("chorus", w, e, b, "song", .4 if full else .3, (.013, .005)); [add("chorus", w, low, b, "song", .42 if full else .3, .6 * q, .01, cents=7 * q, seed=11 + q) for q in (-1, 1)]
def soft(b, lines): [three("soft", w, e, b + 2 * i, "song", .25, (.015, .006), .75) for i, (w, e) in enumerate(lines)]
def yell(w, e, b): three("yell", w, e, b, "rough", .42, (.012, .006))
def under(chord, q): return max(z for t in chord for z in (t - 12, t, t + 12) if z <= q - 3)
def below(chords, i, e):
    """The voice under line i: chord notes, two chords a line, following every turn of a glide."""
    f = lambda a, q: under(chords[(2 * i + int(a >= 16)) % 8], q); return tuple((a, tuple(f(a, z) for z in q) if isinstance(q, tuple) else f(a, q), d) for a, q, d in e)
level = lambda x: (x * (.13 / np.sqrt((x[abs(x) > .02 * abs(x).max()] ** 2).mean()))).astype("f4")
def voice(j):
    kind, w, e, take, st = j; f = BUILD / "sung" / (hashlib.sha1(repr((j, HERE.bpm, STYLE.get(kind))).encode()).hexdigest()[:16] + ".npz")
    if f.exists(): q = np.load(f); return float(q["t"]), q["x"]
    t, x = scream.blend(w, e, dict(st).get("s", 0)) if kind == "yell" else girl.raw(("ja", w, list(e), "sing"), take, **{**STYLE[kind], **dict(st)}); x = level(x); f.parent.mkdir(parents=True, exist_ok=True); np.savez(f, t=t, x=x); return t, x
def record(riffs, bass, lead, drums, more=None, stops={}, gtr={}, solo={}, crowd=(), crowd_level=3.5, sets={}, extra=None):
    """more(s): whatever else plays. stops: {section: the sixteenth where the whole band stops dead}. gtr, solo: how loud the guitars and leads are in a section. crowd: [(words, notes, [(bar, step)], seed)]. extra(pool): more tracks."""
    HERE.__dict__.update(riffs=riffs, bass=bass, lead=lead)
    for k, n in HERE.form: [len(z) == n or sys.exit(f"{w} {k}: {len(z)} bars, not {n}") for w, z in (("riff", riffs.get(k)), ("bass", bass.get(k)), ("lead", lead(k, 0)), ("lead", lead(k, 1))) if z]
    with Pool(4, initializer=setup) as p:
        J = players()
        for i, _ in enumerate(p.imap_unordered(playing, sorted(J, key=lambda j: -HERE.form[j[0]][1]), 1)): i % 25 == 24 and print(i + 1, "of", len(J), "parts played", flush=True)
        s = Session(); G4 = {"main": 1., "thick": .4, "bite": .28, "in": .5}
        for j in J:
            i, k, w = j; x = playing(j); z = sec(HERE.at[k])
            if k in stops: x = x[:int(sec(0, stops[k]) * S)].copy(); f = min(4800, len(x)); x[-f:] *= (np.linspace(1, 0, f)[:, None] ** 2).astype("f4")
            if w in (0, 1): s.p["lead"].put(z, x, solo.get(k, .5 if "chorus" in k else 1.) * (.85 if w else 1.))
            elif w == "bass": s.p["low"].put(z, x)
            else: s.p["gtr"].put(z, x, G4[w] * gtr.get(k, 1.))
        drums(s); s.play_drums(); more and more(s)
        P = {k: Part(HERE.bpm, HERE.n * 4 + 8, k, loose=0.) for k in ("song", "rough", "crowd")}; name = lambda q: (*q[:3], HERE.takes.get(f"{q[0]}|{q[1]}", 0), q[3]); need = list(dict.fromkeys(map(name, HERE.parts))); got = dict(zip(need, p.map(voice, need, 1)))
        for q in HERE.parts: (t, x), (b, part, g, pan, late) = got[name(q)], q[4:]; P[part].put(max(0, sec(b) - 1.4 + t + late), x, g, pan)
        for words, notes, hits, seed in crowd: girl.crowd(P["crowd"], words, notes, hits, np.random.default_rng(seed), sec)
        more_tracks = extra(p) if extra else {}; setup()
    for k in ("rough", "crowd"): P[k].a = room(P[k].a, .3)
    for k, w in (("gtr", .3), ("lead", .3), ("snare", .35), ("kick", .12), ("cym", .3)): s.p[k].a = room(s.p[k].a, w)
    s.p["cym"].a = lp(peq(s.p["cym"].a, 4200, .8, -4.), 9000, 2).astype("f4"); s.p["low"].a = peq(s.p["low"].a, 120, .8, 3.).astype("f4"); used = {k: q for k, q in s.p.items() if abs(q.a).max() > 1e-4}
    her = dict(song=Track(P["song"].a, 7., 0, .1, 0, 170, 0.), rough=Track(P["rough"].a, 6., 0, .08, 0, 170, 0.), **({"crowd": Track(P["crowd"].a, crowd_level, 1, .1, 0, 180, 2.)} if crowd else {}))
    mix({k: Track(q.a, *{**SET, **sets}[k]) for k, q in used.items()} | her | more_tracks, BUILD / HERE.name, sorted(s.hits), -9., dict(seconds=1.5, size=.7, bass=.6, air=.8, lo=250, hi=9000), glue=.1, seconds=sec(HERE.n), title=HERE.name, tail=2.2, sections=[(k, sec(HERE.at[k]), sec(HERE.at[k] + n)) for k, n in HERE.form])
