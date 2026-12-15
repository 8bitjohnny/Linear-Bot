"""
Linear Algebra Theory Bot
-------------------------
Run in VS Code:  open this file -> press the Run button (or type: python linear_algebra_bot.py)
No installation needed. Uses only the Python standard library (Python 3.7+).

Type a question like:  "what is an eigenvalue"  /  "rank nullity theorem"  /  "explain SVD"
Commands: topics (list all topics), help, quit
"""

import difflib
import re

# ---------------------------------------------------------------------------
# KNOWLEDGE BASE
# Each topic: name, keywords (used for matching), answer (theory)
# To add a new topic, just copy one block and add it to TOPICS.
# ---------------------------------------------------------------------------
TOPICS = [
    {
        "name": "Vectors",
        "keywords": ["vector", "vectors", "scalar", "magnitude", "unit vector", "zero vector"],
        "answer": """A vector is an object that has both magnitude (size) and direction. In R^n it is written as an ordered list of n real numbers, e.g. v = (v1, v2, ..., vn).

Basic operations:
  - Addition: (u + v)_i = u_i + v_i
  - Scalar multiplication: (c v)_i = c * v_i
  - Zero vector: the vector with all entries 0 (acts as the additive identity)
  - Unit vector: a vector of length 1, found by v / ||v||

Vectors follow rules like commutativity, associativity, distributivity, and the existence of a zero vector and negatives. These rules are exactly what define a vector space.""",
    },
    {
        "name": "Matrices",
        "keywords": ["matrix", "matrices", "order of matrix", "types of matrix", "square matrix",
                     "identity matrix", "diagonal matrix", "zero matrix", "triangular matrix"],
        "answer": """A matrix is a rectangular array of numbers arranged in m rows and n columns (order m x n).

Common types:
  - Square matrix: m = n
  - Identity matrix (I): 1s on the diagonal, 0s elsewhere; AI = IA = A
  - Zero matrix: all entries 0
  - Diagonal matrix: nonzero entries only on the main diagonal
  - Upper / Lower triangular: zeros below / above the diagonal
  - Symmetric: A^T = A
  - Skew-symmetric: A^T = -A

Operations: addition (same order needed), scalar multiplication, matrix multiplication (A is m x n, B is n x p gives AB as m x p). Matrix multiplication is associative and distributive but NOT commutative in general (AB != BA).""",
    },
    {
        "name": "Matrix Multiplication",
        "keywords": ["matrix multiplication", "multiply matrices", "product of matrices", "multiplying matrices"],
        "answer": """If A is m x n and B is n x p, then AB is m x p, with entries
  (AB)_ij = sum over k of A_ik * B_kj
(the dot product of row i of A with column j of B).

Key facts:
  - The number of columns of A must equal the number of rows of B.
  - Not commutative: AB != BA in general.
  - Associative: (AB)C = A(BC)
  - Distributive: A(B + C) = AB + AC
  - (AB)^T = B^T A^T
  - (AB)^-1 = B^-1 A^-1 (if both are invertible)
  - Meaning: AB represents applying transformation B first, then A.""",
    },
    {
        "name": "Transpose",
        "keywords": ["transpose", "symmetric matrix", "skew symmetric", "skew-symmetric"],
        "answer": """The transpose of A, written A^T, is obtained by swapping rows and columns: (A^T)_ij = A_ji.

Properties:
  - (A^T)^T = A
  - (A + B)^T = A^T + B^T
  - (cA)^T = c A^T
  - (AB)^T = B^T A^T

A matrix is symmetric if A^T = A and skew-symmetric if A^T = -A. Every square matrix can be written as the sum of a symmetric and a skew-symmetric matrix. Real symmetric matrices always have real eigenvalues and orthogonal eigenvectors.""",
    },
    {
        "name": "Determinant",
        "keywords": ["determinant", "det", "cofactor", "minor", "laplace expansion"],
        "answer": """The determinant is a single number defined for a square matrix that tells us about its invertibility and how it scales volume.

Formulas:
  - 2x2: det [[a, b], [c, d]] = ad - bc
  - Larger matrices: cofactor (Laplace) expansion along any row/column:
        det(A) = sum of a_ij * C_ij, where C_ij = (-1)^(i+j) * M_ij
    (M_ij is the minor, the determinant after deleting row i and column j)

Properties:
  - det(AB) = det(A) det(B)
  - det(A^T) = det(A)
  - Swapping two rows changes the sign
  - A row of zeros or two equal rows gives det = 0
  - Scaling one row by c scales det by c
  - A is invertible if and only if det(A) != 0
  - For triangular matrices, det = product of diagonal entries
Geometric meaning: |det A| is the factor by which A scales area (2D) or volume (3D).""",
    },
    {
        "name": "Inverse of a Matrix",
        "keywords": ["inverse", "invertible", "singular", "non-singular", "nonsingular", "adjoint", "adjugate"],
        "answer": """The inverse of a square matrix A is a matrix A^-1 such that A A^-1 = A^-1 A = I.

Existence: A^-1 exists iff det(A) != 0 (A is non-singular). If det(A) = 0, A is singular and has no inverse.

Ways to find it:
  - Adjoint method: A^-1 = adj(A) / det(A)
  - Gauss-Jordan: row reduce [A | I] to [I | A^-1]

Properties:
  - (A^-1)^-1 = A
  - (AB)^-1 = B^-1 A^-1
  - (A^T)^-1 = (A^-1)^T
  - The inverse, if it exists, is unique.

Invertible matrix theorem (equivalent statements): det != 0, rank = n, columns are linearly independent, Ax = 0 has only the trivial solution, Ax = b has a unique solution for every b, 0 is not an eigenvalue.""",
    },
    {
        "name": "Systems of Linear Equations",
        "keywords": ["system of linear equations", "linear equations", "linear system", "ax=b", "ax = b",
                     "consistent", "inconsistent", "homogeneous", "solution of equations", "unique solution",
                     "infinite solutions", "no solution"],
        "answer": """A system of linear equations can be written in matrix form as Ax = b, where A is the coefficient matrix, x the unknowns, and b the constants.

Number of solutions:
  - No solution: inconsistent system
  - Exactly one solution: unique
  - Infinitely many solutions: free variables exist

Rouche-Capelli (rank) test, with n unknowns:
  - rank(A) = rank([A|b]) = n  -> unique solution
  - rank(A) = rank([A|b]) < n  -> infinitely many solutions
  - rank(A) < rank([A|b])      -> no solution

Homogeneous system Ax = 0: always consistent (x = 0 is the trivial solution). It has non-trivial solutions iff rank(A) < n (or det A = 0 for square A).

Methods: Gaussian elimination, Gauss-Jordan, Cramer's rule, matrix inverse (x = A^-1 b), LU decomposition.""",
    },
    {
        "name": "Gaussian Elimination and Row Echelon Form",
        "keywords": ["gaussian", "gauss", "elimination", "row echelon", "rref", "reduced row echelon",
                     "echelon form", "gauss jordan", "gauss-jordan", "row operations", "pivot"],
        "answer": """Gaussian elimination solves Ax = b by using row operations to reach row echelon form (REF), then back-substitution.

Elementary row operations (they do not change the solution set):
  1. Swap two rows
  2. Multiply a row by a nonzero constant
  3. Add a multiple of one row to another

Row Echelon Form: all zero rows are at the bottom, each leading entry (pivot) is to the right of the one above it, and entries below pivots are 0.
Reduced Row Echelon Form (RREF): REF plus every pivot is 1 and is the only nonzero entry in its column. RREF is unique for a given matrix.

Gauss-Jordan elimination goes all the way to RREF. Pivot columns correspond to basic variables; non-pivot columns correspond to free variables. The number of pivots equals the rank.""",
    },
    {
        "name": "Cramer's Rule",
        "keywords": ["cramer", "cramers", "cramer's rule"],
        "answer": """Cramer's rule solves a square system Ax = b when det(A) != 0.

  x_i = det(A_i) / det(A)

where A_i is the matrix A with its i-th column replaced by b.

Notes: it works only for square systems with a unique solution. It is elegant for theory and small systems (2x2, 3x3) but very slow for large systems, where Gaussian elimination is preferred.""",
    },
    {
        "name": "Rank of a Matrix",
        "keywords": ["rank", "rank of matrix", "row rank", "column rank", "full rank"],
        "answer": """The rank of a matrix is the maximum number of linearly independent rows (row rank) which always equals the maximum number of linearly independent columns (column rank). It also equals the number of pivots in the echelon form, and the dimension of the column space.

Properties:
  - rank(A) <= min(m, n) for an m x n matrix
  - rank(A) = rank(A^T)
  - rank(AB) <= min(rank A, rank B)
  - A square n x n matrix is invertible iff rank = n (full rank)
  - Rank-Nullity theorem: rank(A) + nullity(A) = n (number of columns)

Rank tells us how much independent information the matrix holds and decides the nature of solutions of Ax = b.""",
    },
    {
        "name": "Vector Spaces",
        "keywords": ["vector space", "vector spaces", "axioms", "field", "linear space"],
        "answer": """A vector space V over a field F (usually R or C) is a set with two operations, vector addition and scalar multiplication, satisfying 10 axioms:

Addition: closure, commutativity, associativity, a zero vector exists, additive inverses exist.
Scalar multiplication: closure, c(u+v) = cu + cv, (c+d)u = cu + du, c(du) = (cd)u, 1u = u.

Examples: R^n, the set of m x n matrices, polynomials of degree <= n (P_n), the set of continuous functions on [a, b].

Non-example: the set of vectors in R^2 with positive entries is not a vector space (not closed under scalar multiplication by negative numbers, and has no zero vector).""",
    },
    {
        "name": "Subspaces",
        "keywords": ["subspace", "subspaces", "subspace test"],
        "answer": """A subset W of a vector space V is a subspace if W is itself a vector space under the same operations.

Subspace test (it is enough to check three things):
  1. The zero vector is in W
  2. Closed under addition: u, v in W implies u + v in W
  3. Closed under scalar multiplication: c in F, u in W implies cu in W

Examples: any line or plane through the origin in R^3, the null space of a matrix, the column space of a matrix, the span of any set of vectors.
Non-example: a line not passing through the origin.
The intersection of two subspaces is a subspace; the union generally is not. Their sum U + W = {u + w} is a subspace.""",
    },
    {
        "name": "Span and Linear Combination",
        "keywords": ["span", "linear combination", "spanning set", "spanning", "generate"],
        "answer": """A linear combination of vectors v1, ..., vk is any vector of the form c1 v1 + c2 v2 + ... + ck vk, where the c's are scalars.

The span of {v1, ..., vk} is the set of ALL their linear combinations. It is always a subspace, and the smallest subspace containing those vectors.

A set spans V if every vector of V can be written as a linear combination of the set. Example: {(1,0), (0,1)} spans R^2. To check if b is in the span of the columns of A, check whether Ax = b is consistent.""",
    },
    {
        "name": "Linear Independence",
        "keywords": ["linear independence", "linearly independent", "linearly dependent", "linear dependence",
                     "independent", "dependent"],
        "answer": """Vectors v1, ..., vk are linearly independent if the equation
  c1 v1 + c2 v2 + ... + ck vk = 0
has only the trivial solution c1 = c2 = ... = ck = 0. Otherwise they are linearly dependent (one vector can be written as a combination of the others).

How to test: put the vectors as columns of a matrix and row reduce. Independent iff every column has a pivot (rank = number of vectors). For n vectors in R^n, independent iff det != 0.

Useful facts:
  - Any set containing the zero vector is dependent
  - Two vectors are dependent iff one is a scalar multiple of the other
  - More than n vectors in R^n are always dependent""",
    },
    {
        "name": "Basis and Dimension",
        "keywords": ["basis", "bases", "dimension", "standard basis", "coordinates"],
        "answer": """A basis of a vector space V is a set of vectors that (1) is linearly independent and (2) spans V. It is a minimal spanning set and a maximal independent set.

Dimension of V = the number of vectors in any basis. Every basis of V has the same number of vectors (this is a theorem), so dimension is well defined.

Examples: the standard basis of R^3 is e1 = (1,0,0), e2 = (0,1,0), e3 = (0,0,1), so dim R^3 = 3. P_n (polynomials of degree <= n) has basis {1, x, ..., x^n}, so dim = n + 1. The space of m x n matrices has dimension mn.

Every vector has a unique representation in terms of a basis; those coefficients are its coordinates. If dim V = n, any n independent vectors form a basis, and any n spanning vectors form a basis.""",
    },
    {
        "name": "Four Fundamental Subspaces (Null, Column, Row space)",
        "keywords": ["null space", "nullspace", "kernel", "column space", "row space", "left null space",
                     "range", "image", "nullity", "fundamental subspaces"],
        "answer": """For an m x n matrix A:

  - Column space Col(A) (also called range/image): all combinations of the columns; subspace of R^m; dimension = rank.
  - Null space Null(A) (kernel): all x with Ax = 0; subspace of R^n; dimension = nullity.
  - Row space Row(A): all combinations of the rows; subspace of R^n; dimension = rank.
  - Left null space Null(A^T): subspace of R^m; dimension = m - rank.

Rank-Nullity theorem: rank(A) + nullity(A) = n.

Orthogonality: Row(A) is orthogonal to Null(A), and Col(A) is orthogonal to Null(A^T). Together they split R^n and R^m into orthogonal complements. This is Strang's "big picture" of linear algebra.""",
    },
    {
        "name": "Rank-Nullity Theorem",
        "keywords": ["rank nullity", "rank-nullity", "dimension theorem", "nullity theorem"],
        "answer": """Rank-Nullity Theorem: for a linear transformation T: V -> W (V finite dimensional),

  dim(V) = rank(T) + nullity(T)
  i.e.  dim(V) = dim(Im T) + dim(Ker T)

For an m x n matrix A: rank(A) + nullity(A) = n (number of columns).

Meaning: the dimensions of what survives (image) plus what gets crushed to zero (kernel) add up to the dimension of the input space. Example: if a 3x5 matrix has rank 2, then nullity = 5 - 2 = 3.""",
    },
    {
        "name": "Linear Transformations",
        "keywords": ["linear transformation", "linear map", "linear mapping", "transformation", "kernel and image",
                     "one-to-one", "onto", "isomorphism", "standard matrix"],
        "answer": """A function T: V -> W between vector spaces is a linear transformation if for all u, v in V and scalars c:
  1. T(u + v) = T(u) + T(v)
  2. T(c u) = c T(u)
(Equivalently T(au + bv) = aT(u) + bT(v). Note that T(0) = 0 always.)

Every linear transformation T: R^n -> R^m is multiplication by a unique matrix, T(x) = Ax, where the columns of A are T(e1), ..., T(en). This is the standard matrix.

Kernel (null space): Ker(T) = {v : T(v) = 0}. Image (range): Im(T) = {T(v) : v in V}.
  - T is one-to-one (injective) iff Ker(T) = {0}
  - T is onto (surjective) iff Im(T) = W
  - T is an isomorphism if it is both; then V and W have the same dimension
Examples: rotation, reflection, scaling, projection, differentiation of polynomials.""",
    },
    {
        "name": "Eigenvalues and Eigenvectors",
        "keywords": ["eigenvalue", "eigenvalues", "eigenvector", "eigenvectors", "eigen", "characteristic equation",
                     "characteristic polynomial", "eigenspace", "algebraic multiplicity", "geometric multiplicity"],
        "answer": """For a square matrix A, a nonzero vector v is an eigenvector with eigenvalue lambda if
  A v = lambda v
i.e. A only stretches or shrinks v (and possibly flips it), without changing its line of direction.

How to find them:
  1. Solve the characteristic equation det(A - lambda I) = 0 to get eigenvalues.
  2. For each lambda, solve (A - lambda I) v = 0 to get eigenvectors. The set of solutions (plus 0) is the eigenspace.

Important facts:
  - Sum of eigenvalues = trace(A); product of eigenvalues = det(A)
  - Eigenvalues of a triangular matrix are its diagonal entries
  - A is invertible iff 0 is not an eigenvalue
  - Eigenvectors for distinct eigenvalues are linearly independent
  - Algebraic multiplicity = how many times lambda is a root; geometric multiplicity = dim of its eigenspace; geometric <= algebraic
  - Eigenvalues of A^k are lambda^k; of A^-1 are 1/lambda
  - Symmetric real matrices have real eigenvalues and orthogonal eigenvectors""",
    },
    {
        "name": "Cayley-Hamilton Theorem",
        "keywords": ["cayley", "hamilton", "cayley hamilton", "cayley-hamilton"],
        "answer": """Cayley-Hamilton Theorem: every square matrix satisfies its own characteristic equation.

If p(lambda) = det(A - lambda I) = lambda^n + c_(n-1) lambda^(n-1) + ... + c_0, then
  p(A) = A^n + c_(n-1) A^(n-1) + ... + c_0 I = 0 (the zero matrix).

Uses: finding the inverse of A (rearrange p(A) = 0 and factor out A), and computing high powers of A by reducing them to lower powers. Example for 2x2: A^2 - (trace A) A + (det A) I = 0.""",
    },
    {
        "name": "Diagonalization",
        "keywords": ["diagonalization", "diagonalizable", "diagonalize", "similar matrices", "similarity",
                     "spectral theorem", "spectral decomposition"],
        "answer": """A square matrix A is diagonalizable if there is an invertible matrix P and a diagonal matrix D such that
  A = P D P^-1   (equivalently P^-1 A P = D)
The columns of P are eigenvectors of A and the diagonal entries of D are the matching eigenvalues.

Condition: an n x n matrix is diagonalizable iff it has n linearly independent eigenvectors (iff for every eigenvalue, geometric multiplicity = algebraic multiplicity). If A has n distinct eigenvalues, it is automatically diagonalizable.

Why it is useful: A^k = P D^k P^-1, which makes powers (and matrix functions like e^A) easy.

Spectral Theorem: every real symmetric matrix is orthogonally diagonalizable: A = Q D Q^T with Q orthogonal.
Similar matrices (B = P^-1 A P) share the same eigenvalues, determinant, trace, and rank.""",
    },
    {
        "name": "Dot Product and Inner Product",
        "keywords": ["dot product", "inner product", "scalar product", "inner product space", "angle between",
                     "cauchy schwarz", "cauchy-schwarz", "triangle inequality"],
        "answer": """Dot product in R^n: u . v = u1 v1 + u2 v2 + ... + un vn = ||u|| ||v|| cos(theta), where theta is the angle between u and v.

An inner product <u, v> on a vector space is a generalization satisfying:
  1. Symmetry: <u, v> = <v, u>
  2. Linearity in the first argument
  3. Positive-definiteness: <v, v> >= 0, and = 0 only if v = 0
A vector space with an inner product is an inner product space.

Key results:
  - Norm (length): ||v|| = sqrt(<v, v>)
  - Cauchy-Schwarz inequality: |<u, v>| <= ||u|| ||v||
  - Triangle inequality: ||u + v|| <= ||u|| + ||v||
  - Orthogonal: u . v = 0
  - Pythagoras: if u and v are orthogonal, ||u + v||^2 = ||u||^2 + ||v||^2""",
    },
    {
        "name": "Cross Product",
        "keywords": ["cross product", "vector product"],
        "answer": """The cross product is defined only for vectors in R^3. For u and v, u x v is a vector that is perpendicular to both u and v, with direction given by the right-hand rule.

  ||u x v|| = ||u|| ||v|| sin(theta)  (area of the parallelogram formed by u and v)

Computed using a determinant:
  u x v = | i  j  k ; u1 u2 u3 ; v1 v2 v3 |

Properties: anti-commutative (u x v = -(v x u)), u x u = 0, distributive over addition. u x v = 0 iff u and v are parallel.""",
    },
    {
        "name": "Norm",
        "keywords": ["norm", "length of vector", "distance", "euclidean norm", "l1 norm", "l2 norm", "frobenius"],
        "answer": """A norm measures the length (size) of a vector. Properties: ||v|| >= 0 (and = 0 only for v = 0), ||c v|| = |c| ||v||, and the triangle inequality ||u + v|| <= ||u|| + ||v||.

Common norms in R^n:
  - L2 (Euclidean): ||v||_2 = sqrt(v1^2 + ... + vn^2)
  - L1 (Manhattan): ||v||_1 = |v1| + ... + |vn|
  - L-infinity (max): ||v||_inf = max |vi|
  - Frobenius norm of a matrix: square root of the sum of squares of all entries

Distance between u and v is ||u - v||.""",
    },
    {
        "name": "Orthogonality and Orthonormal Sets",
        "keywords": ["orthogonal", "orthonormal", "orthogonality", "orthogonal matrix", "orthogonal complement",
                     "orthogonal set"],
        "answer": """Two vectors are orthogonal if their dot product is 0 (they are perpendicular). A set is orthogonal if every pair is orthogonal; it is orthonormal if additionally every vector has length 1.

Facts:
  - Orthogonal sets of nonzero vectors are linearly independent
  - Coordinates relative to an orthonormal basis are simple: c_i = <v, q_i>
  - Orthogonal complement W-perp = all vectors orthogonal to every vector in W; dim W + dim W-perp = n

Orthogonal matrix Q: its columns are orthonormal, so Q^T Q = I, i.e. Q^-1 = Q^T. It preserves lengths and angles (||Qx|| = ||x||), and det Q = +1 or -1. Rotations and reflections are orthogonal.""",
    },
    {
        "name": "Gram-Schmidt Process",
        "keywords": ["gram schmidt", "gram-schmidt", "gramschmidt", "orthogonalization", "orthonormalization"],
        "answer": """The Gram-Schmidt process converts a linearly independent set {v1, ..., vk} into an orthogonal (or orthonormal) set {u1, ..., uk} spanning the same subspace.

  u1 = v1
  u2 = v2 - proj_{u1}(v2)
  u3 = v3 - proj_{u1}(v3) - proj_{u2}(v3)
  ...
where proj_u(v) = (<v, u> / <u, u>) u.

Finally normalize: q_i = u_i / ||u_i|| to get an orthonormal set. Idea: from each new vector, subtract the parts that already lie along previous directions. It leads to the QR decomposition, A = QR.""",
    },
    {
        "name": "Projections",
        "keywords": ["projection", "project", "orthogonal projection", "projection matrix"],
        "answer": """The projection of v onto a vector u is the component of v along u:
  proj_u(v) = (<v, u> / <u, u>) u

Onto a subspace spanned by the columns of A (independent columns), the projection matrix is
  P = A (A^T A)^-1 A^T
and the projection of b is p = P b.

Properties of a projection matrix: P^2 = P (idempotent) and P^T = P (symmetric). The error b - p is orthogonal to the subspace. The projection is the closest point in the subspace to b.""",
    },
    {
        "name": "Least Squares",
        "keywords": ["least squares", "least square", "best fit", "normal equations", "normal equation",
                     "regression", "curve fitting", "line of best fit"],
        "answer": """When Ax = b has no exact solution (more equations than unknowns), the least squares solution x-hat minimizes ||Ax - b||^2.

It satisfies the normal equations:
  A^T A x-hat = A^T b
and if A has independent columns:  x-hat = (A^T A)^-1 A^T b.

Geometric meaning: A x-hat is the orthogonal projection of b onto the column space of A, so the residual b - A x-hat is perpendicular to Col(A). Application: fitting a line y = mx + c to data points (linear regression).""",
    },
    {
        "name": "LU Decomposition",
        "keywords": ["lu decomposition", "lu factorization", "lu", "lower upper", "doolittle", "crout"],
        "answer": """LU decomposition factors a square matrix as A = L U, where L is lower triangular (usually with 1s on the diagonal) and U is upper triangular (the result of Gaussian elimination). With row swaps it becomes PA = LU, where P is a permutation matrix.

To solve Ax = b: solve Ly = b by forward substitution, then Ux = y by back substitution. This is efficient when solving for many different b's with the same A.

Also useful for computing the determinant: det(A) = product of the diagonal entries of U (times a sign if rows were swapped). Methods: Doolittle (L has unit diagonal) and Crout (U has unit diagonal).""",
    },
    {
        "name": "QR Decomposition",
        "keywords": ["qr decomposition", "qr factorization", "qr"],
        "answer": """QR decomposition writes a matrix A (with independent columns) as A = Q R, where Q has orthonormal columns and R is upper triangular.

Q is obtained by applying Gram-Schmidt to the columns of A, and R = Q^T A. Other methods: Householder reflections and Givens rotations (more numerically stable).

Uses: solving least squares problems (R x = Q^T b), and the QR algorithm for computing eigenvalues.""",
    },
    {
        "name": "Cholesky Decomposition and Positive Definite Matrices",
        "keywords": ["cholesky", "positive definite", "positive semidefinite", "positive semi-definite",
                     "quadratic form", "definiteness"],
        "answer": """A symmetric matrix A is positive definite if x^T A x > 0 for every nonzero x. Equivalent tests: all eigenvalues > 0, all leading principal minors > 0, all pivots > 0. (Positive semi-definite: x^T A x >= 0, eigenvalues >= 0.)

The expression x^T A x is called a quadratic form.

Cholesky decomposition: a symmetric positive definite matrix can be factored as A = L L^T with L lower triangular with positive diagonal. It is about twice as fast as LU and is used in optimization and statistics.""",
    },
    {
        "name": "Singular Value Decomposition (SVD)",
        "keywords": ["svd", "singular value", "singular values", "singular value decomposition", "pseudoinverse",
                     "pseudo inverse", "moore penrose", "moore-penrose"],
        "answer": """Every m x n matrix A (even non-square) can be factored as
  A = U Sigma V^T
where U (m x m) and V (n x n) are orthogonal matrices and Sigma is m x n diagonal with singular values sigma1 >= sigma2 >= ... >= 0.

Singular values are the square roots of the eigenvalues of A^T A. Columns of V are eigenvectors of A^T A (right singular vectors); columns of U are eigenvectors of A A^T (left singular vectors).

Facts: rank(A) = number of nonzero singular values. Geometrically, A rotates (V^T), stretches along axes (Sigma), then rotates again (U).
Applications: image compression, PCA, data science, noise reduction, the pseudoinverse A+ = V Sigma+ U^T, and low-rank approximation.""",
    },
    {
        "name": "Change of Basis",
        "keywords": ["change of basis", "change basis", "transition matrix", "coordinate vector", "basis change"],
        "answer": """A vector has different coordinate lists in different bases. If B = {b1, ..., bn} is a basis and P_B = [b1 ... bn] is the matrix whose columns are the basis vectors, then
  v = P_B [v]_B   and   [v]_B = P_B^-1 v.

To go from basis B to basis C: [v]_C = P_(C<-B) [v]_B, where P_(C<-B) = P_C^-1 P_B.

For a linear transformation with matrix A in the standard basis, its matrix in basis B is
  [T]_B = P^-1 A P
which is a similarity transformation. Diagonalization is exactly choosing a basis of eigenvectors so the matrix becomes diagonal.""",
    },
    {
        "name": "Trace",
        "keywords": ["trace", "tr(a)"],
        "answer": """The trace of a square matrix is the sum of its diagonal entries: tr(A) = a11 + a22 + ... + ann.

Properties:
  - tr(A + B) = tr(A) + tr(B)
  - tr(cA) = c tr(A)
  - tr(AB) = tr(BA)
  - tr(A^T) = tr(A)
  - tr(A) = sum of the eigenvalues of A
Similar matrices have the same trace.""",
    },
    {
        "name": "Jordan Canonical Form",
        "keywords": ["jordan", "jordan form", "jordan canonical", "generalized eigenvector", "minimal polynomial",
                     "nilpotent"],
        "answer": """Not every matrix is diagonalizable. The Jordan canonical form is the next best thing: every square matrix over C is similar to a block diagonal matrix J whose blocks are Jordan blocks:
  [lambda 1 0 ...; 0 lambda 1 ...; ... ; 0 ... lambda]
(eigenvalue on the diagonal, 1s on the superdiagonal).

A is diagonalizable iff all Jordan blocks are 1 x 1. The number of Jordan blocks for lambda equals the geometric multiplicity; the sum of their sizes equals the algebraic multiplicity. Generalized eigenvectors fill the gaps when there are too few ordinary eigenvectors.

The minimal polynomial is the smallest-degree monic polynomial m(x) with m(A) = 0; it divides the characteristic polynomial. A is diagonalizable iff its minimal polynomial has distinct roots. A nilpotent matrix has N^k = 0 for some k (all eigenvalues 0).""",
    },
    {
        "name": "Special Matrices (Orthogonal, Hermitian, Unitary, Idempotent, etc.)",
        "keywords": ["hermitian", "unitary", "idempotent", "involutory", "normal matrix", "permutation matrix",
                     "special matrices", "types of matrices", "conjugate transpose"],
        "answer": """  - Symmetric: A^T = A (real eigenvalues)
  - Skew-symmetric: A^T = -A (eigenvalues purely imaginary or 0)
  - Orthogonal: A^T A = I (real; preserves length)
  - Hermitian: A* = A, where A* is the conjugate transpose (complex analogue of symmetric; real eigenvalues)
  - Unitary: A* A = I (complex analogue of orthogonal)
  - Normal: A A* = A* A (includes all of the above; unitarily diagonalizable)
  - Idempotent: A^2 = A (projection matrices)
  - Involutory: A^2 = I
  - Nilpotent: A^k = 0 for some k
  - Permutation matrix: rows of I rearranged; it is orthogonal""",
    },
    {
        "name": "Applications of Linear Algebra",
        "keywords": ["application", "applications", "uses of linear algebra", "why linear algebra", "importance",
                     "real life", "machine learning", "pca", "computer graphics", "markov"],
        "answer": """Linear algebra is used almost everywhere in science and technology:
  - Computer graphics: rotations, scaling and projections are matrix operations
  - Machine learning / data science: data as matrices, PCA (uses eigenvectors/SVD), linear regression (least squares), neural networks
  - Search engines: Google's PageRank is an eigenvector problem
  - Markov chains: long-term behavior is given by an eigenvector for eigenvalue 1
  - Engineering: solving large systems of equations, circuits, structures, differential equations
  - Cryptography, image compression (SVD), economics (input-output models), quantum mechanics (operators and eigenvalues)""",
    },
    {
        "name": "What is Linear Algebra",
        "keywords": ["what is linear algebra", "linear algebra", "introduction", "overview", "define linear algebra"],
        "answer": """Linear algebra is the branch of mathematics that studies vectors, vector spaces, linear transformations, and systems of linear equations, usually represented with matrices.

Core ideas, in a sensible study order:
  1. Systems of linear equations and matrices
  2. Gaussian elimination, rank, inverse, determinant
  3. Vector spaces, subspaces, span, independence, basis, dimension
  4. Linear transformations, kernel and image
  5. Eigenvalues, eigenvectors, diagonalization
  6. Inner products, orthogonality, projections, least squares
  7. Decompositions: LU, QR, SVD

Type 'topics' to see everything this bot can explain.""",
    },
]

# ---------------------------------------------------------------------------
# MATCHING LOGIC
# ---------------------------------------------------------------------------
STOP_WORDS = {
    "what", "is", "are", "the", "a", "an", "of", "in", "to", "for", "me", "tell", "explain", "about",
    "define", "give", "please", "how", "does", "do", "and", "on", "with", "theory", "meaning", "short",
    "notes", "describe", "state", "write", "i", "want", "know", "can", "you", "mean", "by",
}


def clean(text):
    text = text.lower().replace("’", "'")
    return re.sub(r"[^a-z0-9'\-\s=()^]", " ", text)


def score_topic(query, topic):
    """Higher score = better match. Longer keyword matches count more."""
    q = clean(query)
    q_words = q.split()
    score = 0
    for kw in topic["keywords"]:
        kw_l = kw.lower()
        # whole-phrase match (word boundaries so 'det' doesn't match inside 'determine')
        if re.search(r"(?<![a-z0-9])" + re.escape(kw_l) + r"(?![a-z0-9])", q):
            score += 10 + len(kw_l) * 2
    # name match
    if topic["name"].lower() in q:
        score += 15
    # fuzzy fallback for typos
    if score == 0:
        content = [w for w in q_words if w not in STOP_WORDS and len(w) > 3]
        for w in content:
            for kw in topic["keywords"]:
                for part in kw.lower().split():
                    if len(part) > 3 and difflib.SequenceMatcher(None, w, part).ratio() >= 0.82:
                        score += 4
    return score


def find_answers(query, top_n=3):
    scored = [(score_topic(query, t), t) for t in TOPICS]
    scored = [s for s in scored if s[0] > 0]
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:top_n]


# ---------------------------------------------------------------------------
# CHAT LOOP
# ---------------------------------------------------------------------------
def show_topics():
    print("\nTopics I can explain:")
    for i, t in enumerate(TOPICS, 1):
        print(f"  {i:2d}. {t['name']}")
    print("\nTip: type a topic name, a number from this list, or any question.\n")


def show_help():
    print(
        "\nHow to use me:\n"
        "  - Ask anything, e.g. 'what is a basis?', 'explain rank nullity theorem', 'eigenvalue properties'\n"
        "  - Numericals too, e.g. 'determinant of [[1,2],[3,4]]', 'solve 2x + y = 5, x + 3y = 10',\n"
        "    'eigenvalues of [[4,1],[2,3]]', 'inverse of [[2,1],[1,1]]', 'rank of [[1,2],[2,4]]'\n"
        "  - 'topics'  -> list all topics\n"
        "  - a number  -> open that topic from the list\n"
        "  - 'help'    -> show this message\n"
        "  - 'quit'    -> exit\n"
    )


def respond(query):
    q = query.strip()
    if q.isdigit():
        idx = int(q) - 1
        if 0 <= idx < len(TOPICS):
            t = TOPICS[idx]
            print(f"\n=== {t['name']} ===\n{t['answer']}\n")
        else:
            print(f"\nPlease pick a number between 1 and {len(TOPICS)}.\n")
        return

    try:
        from la_solver import solve  # numerical problems (keep la_solver.py in the same folder)
        sol = solve(q)
    except ImportError:
        sol = None
    if sol:
        print("\n=== Step-by-step solution ===\n" + sol + "\n")
        return

    results = find_answers(q)
    if not results:
        print(
            "\nSorry, I could not find that in my notes. Try different words, "
            "or type 'topics' to see what I know.\n"
        )
        return

    best = results[0][1]
    print(f"\n=== {best['name']} ===\n{best['answer']}\n")

    related = [t["name"] for _, t in results[1:]]
    if related:
        print("Related topics you may also want: " + "; ".join(related) + "\n")


def main():
    print("=" * 60)
    print("   LINEAR ALGEBRA THEORY BOT")
    print("   Ask theory questions or solve numericals. Type 'topics', 'help' or 'quit'.")
    print("=" * 60)
    while True:
        try:
            user = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye! Good luck with your studies.")
            break
        if not user:
            continue
        low = user.lower()
        if low in {"quit", "exit", "q", "bye"}:
            print("Bye! Good luck with your studies.")
            break
        if low in {"topics", "list", "menu"}:
            show_topics()
        elif low in {"help", "?"}:
            show_help()
        elif low in {"hi", "hello", "hey"}:
            print("\nHello! Ask me anything about linear algebra theory.\n")
        else:
            respond(user)


if __name__ == "__main__":
    main()
