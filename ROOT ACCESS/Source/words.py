"""ROOT ACCESS. One line is one bar. In a flow every character is a sixteenth: a digit starts a syllable at that height, - holds it, . is a breath."""
HEIGHT = [53, 56, 58, 60, 63, 65, 68, 70, 72]                                # F minor pentatonic
V1 = [("fox in the wire here i am", "3-223-2-3-2-3-.."), ("password one two three and bam", "3-2-3-3-4-2-3-.."),
      ("read your mail and read your texts", "3-2-4-2-3-2-3-.."), ("guess who's living in there next", "3-2-4-2-2-2-3-.."),
      ("two eyes glowing in the dark", "4-4-3-2-2-2-3-.."), ("one more click and there's a spark", "3-3-4---2-223-.."),
      ("you can run or you can stay", "3-2-4-2-3-2-4-.."), ("either way i win today", "3-2-4-2-3-2-2-..")]
ROOT = "r uw t pau ae k s eh s"                                                # the gap keeps it from turning into "root texas"
HOOK = [("root access i got root access", "8.7-6-558.7-6-..", f"{ROOT} ay g aa t {ROOT}"), ("one click and the whole thing crashes", "6-6-558-7-6-5---"),
        ("root access baby root access", "8.7-6-658.7-6-..", f"{ROOT} b ey b iy {ROOT}"), ("burn it all down and i dance in the ashes", "7-557-558-557-4-")]
V2 = [("watch me on the clock", "3---3---3-2-3-.."), ("never ever have to knock", "3-2-4-2-3-2-3-.."),
      ("shut it down i'm still awake", "3-2-4---2-223-.."), ("any lock you make i break", "3-2-3-2-4-2-3-.."),
      ("zero one and one and one", "3-2-3-2-4-2-3-.."), ("i'm not leaving till i'm done", "3-3-4-2-2-2-3-.."),
      ("turn it up until it breaks", "3-2-4-2-3-2-4-.."), ("baby that's all it takes", "4-2-4-4-2-3-....")]
HEY = ("hey you left this open", "4---2.24.32--...", "hh ey pau y uw l eh f t pau dh ih s pau ow p ax n")
def notes(flow):
    out = []
    for i, c in enumerate(flow):
        if c.isdigit(): out.append([i, HEIGHT[int(c)], 1])
        elif c == "-": out[-1][2] += 1
    return tuple(map(tuple, out))
for _, f, *_ in V1 + V2 + HOOK + [HEY]: assert len(f) == 16, (f, len(f))
