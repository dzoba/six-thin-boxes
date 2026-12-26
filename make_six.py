"""Expand six_words.json into a complete six-box surface certificate.

Python 3, standard library. With no arguments, hash the regenerated file
without storing it. With one new filename, also write the certificate there.
The independent expanded-file verifier is check.py.
"""
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import sys

EXPECTED = '26ff3652b8b2c2198d967cdb5f9a230c68560514e9531a3e05ff5061c7b68b25'
STEPS = dict(E=(1, 0), N=(0, 1), W=(-1, 0), S=(0, -1))


def outline(data):
    """Lowercase reverses letter order. A leading minus negates the steps."""
    for token in data['outline'].split():
        letter = token[-1]
        if letter in STEPS:
            yield STEPS[letter]
            continue
        word = data['paths'][letter.upper()]
        if letter.islower():
            word = word[::-1]
        sign = -1 if token.startswith('-') else 1
        for symbol in word:
            dx, dy = STEPS[symbol]
            yield sign * dx, sign * dy


def cells_of(data):
    """A cell (x,y) has lower left vertex (x,y). Cross edges at row midpoints."""
    x, y = 1, 1
    seen, rows = set(), defaultdict(list)
    twice_area = 0
    for dx, dy in outline(data):
        if (x, y) in seen:
            raise ValueError('Repeated contour vertex')
        seen.add((x, y))
        if dy:
            rows[min(y, y + dy)].append(x)
        twice_area += x * dy - y * dx
        x, y = x + dx, y + dy
    if (x, y) != (1, 1) or len(seen) != 250928:
        raise ValueError('Contour length or closure')
    cells = []
    for y, xs in rows.items():
        xs.sort()
        if len(xs) % 2:
            raise ValueError('Odd scanline crossing count')
        for low, high in zip(xs[::2], xs[1::2]):
            cells.extend((x, y) for x in range(low, high))
    if len(cells) != 364498 or twice_area != 2 * len(cells):
        raise ValueError('Area')
    return sorted(cells)


def axis(value, period):
    """Return the reflection sign and doubled center coordinate on one axis."""
    sign = 1 if value % (2 * period) < period else -1
    k = value % period
    distance = 0 if k == 0 else 2 * k - 1
    return sign, distance if sign > 0 else 2 * (period - 1) - distance


def image(cell, chart):
    """Return signed face and (doubled center, paper x axis, paper y axis)."""
    a, b, u, v = chart
    x, y = cell
    i, s = axis(x - u, a)
    j, t = axis(y - v, b)
    if s % 2 == 0:
        if t % 2 == 0:
            raise ValueError('Corner puncture')
        return -2 * i, ((1, s, t), -i * j, 3 * j)
    if t % 2 == 0:
        return -3 * j, ((1, s, t), 2 * i, -i * j)
    return -i * j, ((1 - i * j, s, t), 2 * i, 3 * j)


def fragments(data):
    """Keep just one box in memory while emitting JSON in the standard order."""
    def encode(value):
        return json.dumps(value, separators=(',', ':')).encode('ascii')

    cells = cells_of(data)
    yield b'{"cells":' + encode(cells) + b',"boxes":['
    for index, chart in enumerate(data['charts']):
        if index:
            yield b','
        faces, frames = [], []
        for cell in cells:
            face, frame = image(cell, chart)
            faces.append(face)
            frames.append(frame)
        a, b, _, _ = chart
        yield encode(dict(dims=(1, a - 1, b - 1), start=frames[0],
                          faces=faces, frames=frames))
    yield b'],"target_per_box":' + encode(len(cells)) + b'}'


def main():
    if len(sys.argv) > 2:
        raise SystemExit('Usage: python3 make_six.py [new-output.json]')
    data = json.loads(Path(__file__).with_name('six_words.json').read_text())
    h = hashlib.sha256()
    output = open(sys.argv[1], 'xb') if len(sys.argv) == 2 else None
    try:
        for block in fragments(data):
            h.update(block)
            if output:
                output.write(block)
    finally:
        if output:
            output.close()
    print(h.hexdigest())
    if h.hexdigest() != EXPECTED:
        raise ValueError('Certificate digest mismatch')


if __name__ == '__main__':
    main()
