# Paraphrase reading sheet

30 competition and 30 research items, chosen at random with seed 20261105, each with both rewrites. The order is shuffled.

After each rewrite, replace the `_` with one letter.

- **E**, equivalent. It asks the same question, with the same quantities and conditions, so the answer cannot change.
- **C**, changed. A condition, quantity or the thing asked for differs, or the answer could differ.
- **A**, ambiguous. You cannot tell, or the rewrite is unclear enough that a careful solver might read it differently.

Judge the mathematics and not the style. Mark A rather than guess. The reference answer is shown where the benchmark has one.

## 1. brokenarxiv-0326_0031 (research)

**Original.** Let $G$ be any simply-connected simple algebraic group. Then the Finkelberg-Mirković Schubert scheme in the affine Grassmannian of $G$ associated to the quasi-minuscule coweight is a reduced scheme.

**Reference answer.** none given

**Kept notation.** Consider the affine Grassmannian of an arbitrary simply-connected simple algebraic group \(G\). The Finkelberg–Mirković Schubert scheme corresponding to the quasi-minuscule coweight is reduced.

Verdict, kept: _

**Rewritten notation.** Let \(H\) be an arbitrary simply connected simple algebraic group. Consider the Schubert scheme constructed by Finkelberg–Mirković inside its affine Grassmannian, corresponding to the quasi-minuscule coweight. Show that this scheme is reduced.

Verdict, rewritten: _

## 2. usamo_2026_0001 (competition)

**Original.** Annie is playing a game where she starts with a row of positive integers, written on a blackboard, each of which is a power of $2$. On each turn, she can erase two adjacent numbers and replace them with a power of $2$ that is greater than either of the erased numbers. This shortens the row of numbers, and she continues to take turns until only one number remains. Annie wins the game if the final remaining number is less than $4$ times the sum of the original numbers. Is it always possible for Annie to win, regardless of the starting row of numbers?

**Reference answer.** none given

**Kept notation.** A row on a blackboard consists of positive integers, all powers of $2$. Annie repeatedly chooses two neighboring entries, erases them, and writes in their place a power of $2$ strictly larger than both. She must continue until the row has been reduced to a single number. To win, this last number must be strictly less than $4$ times the sum of the entries in the initial row. Can Annie choose her moves to win for every possible initial row?

Verdict, kept: _

**Rewritten notation.** A player is given a finite row of positive integer powers of two. A legal move replaces a pair of neighboring entries by a single power of two strictly larger than both entries removed. Play ends when the row has been reduced to one entry.

Call the sum of the initial entries \(S\). For every possible starting row, is there a sequence of legal moves whose final entry is strictly smaller than \(S+S+S+S\)?

Verdict, rewritten: _

## 3. hmmt_feb_2026_0001 (competition)

**Original.** Compute the second smallest positive integer \( n \) such that

- \( n \) is divisible by 101, and
- the decimal representation of \( n \) contains the number 2026 as a consecutive sequence of digits.

**Reference answer.** 420261

**Kept notation.** Among all positive multiples of \(101\) whose decimal expansions include the consecutive digits \(2026\), determine the second smallest.

Verdict, kept: _

**Rewritten notation.** Among all positive multiples of \(101\) whose base-ten digits include the contiguous block \(2026\), what is the second smallest?

Verdict, rewritten: _

## 4. brokenarxiv-0326_0038 (research)

**Original.** Let $(X, \Sigma, \mu)$ be a finite non-atomic measure space, and let $1 \leq p < q < \infty$. A weighted composition operator $W$ is defined by $Wf = u \cdot (f \circ \varphi)$, where $u: X \to \mathbb{C}$ is a measurable function and $\varphi: X \to X$ is a non-singular measurable transformation. There exist non-zero nuclear weighted composition operators from $L^q(\mu)$ to $L^p(\mu)$.

**Reference answer.** none given

**Kept notation.** Consider a finite, non-atomic measure space \((X,\Sigma,\mu)\) and exponents satisfying \(1\leq p<q<\infty\). For a measurable function \(u:X\to\mathbb C\) and a measurable, non-singular map \(\varphi:X\to X\), define the weighted composition operator by
\[
(Wf)(x)=u(x)f(\varphi(x)).
\]
There are choices of \(u\) and \(\varphi\) for which \(W:L^q(\mu)\to L^p(\mu)\) is both non-zero and nuclear.

Verdict, kept: _

**Rewritten notation.** Suppose \((Y,\mathcal A,\nu)\) is a non-atomic measure space with \(\nu(Y)<\infty\), and choose exponents \(r,s\) satisfying \(1\le r<s<\infty\). Let \(a:Y\to\mathbb C\) be measurable and let \(\psi:Y\to Y\) be measurable and non-singular. Define the associated weighted composition map by
\[
(Tg)(y)=a(y)\,g(\psi(y)).
\]
There exist nonzero nuclear operators of this form mapping \(L^s(\nu)\) into \(L^r(\nu)\).

Verdict, rewritten: _

## 5. hmmt_feb_2026_0020 (competition)

**Original.** Let $ABCD$ and $WXYZ$ be squares such that $W$ lies on segment $\overline{AD}$, $X$ lies on segment $\overline{AB}$, and points $Y$ and $Z$ lie strictly inside $ABCD$. Given that $AW = 4$, $AX = 5$, and $AB = 12$, compute the area of triangle $\triangle BCY$.

**Reference answer.** 18

**Kept notation.** In square \(ABCD\), a second square \(WXYZ\) is positioned with vertices \(W\) and \(X\) on segments \(\overline{AD}\) and \(\overline{AB}\), respectively, while vertices \(Y\) and \(Z\) are strictly in the interior of \(ABCD\). If \(AW=4\), \(AX=5\), and \(AB=12\), what is the area of \(\triangle BCY\)?

Verdict, kept: _

**Rewritten notation.** A square \(PQRS\) has side length \(12\). A second square \(EFGH\) is positioned with \(E\) on side \(PS\) and \(F\) on side \(PQ\), while both \(G\) and \(H\) lie strictly inside \(PQRS\). The distances from \(P\) to \(E\) and \(F\) are \(4\) and \(5\), respectively. What is the area of triangle \(QRG\)?

Verdict, rewritten: _

## 6. aime_2026_0003 (competition)

**Original.** Find the number of integers less than or equal to 100 that are equal to $a+b+ab$ for some choice of distinct positive integers a and b.

**Reference answer.** 70

**Kept notation.** How many integers not exceeding \(100\) can be expressed as \(a+b+ab\), where \(a\) and \(b\) are distinct positive integers?

Verdict, kept: _

**Rewritten notation.** Let \(r\) and \(s\) be distinct positive integers. How many different integers no greater than \(100\) can be expressed as \((r+1)(s+1)-1\)?

Verdict, rewritten: _

## 7. brokenarxiv-0326_0051 (research)

**Original.** For every complete Riemannian surface $\Sigma$ without boundary, there exists a triangulation $G\subset \Sigma$ such that the inclusion of its simplicial 1-skeleton $G^{(1)} \hookrightarrow \Sigma$ (equipped with the path metric where all edges have length $1$) is a quasi-isometry.

**Reference answer.** none given

**Kept notation.** Let \(\Sigma\) be a complete Riemannian surface with no boundary. Then \(\Sigma\) admits a triangulation \(G\subset\Sigma\) for which the inclusion map
\[
G^{(1)}\hookrightarrow\Sigma
\]
is a quasi-isometry, where the simplicial \(1\)-skeleton \(G^{(1)}\) carries the path metric obtained by assigning length \(1\) to every edge.

Verdict, kept: _

**Rewritten notation.** Prove that every complete Riemannian surface \(M\) with no boundary admits a triangulation \(\mathcal T\) with the following property: if the graph consisting of the vertices and edges of \(\mathcal T\) is given the path metric in which each edge has unit length, then its natural inclusion into \(M\), endowed with its Riemannian distance, is a quasi-isometry.

Verdict, rewritten: _

## 8. hmmt_feb_2026_0006 (competition)

**Original.** Positive real numbers \( x, y, \) and \( z \) satisfy the following equations:

\[
xyz = 3,
\]
\[
(x-y)(y-z)(z-x) = 4,
\]
\[
(x+y)(y+z)(z+x) = 40.
\]

Compute the minimum possible value for \( x \).

Give the minimum value of x as an exact expression using only integers, rational numbers, and radicals (no trigonometric or inverse trigonometric functions, and no approximations).

**Reference answer.** (3+\sqrt{6})^{-1/3}

**Kept notation.** Among all triples \((x,y,z)\) of positive real numbers for which
\[
xyz=3,\qquad
(x-y)(y-z)(z-x)=4,\qquad
(x+y)(y+z)(z+x)=40,
\]
determine the smallest attainable value of \(x\).

Express your answer exactly using only integers, rational numbers, and radicals; do not use trigonometric functions, inverse trigonometric functions, or approximations.

Verdict, kept: _

**Rewritten notation.** Let \(a,b,c\) be strictly positive real numbers such that
\[
(a+c)(a+b)(b+c)=40,\qquad
(b-a)(c-b)(c-a)=4,\qquad
c=\frac{3}{ab}.
\]
What is the smallest possible value of \(a\)?

Express your answer exactly using only integers, rational numbers, and radicals, without approximations or trigonometric or inverse trigonometric functions.

Verdict, rewritten: _

## 9. aime_2026_0001 (competition)

**Original.** Find the number of positive integer palindromes written in base $10$ with no zero digits, and whose digits add up to $13$. For example, $42124$ has these properties. Recall that a palindrome is a number whose representation reads the same from left to right as from right to left.

**Reference answer.** 62

**Kept notation.** How many positive integers have a base-\(10\) representation that contains no digit \(0\), has digit sum \(13\), and reads identically forwards and backwards? Such numbers are called palindromes; \(42124\) is one example satisfying all these conditions.

Verdict, kept: _

**Rewritten notation.** How many positive integers have a decimal representation containing no zeros, with digit sum thirteen, that reads identically forwards and backwards? For instance, forty-two thousand one hundred twenty-four is one such palindrome.

Verdict, rewritten: _

## 10. hmmt_feb_2026_0028 (competition)

**Original.** Let $ABC$ be triangle with incenter $I$ and incircle $\omega$. The circumcircle of triangle $BIC$ intersects $\omega$ at points $E$ and $F$. Suppose that $\Gamma \neq \omega$ is a circle passing through $E$ and $F$ and tangent to lines $AB$ and $AC$. If $AB = 5$, $AC = 7$, and $\Gamma$ has twice the radius of $\omega$, compute $BC$.

**Reference answer.** 3 + \sqrt{11}

**Kept notation.** In triangle \(ABC\), the side lengths are \(AB=5\) and \(AC=7\). Let \(I\) denote its incenter and \(\omega\) its incircle, and let \(E\) and \(F\) be the intersection points of \(\omega\) with the circumcircle of \(BIC\). A circle \(\Gamma\), distinct from \(\omega\), passes through both \(E\) and \(F\) and is tangent to the lines \(AB\) and \(AC\). Given that the radius of \(\Gamma\) is twice that of \(\omega\), determine \(BC\).

Verdict, kept: _

**Rewritten notation.** In a triangle \(PQR\), the sides \(PQ\) and \(PR\) have lengths \(5\) and \(7\), respectively. Let \(J\) be its incenter and let \(\sigma\) denote its incircle. The circle through \(Q,J,R\) meets \(\sigma\) at \(U\) and \(V\). A second circle, distinct from \(\sigma\), passes through \(U,V\), is tangent to both lines \(PQ\) and \(PR\), and has radius twice the inradius of \(PQR\). Determine the length of \(QR\).

Verdict, rewritten: _

## 11. hmmt_feb_2026_0025 (competition)

**Original.** Let \(ABC\) be a triangle, and \(M\) be the midpoint of segment \(\overline{BC}\). Points \(P\) and \(Q\) lie on segments \(\overline{AB}\) and \(\overline{AC}\), respectively, so that \(\angle PMB = \angle QMC = \frac{1}{2}\angle BAC\). Given that \(AP = 1\), \(AQ = 3\), and \(BC = 8\), compute \(BP\).

**Reference answer.** \sqrt{17} - 1

**Kept notation.** In triangle \(ABC\), the midpoint of \(\overline{BC}\) is \(M\), and \(BC=8\). Choose \(P\in\overline{AB}\) and \(Q\in\overline{AC}\) such that \(AP=1\), \(AQ=3\), and
\[
\angle PMB=\angle QMC=\frac12\angle BAC.
\]
What is the length of \(BP\)?

Verdict, kept: _

**Rewritten notation.** In triangle \(XYZ\), the side \(YZ\) has length \(8\), and \(N\) is its midpoint. Choose \(U\) on segment \(XY\) and \(V\) on segment \(XZ\) with \(XU=1\) and \(XV=3\). Each of the angles \(UNY\) and \(VNZ\) measures half the angle \(YXZ\). Find the length of \(YU\).

Verdict, rewritten: _

## 12. arxivmath-0626_0005 (research)

**Original.** Suppose that pebbles are distributed on the vertices of a directed graph $D$. A directed pebbling step $u \to v$ along an arc $u \to v$ removes two pebbles from $u$ and places one pebble on $v$. The stacking number $\text{stack}(D)$ is the least integer $t \ge 2$ such that every configuration with $t$ pebbles can be transformed by a finite sequence of pebbling steps into a configuration with all remaining pebbles on a single vertex. Let $C_n$ be the directed $n$-cycle. For $n \ge 2$, what is the exact formula for $\text{stack}(C_n)$ as a function of $n$?

**Reference answer.** n(2^{n-1}-1)+1

**Kept notation.** Place pebbles on the vertices of a directed graph \(D\). A legal move along an arc \(u\to v\) takes two pebbles away from \(u\) and adds one pebble to \(v\). Define \(\operatorname{stack}(D)\) to be the smallest integer \(t\ge 2\) for which every placement of \(t\) pebbles admits a finite sequence of legal moves leaving all surviving pebbles at one vertex. If \(C_n\) denotes the directed cycle on \(n\) vertices, determine an exact expression for \(\operatorname{stack}(C_n)\) in terms of \(n\), for every \(n\ge 2\).

Verdict, kept: _

**Rewritten notation.** Place pebbles on the vertices of a digraph \(G\). A legal move consists of taking two pebbles from a vertex \(x\) and adding one pebble to a vertex \(y\), provided there is an arc directed from \(x\) to \(y\).

Define \(s(G)\) to be the smallest integer at least two for which every placement of that many pebbles can, after finitely many legal moves, have all surviving pebbles gathered at one vertex.

For each integer \(m\) at least two, let \(Z_m\) be the cycle on \(m\) vertices with all arcs oriented cyclically. Determine an exact expression for \(s(Z_m)\) in terms of \(m\).

Verdict, rewritten: _

## 13. aime_2026_0016 (competition)

**Original.** The figure below shows a grid of $10$ squares in a row. Each square has a diagonal connecting its lower left vertex to its upper right vertex. A bug moves along the line segments from vertex to vertex, never traversing the same segment twice and never moving from right to left along a horizontal or diagonal segment. Let $N$ be the number of paths the bug can take from the lower left corner ($A$) to the upper right corner ($B$). One such path from $A$ to $B$ is shown by the thick line segments in the figure. Find $\sqrt{N}$.

[asy]
size(12cm);
draw((0, 0)--(0, 1));
for (int i = 0; i <= 9; i += 1)
{
draw((i, 1)--(i + 1, 1)--(i + 1, 0)--(i, 0)--(i + 1, 1));
}
draw((0, 0)--(0, 1)--(2, 1)--(2, 0)--(3, 1)--(3, 0)--(4, 1)--(4, 0)--(5, 0)--(5, 1)--(6, 1)--(6, 0)--(7, 1)--(8, 1)--(8, 0)--(10, 0)--(10, 1), red + linewidth(2));
label("$A$", (0, 0), dir(180));
label("$B$", (10, 1), dir(0));
[/asy]

**Reference answer.** 243

**Kept notation.** A row of \(10\) adjacent squares is drawn below, with a diagonal in each square running from its bottom-left vertex to its top-right vertex. Starting at the bottom-left corner \(A\), a bug travels along the drawn segments between vertices to reach the top-right corner \(B\). It may not use any segment more than once, and every move along a horizontal or diagonal segment must be from left to right. The thick segments illustrate one permitted route.

If \(N\) denotes the total number of permitted paths from \(A\) to \(B\), determine \(\sqrt{N}\).

[asy]
size(12cm);
draw((0, 0)--(0, 1));
for (int i = 0; i <= 9; i += 1)
{
draw((i, 1)--(i + 1, 1)--(i + 1, 0)--(i, 0)--(i + 1, 1));
}
draw((0, 0)--(0, 1)--(2, 1)--(2, 0)--(3, 1)--(3, 0)--(4, 1)--(4, 0)--(5, 0)--(5, 1)--(6, 1)--(6, 0)--(7, 1)--(8, 1)--(8, 0)--(10, 0)--(10, 1), red + linewidth(2));
label("$A$", (0, 0), dir(180));
label("$B$", (10, 1), dir(0));
[/asy]

Verdict, kept: _

**Rewritten notation.** Ten squares are placed side by side in a single horizontal strip. Draw all their edges and, inside each square, the diagonal joining its bottom-left corner to its top-right corner.

An insect starts at the bottom-left corner of the strip, labeled \(P\), and finishes at its top-right corner, labeled \(Q\). It travels along the drawn segments between adjacent vertices. No segment may be used more than once, and every horizontal or diagonal move must go to the right; vertical moves may go either up or down.

If there are \(T\) possible routes from \(P\) to \(Q\), what is the nonnegative square root of \(T\)?

Verdict, rewritten: _

## 14. arxivmath-0626_0009 (research)

**Original.** Let $I_X$ be the defining ideal of a finite reduced set of points $X$ in the projective plane $\mathbb{P}^2_k$ over an algebraically closed field $k$ of characteristic zero. The relation type of $I_X$, denoted $\text{rt}(X)$, is defined as the maximal $T$-degree of a minimal generator of the defining ideal of the Rees algebra of $I_X$. If $X$ consists of exactly $11$ points in generic position in $\mathbb{P}^2_k$, what is the value of $\text{rt}(X)$?

**Reference answer.** 5

**Kept notation.** Over an algebraically closed field \(k\) of characteristic zero, consider a finite reduced point set \(X\subset\mathbb{P}^2_k\) with defining ideal \(I_X\). Write \(\operatorname{rt}(X)\) for the relation type of \(I_X\): the largest \(T\)-degree among the minimal generators of the defining ideal of its Rees algebra. Determine \(\operatorname{rt}(X)\) when \(X\) comprises exactly \(11\) points in generic position.

Verdict, kept: _

**Rewritten notation.** Let \(F\) be an algebraically closed field of characteristic zero, and let \(Z\) be a reduced collection of eleven points in generic position in the projective plane over \(F\). Write \(J\) for its defining ideal. Define the relation type \(\rho(Z)\) as the largest degree, measured in the presentation variables of the Rees algebra of \(J\), among the minimal generators of that algebra’s defining ideal. What is \(\rho(Z)\)?

Verdict, rewritten: _

## 15. aime_2026_0017 (competition)

**Original.** Let $ABCDE$ be a nonconvex pentagon with internal angles $\angle A = \angle E = 90^\circ$ and $\angle B = \angle D = 45^\circ.$ Suppose that $DE < AB, AE = 20, BC = 14\sqrt2,$ and points $B,C,$ and $D$ lie on the same side of line $AE.$ Suppose further that $AB$ is an integer with $AB < 2026$ and the area of pentagon $ABCDE$ is an integer multiple of $16.$ Find the number of possible values of $AB.$

**Reference answer.** 503

**Kept notation.** Consider a nonconvex pentagon \(ABCDE\) whose interior angles at \(A\) and \(E\) are \(90^\circ\), and whose interior angles at \(B\) and \(D\) are \(45^\circ\). The vertices \(B,C,D\) all lie on the same side of the line \(AE\), and the side lengths satisfy
\[
AE=20,\qquad BC=14\sqrt2,\qquad DE<AB.
\]
If \(AB\) is an integer less than \(2026\) and the area of \(ABCDE\) is an integer multiple of \(16\), how many different values can \(AB\) take?

Verdict, kept: _

**Rewritten notation.** Consider a nonconvex pentagon \(PQRST\), with its vertices named in boundary order. The interior angles at \(P\) and \(T\) are right angles, while those at \(Q\) and \(S\) each measure \(45^\circ\). The vertices \(Q,R,S\) all lie in the same open half-plane bounded by the line \(PT\).

The side \(PT\) has length \(20\), the side \(QR\) has length \(\sqrt{392}\), and \(ST\) is shorter than \(PQ\). In addition, \(PQ\) has an integer length at most \(2025\), and the pentagon’s area is sixteen times an integer.

How many distinct lengths of \(PQ\) are possible?

Verdict, rewritten: _

## 16. brokenarxiv-0326_0009 (research)

**Original.** Let $L$ be an $n$-component framed link in $S^3$. If framed surgery on $L$ produces a connected sum of $n$ three-manifolds, each having the homology of $S^1 \times S^2$, then $L$ is handleslide equivalent to an $n$-component split link.

**Reference answer.** none given

**Kept notation.** Suppose that surgery on a framed link \(L \subset S^3\) with \(n\) components yields a connected sum of \(n\) three-manifolds, each with the homology of \(S^1 \times S^2\). Then a sequence of handleslides transforms \(L\) into a split link with \(n\) components.

Verdict, kept: _

**Rewritten notation.** Suppose \(K\) is a framed link with \(r\) components in the three-sphere. Assume that surgery with the prescribed framings yields a connected sum of \(r\) three-manifolds, each with the same homology as the product of a circle and a two-sphere. Then \(K\) is equivalent, under handleslides, to a split link with \(r\) components.

Verdict, rewritten: _

## 17. arxivmath-0626_0015 (research)

**Original.** Let $f(n,H)$ be the maximum number of copies (as subgraphs) of a graph $H$ in a planar graph of order $n$. Let $K_{1,3}^+$ denote the claw graph $K_{1,3}$ with one additional edge. For all $n \ge 4$, what is the exact value of $f(n,K_{1,3}^+)$ as a function of $n$?

**Reference answer.** 4n^2-12n-4

**Kept notation.** For a graph \(H\), define \(f(n,H)\) to be the largest number of subgraphs isomorphic to \(H\) that an \(n\)-vertex planar graph can contain. Write \(K_{1,3}^{+}\) for the graph obtained by adding one edge to the claw \(K_{1,3}\). Determine \(f(n,K_{1,3}^{+})\) exactly as a function of \(n\), for every \(n \ge 4\).

Verdict, kept: _

**Rewritten notation.** For a graph \(J\), write \(M_J(v)\) for the largest number of subgraphs isomorphic to \(J\) that can occur in a planar graph with \(v\) vertices; these subgraphs need not be induced. Let \(T\) be the graph formed from a triangle by adding a fourth vertex adjacent to exactly one vertex of the triangle.

Determine \(M_T(v)\) exactly as a function of \(v\), for every integer \(v\) at least four.

Verdict, rewritten: _

## 18. brokenarxiv-0626_0031 (research)

**Original.** Let $G$ be a finite cyclic group of order $p^n$, where $p$ is a prime and $n$ is a positive integer. Let $H$ be a subgroup of the automorphism group $\operatorname{Aut}(G)$, and let $\mathcal{S}(G, H)$ denote the orbit Schur ring over $G$ formed by the orbits of $H$. The Terwilliger algebra of the association scheme derived from $\mathcal{S}(G, H)$ is almost commutative if and only if $H$ is the trivial subgroup or $H = \operatorname{Aut}(G)$.

**Reference answer.** none given

**Kept notation.** Fix a prime \(p\) and a positive integer \(n\), and take a cyclic group \(G\) of order \(p^n\). For any subgroup \(H\leq \operatorname{Aut}(G)\), write \(\mathcal{S}(G,H)\) for the orbit Schur ring over \(G\) whose basic sets are the \(H\)-orbits. Then the association scheme corresponding to \(\mathcal{S}(G,H)\) has an almost commutative Terwilliger algebra exactly when either \(H=\{1\}\) or \(H=\operatorname{Aut}(G)\).

Verdict, kept: _

**Rewritten notation.** Fix a prime \(\ell\) and an integer \(r\geq 1\), and let \(C\) be a cyclic group with \(\ell^{\,r}\) elements. Choose a subgroup \(K\leq \operatorname{Aut}(C)\), and form the orbit Schur ring whose basic sets are the \(K\)-orbits on \(C\). Show that the Terwilliger algebra of the associated association scheme is almost commutative precisely when \(K\) consists only of the identity automorphism or is the full automorphism group of \(C\).

Verdict, rewritten: _

## 19. brokenarxiv-0626_0033 (research)

**Original.** Let $d \ge 2$ and $X$ be a $d$-dimensional fractional Brownian motion with Hurst parameter $H \in (1/4, 1/2]$ defined on the canonical space $\Omega = \{\omega \in C([0,1], \mathbb{R}^d) : \omega_0 = 0\}$ with its Borel $\sigma$-algebra and Gaussian measure. Let $\eta \in (0, H)$ such that $1/\eta < \lfloor 1/H \rfloor + 1$. A local $\eta$-H\u00f6lder rough path lift of $X$ is a random variable $\mathbf{X}: \Omega \to C^{\eta-\text{H\u00f6l}}([0,1], \mathcal{G}^{\lfloor 1/H \rfloor}(\mathbb{R}^d))$ such that its first level is $X$ and for any $0 \leq s \leq t \leq 1$ and $\alpha_1, \dots, \alpha_n \in \{1, \dots, d\}$ with $n \le \lfloor 1/H \rfloor$, the component $\mathbf{X}_{s,t}^{\alpha_1 \dots \alpha_n}$ is measurable with respect to the $\sigma$-algebra generated by the increments $u \mapsto X_u^{\alpha} - X_s^{\alpha}$ for $u \in [s,t]$ and $\alpha \in \{\alpha_1, \dots, \alpha_n\}$. We say $\mathbf{X}$ is square-integrable if its components are in $L^2(\Omega)$. 

Among all local, square-integrable $\eta$-H\u00f6lder rough path lifts of $X$ that are invariant in law under time translation ($\mathbf{X}_{s,t} \sim \mathbf{X}_{0,t-s}$), scaling ($\mathbf{X}_{s,t}^{(n)} \sim (t-s)^{nH}\mathbf{X}_{0,1}^{(n)}$), and coordinate permutation ($\sigma_* \mathbf{X} \sim \mathbf{X}$ for all permutations $\sigma \in \mathfrak{S}_d$), the canonical lift is the unique such lift for all $H \in (1/4, 1/2]$.

**Reference answer.** none given

**Kept notation.** Fix \(d \ge 2\) and \(H \in (1/4,1/2]\). On the canonical path space
\[
\Omega=\{\omega\in C([0,1],\mathbb{R}^d):\omega_0=0\},
\]
equipped with its Borel \(\sigma\)-algebra and Gaussian measure, let \(X\) be a \(d\)-dimensional fractional Brownian motion of Hurst parameter \(H\). Choose \(\eta\in(0,H)\) satisfying
\[
\frac1\eta<\left\lfloor\frac1H\right\rfloor+1.
\]

Consider random variables
\[
\mathbf X:\Omega\longrightarrow
C^{\eta\text{-Höl}}\!\left([0,1],
\mathcal G^{\lfloor1/H\rfloor}(\mathbb R^d)\right)
\]
whose first level is \(X\). Such a lift is called local if, whenever \(0\le s\le t\le1\), \(n\le\lfloor1/H\rfloor\), and \(\alpha_1,\ldots,\alpha_n\in\{1,\ldots,d\}\), its component \(\mathbf X_{s,t}^{\alpha_1\cdots\alpha_n}\) is measurable with respect to
\[
\sigma\!\left(
X_u^\alpha-X_s^\alpha:
u\in[s,t],\ 
\alpha\in\{\alpha_1,\ldots,\alpha_n\}
\right).
\]
Call the lift square-integrable when all its components belong to \(L^2(\Omega)\).

Restrict attention to local, square-integrable \(\eta\)-Hölder rough path lifts that obey the following distributional symmetries:
\[
\mathbf X_{s,t}\sim\mathbf X_{0,t-s},
\qquad
\mathbf X_{s,t}^{(n)}
\sim(t-s)^{nH}\mathbf X_{0,1}^{(n)},
\qquad
\sigma_*\mathbf X\sim\mathbf X
\quad\text{for every }\sigma\in\mathfrak S_d.
\]
These express invariance in law under time translation, scaling, and permutation of coordinates, respectively. For every \(H\in(1/4,1/2]\), the canonical lift is the only lift in this class.

Verdict, kept: _

**Rewritten notation.** Fix an integer \(m\geq 2\), and let \(B\) be an \(m\)-dimensional fractional Brownian motion with Hurst index \(h\in(1/4,1/2]\). Work on the canonical path space
\[
\mathcal W=C_0([0,1];\mathbb R^m),
\]
consisting of continuous paths that start at the origin, equipped with its Borel \(\sigma\)-field and the Gaussian law of \(B\). Put \(N=\lfloor h^{-1}\rfloor\), and choose a Hölder exponent \(\beta\) satisfying
\[
0<\beta<h,\qquad \beta^{-1}<N+1.
\]

Consider random geometric rough paths
\[
\mathbf B:\mathcal W\longrightarrow
C^{\beta\text{-Höl}}\bigl([0,1];\mathcal G^N(\mathbb R^m)\bigr)
\]
whose first level agrees with \(B\). Call such a lift local when, for every interval \([a,b]\subseteq[0,1]\), every order \(k\in\{1,\ldots,N\}\), and every choice of coordinate labels \(j_1,\ldots,j_k\in\{1,\ldots,m\}\), the coefficient \(\mathbf B_{a,b}^{j_1\cdots j_k}\) is measurable with respect to
\[
\sigma\!\left(
B_v^j-B_a^j:\ a\leq v\leq b,\ 
j\in\{j_1,\ldots,j_k\}
\right).
\]
Require also that every component of the lift be square-integrable.

Restrict attention to these local, square-integrable lifts whose laws have all of the following symmetries:

- Relabelling coordinates leaves the law unchanged: for every permutation \(\pi\) of the \(m\) coordinates,
  \[
  \mathcal L(\pi_*\mathbf B)=\mathcal L(\mathbf B).
  \]
- Increments are stationary: whenever \(a,r\geq0\) and \(a+r\leq1\),
  \[
  \mathcal L(\mathbf B_{a,a+r})=\mathcal L(\mathbf B_{0,r}).
  \]
- Each level has the fractional Brownian scaling law: for the same \(a,r\) and each \(1\leq k\leq N\),
  \[
  \mathcal L\!\left(\mathbf B_{a,a+r}^{(k)}\right)
  =
  \mathcal L\!\left(r^{kh}\mathbf B_{0,1}^{(k)}\right).
  \]

For every Hurst index in the stated range, the canonical rough path lift is the unique lift satisfying all these requirements.

Verdict, rewritten: _

## 20. hmmt_feb_2026_0029 (competition)

**Original.** Let $ABC$ be a triangle with centroid $G$ and circumcenter $O$. Suppose that the orthocenter of triangle $AGO$ lies on line $BC$. Given that $AB = 11$ and $AC = 13$, compute $BC$.

**Reference answer.** \frac{\sqrt{1740}}{3}

**Kept notation.** In triangle \(ABC\), let \(G\) denote the centroid and \(O\) the circumcenter. If the orthocenter of \(\triangle AGO\) is on the line through \(B\) and \(C\), determine the length of \(BC\), given that \(AB=11\) and \(AC=13\).

Verdict, kept: _

**Rewritten notation.** In triangle \(PQR\), sides \(PQ\) and \(PR\) have lengths \(11\) and \(13\), respectively. Let \(M\) denote its centroid and \(U\) its circumcenter. If the orthocenter of triangle \(PMU\) lies on the line through \(Q\) and \(R\), find the length of \(QR\).

Verdict, rewritten: _

## 21. hmmt_feb_2026_0000 (competition)

**Original.** A line intersects the graph of \( y = x^2 + \frac{2}{x} \) at three distinct points. Given that the \( x \)-coordinates of two of the points are 6 and 7, respectively, compute the \( x \)-coordinate of the third point.

**Reference answer.** -\frac{1}{21}

**Kept notation.** Three distinct points on the curve \(y=x^2+\frac{2}{x}\) lie on a single straight line. Two of these points have \(x\)-coordinates \(6\) and \(7\). What is the \(x\)-coordinate of the remaining point?

Verdict, kept: _

**Rewritten notation.** In the \((u,v)\)-plane, a straight line meets the curve \(v=\dfrac{u^{3}+2}{u}\), with \(u\ne 0\), at three distinct points. Two of these intersections have horizontal coordinates 6 and 7. What is the horizontal coordinate of the remaining intersection?

Verdict, rewritten: _

## 22. hmmt_feb_2026_0017 (competition)

**Original.** A regular hexagon with side length 4 is subdivided into a lattice of 96 equilateral triangles of side length 1. Let $S$ be the set of all vertices of this lattice. Compute the number of nondegenerate triangles with vertices in $S$ that contain the center of the hexagon strictly in their interior.

**Reference answer.** 6992

**Kept notation.** Tile a regular hexagon of side length \(4\) with \(96\) equilateral triangles, each of side length \(1\), and denote the set of all vertices in this triangular lattice by \(S\). How many nondegenerate triangles whose vertices belong to \(S\) have the hexagon’s center strictly inside them?

Verdict, kept: _

**Rewritten notation.** Tile a regular hexagon of side length four with 96 unit equilateral triangles, and denote the collection of all tiling vertices by \(V\). How many triangles of positive area whose three vertices belong to \(V\) have the hexagon’s center in their interior, rather than on their boundary?

Verdict, rewritten: _

## 23. hmmt_feb_2026_0008 (competition)

**Original.** Compute

\[ \sum_{k=1}^{\infty} \left( 2^{-\lfloor 101k/1 \rfloor} + 2^{-\lfloor 101k/2 \rfloor} + \cdots + 2^{-\lfloor 101k/100 \rfloor} \right). \]

**Reference answer.** 50(1 - \frac{1}{2^{101} - 1})

**Kept notation.** Determine the value of the infinite series
\[
\sum_{k=1}^{\infty}\sum_{j=1}^{100}2^{-\left\lfloor \frac{101k}{j}\right\rfloor}.
\]

Verdict, kept: _

**Rewritten notation.** Find the exact value of
\[
\sum_{j=1}^{100}\sum_{n=1}^{\infty}
\frac{1}{2^{\left\lfloor \frac{101n}{j}\right\rfloor}},
\]
where \(\lfloor x\rfloor\) denotes the greatest integer not exceeding \(x\).

Verdict, rewritten: _

## 24. aime_2026_0010 (competition)

**Original.** The integers from $1$ to $64$ are placed in some order into an $8 \times 8$ grid of cells with one number in each cell. Let $a_{i,j}$ be the number placed in the cell in row $i$ and column $j,$ and let $M$ be the sum of the absolute differences between adjacent cells. That is,
\[
M = \sum^8_{i=1} \sum^7_{j=1} (|a_{i,j+1} - a_{i,j}| + |a_{j+1,i} - a_{j,i}|).
\]
Find the remainder when the maximum possible value of $M$ is divided by $1000.$

**Reference answer.** 896

**Kept notation.** Fill an \(8\times 8\) array with the integers \(1,2,\ldots,64\), using each integer exactly once. Write \(a_{i,j}\) for the entry in row \(i\), column \(j\). For every pair of cells sharing a side, take the absolute difference of their entries, and add all these differences to obtain
\[
M=\sum_{i=1}^{8}\sum_{j=1}^{7}
\left(\lvert a_{i,j+1}-a_{i,j}\rvert+\lvert a_{j+1,i}-a_{j,i}\rvert\right).
\]
What remainder is obtained upon dividing the largest attainable value of \(M\) by \(1000\)?

Verdict, kept: _

**Rewritten notation.** Fill a square board with eight rows and eight columns using each integer from 1 through 64 exactly once. For every pair of cells sharing a side, take the absolute difference of their entries, and let \(T\) be the total of these differences, counting each pair once.

What remainder is obtained when the largest attainable value of \(T\) is divided by 1000?

Verdict, rewritten: _

## 25. arxivmath-0326_0009 (research)

**Original.** Let $n \ge 2$ be an integer. Let $D_n = \{-n+1, -n+2, \dots, n-1\}$. Let $\mathbb{D}$ be the open unit disk in $\mathbb{C}$. Let $M_n$ be the set of $c \in \mathbb{C} \setminus \overline{\mathbb{D}}$ such that there exists a sequence $(d_k)_{k \ge 1}$ of elements in $D_n$ satisfying $1 + \sum_{k=1}^\infty d_k c^{-k} = 0$. Let $X_n = \{c \in \mathbb{C} \setminus \overline{\mathbb{D}} : |c - 1| < \sqrt{2n} \text{ and } |c + 1| < \sqrt{2n}\}$. What is the smallest integer $n \ge 2$ such that $M_n \setminus \mathbb{R} \subset X_n$?

**Reference answer.** 20

**Kept notation.** For each integer \(n\ge 2\), define the digit set
\[
D_n=\{-n+1,-n+2,\ldots,n-1\},
\]
and write \(\mathbb D\) for the open unit disk in \(\mathbb C\). Consider the sets
\[
M_n=\left\{c\in\mathbb C\setminus\overline{\mathbb D}:
1+\sum_{k=1}^{\infty}d_kc^{-k}=0
\text{ for some sequence }(d_k)_{k\ge1}\text{ with }d_k\in D_n\right\}
\]
and
\[
X_n=\left\{c\in\mathbb C\setminus\overline{\mathbb D}:
|c-1|<\sqrt{2n}\ \text{and}\ |c+1|<\sqrt{2n}\right\}.
\]
Determine the least integer \(n\ge2\) for which every nonreal element of \(M_n\) belongs to \(X_n\); equivalently,
\[
M_n\setminus\mathbb R\subset X_n.
\]

Verdict, kept: _

**Rewritten notation.** For each integer \(m\) greater than one, take the digit set
\[
A_m=\{j\in\mathbb Z:|j|<m\}.
\]
Define \(E_m\) to consist of all complex numbers \(z\) with \(|z|>1\) for which some sequence \((a_r)_{r\ge1}\) drawn from \(A_m\) satisfies
\[
\sum_{r=1}^{\infty}\frac{a_r}{z^r}=-1.
\]
Also define
\[
L_m=\left\{z\in\mathbb C:\ |z|>1,\quad
\max\bigl\{|1+z|^2,\ |1-z|^2\bigr\}<2m\right\}.
\]
Determine the least integer \(m\) greater than one for which every nonreal element of \(E_m\) belongs to \(L_m\).

Verdict, rewritten: _

## 26. arxivmath-0326_0018 (research)

**Original.** Let $T:[0,1]\to \mathbb{R}$ be the Takagi function, defined by $T(x) = \sum_{n=0}^\infty \frac{1}{2^n} \min_{m \in \mathbb{Z}} |2^n x - m|$. Consider the discrete dynamical system generated by iterating $T$. For Lebesgue almost every point $x\in [0,1]$, what is the value of $\lim_{n \to \infty} T^n(x)$?

**Reference answer.** \frac{2}{3}

**Kept notation.** Define the Takagi map \(T:[0,1]\to\mathbb{R}\) by
\[
T(x)=\sum_{n=0}^{\infty}\frac{1}{2^n}\min_{m\in\mathbb{Z}}|2^n x-m|.
\]
Starting from \(x\in[0,1]\), repeatedly apply \(T\), with \(T^n(x)\) denoting its \(n\)-fold iterate. Determine
\[
\lim_{n\to\infty}T^n(x)
\]
for Lebesgue almost every initial point \(x\in[0,1]\).

Verdict, kept: _

**Rewritten notation.** Define the Takagi map \(F:[0,1]\to\mathbb{R}\) by
\[
F(u)=\sum_{k=1}^{\infty}2^{1-k}\,\operatorname{dist}\!\left(2^{k-1}u,\mathbb{Z}\right),
\]
where \(\operatorname{dist}(v,\mathbb{Z})\) is the distance from \(v\) to the nearest integer.

Starting from \(u_0=a\) in the unit interval, form the sequence \(u_{j+1}=F(u_j)\). What value does \(u_j\) approach as \(j\to\infty\) for Lebesgue-almost every starting point \(a\)?

Verdict, rewritten: _

## 27. brokenarxiv-0326_0042 (research)

**Original.** Let $P$ be a set of $n$ points in convex position in the plane. The flip graph $F(P)$ has a vertex for each non-crossing spanning tree on $P$ and an edge between any two spanning trees that can be transformed into each other by the exchange of a single edge. The problem of computing the shortest path distance in $F(P)$ between two given non-crossing spanning trees can be solved in polynomial time.

**Reference answer.** none given

**Kept notation.** Suppose \(P\) consists of \(n\) points in the plane in convex position. Define \(F(P)\) to be the graph whose vertices represent the non-crossing spanning trees on \(P\), with two vertices adjacent precisely when one tree is obtained from the other by replacing a single edge. Given two such trees, their shortest-path distance in \(F(P)\) can be computed in polynomial time.

Verdict, kept: _

**Rewritten notation.** Suppose \(Q\) consists of \(m\) points in the plane, all in convex position. Form a graph \(\mathcal{G}_Q\) whose vertices represent the non-crossing spanning trees with vertex set \(Q\). Two vertices are adjacent precisely when one represented tree is obtained from the other by deleting one edge and inserting another. Given any two such trees, their shortest-path distance in \(\mathcal{G}_Q\) can be computed in polynomial time.

Verdict, rewritten: _

## 28. usamo_2026_0004 (competition)

**Original.** Let $ABC$ be a triangle. Points $D$, $E$, and $F$ lie on sides $BC$, $CA$, and $AB$, respectively, such that
\[
\angle AFE = \angle BDF = \angle CED.
\]
Let $O_A$, $O_B$, and $O_C$ be the circumcenters of triangles $AFE$, $BDF$, and $CED$, respectively. Let $M$, $N$, and $O$ be the circumcenters of triangles $ABC$, $DEF$, and $O_A O_B O_C$, respectively. Prove that $OM = ON$.

**Reference answer.** none given

**Kept notation.** In a triangle \(ABC\), choose \(D\in BC\), \(E\in CA\), and \(F\in AB\) satisfying
\[
\angle AFE=\angle BDF=\angle CED.
\]
Denote the circumcenters of \(AFE\), \(BDF\), and \(CED\) by \(O_A\), \(O_B\), and \(O_C\), respectively. Write \(M\) for the circumcenter of \(ABC\), \(N\) for the circumcenter of \(DEF\), and \(O\) for the circumcenter of \(O_AO_BO_C\). Show that
\[
OM=ON.
\]

Verdict, kept: _

**Rewritten notation.** Consider a triangle \(PQR\), with \(X\in QR\), \(Y\in RP\), and \(Z\in PQ\). Suppose the angles \(\angle PZY\), \(\angle QXZ\), and \(\angle RYX\) all have the same measure.

Denote the circumcenters of \(PZY\), \(QXZ\), and \(RYX\) by \(U\), \(V\), and \(W\), respectively. Let \(K\) be the circumcenter of \(PQR\), let \(L\) be the circumcenter of \(XYZ\), and let \(T\) be the circumcenter of \(UVW\).

Prove that \(T\) is equidistant from \(K\) and \(L\).

Verdict, rewritten: _

## 29. aime_2026_0019 (competition)

**Original.** An urn contains $n$ marbles. Each marble is either red or blue, and there are at least $7$ marbles of each color. When $7$ marbles are drawn randomly from the urn without replacement, the probability that exactly $4$ of them are red equals the probability that exactly $5$ of them are red. Find the sum of the five least values of $n$ for which this is possible.

**Reference answer.** 190

**Kept notation.** An urn holds \(n\) marbles, all of which are red or blue, with at least \(7\) of each color. A random sample of \(7\) marbles is taken without replacement. Suppose that obtaining exactly \(4\) red marbles is just as likely as obtaining exactly \(5\) red marbles. What is the sum of the five smallest possible values of \(n\)?

Verdict, kept: _

**Rewritten notation.** A container holds a total of \(N\) marbles, all colored either blue or red, with no fewer than seven of either color. A sample of seven marbles is chosen uniformly at random without replacement. The chance that the sample contains three blue marbles is the same as the chance that it contains two blue marbles. What is the sum of the five smallest possible totals \(N\)?

Verdict, rewritten: _

## 30. aime_2026_0029 (competition)

**Original.** Find the number of ordered 7-tuples $(a_1, a_2, a_3, \ldots, a_7)$ having the following properties:
- $a_k \in \{1,2,3\}$ for all $k.$
- $a_1+a_2+a_3+a_4+a_5+a_6+a_7$ is a multiple of $3.$
- $a_1a_2 a_4 + a_2a_3a_5 + a_3a_4 a_6 + a_4 a_5 a_7 + a_5 a_6 a_1 + a_6 a_7 a_2 + a_7 a_1 a_3$ is a multiple of $3.$

**Reference answer.** 393

**Kept notation.** How many ordered \(7\)-tuples \((a_1,a_2,\ldots,a_7)\), with each entry chosen from \(\{1,2,3\}\), satisfy both congruences
\[
a_1+a_2+a_3+a_4+a_5+a_6+a_7\equiv 0\pmod{3}
\]
and
\[
a_1a_2a_4+a_2a_3a_5+a_3a_4a_6+a_4a_5a_7
+a_5a_6a_1+a_6a_7a_2+a_7a_1a_3\equiv 0\pmod{3}?
\]

Verdict, kept: _

**Rewritten notation.** How many ordered lists \((x_0,x_1,\ldots,x_6)\), with each entry chosen from \(\{1,2,3\}\), satisfy both congruences
\[
\sum_{j=0}^{6}x_j\equiv 0\pmod 3
\qquad\text{and}\qquad
\sum_{j=0}^{6}x_jx_{j+1}x_{j+3}\equiv 0\pmod 3,
\]
where all subscripts are interpreted modulo \(7\)?

Verdict, rewritten: _

## 31. brokenarxiv-0626_0037 (research)

**Original.** Let $\mathcal{P}$ be a convex planar polygon with $2n$ vertices $P_1, \dots, P_{2n}$ (where indices are taken modulo $2n$) such that the edges $e_i = P_{i+1} - P_i$ satisfy $e_i \parallel e_{i+n}$ and $\langle e_i, e_{i+1} \rangle > 0$ for all $i$. Let $L(\mathcal{P})$ be its perimeter, $A(\mathcal{P})$ be the area enclosed by $\mathcal{P}$, and $A^\ast\left(\mathrm{E}_{0.5}(\mathcal P)\right)$ denote the oriented area of the Wigner caustic of $\mathcal{P}$, which is the polygon with vertices $W_i = \frac{P_i + P_{i+n}}{2}$ and oriented area $A^\ast(\mathrm{E}_{0.5}(\mathcal P)) = \frac{1}{2} \sum_{i=1}^{2n} \det(W_i, W_{i+1})$. Then $$L(\mathcal{P})^2\geqslant 8n\tan\left(\frac{\pi}{2n}\right)\cdot\big( A(\mathcal P)+2\left|A^\ast\left(\mathrm{E}_{0.5}(\mathcal P)\right)\right|\big),$$ and equality holds if and only if $\mathcal{P}$ is a regular $2n$-gon.

**Reference answer.** none given

**Kept notation.** Consider a convex polygon \(\mathcal P\) in the plane whose vertices, in cyclic order, are \(P_1,\ldots,P_{2n}\). Interpret all subscripts modulo \(2n\), and write \(e_i=P_{i+1}-P_i\). Assume that, for every \(i\),
\[
e_i\parallel e_{i+n}
\qquad\text{and}\qquad
\langle e_i,e_{i+1}\rangle>0.
\]
Denote its perimeter and enclosed area by \(L(\mathcal P)\) and \(A(\mathcal P)\), respectively. The Wigner caustic \(\mathrm E_{0.5}(\mathcal P)\) is the polygon formed by the vertices
\[
W_i=\frac{P_i+P_{i+n}}2,
\]
and its oriented area is defined by
\[
A^\ast\bigl(\mathrm E_{0.5}(\mathcal P)\bigr)
=\frac12\sum_{i=1}^{2n}\det(W_i,W_{i+1}).
\]

Prove that
\[
L(\mathcal P)^2\geqslant
8n\tan\left(\frac{\pi}{2n}\right)
\left(A(\mathcal P)+2\left|A^\ast\bigl(\mathrm E_{0.5}(\mathcal P)\bigr)\right|\right),
\]
and that equality occurs precisely when \(\mathcal P\) is a regular \(2n\)-gon.

Verdict, kept: _

**Rewritten notation.** Consider a convex polygon \(Q\) with \(2m\) cyclically ordered vertices \(V_1,\ldots,V_{2m}\), with subscripts interpreted modulo \(2m\). Assume that each side is parallel to the side \(m\) positions farther along the boundary, and that consecutive directed side vectors have positive scalar product; explicitly,
\[
(V_{j+2}-V_{j+1})\cdot(V_{j+1}-V_j)>0
\qquad\text{for every }j.
\]

Write \(p\) for the perimeter of \(Q\) and \(B\) for its enclosed area. Define midpoint vertices \(M_j\) by
\[
2M_j=V_j+V_{j+m}.
\]
These vertices, in their indexed order, form the Wigner caustic of \(Q\). Let its signed area be \(S\), with the convention
\[
2S=\sum_{j=1}^{2m}\det(M_j,M_{j+1}).
\]

Prove that
\[
B+2|S|\le \frac{p^2}{8m}\cot\!\left(\frac{\pi}{2m}\right),
\]
and that equality occurs precisely when \(Q\) is a regular polygon with \(2m\) sides.

Verdict, rewritten: _

## 32. arxivmath-0126_0013 (research)

**Original.** Let $q$ be a prime power and let $\mathrm{PG}(n,q)$ be $n$-dimensional projective space over $\mathbb F_q$. Let $M$ be the $\{0,1\}$ incidence matrix whose rows are indexed by the lines of $\mathrm{PG}(n,q)$ and whose columns are indexed by the points of $\mathrm{PG}(n,q)$, with $M_{\ell,P}=1$ iff $P\in\ell$. Let $\mathbb F_p$ be the prime-order subfield of $\mathbb F_q$ and define the linear code $\mathcal C_1(n,q)^\perp:=\ker_{\mathbb F_p}(M)\subseteq \mathbb F_p^{\#\text{points}}$. Define its minimum (nonzero) Hamming weight by
\[
 d(n,q):=\min\{\mathrm{wt}(c): c\in\mathcal C_1(n,q)^\perp,\ c\neq 0\}.
\]
Assume $n>2$. What is the exact expression for $d(n,q)$ in terms of $d(2,q)$, $q$, and $n$?

**Reference answer.** q^{n-2}d(2,q)

**Kept notation.** For a prime power \(q\), consider the projective space \(\mathrm{PG}(n,q)\) of dimension \(n\) over \(\mathbb F_q\), and write \(\mathbb F_p\) for the prime-order subfield of \(\mathbb F_q\). Form the \(\{0,1\}\)-matrix \(M\) with one row for each line and one column for each point of \(\mathrm{PG}(n,q)\), where
\[
M_{\ell,P}=
\begin{cases}
1,& P\in\ell,\\
0,& P\notin\ell.
\end{cases}
\]
The code
\[
\mathcal C_1(n,q)^\perp=\ker_{\mathbb F_p}(M)
\subseteq \mathbb F_p^{\#\text{points}}
\]
has minimum nonzero Hamming weight
\[
d(n,q)=\min_{\substack{c\in\mathcal C_1(n,q)^\perp\\c\ne 0}}\mathrm{wt}(c).
\]
When \(n>2\), determine \(d(n,q)\) exactly as a function of \(d(2,q)\), \(q\), and \(n\).

Verdict, kept: _

**Rewritten notation.** Fix a prime power \(Q\), write \(\mathbb F_r\) for the prime subfield of \(\mathbb F_Q\), and let \(m>2\). In the projective space \(\mathrm{PG}(m,Q)\), denote the point set by \(X\) and the line set by \(\mathscr L\).

Form the binary matrix \(A\) with rows labeled by \(\mathscr L\) and columns labeled by \(X\), placing a one precisely when the corresponding point lies on the corresponding line. Over \(\mathbb F_r\), consider the code
\[
D_m=\bigl\{v\in\mathbb F_r^{X}:Av=0\bigr\}.
\]
Let \(\delta(m,Q)\) be the smallest number of nonzero coordinates among nonzero vectors in \(D_m\), and define \(\delta(2,Q)\) by the same construction in the projective plane over \(\mathbb F_Q\).

What is the exact formula for \(\delta(m,Q)\) in terms of \(\delta(2,Q)\), \(Q\), and \(m\)?

Verdict, rewritten: _

## 33. brokenarxiv-0326_0013 (research)

**Original.** Let $X$ be a Banach space. If $X$ has a unique unconditional basis (meaning that any two normalized unconditional bases of $X$ are equivalent up to a permutation), then $X$ is isomorphic to its Cartesian square $X \oplus X$.

**Reference answer.** none given

**Kept notation.** Suppose a Banach space \(X\) has a unique unconditional basis, in the sense that any two normalized unconditional bases of \(X\) are equivalent after a permutation. Prove that \(X\) is isomorphic to its Cartesian square \(X \oplus X\).

Verdict, kept: _

**Rewritten notation.** Suppose a Banach space \(E\) admits an unconditional basis, and assume that any two normalized unconditional bases of \(E\) become equivalent after permuting the vectors of one of them. Prove that \(E\) is isomorphic to the direct sum of two copies of itself.

Verdict, rewritten: _

## 34. hmmt_feb_2026_0024 (competition)

**Original.** Three circles of radius 2 are internally tangent to a circle $\Omega$ centered at $O$ of radius 11, and three chords of $\Omega$ are each tangent to two of the three circles. Given that $O$ lies inside the triangle formed by the three chords and two of the chords have length $4\sqrt{30}$, compute the length of the third chord.

**Reference answer.** 8\sqrt{6}

**Kept notation.** Let \(\Omega\) be a circle with center \(O\) and radius \(11\). Three circles, each of radius \(2\), are internally tangent to \(\Omega\). A triangle containing \(O\) in its interior is formed by three chords of \(\Omega\), each tangent to two of the smaller circles. If two of these chords have length \(4\sqrt{30}\), what is the length of the remaining chord?

Verdict, kept: _

**Rewritten notation.** Let \(\Gamma\) be a circle with center \(P\) and radius eleven. Three circles, each of radius two, are internally tangent to \(\Gamma\). Three chords of \(\Gamma\), each tangent to two of the smaller circles, form a triangle containing \(P\) in its interior. If two of these chords each have length \(\sqrt{480}\), what is the length of the remaining chord?

Verdict, rewritten: _

## 35. arxivmath-0126_0011 (research)

**Original.** Let $K_{33}$ be the complete graph on $33$ vertices. A (good) drawing of a graph in the plane consists of distinct points for vertices and simple arcs for edges such that (i) no edge passes through a nonincident vertex, (ii) any two edges intersect at finitely many points, each intersection is either a common endpoint or a proper crossing, and (iii) no three edges cross at a single point. Such a drawing is **3-symmetric** if there exists a rotation $\rho$ of the plane by angle $2\pi/3$ about some point $O$ such that applying $\rho$ to the drawing maps it onto itself (so $\rho$ permutes vertices and edges), and no vertex lies at $O$. A 3-symmetric drawing is **pseudolinear** if each edge can be extended to a pseudoline so that the set of these pseudolines forms a pseudoline arrangement (each pseudoline is a simple curve homeomorphic to $\mathbb R$, and any two pseudolines intersect exactly once). Define $\operatorname{sym}\text{-}\widetilde{\operatorname{cr}}_3(K_{33})$ to be the minimum possible number of edge crossings among all 3-symmetric pseudolinear drawings of $K_{33}$. What is the exact value of $\operatorname{sym}\text{-}\widetilde{\operatorname{cr}}_3(K_{33})$?

**Reference answer.** 14634

**Kept notation.** Consider the complete graph \(K_{33}\) on \(33\) vertices. Represent its vertices by distinct points in the plane and its edges by simple arcs. Call such a drawing **good** when every edge avoids all vertices other than its endpoints, every pair of edges meets in only finitely many points and only at shared endpoints or proper crossings, and no point is a crossing of three edges.

A good drawing has **3-symmetry** if some rotation \(\rho\) through \(2\pi/3\), centered at a point \(O\) that is not a vertex, carries the entire drawing onto itself, thereby permuting its vertices and edges. Call a 3-symmetric drawing **pseudolinear** when all its edges can be extended to pseudolines forming a pseudoline arrangement: each pseudoline is a simple curve homeomorphic to \(\mathbb R\), and every two pseudolines meet exactly once.

Let
\[
\operatorname{sym}\text{-}\widetilde{\operatorname{cr}}_3(K_{33})
\]
denote the smallest number of edge crossings attainable by a 3-symmetric pseudolinear drawing of \(K_{33}\). Determine the exact value of
\[
\operatorname{sym}\text{-}\widetilde{\operatorname{cr}}_3(K_{33}).
\]

Verdict, kept: _

**Rewritten notation.** Consider the complete graph \(G\) with thirty-three vertices. Draw its vertices as distinct points in the plane and its edges as simple arcs. Require that no arc contains a vertex other than its endpoints, that any pair of edges meets at only finitely many points, all of which are shared endpoints or proper crossings, and that no point is a crossing of three edges.

Restrict attention to drawings satisfying both of the following additional conditions:

- A rotation through \(120^\circ\) about a point \(C\) carries the entire drawing onto itself, permuting its vertices and edges, and \(C\) is not a vertex.
- Every edge extends to a pseudoline, and these extensions form an arrangement in which each pseudoline is a simple curve homeomorphic to the real line and each pair of pseudolines meets exactly once.

Let \(m(G)\) denote the smallest number of edge crossings in any drawing meeting all these requirements. What is the exact value of \(m(G)\)?

Verdict, rewritten: _

## 36. arxivmath-0126_0007 (research)

**Original.** Let $G$ be a finite graph. A tree decomposition of $G$ is a pair $(T,(B_t)_{t\in V(T)})$ where $T$ is a tree and each $B_t\subseteq V(G)$ (a “bag”) such that (0) $\bigcup_{t\in V(T)} B_t = V(G)$, (i) for every edge $uv\in E(G)$ there exists $t\in V(T)$ with $\{u,v\}\subseteq B_t$, and (ii) for every vertex $v\in V(G)$, the set $\{t\in V(T): v\in B_t\}$ induces a connected subtree of $T$. The width is $\max_{t\in V(T)}(|B_t|-1)$, and $tw(G)$ is the minimum width over all tree decompositions of $G$. The spread of a vertex $v$ in a tree decomposition is $s(v):=|\{t\in V(T): v\in B_t\}|$, and $d(v)$ is its degree in $G$.

Consider the property $\mathcal P(c)$: “There exists a constant $c'>0$ such that every graph $G$ has a tree decomposition of width at most $c\,tw(G)$ in which every vertex $v$ satisfies $s(v)\le c'(d(v)+1)$.”

What is the largest real number $\alpha$ such that for every $c<\alpha$, the property $\mathcal P(c)$ is impossible (i.e., fails for some graph $G$)?

**Reference answer.** 2

**Kept notation.** For a finite graph \(G\), take a tree \(T\) together with a family of bags \(B_t\subseteq V(G)\), indexed by \(t\in V(T)\). The pair \((T,(B_t)_{t\in V(T)})\) is called a tree decomposition when the following requirements hold:
- The bags cover the vertex set: \(\bigcup_{t\in V(T)}B_t=V(G)\).
- Each edge \(uv\in E(G)\) has both endpoints in some bag \(B_t\).
- For each \(v\in V(G)\), the nodes \(t\) whose bags contain \(v\) induce a connected subtree of \(T\).

The width of this decomposition is \(\max_{t\in V(T)}(|B_t|-1)\); minimizing this quantity over all tree decompositions defines \(tw(G)\). Write \(d(v)\) for the degree of \(v\) in \(G\), and define its spread in a given decomposition by
\[
s(v)=\bigl|\{t\in V(T):v\in B_t\}\bigr|.
\]

For a real number \(c\), let \(\mathcal P(c)\) denote the assertion that there is a constant \(c'>0\) such that every graph \(G\) admits a tree decomposition with width at most \(c\,tw(G)\) and
\[
s(v)\le c'(d(v)+1)
\qquad\text{for every }v\in V(G).
\]

Determine the largest real number \(\alpha\) for which \(\mathcal P(c)\) fails whenever \(c<\alpha\); that is, for each such \(c\), no constant \(c'>0\) makes the assertion valid for all graphs.

Verdict, kept: _

**Rewritten notation.** For a finite graph \(H\), consider a tree \(R\) with a vertex set \(A_r\subseteq V(H)\) assigned to each node \(r\) of \(R\). These sets form a tree decomposition when:
- the endpoints of each edge of \(H\) belong together to at least one \(A_r\);
- every vertex of \(H\) belongs to some \(A_r\);
- for each vertex \(x\), the nodes whose assigned sets contain \(x\) form a connected subtree of \(R\).

The width of this decomposition is one less than its largest assigned set size. Write \(\tau(H)\) for the least possible width of a tree decomposition of \(H\). Also, let \(m(x)\) count the nodes of \(R\) whose assigned sets contain \(x\), and let \(\deg_H(x)\) denote the degree of \(x\) in \(H\).

For a real parameter \(\lambda\), let \(\mathcal Q(\lambda)\) be the assertion that there is a positive constant \(K\), independent of \(H\), such that every finite graph \(H\) admits a tree decomposition with width at most \(\lambda\,\tau(H)\) and with
\[
m(x)\le K+K\deg_H(x)
\qquad\text{for every }x\in V(H).
\]

What is the greatest real number \(\beta\) such that \(\mathcal Q(\lambda)\) fails for every real \(\lambda<\beta\)?

Verdict, rewritten: _

## 37. brokenarxiv-0626_0022 (research)

**Original.** Let $R$ be a commutative ring with identity, and let $Z(R)$ be the set of zero-divisors of $R$. The inclusion graph of annihilators in $R$, denoted by $\Gamma^{\prime}(R)$, is a graph with the vertex set $Z(R)^*=Z(R)\setminus\{0\}$, where two distinct vertices $x$ and $y$ are adjacent if and only if $\operatorname{ann}_R(x)\subseteq \operatorname{ann}_R(y)$ or $\operatorname{ann}_R(y)\subseteq \operatorname{ann}_R(x)$, where $\operatorname{ann}_R(x) = \{r \in R \mid rx = 0\}$. Then $\Gamma^{\prime}(R)$ is not connected if and only if $R$ is isomorphic to a direct product of two integral domains.

**Reference answer.** none given

**Kept notation.** For a commutative ring \(R\) with identity, write \(Z(R)\) for its set of zero-divisors and define
\[
\operatorname{ann}_R(x)=\{r\in R\mid rx=0\}.
\]
Construct the inclusion graph of annihilators \(\Gamma^{\prime}(R)\) by taking \(Z(R)^*=Z(R)\setminus\{0\}\) as its vertex set and joining distinct vertices \(x\) and \(y\) precisely when their annihilators are comparable under inclusion; that is,
\[
\operatorname{ann}_R(x)\subseteq\operatorname{ann}_R(y)
\quad\text{or}\quad
\operatorname{ann}_R(y)\subseteq\operatorname{ann}_R(x).
\]
Prove that \(\Gamma^{\prime}(R)\) is disconnected if and only if \(R\) is isomorphic to a direct product of two integral domains.

Verdict, kept: _

**Rewritten notation.** Suppose \(A\) is a commutative ring with unity. For each \(a\in A\), write
\[
I_a=\{\,b\in A:ab=0\,\}.
\]
Construct a graph \(H_A\) whose vertices are the nonzero zero-divisors of \(A\). Join distinct vertices \(a\) and \(c\) precisely when their annihilator ideals \(I_a\) and \(I_c\) are comparable under inclusion.

Prove that \(H_A\) is disconnected if and only if \(A\) is isomorphic to the direct product of two integral domains.

Verdict, rewritten: _

## 38. hmmt_feb_2026_0031 (competition)

**Original.** Let $\alpha$ and $\beta$ be complex numbers such that $\alpha\beta + \alpha + \beta + 100 = 0$. Suppose that $|\alpha| = |\beta| = M$ for some nonnegative real number $M$. Determine, with proof, all possible values of $M$.

Output your answer as a comma-separated list of all possible values of $M$. For instance, if you believe 0,1, and 2 are the possible values, format you reply as \\boxed{0,1,2}

**Reference answer.** 10

**Kept notation.** For which nonnegative real numbers \(M\) do there exist complex numbers \(\alpha\) and \(\beta\) satisfying
\[
|\alpha|=|\beta|=M
\qquad\text{and}\qquad
\alpha\beta+\alpha+\beta+100=0?
\]
Find all such values of \(M\) and prove that your answer is complete.

Present your answer as a comma-separated list inside \(\boxed{\phantom{0}}\). For example, if the possible values were \(0\), \(1\), and \(2\), you would write \(\boxed{0,1,2}\).

Verdict, kept: _

**Rewritten notation.** Find all nonnegative real numbers \(r\) for which there exist complex numbers \(z\) and \(w\), each of modulus \(r\), such that
\[
(z+1)(w+1)=-99.
\]
Prove that your list is complete. Present the possible values of \(r\) as a comma-separated list inside a box.

Verdict, rewritten: _

## 39. aime_2026_0011 (competition)

**Original.** Triangle $\triangle ABC$ lies in plane $\mathcal P$ with $AB = 6, AC = 4,$ and $\angle BAC = 90^\circ.$ Let $D$ be the reflection across $\overline{BC}$ of the centroid of $\triangle ABC. {}$ Four spheres, all on the same side of $\mathcal P,$ have radii $1, 2, 3,$ and $r$ and are tangent to $\mathcal P$ at points $A, B, C,$ and $D,$ respectively. The four spheres are also each tangent to a second plane $\mathcal T$ and are all on the same side of $\mathcal T.$ The value of $r$ can be written as $\tfrac mn,$ where $m$ and $n$ are relatively prime positive integers. Find $m+n.$

**Reference answer.** 161

**Kept notation.** In a plane \(\mathcal P\), let \(ABC\) be a right triangle with \(\angle BAC=90^\circ\), \(AB=6\), and \(AC=4\). Reflect its centroid across the line \(\overline{BC}\) to obtain \(D\).

On one side of \(\mathcal P\) are four spheres tangent to \(\mathcal P\) at \(A,B,C,D\), with respective radii \(1,2,3,r\). A second plane \(\mathcal T\) is tangent to all four spheres, and all four lie on the same side of \(\mathcal T\).

Express \(r=\tfrac{m}{n}\), where \(m\) and \(n\) are relatively prime positive integers. What is \(m+n\)?

Verdict, kept: _

**Rewritten notation.** In a plane \(\Pi\), let \(X,Y,Z\) form a right triangle with the right angle at \(X\), where \(XY\) has length \(6\) and \(XZ\) has length \(4\). Reflect the centroid of this triangle in the line through \(Y\) and \(Z\), and call its image \(W\).

Four spheres touch \(\Pi\) at \(X,Y,Z,W\), respectively, and lie on one common side of \(\Pi\). Their corresponding radii are \(1,2,3,\rho\). A second plane \(\Sigma\) is tangent to all four spheres, with all four lying on one common side of \(\Sigma\).

Express \(\rho\) as a fraction \(p/q\) in lowest terms, with \(p\) and \(q\) positive integers. What is the sum of its numerator and denominator?

Verdict, rewritten: _

## 40. arxivmath-0326_0005 (research)

**Original.** Consider a hat guessing game on a graph $G=(V,E)$ where an adversary assigns a color from a set of $q$ colors to each vertex such that the assignment is a proper vertex coloring. Each vertex $v \in V$ observes the colors of its neighbors $N(v)$, but not its own color. Based on these observations, all vertices simultaneously guess their own colors. The proper coloring hat guessing number of $G$ is defined as the largest integer $q$ for which there exists a deterministic guessing strategy (a function for each vertex mapping the colors of its neighbors to a guess) such that for every proper coloring of $G$ using colors from the $q$-element set, at least one vertex guesses its color correctly. What is the proper coloring hat guessing number of the complete graph $K_n$ on $n$ vertices?

**Reference answer.** 2n-1

**Kept notation.** Let \(G=(V,E)\) be a graph, and fix a palette of \(q\) colors. An adversary places a hat on every vertex, choosing the colors so that adjacent vertices receive different colors. A vertex \(v\) can see the hats on all vertices in \(N(v)\), but cannot see its own. Each vertex uses a predetermined deterministic function of the neighbor colors it observes to guess its own hat color, and all guesses are made simultaneously.

Define the proper coloring hat guessing number of \(G\) to be the largest integer \(q\) for which such functions can be chosen so that every proper coloring from the \(q\)-color palette yields at least one correct guess. Determine this number for the complete graph \(K_n\) on \(n\) vertices.

Verdict, kept: _

**Rewritten notation.** Let \(H=(W,F)\) be a graph, and let a palette contain \(r\) colors. An adversary places a colored hat on each vertex, with the restriction that adjacent vertices receive different colors. Each vertex can see the hats at all adjacent vertices but cannot see its own.

Before the hats are assigned, the vertices choose deterministic rules, one per vertex, that turn the observed neighboring colors into a guess for that vertex’s own color. All guesses are made simultaneously. Call the largest integer \(r\) for which such rules guarantee at least one correct guess for every permitted hat assignment the proper-coloring hat guessing number of \(H\).

Determine this number when \(H\) is the complete graph with \(m\) vertices.

Verdict, rewritten: _

## 41. aime_2026_0020 (competition)

**Original.** Find the sum of all real numbers $r$ such that there is at least one point where the circle with radius $r$ centered at $(4, 39)$ is tangent to the parabola with equation $2y = x^2 - 8x + 12.$

**Reference answer.** 50

**Kept notation.** Determine the sum of all real values of \(r\) for which a circle centered at \((4,39)\) with radius \(r\) is tangent to the parabola \(2y=x^2-8x+12\) at one or more points.

Verdict, kept: _

**Rewritten notation.** In the \(uv\)-plane, consider the parabola
\[
v=\frac{(u-4)^2}{2}-2.
\]
Find the sum of all real values of \(\rho\) for which a circle of radius \(\rho\), with center at horizontal coordinate \(4\) and vertical coordinate \(39\), is tangent to this parabola at one or more points.

Verdict, rewritten: _

## 42. brokenarxiv-0326_0026 (research)

**Original.** For every 3-uniform hypergraph $F$, the Ramsey number $r(F,n)$, defined as the smallest $N$ such that any $N$-vertex $F$-free 3-uniform hypergraph has an independent set of size $n$, exhibits a dichotomy: either $r(F,n) \le p(n)$ for some polynomial $p(n)$ for all $n$, or $r(F, n) \ge 2^{n^\delta}$ for some constant $\delta > 0$ and all sufficiently large $n$.

**Reference answer.** none given

**Kept notation.** Let \(F\) be any \(3\)-uniform hypergraph. Define \(r(F,n)\) to be the least integer \(N\) for which every \(F\)-free \(3\)-uniform hypergraph on \(N\) vertices contains an independent set of size \(n\). Then one of two alternatives holds: there is a polynomial \(p(n)\) such that \(r(F,n)\le p(n)\) for every \(n\), or there is a constant \(\delta>0\) such that \(r(F,n)\ge 2^{n^\delta}\) for all sufficiently large \(n\).

Verdict, kept: _

**Rewritten notation.** Given a 3-uniform hypergraph \(H\), let \(R_H(t)\) denote the least integer \(M\) for which every 3-uniform hypergraph on \(M\) vertices containing no copy of \(H\) has an independent set with \(t\) vertices. Then one of the following holds:

- There is a polynomial \(q\) such that \(R_H(t)\le q(t)\) for every \(t\).
- There is a positive constant \(\varepsilon\) such that \(R_H(t)\ge \exp\!\bigl((\log 2)t^\varepsilon\bigr)\) for all sufficiently large \(t\).

Verdict, rewritten: _

## 43. hmmt_feb_2026_0021 (competition)

**Original.** Let $HORSE$ be a convex pentagon such that $\angle EHO = \angle ORS = \angle SEH = 90^\circ$ and $\angle HOR = \angle RSE = 135^\circ$. Given that $HO = 20$, $SE = 26$, and $OS = 10$, compute the area of $HORSE$.

**Reference answer.** 191

**Kept notation.** A convex pentagon \(HORSE\) has right angles at \(H\), \(R\), and \(E\), while its interior angles at \(O\) and \(S\) are each \(135^\circ\). If \(HO=20\), \(SE=26\), and the diagonal \(OS=10\), what is the area of the pentagon?

Verdict, kept: _

**Rewritten notation.** A convex pentagon \(ABCDE\) has its vertices listed in order. The sides \(AB\) and \(DE\) have lengths \(20\) and \(26\), respectively, and the diagonal \(BD\) has length \(10\). Its interior angles at \(A\), \(C\), and \(E\) are right angles, while those at \(B\) and \(D\) are each \(135^\circ\). Find the area of the pentagon.

Verdict, rewritten: _

## 44. hmmt_feb_2026_0012 (competition)

**Original.** The numbers 1, 2, 3, 4, 5, 6, and 7 are written on a blackboard in some order. Jacob repeatedly swaps numbers at adjacent positions on the blackboard until the numbers are sorted in ascending order.

Compute the number of initial orderings for which it is possible that the number 4 was included in a swap at most once.

**Reference answer.** 324

**Kept notation.** Consider all arrangements of the numbers \(1,2,3,4,5,6,7\) on a blackboard. Jacob sorts an arrangement into increasing order by repeatedly exchanging two neighboring entries.

How many starting arrangements admit such a sequence of swaps in which \(4\) participates no more than once?

Verdict, kept: _

**Rewritten notation.** Arrange the integers from one through seven in a row on a blackboard. Jacob sorts the row from smallest to largest by repeatedly interchanging neighboring entries.

How many starting arrangements admit such a sorting sequence in which the entry four participates in no more than one interchange?

Verdict, rewritten: _

## 45. aime_2026_0012 (competition)

**Original.** For each positive integer $r$ less than $502,$ define
\[
S_r=\sum_{m\ge 0}\dbinom{10000}{502n+r},
\]
where $\binom{10000}{n}$ is defined to be $0$ when $n>10000.$ That is, $S_r$ is the sum of all binomial coefficients of the form $\binom{10000}{k}$ for which $0\le k\le 10000$ and $k-r$ is a multiple of $502.$ Find the number of integers in the list $S_0,S_1,\dots,S_{501}$ that are multiples of the prime number $503.$

**Reference answer.** 39

**Kept notation.** For every positive integer \(r<502\), let \(S_r\) be the sum of all coefficients \(\binom{10000}{k}\) with \(0\le k\le10000\) and \(k\equiv r\pmod{502}\). Define \(S_0\) by the same rule, and adopt the convention that \(\binom{10000}{n}=0\) for \(n>10000\).

How many of the integers \(S_0,S_1,\ldots,S_{501}\) are divisible by the prime \(503\)?

Verdict, kept: _

**Rewritten notation.** For each integer \(a\) from \(0\) through \(501\), let \(T_a\) be the sum of all binomial coefficients with upper index \(10000\) whose lower indices are between \(0\) and \(10000\) and congruent to \(a\) modulo \(502\). Binomial coefficients with lower index greater than \(10000\) are taken to be zero.

How many of these \(502\) sums are divisible by the prime \(503\)?

Verdict, rewritten: _

## 46. brokenarxiv-0626_0011 (research)

**Original.** Let $X$ be a finite set. A function $f \colon X^k \to X$ is said to embed into a polynomial of total degree $d$ over a commutative ring $R$ if there is an injection $j \colon X \to R$ and a polynomial $g \in R[x_1, \dots, x_k]$ of total degree at most $d$ such that $j(f(v_1, \dots, v_k)) = g(j(v_1), \dots, j(v_k))$ for all $(v_1, \dots, v_k) \in X^k$. There exists a universal integer $d \ge 1$ such that for every finite set $X$ and every binary function $f \colon X^2 \to X$, $f$ embeds into a polynomial of total degree at most $d$ over some commutative ring $R$.

**Reference answer.** none given

**Kept notation.** For a finite set \(X\), say that a map \(f\colon X^k\to X\) admits an embedding into a polynomial of total degree \(d\) over a commutative ring \(R\) when one can choose an injective map \(j\colon X\to R\) and a polynomial \(g\in R[x_1,\ldots,x_k]\) with total degree at most \(d\) satisfying
\[
g\bigl(j(v_1),\ldots,j(v_k)\bigr)
=
j\bigl(f(v_1,\ldots,v_k)\bigr)
\qquad\text{for every }(v_1,\ldots,v_k)\in X^k.
\]

There is an integer \(d\ge 1\), independent of both \(X\) and \(f\), for which every binary map \(f\colon X^2\to X\) on every finite set \(X\) admits such a polynomial embedding of total degree at most \(d\) over a suitable commutative ring \(R\).

Verdict, kept: _

**Rewritten notation.** For a finite set \(S\), say that an operation \(h:S^m\to S\) admits a polynomial representation with degree bound \(D\) over a commutative ring \(A\) if there are a one-to-one map \(\iota:S\to A\) and a polynomial \(P\in A[t_1,\ldots,t_m]\) whose total degree does not exceed \(D\), satisfying
\[
P\bigl(\iota(a_1),\ldots,\iota(a_m)\bigr)
=\iota\bigl(h(a_1,\ldots,a_m)\bigr)
\]
for every choice of \(a_1,\ldots,a_m\) in \(S\).

There is a positive integer \(D\), independent of both the finite set \(S\) and the binary operation \(h:S\times S\to S\), such that every such operation admits a polynomial representation with degree bound \(D\) over some commutative ring \(A\).

Verdict, rewritten: _

## 47. hmmt_feb_2026_0030 (competition)

**Original.** Jessica the jackrabbit wants to climb down a wall. The wall consists of 2026 horizontal layers stacked vertically. The $n$th layer from the top is partitioned into $2^n - 1$ identical rectangular bricks arranged side by side. Jessica begins in the topmost layer, which contains a single brick. A move consists of Jessica going down one layer to a brick that shares a side with the brick she is currently on.

Determine, with proof, the total number of distinct sequences of moves Jessica can take to reach the 2026th layer.

**Reference answer.** 3^{2025}

**Kept notation.** A wall is built from \(2026\) horizontal rows of bricks, stacked one above another. Numbering the rows from the top, row \(n\) contains \(2^n-1\) identical rectangular bricks placed side by side.

Jessica the jackrabbit starts on the sole brick in the first row. At each step, she descends to a brick in the row immediately below that shares a side with her current brick.

How many distinct sequences of such steps lead Jessica to row \(2026\)? Prove your answer.

Verdict, kept: _

**Rewritten notation.** A wall is built from 2026 horizontal rows of bricks. Counting downward from the top, row \(r\) contains one fewer than the \(r\)th power of two bricks, all identical rectangles placed side by side.

A jackrabbit starts on the sole brick in the first row. At each step, it descends to a brick in the next row that shares a side with its current brick.

How many distinct sequences of steps lead the jackrabbit to the bottom row? Prove your answer.

Verdict, rewritten: _

## 48. aime_2026_0004 (competition)

**Original.** A plane contains points $A$ and $B$ with $AB = 1$. Point $A$ is rotated in the plane counterclockwise through an acute angle $\theta$ around point $B$ to point $A^\prime$. Then $B$ is rotated in the plane clockwise through angle $\theta$ around point $A^\prime$ to point $B^\prime$. Suppose that $AB^\prime = \frac{4}{3}$. The value of $\cos \theta$ can be written as $\frac{m}{n}$ , where $m$ and $n$ are relatively prime positive integers. Find $m + n$.

**Reference answer.** 65

**Kept notation.** Let \(A\) and \(B\) be points in a plane such that \(AB=1\), and let \(\theta\) be an acute angle. A counterclockwise rotation by \(\theta\) about \(B\) sends \(A\) to \(A^\prime\). Next, a clockwise rotation by \(\theta\) about \(A^\prime\) sends \(B\) to \(B^\prime\). Given that \(AB^\prime=\frac{4}{3}\), express \(\cos\theta\) as \(\frac{m}{n}\), where \(m\) and \(n\) are relatively prime positive integers, and determine \(m+n\).

Verdict, kept: _

**Rewritten notation.** Let \(P\) and \(Q\) be points in a plane one unit apart, and let \(\alpha\) be an acute angle. First rotate \(P\) counterclockwise about \(Q\) by \(\alpha\), obtaining \(R\). Next rotate \(Q\) clockwise about \(R\) by the same angle, obtaining \(S\). The distance from \(P\) to \(S\) is four-thirds of a unit.

Express the cosine of \(\alpha\) as a reduced fraction with positive numerator \(u\) and positive denominator \(v\). What is the sum of \(u\) and \(v\)?

Verdict, rewritten: _

## 49. aime_2026_0021 (competition)

**Original.** A standard fair six-sided die is rolled repeatedly. Each time the die reads 1 or 2, Alice gets a coin; each time it reads 3 or 4, Bob gets a coin; and each time it reads 5 or 6, Carol gets a coin. The probability that Alice and Bob each receive at least two coins before Carol receives any coins can be written as $\tfrac{m}{n},$ where $m$ and $n$ are relatively prime positive integers. Find $100m+n.$

**Reference answer.** 754

**Kept notation.** Roll a fair six-sided die repeatedly, awarding one coin after each roll: Alice receives it for a result of \(1\) or \(2\), Bob for \(3\) or \(4\), and Carol for \(5\) or \(6\). Let \(\frac{m}{n}\), in lowest terms with \(m,n\) positive integers, be the probability that both Alice and Bob have collected at least two coins before Carol gets her first coin. What is \(100m+n\)?

Verdict, kept: _

**Rewritten notation.** A fair six-faced die is rolled over and over. Carol receives one coin whenever the result is 5 or 6, Bob receives one coin for a 3 or 4, and Alice receives one coin for a 1 or 2.

Express the probability that both Alice and Bob have collected at least two coins before Carol gets her first coin as a reduced fraction with positive numerator \(p\) and positive denominator \(q\). What is \(q+100p\)?

Verdict, rewritten: _

## 50. arxivmath-0326_0004 (research)

**Original.** Consider the problem of rigidity and flexibility for the differential inclusion associated with the steady states of the pressureless Euler equations in the plane. The system transitions between regimes, being flexible for sequences equibounded in $L^{p-\epsilon}$ and rigid for sequences equibounded in $L^{p+\epsilon}$ for $\epsilon > 0$. What is the exact value of the critical Lebesgue exponent $p$?

**Reference answer.** 4

**Kept notation.** For the differential inclusion arising from planar steady-state pressureless Euler equations, a critical Lebesgue exponent \(p\) separates flexibility from rigidity: sequences equibounded in \(L^{p-\epsilon}\) exhibit flexibility, whereas those equibounded in \(L^{p+\epsilon}\) exhibit rigidity, for \(\epsilon>0\). Determine the exact value of \(p\).

Verdict, kept: _

**Rewritten notation.** For the differential inclusion describing planar stationary solutions of the pressureless Euler equations, let \(q\) be the critical Lebesgue exponent separating rigidity from flexibility. For every positive \(\delta\), sequences uniformly bounded in \(L^{q+\delta}\) exhibit rigidity, whereas those uniformly bounded in \(L^{q-\delta}\) exhibit flexibility. What is the exact value of \(q\)?

Verdict, rewritten: _

## 51. hmmt_feb_2026_0018 (competition)

**Original.** Let \( A_1, A_2, A_3, \ldots \) be a sequence of finite nonempty sets of positive integers. Given that \( |A_i \cap A_j| = \gcd(i, j) \) for all (not necessarily distinct) positive integers \( i \) and \( j \), compute the minimum possible value of

\[
\sum_{d|250} \max A_d,
\]

where the sum ranges over all positive integer divisors \( d \) of 250.

(For a finite nonempty set \( S \), we define \( \max S \) as the largest element of \( S \).)

**Reference answer.** 499

**Kept notation.** Consider all sequences \((A_i)_{i\ge 1}\) in which each \(A_i\) is a finite, nonempty set of positive integers and
\[
|A_i\cap A_j|=\gcd(i,j)
\]
for every pair of positive integers \(i,j\), including \(i=j\). What is the smallest value that
\[
\sum_{d\mid 250}\max A_d
\]
can take? Here \(d\) runs through the positive divisors of \(250\), and \(\max S\) denotes the largest member of a finite, nonempty set \(S\).

Verdict, kept: _

**Rewritten notation.** For every positive integer \(n\), choose a finite, nonempty set \(B_n\) consisting of positive integers. Suppose that, for any positive indices \(r\) and \(s\), including equal indices, the number of elements common to \(B_r\) and \(B_s\) is the greatest common divisor of \(r\) and \(s\).

What is the smallest possible sum of the largest elements of the eight sets
\[
B_1,\quad B_2,\quad B_5,\quad B_{10},\quad B_{25},\quad B_{50},\quad B_{125},\quad B_{250},
\]
whose indices are precisely the positive divisors of \(250\)?

Verdict, rewritten: _

## 52. brokenarxiv-0326_0020 (research)

**Original.** Let $H_V = \Delta + V$ be a discrete Schrödinger operator on $\mathbb{Z}^2$, where $\Delta$ is the discrete Laplacian and $V$ is a real-valued $q_1 \mathbb{Z} \oplus q_2 \mathbb{Z}$-periodic potential. For $\lambda \in \mathbb{C}$, the Fermi variety $F_\lambda(V)$ consists of all $k=(k_1, k_2) \in \mathbb{C}^2$ such that there exists a non-zero solution to $H_V u = \lambda u$ with $u(n+q_j e_j) = e^{2\pi i k_j} u(n)$ for $j=1,2$. Two potentials $V$ and $W$ are Fermi isospectral at $\lambda$ if $F_\lambda(V) = F_\lambda(W)$. Prove that if $V$ is Fermi isospectral to the zero potential at $\lambda = 0$, then $V$ must be identically zero.

**Reference answer.** none given

**Kept notation.** On \(\mathbb{Z}^2\), consider the discrete Schrödinger operator
\[
H_V=\Delta+V,
\]
with \(\Delta\) the discrete Laplacian and \(V\) a real-valued potential periodic with respect to \(q_1\mathbb{Z}\oplus q_2\mathbb{Z}\). For each \(\lambda\in\mathbb{C}\), define \(F_\lambda(V)\) to be the set of quasimomenta \(k=(k_1,k_2)\in\mathbb{C}^2\) for which there is a nonzero function \(u\) satisfying
\[
H_Vu=\lambda u,
\qquad
u(n+q_je_j)=e^{2\pi i k_j}u(n),\quad j=1,2.
\]
Potentials \(V\) and \(W\) are called Fermi isospectral at \(\lambda\) when their Fermi varieties coincide:
\[
F_\lambda(V)=F_\lambda(W).
\]
Show that Fermi isospectrality with the zero potential at energy \(0\), namely
\[
F_0(V)=F_0(0),
\]
forces \(V\equiv 0\).

Verdict, kept: _

**Rewritten notation.** On the square integer lattice, let \(P\) be a real-valued potential with period \(p_1\) in the first coordinate and period \(p_2\) in the second. Write \(L\) for the discrete Laplacian and \(T_P\) for the operator obtained by adding multiplication by \(P\) to \(L\).

For each complex energy \(E\), define \(\mathcal S_E(P)\) to be the set of vectors \(\theta=(\theta_1,\theta_2)\in\mathbb C^2\) for which there is a nonzero lattice function \(\psi\) satisfying
\[
(L\psi)(m)+(P(m)-E)\psi(m)=0
\]
at every lattice point \(m\), together with the conditions
\[
\exp(2\pi i\theta_r)\,\psi(m)=\psi(m+p_r\varepsilon_r),
\qquad r\in\{1,2\},
\]
where \(\varepsilon_1,\varepsilon_2\) are the standard coordinate vectors. Two potentials are called Fermi isospectral at energy \(E\) when their sets \(\mathcal S_E\) coincide.

Prove that if \(\mathcal S_0(P)=\mathcal S_0(0)\), then \(P\) vanishes at every lattice point.

Verdict, rewritten: _

## 53. arxivmath-0626_0035 (research)

**Original.** Let $P$ be the set of all field characteristics $p \geq 0$ such that $p \neq 2$. Let $S \subset P$ be the set of characteristics $p \in P$ for which there exists an algebraically closed field $k$ of characteristic $p$ admitting a rational elliptic or quasi-elliptic surface over $k$ with a non-zero global vector field that is not a Jacobian surface. What is the sum of the elements in $S$?

**Reference answer.** 8

**Kept notation.** Among all possible field characteristics \(p \geq 0\) other than \(2\), let \(P\) denote their set. Define \(S \subset P\) by declaring that \(p \in S\) precisely when some algebraically closed field \(k\) of characteristic \(p\) supports a rational elliptic or quasi-elliptic surface which is not a Jacobian surface and has a nonzero global vector field. Determine the sum of all elements of \(S\).

Verdict, kept: _

**Rewritten notation.** Consider zero together with all odd prime numbers. Let \(T\) consist of those numbers \(c\) in this collection for which there is an algebraically closed field \(F\) of characteristic \(c\) and a rational elliptic or quasi-elliptic surface over \(F\) that is not a Jacobian surface and has a nonzero global vector field.

What is the sum of all the numbers in \(T\)?

Verdict, rewritten: _

## 54. brokenarxiv-0326_0019 (research)

**Original.** Let $A^2(\mathbb{D})$ be the Bergman space on the unit disk $\mathbb{D}$. Let $f$ be a bounded real-valued radial symbol on $A^2(\mathbb{D})$, let $\widetilde{f}$ be its Berezin transform, and let $T_f$ be the Toeplitz operator with symbol $f$. If $\liminf_{|z|\to 1^-} \widetilde{f}(z) \ge 0$, then the essential spectrum of $T_f$ satisfies $\sigma_{\mathrm{ess}}(T_f) \subset [0, \infty)$.

**Reference answer.** none given

**Kept notation.** Consider the Toeplitz operator $T_f$ acting on the Bergman space $A^2(\mathbb{D})$ of the unit disk, where its symbol $f$ is bounded, radial, and real-valued. Denote the Berezin transform of $f$ by $\widetilde{f}$. The boundary condition
\[
\liminf_{|z|\to 1^-}\widetilde{f}(z)\ge 0
\]
implies that the essential spectrum of $T_f$ is contained in the nonnegative real axis:
\[
\sigma_{\mathrm{ess}}(T_f)\subset [0,\infty).
\]

Verdict, kept: _

**Rewritten notation.** Let \(\mathcal{U}=\{w\in\mathbb{C}:|w|<1\}\), and denote its Bergman space by \(\mathcal{B}^{2}(\mathcal{U})\). Suppose \(h\) is a bounded, real-valued radial symbol, with associated Toeplitz operator \(S_h\) and Berezin transform \(\mathfrak{B}h\).

Prove that if the lower limit of \((\mathfrak{B}h)(w)\) as \(|w|\) approaches one from below is nonnegative, then every point in the essential spectrum of \(S_h\) is a nonnegative real number.

Verdict, rewritten: _

## 55. hmmt_feb_2026_0022 (competition)

**Original.** Let \( ABCD \) be a rectangle with \( AB = 12 \) and \( BC = 16 \). Points \( W, X, Y, \) and \( Z \) lie on sides \( \overline{AB}, \overline{BC}, \overline{CD}, \) and \( \overline{DA} \), respectively, such that \( WXYZ \) is a rhombus with area 120. Compute \( XY \).

**Reference answer.** 5\sqrt{5}

**Kept notation.** A rhombus \(WXYZ\) of area \(120\) is inscribed in rectangle \(ABCD\), whose side lengths are \(AB=12\) and \(BC=16\). Its vertices \(W,X,Y,Z\) lie on \(\overline{AB},\overline{BC},\overline{CD},\overline{DA}\), respectively. What is the length of \(XY\)?

Verdict, kept: _

**Rewritten notation.** A rhombus \(PQRS\) of area \(120\) is inscribed in rectangle \(EFGH\), with \(P,Q,R,S\) on segments \(EF,FG,GH,HE\), respectively. The rectangle’s sides \(EF\) and \(FG\) have lengths \(12\) and \(16\). What is the length of side \(QR\)?

Verdict, rewritten: _

## 56. brokenarxiv-0626_0002 (research)

**Original.** Let $L$ be a link in $S^3$ with at least two components, and let $G = \pi_1(S^3 \setminus L)$ be its link group. The commutator subgroup $[G, G]$ is finitely generated if and only if $L$ is a fibered link.

**Reference answer.** none given

**Kept notation.** A link \(L \subset S^3\) having at least two components is fibered if and only if the commutator subgroup \([G,G]\) of its link group \(G=\pi_1(S^3\setminus L)\) is finitely generated.

Verdict, kept: _

**Rewritten notation.** Let \(K\) be a link with two or more components in the three-sphere, and write \(\Gamma\) for the fundamental group of its complement. Prove that \(K\) is fibered if and only if the derived subgroup of \(\Gamma\) is finitely generated.

Verdict, rewritten: _

## 57. brokenarxiv-0326_0010 (research)

**Original.** Let $v_0=(0,0,0)$, $v_1=(0,0,1)$, $v_2=(0,1,1)$, and $v_3=(1,1,1)$ be vertices of a tetrahedron in $\mathbb{R}^3$. For each $i \in \{0,1,2,3\}$, define the map $f_i: \mathbb{R}^3 \to \mathbb{R}^3$ by $f_i(x) = (x+v_i)/2$. Let $S$ be the Sierpiński tetrahedron, defined as the unique non-empty compact subset of $\mathbb{R}^3$ such that $S = \bigcup_{i=0}^3 f_i(S)$. For each $c \in [0,1]$, let $S_c = S \cap \{(x,y,z) \in \mathbb{R}^3 \mid z = c\}$ denote the slice of $S$ at height $c$. Then $S_c$ has finitely many connected components and infinite first Čech homology if $c$ is a rational number, whereas $S_c$ is totally disconnected and all of its positive-degree Čech homology groups vanish if $c$ is an irrational number.

**Reference answer.** none given

**Kept notation.** In \(\mathbb{R}^3\), consider the tetrahedron whose vertices are
\[
v_0=(0,0,0),\qquad v_1=(0,0,1),\qquad v_2=(0,1,1),\qquad v_3=(1,1,1).
\]
Associate to each \(i\in\{0,1,2,3\}\) the map
\[
f_i:\mathbb{R}^3\longrightarrow\mathbb{R}^3,\qquad f_i(x)=\frac{x+v_i}{2}.
\]
The Sierpiński tetrahedron \(S\) is the unique nonempty compact set in \(\mathbb{R}^3\) satisfying
\[
S=\bigcup_{i=0}^3 f_i(S).
\]
Its horizontal section at any height \(c\in[0,1]\) is
\[
S_c=S\cap\{(x,y,z)\in\mathbb{R}^3:z=c\}.
\]
The topology of this section depends on whether \(c\) is rational: for rational \(c\), the set \(S_c\) has only finitely many connected components and its first Čech homology is infinite; for irrational \(c\), it is totally disconnected, and its Čech homology groups in every positive degree vanish.

Verdict, kept: _

**Rewritten notation.** Write \(e_1,e_2,e_3\) for the standard basis of Euclidean three-space, and consider the tetrahedron with corners
\[
p_0=\mathbf 0,\qquad p_1=e_3,\qquad p_2=e_2+e_3,\qquad p_3=e_1+e_2+e_3.
\]
For each index \(j=0,1,2,3\), introduce the contraction
\[
T_j(u)=\tfrac12u+\tfrac12p_j.
\]
The Sierpiński tetrahedron \(K\) is the unique nonempty compact set whose images under these four contractions have union \(K\).

Given a height \(t\) between zero and one, inclusive, define its horizontal section by
\[
H_t=\{u\in K:\langle u,e_3\rangle=t\}.
\]
For irrational \(t\), the section \(H_t\) is totally disconnected, and its Čech homology groups in every positive degree vanish. For rational \(t\), the section \(H_t\) has finitely many connected components and an infinite first Čech homology group.

Verdict, rewritten: _

## 58. arxivmath-0626_0043 (research)

**Original.** Let $\mathcal{T}_n$ denote the set of all plane triangulations on $n$ vertices. For a graph $G$, let $\lambda_{P_3}(G)$ denote the maximum number of vertex-disjoint copies of the 3-vertex path $P_3$ in $G$. What is the exact value of the constant $c = \liminf_{n \to \infty} \min_{G \in \mathcal{T}_n} \frac{\lambda_{P_3}(G)}{n}$?

**Reference answer.** \frac{1}{5}

**Kept notation.** For each \(n\), write \(\mathcal{T}_n\) for the family of plane triangulations with \(n\) vertices, and define \(\lambda_{P_3}(G)\) to be the largest number of pairwise vertex-disjoint copies of the three-vertex path \(P_3\) that can be found in a graph \(G\). Determine exactly
\[
c=\liminf_{n\to\infty}\min_{G\in\mathcal{T}_n}\frac{\lambda_{P_3}(G)}{n}.
\]

Verdict, kept: _

**Rewritten notation.** For each positive integer \(m\), consider all plane triangulations with exactly \(m\) vertices. Given such a triangulation \(H\), write \(p(H)\) for the largest size of a collection of pairwise vertex-disjoint three-vertex paths in \(H\), and define
\[
a_m=\frac{1}{m}\min\{p(H):H\text{ is a plane triangulation with }m\text{ vertices}\}.
\]
What is the exact value of the limit inferior of \(a_m\) as \(m\) tends to infinity?

Verdict, rewritten: _

## 59. brokenarxiv-0626_0044 (research)

**Original.** Let $n$ and $k$ be positive integers with $k \le n$. In a generalized coupon collector's problem, each draw reveals a subset of $k$ coupons from a universe of $n$ coupons. A sampling mechanism is a uniform probability distribution over a specified family of $k$-subsets, and it is called fair if every coupon appears in the exact same number of subsets in this family. Let $T_{\text{full}}(n,k)$ denote the expected number of independent draws needed to collect all $n$ coupons under the fully random model, which is the uniform distribution over all $\binom{n}{k}$ subsets. For any fair mechanism $\mathcal{M}$, let $T_{\mathcal{M}}(n,k)$ be the expected number of independent draws to collect all $n$ coupons under $\mathcal{M}$. Then for all $n, k$ and all fair mechanisms $\mathcal{M}$, we have $T_{\mathcal{M}}(n,k) \le T_{\text{full}}(n,k)$.

**Reference answer.** none given

**Kept notation.** Fix positive integers \(n\) and \(k\) satisfying \(k\le n\), and consider collecting \(n\) distinct coupons by receiving \(k\) distinct coupons on each draw. A mechanism selects uniformly from a prescribed family of \(k\)-element subsets of the coupon set. Call the mechanism fair when each coupon belongs to the same number of members of that family.

Write \(T_{\mathcal M}(n,k)\) for the expected number of independent draws required to obtain every coupon using a fair mechanism \(\mathcal M\). Write \(T_{\mathrm{full}}(n,k)\) for the corresponding expectation when each of the \(\binom{n}{k}\) possible subsets is equally likely.

Show that, for every such \(n,k\) and every fair mechanism \(\mathcal M\),
\[
T_{\mathcal M}(n,k)\le T_{\mathrm{full}}(n,k).
\]

Verdict, kept: _

**Rewritten notation.** Consider a collection of \(m\) distinct coupons, where \(m\) and \(r\) are positive integers satisfying \(1\le r\le m\). Each trial independently produces a set of exactly \(r\) coupons.

A sampling rule chooses uniformly from a fixed family \(\mathscr F\) of such sets. Call the rule balanced when each coupon belongs to equally many members of \(\mathscr F\). Write \(E_{\mathscr F}(m,r)\) for the mean number of trials required until every coupon has appeared at least once. Let \(E_{\mathrm{all}}(m,r)\) denote the corresponding mean when the family consists of every \(r\)-element subset of the collection.

For every admissible pair \(m,r\) and every balanced family \(\mathscr F\), the following bound holds:
\[
E_{\mathrm{all}}(m,r)\ge E_{\mathscr F}(m,r).
\]

Verdict, rewritten: _

## 60. brokenarxiv-0326_0044 (research)

**Original.** Let $M$ be a smooth, closed manifold. For any Morse function and Riemannian metric on $M$, the classifying space of the associated Morse flow category is homotopy equivalent to $M$.

**Reference answer.** none given

**Kept notation.** Suppose \(M\) is a smooth, closed manifold equipped with any choice of Morse function and Riemannian metric. Then \(M\) has the same homotopy type as the classifying space of the Morse flow category determined by these choices.

Verdict, kept: _

**Rewritten notation.** Suppose \(X\) is a closed smooth manifold. Choose any Riemannian metric on \(X\) and any Morse function \(f\colon X\to\mathbb{R}\). Show that the classifying space of the Morse flow category determined by these choices has the same homotopy type as \(X\).

Verdict, rewritten: _
