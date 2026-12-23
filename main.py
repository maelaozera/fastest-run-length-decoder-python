"""Fastest run-length decoder.

Reads the single /input/<id>.in file (letter+count pairs such as
``a3b12c1`` followed by one LF) and writes the decoded string plus one
LF to /output/<id>.out.

Method, chosen by benchmarking on the kit examples:

* Two C-level ``bytes.translate`` passes split the input into the
  letters (digits deleted) and the count strings (letters turned into
  spaces, then ``split``).  This was chosen because both passes run
  entirely in C over the raw bytes, so separating the two fields
  costs no Python-level loop at all; the alternative of scanning
  pair by pair in Python was several times slower on the large
  examples.  No ``re`` import either: importing and compiling a
  pattern costs far more than the decode itself at these sizes, and
  ``findall`` would still hand back tuples that need unpacking.
* Counts 1..99 come from a dict lookup, which beats ``int()`` parsing
  for the overwhelmingly common small counts; larger counts fall back
  to ``int()``.  The lookup table is built once at import time from
  the exact byte strings the split produces, so the hot loop hashes
  a short bytes object instead of running the general integer parser
  (sign handling, base detection, digit validation) on every pair.
* Repeated blocks for counts below 16 are prebuilt per letter, so the
  hot loop mostly does one dict lookup, one list index and one
  ``bytearray.extend`` per pair instead of allocating a fresh
  multiplied bytes object every time.
"""

from os import listdir

# Translation table: every lowercase letter becomes a space.
TO_SPACE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz",
    b" " * 26,
)

# Bytes deleted to keep only the letters: digits and the trailing LF.
DIGITS_AND_LF = b"0123456789\n"

# Count strings "1".."99" mapped to their integer values.
SMALL_COUNTS = {str(n).encode(): n for n in range(1, 100)}

# BLOCKS[letter][n] is that letter repeated n times, for n below 16.
# Indexed by byte value, so only the a-z rows are filled.
BLOCKS = [None] * 256
for _code in range(97, 123):
    _one = bytes([_code])
    BLOCKS[_code] = [_one * n for n in range(16)]


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as handle:
        data = handle.read()

    letters = data.translate(None, DIGITS_AND_LF)
    count_strings = data.translate(TO_SPACE).split()

    get_count = SMALL_COUNTS.get
    blocks = BLOCKS
    out = bytearray()
    extend = out.extend

    for letter, count_string in zip(letters, count_strings):
        count = get_count(count_string)
        if count is None:
            count = int(count_string)
        row = blocks[letter]
        try:
            # Prebuilt block; counts below 16 are the common case, so
            # the try block costs nothing when it succeeds.
            extend(row[count])
        except IndexError:
            extend(row[1] * count)

    out += b"\n"
    with open("/output/" + name[:-3] + ".out", "wb") as handle:
        handle.write(out)


main()
