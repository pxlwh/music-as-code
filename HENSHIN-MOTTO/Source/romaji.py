"""Japanese words, written in plain romaji, as the English sounds the voice knows. One word per syllable: "ki tsu ne". A q on the end is a tiny stop."""
V = dict(a="aa", i="iy", u="uw", e="eh", o="ow"); CON = dict(sh="sh", ch="ch", ts="t s", j="jh", f="hh", r="r", h="hh", y="y")
def spell(rom, **v):
    v = {**V, **v}; con = {**CON, **{k: x for k, x in v.items() if k in CON}}; out = []
    for q in rom.split():
        i = next((i for i, c in enumerate(q) if c in "aiueo"), None)
        if q == "n": out.append("n"); continue
        c, w, end = q[:i], q[i], q[i + 1:]
        if len(c) == 2 and c[1] == "y": out += [con.get(c[0], c[0]), "y"]
        elif c: out.append(con.get(c, c))
        out.append(v[w]); out += ["n"] * (end[:1] == "n") + ["pau"] * (end[:1] == "q") + ([v[end]] if end in tuple("iu") and end else [])
    return " ".join(out)
