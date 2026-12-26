"""Verify the compact six-box proof on physical vertices. Standard library only."""
from pathlib import Path
import json

def require(condition, message):
    if not condition:
        raise ValueError(message)

def columns(data):
    # Complex integer coordinates remain exact at this small bounded perimeter.
    dirs = dict(E=1, N=1j, W=-1, S=-1j)
    p = start = 1 + 1j
    seen, cuts = set(), {}
    for token in data['outline'].split():
        key = token[-1]
        if key in dirs:
            steps = key
        else:
            steps = data['paths'][key.upper()]
            if key.islower():
                steps = steps[::-1]
        for step in steps:
            require(p not in seen, 'self-intersection')
            seen.add(p)
            d = dirs[step]
            q = p - d if token.startswith('-') else p + d
            if p.imag == q.imag:
                cuts.setdefault(int(min(p.real, q.real)), []).append(int(p.imag))
            p = q
    require(p == start and len(seen) == 250928, 'closure or perimeter')
    # A simple closed grid contour bounds a disk. Fill its vertical intervals.
    for x, ys in cuts.items():
        ys.sort()
        require(len(ys) % 2 == 0, 'scanline')
        cuts[x] = list(zip(ys[::2], ys[1::2]))
    return cuts

def surface(cuts, chart):
    a, b, u, v = chart
    require(all(type(t) is int for t in chart) and a > 1 and b > 1, 'dimensions')
    require(2 * a * b - 2 == 364498, 'area')
    bounds = (1, a-1, b-1)
    def vertex(x, y):
        m, r = divmod(x-u-1, a)
        n, s = divmod(y-v-1, b)
        return ((m+n) % 2, r if m%2 == 0 else a-1-r, s if n%2 == 0 else b-1-s)
    # Index by doubled center. A valid boundary square has exactly one
    # even coordinate, at one of the two extremes of that coordinate.
    used = bytearray(3 * (2*a-1) * (2*b-1))
    count = 0
    for x, runs in cuts.items():
        for lo, hi in runs:
            p, q = vertex(x, lo), vertex(x+1, lo)
            for y in range(lo, hi):
                r, s = vertex(x, y+1), vertex(x+1, y+1)
                horizontal = vertical = 0
                for k in range(3):
                    require(p[k] + s[k] == q[k] + r[k], 'parallelogram')
                    horizontal += (p[k] - q[k])**2
                    vertical += (p[k] - r[k])**2
                require(horizontal == vertical == 1, 'unit sides')
                i, j, k = p[0]+s[0], p[1]+s[1], p[2]+s[2]
                require((i%2 + j%2 + k%2 == 2) and
                        (i in (0, 2) or j in (0, 2*bounds[1]) or k in (0, 2*bounds[2])),
                        'surface square')
                pos = (i*(2*a-1) + j)*(2*b-1) + k
                require(not used[pos], 'repeated surface square')
                used[pos] = 1
                count += 1
                p, q = r, s
    require(count == 2*a*b-2, 'incomplete')
    return tuple(sorted(bounds)), count

def verify(data):
    cuts = columns(data)
    dims = set()
    for chart in data['charts']:
        d, count = surface(cuts, chart)
        require(d not in dims, 'duplicate cuboid')
        dims.add(d)
    require(len(dims) >= 6, 'too few cuboids')
    return sorted(dims), count

if __name__ == '__main__':
    source = Path(__file__).with_name('six_words.json')
    data = json.loads(source.read_text())
    print('PASS', verify(data))
    for mode in range(3):
        alt = json.loads(source.read_text())
        if mode == 0:
            alt['outline'] = 'E W ' + alt['outline']
        elif mode == 1:
            alt['charts'][0][2] += 1
        else:
            alt['charts'][1] = alt['charts'][0]
        try:
            verify(alt)
        except ValueError as e:
            print('rejected', mode, str(e))
        else:
            raise RuntimeError('corrupt input passed')
