# Independent quadrature check for the two length-six arms

Run from the restored proof root. Use CPython 3.12 with assertions enabled and the NumPy dependency of the proof package.

~~~text
py -3.12 -B -X utf8 <package>/replay/six_weights.py
py -3.12 -B -X utf8 <package>/replay/six_weights.py --primary
~~~

The first command checks both grids. The second checks only the tables used by `a24main`, `a26main` and `a27main`. The program reads `tmp/a228bind.json` and checks the local source files against that inventory. The release-level integrity check should be run separately. No compiler, native integration, archived score or saved quadrature output is needed. The original programs generate the tables in memory, so the verifier loads the actual Python entry points. The independent construction uses integers and standard-library fractions. NumPy serves the original table constructors and a small test of the calling convention.

This check establishes the finite domains, cell ordering, rank weights, interpolation quadratures, signed rounding and range estimates below. Its analytic inputs are the two-sided trial inequality for the volume centroid and the fact that the minimum of affine rows is concave. The geometric validity of the individual rows, assignments, score bounds, and combinatorial reduction to these arms remain separate parts of the proof. Use `arms.py --full --group 66` for the native and geometric replays.

## Domains and ordering

Write a trial plane as \(h+a t-b\ell\). The following single-arm pairs \((h,a)\) are in millionths.

~~~text
(1461977,  160956)   (1606491, -243973)
(2109549, -745923)   (3386297,-1586407)
(4828406,-1582159)
~~~

Give the first and last pairs an active flag. The flags of pairs two through four are the three bits of a mask in order of increasing significance. Set \(b=h\) for an active pair and \(b=1584244\) otherwise. For trial \(m=0,1,2\), split the integer \(18,21,45\), respectively, into low and high triples of bits for the two trial lists. Use all 25 sums between lists, marking a sum active when both summands are active. Add the active cutting row \(2320-1000t-2320\ell\) in ordinary units. The program verifies the 25 sums and flags against the original constructor. These are auxiliary planes for choosing a trial. They impose no geometric conditions on physical facet poles.

Intersect their nonnegative half-planes with the first quadrant. Every \(b\) is positive, so the result has full vertical fibres from zero to the upper boundary. The cutting row ensures \(t\le (58/25)(1-\ell)\). Where the fibre is empty take its height to be zero. The axis trial uses a separate interval, ending at the least \(h/(-a)\) for a negative slope among the active rows. Its endpoint is at most \(58/25\). The all-row correction uses another common endpoint \(213/100\).

For each distinct plane, impose the inequalities saying that it is minimal. The verifier intersects all pairs of supporting lines in homogeneous coordinates, checks all signs before division, and constructs the convex hull of the feasible intersections. Each set is bounded, hence this procedure gives every vertex. Interiors of cells for different planes are disjoint. The sums of the cell areas and three polynomial moments agree with the corresponding domain quantities. The verifier also checks the complete counterclockwise vertex cycles from the primary constructor, allowing a cyclic rotation. Only after this check does it use the recorded initial vertex for a fan.

Order the cells by increasing \(b\), breaking ties by \(h,a\). At a fixed \(t\), a lower envelope can pass, as \(\ell\) increases, only to a larger \(b\) except for ties along a negligible set. A direct adjacency test confirms this. Each interior edge occurs in both orientations. Each exterior edge occurs once, splitting the boundary at any intermediate vertices. Vertical edges have zero \(dt\) and the bottom contributes zero since \(\ell=0\). An upper edge of a counterclockwise cell runs to the left. Its jump is from the rank of that cell to the rank of the cell above it, or to the terminal value at the outer roof. All remaining jumps have strictly positive certified size. This includes the terminal jumps.

## Integrals

Use mass \(d\mu=24t\ell\,dt\,d\ell\). A cell taking the cumulative mass from \(u\) to \(v\) has weight
\[
 w=\frac{v^{3/2}-u^{3/2}}{v-u}.
\]
The terminal weight is \(3\sqrt R/2\), where \(R\) is the total mass. These are the rank averages already multiplied by the factor in the trial inequality. For \(x=p/q\ge0\), enclose \(\sqrt x=\sqrt{pq}/q\) by integer square tests on \(\sqrt{pq}\,10^{56}\), using a singleton when the root is exact. No floating approximation is used to determine a sign or a packed integer.

For a concave row minimum \(f\), the trial integral has contributions
\[
 \sum_C w_C\int_C24t f\,dt\,d\ell+
 \sum_E \Delta w_E\int_E24t\ell f\,dt ,
\]
where each jump edge is integrated with increasing \(t\). The linear interpolant of \(f\) at the vertices of a triangle or a segment is a lower bound, including where \(f\) is negative. The following operations compute the nodal coefficients of these interpolants.

* For the primary grid use the fan from the first vertex. For the second grid use the fan from the vertex mean. Each triangle has the lattice of barycentric integer triples of sum \(n\), scaled by \(1/n\). The elementary triangles have vertices \(k+e_i\) for triples of sum \(n-1\), and \(k+\mathbf 1-e_i\) for triples of sum \(n-2\). There are \(n^2\) equal-area triangles. The checker verifies counts and areas.
* The three edge midpoints with equal weights integrate polynomials of degree at most two exactly. This follows by testing \(1,\lambda_i,\lambda_i^2,\lambda_i\lambda_j\) in barycentric coordinates. Thus this rule integrates the mass and the product of \(24t\) with each affine nodal function. On a triangle of area \(A\), each edge midpoint contributes \(4At_{\rm mid}\) to each of its two endpoint coefficients before multiplication by the rank.
* On a jump edge use Simpson's rule on each subsegment, distributing the midpoint value of the linear interpolant equally between its endpoints. The integrand is cubic. On the axis the same argument applies to the density \(12t^2\). For an axis ending at \(d\), the weight sum and first weighted moment must equal \(4d^3\) and \(3d^4\).

The mixed coefficients have three extra checks. For \(f=1,t,\ell\) the exact totals are
\[
 \tfrac32\sqrt R\int_\Omega24t,\qquad
 \tfrac32\sqrt R\int_\Omega24t^2,\qquad 2R^{3/2}.
\]
The first two follow by adding the jumps on each vertical fibre. For the third, integration by parts gives the terminal term \(3R^{3/2}\) less the sum of rank times cell mass, which telescopes to \(R^{3/2}\).

## Rounding and signed arithmetic

For the primary scheme the verifier checks the complete multiset of four-integer rows, with multiplicity, against
\[
 \big(\lfloor Sw\rfloor,\lfloor Stw\rfloor,
       \lceil Stw\rceil,\lceil S\ell w\rceil\big),\qquad S=10^{10}.
\]
Here \(w\) now denotes the total coefficient at a node after all incident contributions. The two ends of each independent rational enclosure give the same packed row. Column order matters. The node order does not, since `a19fast.c` evaluates every row at every node and sums the minima. Its formula for \(h+at-b\ell\) uses column 1 for \(h\), column 2 or 3 for \(a\) according as \(a\ge0\) or \(a<0\), and column 4 for the subtracted \(b\ell\). This rounds down when \(h,b\ge0\). Taking the minimum preserves the bound. After summation the divisor is \(10^9\) for row units \(10^{-6}\) and result units \(10^{-7}\). For a negative numerator subtracting \(10^9-1\) before truncation toward zero gives the floor.

The driver bounds the absolute integer row coefficients by \(50\cdot10^6\). Bounding the sum of absolute products by this constant times columns 1, 3 and 4 added together gives at most \(3\,005\,653\,460\,000\,000\,000<2^{63}\) per node. The code also checks the signed 128-bit bound for sums with the rounding adjustment.

For `e24quad`, `e26quad` and `e27quad` the independent grid uses tuples
\[
 (\lfloor10^8t\rfloor,\ \lceil10^8\ell\rceil,\ \lfloor10^{12}w\rfloor).
\]
The verifier checks both the exact tuples and the driver's weaker upper enclosure by the last component plus two. A negative time coefficient uses the first coordinate plus one. A negative value of the rounded row minimum uses the upper weight. A nonnegative value uses the lower weight. Both choices bound the product below, even if rounding the row changes its sign. For the driver coefficient bound \(500\cdot10^6\), the absolute row expression is at most \(166\,000\,000\,500\,000\,000<2^{63}\). The weighted sums fit into signed 128-bit integers. Division by \(10^{18}\) with rounding down gives units \(10^{-8}\).

## Agreement across the three ranges

In `a24main`, `a26main` and `a27main` the same arrays apply throughout the geometric tables. The primary wrapper test supplies distinct trial rows, with the fifth and sixth rows in the assignable regime, and a diagnostic substitute for the native integration and reduction calls. It checks which actual array reaches each of the 17 integration calls, the complementary label pairings, and the adjustments made before reduction. No native score is inferred from this diagnostic. The mesh parameters and axis endpoints are also checked independently from the returned integer arrays in all three ranges. For the companion drivers the test compares their actual tables and does not invoke the native wrappers.

On one sign let \(a,b\) be the two sixth-row bits, including a dummy bit for a retained row. Both arms use plan \(a+b\) on that sign, and \(2-a-b\) on its complement. The local code chooses the sign with its own bit zero and enumerates the other bit \(j=0,1\). Reading the two signs in reverse covers the other cases. The signed adjustment to the first arm is \((a-b)(7,4)\), with opposite adjustment on the second arm. The cancellation is exact on each sign. The mixed domain need only be common to the two ends for a given sign. It need not agree across different plans or extend to the corresponding axial endpoint.

| Plan | Cells | Positive jumps | Axis endpoint | Primary mixed nodes | Companion mixed nodes |
|---|---:|---:|---:|---:|---:|
| 0 | 5 | 8 | \(58/25\) | 509 | 1226 |
| 1 | 8 | 12 | \(58/25\) | 669 | 1746 |
| 2 | 4 | 5 | \(3386297/1586407\) | 337 | 881 |

The primary subdivision counts on triangle sides, jump edges and axes are \(8,25,80\). The companion counts are \(10,32,100\). Both include both endpoints of every axis. A successful default run ends with `PASS 6+6 trial quadrature and shared tables both grids`.
