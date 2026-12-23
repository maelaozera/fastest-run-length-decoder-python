# Fastest Run-Length Decoder in Python

[![make.fun · u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/maelaozera/fastest-run-length-decoder-python/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/maelaozera/fastest-run-length-decoder-python/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

Entry for the make.fun bounty "Fastest Run-Length Decoder in Python 3.13".
`main.py` reads the single `/input/<id>.in` file, decodes its
letter+count pairs (for example `a3b12c1` becomes `aaabbbbbbbbbbbbc`),
and writes the result plus one trailing newline to `/output/<id>.out`.
Standard library only, no imports beyond `os.listdir`.

## Method

Two C-level `bytes.translate` passes separate the letters from the
count strings, avoiding the expensive `re` module entirely. Counts
from 1 to 99 are resolved with a dict lookup instead of `int()`
parsing, larger counts fall back to `int()`, and prebuilt repeated
blocks cover counts below 16 so the hot loop is one lookup, one index
and one `bytearray.extend` per pair. The decoded output is written in
a single write.

Verified byte-for-byte against all six kit examples (including the
1,000,000-letter single-pair case and the 100,000-pair large case)
under `python3 -P -s main.py`. On the practice examples the decode
itself takes roughly 11 ms (72,000 pairs) and 13–14 ms (100,000
pairs) in-process, versus about 15 ms and 20 ms for the plain
translate-plus-`int()`-plus-join approach. Local benchmark on this
machine measured p1-practice at about 10.9 ms and p2-large at about
13.4 ms in-process (best of repeated runs, interpreter startup
excluded).
