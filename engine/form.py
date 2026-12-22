"""The shape of a record. Everything is addressed as (section name, bar), never as a frame number."""
from dataclasses import dataclass, field
import numpy as np

S = 48000
BARS = 32


@dataclass
class Section:
    name: str
    part: int                 # which track it belongs to
    seconds: float            # 32 bars long
    rows: list                # four 8-bar phrases: harmony, beat, bass, layers, tune+voices, last-bar cut, level
    thin: tuple = ()          # (bar, bars) stretches where the drums are band limited
    air: float = .24          # level of the noise bed
    ride: list = field(default_factory=lambda: [(0, 1), (32, 1)])   # (bar, gain)


class Form:
    def __init__(self, sections):
        self.sections = sections
        self.index = {s.name: i for i, s in enumerate(sections)}
        assert len(self.index) == len(sections), "section names must be unique"
        self.cue = np.rint(np.cumsum([0] + [s.seconds for s in sections]) * S).astype(int)
        self.length = int(self.cue[-1])

    def at(self, name, bar):
        i = self.index[name]
        return int(self.cue[i] + round(self.sections[i].seconds * bar * S / BARS))

    def split(self):
        """First sample of the second part."""
        return int(self.cue[next(i for i, s in enumerate(self.sections) if s.part)])
