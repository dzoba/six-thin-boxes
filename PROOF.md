# Constructing and checking the six surface maps

## Statement

There is a disk polyomino of area 364,498 admitting six grid-edge foldings onto pairwise noncongruent cuboids with positive integer sides, each of thickness one. Here a folding assigns each paper square isometrically to a unit square of the surface, agrees on shared edges and covers the surface exactly once apart from common boundaries.

The data are in [six_words.json](six_words.json). The certificate has two parts, a simple closed walk in the square lattice and six maps defined on all its lattice vertices. Both can be checked with integer arithmetic.

## The paper

Start at (1,1). Read the space-separated tokens of `outline` from left to right.

* E, N, W and S are single unit steps east, north, west and south.
* X, Y and Z stand for the strings in `paths`, with lengths 4,818, 1,880 and 2,416 respectively.
* Lowercase reverses the order of the steps of a string. A leading minus changes the sign of every step. Thus reversing the traversal of X is written `-x`.

The 198 tokens expand to 250,928 unit steps. The terminal vertex equals the initial one. Every vertex before that return is distinct. Lattice edges of length one can meet only at lattice vertices unless they coincide, which would repeat a vertex. The contour is therefore simple. Its bounded region is a disk tiled by the unit squares inside it. The simple contour excludes point contacts between separate branches of the boundary.

The compact checker intersects the outline with vertical lines through cell centers. At each half-integer x, sort the heights of intersection and take the intervals between successive pairs. The interiors of the squares in those intervals are exactly the interior cells. This yields 364,498 squares. A second implementation fills the rows using horizontal lines and checks the signed area. The perimeter also gives the number of shared paper edges as (4 × 364,498 − 250,928) / 2 = 603,532.

## Mapping a vertex to a box

For each row in the following table, the target is the boundary of the rectangular solid [0,1] × [0,A−1] × [0,B−1]. The table is the `charts` field of the certificate, in order.

| A | B | u | v |
|---:|---:|---:|---:|
| 1350 | 135 | −2699 | −2115 |
| 6750 | 27 | −2699 | −2115 |
| 450 | 405 | 1801 | 1395 |
| 2250 | 81 | 1801 | 1395 |
| 750 | 243 | 1801 | 1395 |
| 4050 | 45 | 1 | 0 |

All rows have AB = 182,250. A box of dimensions 1 × (A−1) × (B−1) has surface area 2(AB−1), as required. The six sorted side triples differ.

At every paper vertex (x,y) form the Euclidean divisions below. The remainders are nonnegative even for negative coordinates.

```python
m, r = divmod(x - u - 1, A)
n, s = divmod(y - v - 1, B)
image = ((m + n) % 2,
         r if m % 2 == 0 else A - 1 - r,
         s if n % 2 == 0 else B - 1 - s)
```

The last two coordinates run back and forth between the endpoints of the long sides. When a coordinate reverses it spends one step at its endpoint while the first coordinate changes layers. That step crosses the thickness of the box.

## Finite proof

For each chart and every cell with lower-left corner (x,y), let P, Q, R, S be the vertex images at (x,y), (x+1,y), (x,y+1), (x+1,y+1), respectively. The [compact checker](compact_check.py) establishes the following facts directly.

1. P + S = Q + R, and the vectors Q − P and R − P have squared length 1. These integer vectors therefore each point along a signed coordinate axis.
2. P + S has exactly two odd coordinates. If the two unit vectors were parallel or antiparallel, all three coordinates would be even. Thus the vectors are perpendicular and the image is a unit square.
3. The even coordinate of P + S is either zero or twice the upper bound of that coordinate. The image square lies on the boundary. All coordinates stay within bounds by the vertex formula.
4. The doubled centers P + S are pairwise distinct within a chart. There are exactly as many as there are unit squares on the box, proving bijectivity.

The affine isometries of adjacent cells agree on both endpoints of each shared edge since the vertex function is global. They therefore agree everywhere along that edge. Together the checks give a continuous piecewise isometry onto each surface with no overlap of square interiors. They do not describe the motion of the paper during folding.

## Independent expanded check

[make_six.py](make_six.py) encodes every cell using an integer frame. In the resulting file, `cells` lists lower-left paper coordinates. For each box, `dims` lists its side lengths, `faces` gives the signed outward face numbers, and `frames` lists triples [doubled center, positive paper x direction, positive paper y direction]. Directions are signed coordinate axes numbered 1 to 3.

[check.py](check.py) reconstructs the four corners from each frame and enumerates the six faces of the target directly. It requires a bijection of unoriented unit quadrilaterals, the correct face label, and one common 3D position per paper vertex. It checks edge connectivity, Euler characteristic and the absence of diagonal pinches on the paper independently of the boundary encoding.

Run `python3 -B verify.py --full` for both checks. The SHA-256 of the compact input is `da31d64dd5bcf857a5419fc85089cd7b71573c78710134399dc841876cdd5faa`.
