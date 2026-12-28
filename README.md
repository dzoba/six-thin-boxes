# One polyomino for six boxes of unit thickness

**Chris Dzoba · December 2026**

**[Explore all six foldings in your browser](https://dzoba.github.io/six-thin-boxes/)**

The same sheet of **364,498 unit squares** covers each of six different integer-sided cuboids. Each box is just one unit thick. The sheet is connected by edges and has no holes, slits or point pinches.

Every square covers exactly one unit square of the chosen box. Each pair of neighboring squares agrees point for point along its common edge. These are six exact folded surface maps. A continuous collision-free motion from the plane is a separate question.

![Six views of the same patch of paper, colored by the face it covers on each box](diagram.svg)

Each panel shows the **same 723 paper squares** in a 52 × 36 window. Teal and blue distinguish the two broad faces. Orange marks the four thin sides. The sheet continues beyond the window. Use the slider in the [interactive viewer](https://dzoba.github.io/six-thin-boxes/) to move along the sheet. For offline use, download [explore.html](explore.html) and open it locally.

## The six cuboids

| Dimensions | Area |
|---|---:|
| 1 × 1,349 × 134 | 364,498 |
| 1 × 6,749 × 26 | 364,498 |
| 1 × 449 × 404 | 364,498 |
| 1 × 2,249 × 80 | 364,498 |
| 1 × 749 × 242 | 364,498 |
| 1 × 4,049 × 44 | 364,498 |

## Verify it

Run this in the repository with Python 3.10 or later. Only the standard library is needed.

```sh
python3 -B verify.py
```

The [compact checker](compact_check.py) expands the outline, verifies that it is a simple closed lattice path and checks all **2,186,988** unit-square images directly from the vertex formula. It also tests three deliberately damaged inputs.

For a second verification, allow several GB of RAM and about 52 MB of temporary disk space.

```sh
python3 -B verify.py --full
```

This also builds an explicit file containing every paper cell and its six positions, then checks coverage and agreement of the 3D corners by [independent code](check.py). There are 603,532 paper joins to check on each box.

## Reconstruct the certificate

The [9,958-byte input](six_words.json) encodes the boundary using three walks and gives six sets of integers for the surface maps. The [construction and proof](PROOF.md) define the encoding, maps and finite tests.

To save the expanded 51,466,788-byte JSON file, choose an unused output name.

```sh
python3 -B make_six.py surface.json
python3 -B check.py surface.json 6
```

The expanded SHA-256 is `26ff3652b8b2c2198d967cdb5f9a230c68560514e9531a3e05ff5061c7b68b25`.

## Earlier work and credit

[Demaine et al.](https://arxiv.org/abs/2611.04246) give constructions for four and five boxes. [Ryuhei Uehara’s collection](https://github.com/RyuheiUehara/common-box-folding-nets) already contains a [10,252-cell six-box net](https://github.com/RyuheiUehara/common-box-folding-nets/blob/a6c4555544f54a39771cad7eb99f725e216c8265/six-box-net-10252-folding-en.html) for six boxes of thickness two. Here all six boxes have thickness one. We make no claim of priority, minimum area or a maximum number of foldings.

Chris Dzoba directed this computational project using OpenAI Codex agents for construction, programming and verification. We obtained this example independently on December 26, 2026 and subsequently located the earlier six-box example.
