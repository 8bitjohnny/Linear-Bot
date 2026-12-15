"""
la_solver.py - Linear algebra numerical solver (exact fractions, step by step).
Used by linear_algebra_bot.py and linear_algebra_web.py. Keep all files in the same folder.
No installation needed (standard library only).
"""
import math
import re
from fractions import Fraction as F

EPS = 1e-7

HELP = (
    "How to type numericals:\n"
    "  Matrix : [[1,2],[3,4]]   (or  [1 2; 3 4])\n"
    "  Vector : [1,2,3]  or  (1,2,3)\n"
    "Examples:\n"
    "  determinant of [[1,2],[3,4]]\n"
    "  inverse of [[2,1],[1,1]]\n"
    "  eigenvalues of [[4,1],[2,3]]\n"
    "  diagonalize [[4,1],[2,3]]\n"
    "  solve [[2,1],[1,3]] = [5,10]\n"
    "  solve 2x + y = 5, x + 3y = 10\n"
    "  rank of [[1,2,3],[2,4,6]]\n"
    "  null space of [[1,2,3],[2,4,6]]\n"
    "  LU decomposition of [[2,1],[4,5]]\n"
    "  gram schmidt (1,1,0) (1,0,1) (0,1,1)\n"
    "  project (3,4) onto (1,0)\n"
    "  least squares fit points (1,2) (2,3) (3,5)\n"
    "  dot product (1,2,3) (4,5,6)   |   cross product (1,0,0) (0,1,0)\n"
    "  multiply [[1,2],[3,4]] [[0,1],[1,0]]"
)


class Err(Exception):
    pass


# ----------------------------------------------------------------- helpers
def num(s):
    try:
        return F(s.strip())
    except (ValueError, ZeroDivisionError):
        raise Err(f"I could not read '{s.strip()}' as a number.")


def fmt(x):
    if isinstance(x, complex):
        return f"{fmt(x.real)} {'+' if x.imag >= 0 else '-'} {fmt(abs(x.imag))}i"
    if isinstance(x, float):
        s = f"{x:.4f}".rstrip("0").rstrip(".")
        return "0" if s in ("", "-0") else s
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def vecstr(v):
    return "(" + ", ".join(fmt(x) for x in v) + ")"


def mstr(M, aug=None, ind="  "):
    c = [[fmt(v) for v in r] for r in M]
    n = len(c[0])
    w = [max(len(r[j]) for r in c) for j in range(n)]
    lines = []
    for r in c:
        s = ""
        for j in range(n):
            s += ("| " if aug is not None and j == aug else "") + r[j].rjust(w[j]) + "  "
        lines.append(ind + "[ " + s.rstrip() + " ]")
    return "\n".join(lines)


def mul(A, B):
    return [[sum(a * b for a, b in zip(r, c)) for c in zip(*B)] for r in A]


def tr(A):
    return [list(r) for r in zip(*A)]


def ident(n):
    return [[F(int(i == j)) for j in range(n)] for i in range(n)]


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def det(M):
    A = [r[:] for r in M]
    n, d = len(A), F(1)
    for c in range(n):
        p = next((i for i in range(c, n) if A[i][c] != 0), None)
        if p is None:
            return F(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            d = -d
        d *= A[c][c]
        for i in range(c + 1, n):
            f = A[i][c] / A[c][c]
            A[i] = [a - f * b for a, b in zip(A[i], A[c])]
    return d


def nz(x):
    return abs(x) > EPS if isinstance(x, float) else x != 0


def rref(M, aug=None, log=None):
    A = [r[:] for r in M]
    m, n = len(A), len(A[0])
    lim = n if aug is None else aug
    flt = isinstance(A[0][0], float)
    piv, r = [], 0

    def rec(s):
        if log is not None:
            log.append(s + "\n" + mstr(A, aug))

    for c in range(lim):
        if r == m:
            break
        cand = [i for i in range(r, m) if nz(A[i][c])]
        if not cand:
            continue
        p = max(cand, key=lambda i: abs(A[i][c])) if flt else cand[0]
        if p != r:
            A[r], A[p] = A[p], A[r]
            rec(f"R{r+1} <-> R{p+1}")
        f = A[r][c]
        if f != 1:
            A[r] = [v / f for v in A[r]]
            rec(f"R{r+1} -> R{r+1} / ({fmt(f)})" if "/" in fmt(f) else f"R{r+1} -> R{r+1} / {fmt(f)}")
        for i in range(m):
            if i != r and nz(A[i][c]):
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
                rec(f"R{i+1} -> R{i+1} - ({fmt(f)})*R{r+1}")
        piv.append(c)
        r += 1
    return A, piv


def steps(log):
    return "\n\n".join(f"Step {i+1}: {s}" for i, s in enumerate(log)) or "(already in reduced form)"


def nullspace(M):
    R, piv = rref(M)
    n = len(M[0])
    z = M[0][0] * 0
    out = []
    for f in range(n):
        if f in piv:
            continue
        v = [z] * n
        v[f] = z + 1
        for i, pc in enumerate(piv):
            v[pc] = -R[i][f]
        out.append(v)
    return out


def intvec(v):
    if any(isinstance(x, float) for x in v):
        return v
    L = 1
    for x in v:
        L = L * x.denominator // math.gcd(L, x.denominator)
    w = [int(x * L) for x in v]
    g = 0
    for x in w:
        g = math.gcd(g, x)
    return [F(x // g) for x in w] if g else v


def inv(M):
    n = len(M)
    I = ident(n)
    R, p = rref([M[i] + I[i] for i in range(n)], aug=n)
    return [r[n:] for r in R] if len(p) == n else None


def rt(x):
    x = F(x)
    a, b = math.isqrt(x.numerator), math.isqrt(x.denominator)
    if a * a == x.numerator and b * b == x.denominator:
        return fmt(F(a, b))
    return f"sqrt({fmt(x)})"


def need_sq(M):
    if len(M) != len(M[0]):
        raise Err("This operation needs a square matrix (same number of rows and columns).")
    return M


def getM(c, k=1):
    if len(c["M"]) < k:
        raise Err(f"I need {k} matrix{'es' if k > 1 else ''} written like [[1,2],[3,4]].")
    return c["M"][:k]


def two(c):
    if len(c["V"]) < 2:
        raise Err("I need two vectors, e.g. (1,2,3) (4,5,6).")
    u, v = c["V"][:2]
    if len(u) != len(v):
        raise Err("Both vectors must have the same number of entries.")
    return u, v


def vectors(c, minn=1):
    if len(c["V"]) >= 2:
        return c["V"]
    if c["M"]:
        return [list(col) for col in zip(*c["M"][0])]
    if len(c["V"]) >= minn:
        return c["V"]
    raise Err("I need vectors like (1,1,0) (1,0,1) (0,1,1), or a matrix whose columns are the vectors.")


def get_Ab(c):
    if not c["M"]:
        raise Err("I need the coefficient matrix, e.g. solve [[2,1],[1,3]] = [5,10]")
    A = c["M"][0]
    if c["V"]:
        b = c["V"][0]
    elif len(c["M"]) > 1:
        b = [x for r in c["M"][1] for x in r]
    elif "augmented" in c["t"] and len(A[0]) > 1:
        b = [r[-1] for r in A]
        A = [r[:-1] for r in A]
    else:
        raise Err("I need the right-hand side b, e.g. solve [[2,1],[1,3]] = [5,10]")
    if len(b) != len(A):
        raise Err("The vector b must have as many entries as the matrix has rows.")
    return A, b, None


# ------------------------------------------------------- polynomials / eigen
def charpoly(A):
    n = len(A)
    I = ident(n)
    M = [[F(0)] * n for _ in range(n)]
    c = [F(1)]
    for k in range(1, n + 1):
        AM = mul(A, M)
        M = [[AM[i][j] + (c[-1] if i == j else 0) for j in range(n)] for i in range(n)]
        c.append(-sum(mul(A, M)[i][i] for i in range(n)) / k)
    return c


def pstr(c, v="lambda"):
    n = len(c) - 1
    parts = []
    for i, a in enumerate(c):
        p = n - i
        if a == 0:
            continue
        s = fmt(abs(a)) if (abs(a) != 1 or p == 0) else ""
        if p >= 1:
            s = (s + "*" if s else "") + v + (f"^{p}" if p > 1 else "")
        parts.append(("- " if a < 0 else "+ ") + s)
    r = " ".join(parts)
    return r[2:] if r.startswith("+ ") else "-" + r[2:]


def horner(c, r):
    a = F(0)
    for x in c:
        a = a * r + x
    return a


def divs(n):
    n = abs(n)
    return [d for d in range(1, n + 1) if n % d == 0] if n <= 10 ** 6 else [1]


def rat_roots(c):
    c, roots = c[:], []
    while len(c) > 1:
        if c[-1] == 0:
            roots.append(F(0))
            c = c[:-1]
            continue
        L = 1
        for a in c:
            L = L * a.denominator // math.gcd(L, a.denominator)
        ic = [int(a * L) for a in c]
        found = None
        for p in divs(ic[-1]):
            for q in divs(ic[0]):
                for s in (1, -1):
                    if horner(c, F(s * p, q)) == 0:
                        found = F(s * p, q)
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found is None:
            break
        roots.append(found)
        new = [c[0]]
        for a in c[1:-1]:
            new.append(a + new[-1] * found)
        c = new
    return roots, c


def durand_kerner(c):
    n = len(c) - 1
    a = [complex(x / c[0]) for x in c]
    z = [(0.4 + 0.9j) ** k for k in range(n)]
    for _ in range(500):
        for i in range(n):
            val = 0
            for co in a:
                val = val * z[i] + co
            den = 1
            for j in range(n):
                if j != i:
                    den *= z[i] - z[j]
            z[i] -= val / den
    return [x.real if abs(x.imag) < 1e-7 else x for x in z]


def eig_data(A):
    cp = charpoly(A)
    roots, rest = rat_roots(cp)
    rats = [(r, roots.count(r)) for r in sorted(set(roots))]
    others, exact = [], None
    if len(rest) == 3:
        a, b, cc = rest
        d = b * b - 4 * cc * a
        sq = math.sqrt(abs(float(d)))
        if d >= 0:
            others = [(-float(b) + sq) / float(2 * a), (-float(b) - sq) / float(2 * a)]
        else:
            re_, im = float(-b / (2 * a)), sq / float(2 * a)
            others = [complex(re_, im), complex(re_, -im)]
        exact = f"({fmt(-b)} +/- sqrt({fmt(d)})) / {fmt(2 * a)}"
    elif len(rest) > 3:
        others = durand_kerner(rest)
    return cp, rats, others, exact


# --------------------------------------------------------------- solvers
def f_det(c):
    A = need_sq(getM(c)[0])
    n = len(A)
    L = ["Matrix A:", mstr(A), ""]
    if n == 1:
        L.append(f"det(A) = {fmt(A[0][0])}")
    elif n == 2:
        (a, b), (cc, d) = A
        L.append(f"det(A) = ad - bc = ({fmt(a)})({fmt(d)}) - ({fmt(b)})({fmt(cc)}) = {fmt(a*d - b*cc)}")
    elif n == 3:
        a = A
        m1 = a[1][1] * a[2][2] - a[1][2] * a[2][1]
        m2 = a[1][0] * a[2][2] - a[1][2] * a[2][0]
        m3 = a[1][0] * a[2][1] - a[1][1] * a[2][0]
        L.append("Expand along the first row:")
        L.append("det(A) = a11(a22*a33 - a23*a32) - a12(a21*a33 - a23*a31) + a13(a21*a32 - a22*a31)")
        L.append(f"       = ({fmt(a[0][0])})({fmt(m1)}) - ({fmt(a[0][1])})({fmt(m2)}) + ({fmt(a[0][2])})({fmt(m3)})")
        L.append(f"       = {fmt(a[0][0]*m1 - a[0][1]*m2 + a[0][2]*m3)}")
    else:
        L.append("Row reduce to upper triangular form (swapping rows changes the sign);")
        L.append("det = product of the diagonal entries.")
    d = det(A)
    L.append("")
    L.append(f"det(A) = {fmt(d)}")
    L.append("Since det(A) != 0, A is invertible." if d != 0 else "Since det(A) = 0, A is singular (not invertible).")
    return "\n".join(L)


def f_inv(c):
    A = need_sq(getM(c)[0])
    n = len(A)
    d = det(A)
    L = ["Matrix A:", mstr(A), "", f"det(A) = {fmt(d)}"]
    if d == 0:
        L.append("Since det(A) = 0, A is singular, so the inverse does NOT exist.")
        return "\n".join(L)
    if n == 2:
        (a, b), (cc, dd) = A
        L += ["", "For a 2x2 matrix: A^-1 = (1/det) * [[d, -b], [-c, a]]"]
    log = []
    aug = [A[i] + ident(n)[i] for i in range(n)]
    R, _ = rref(aug, aug=n, log=log)
    L += ["", "Gauss-Jordan method: row reduce [A | I] until it becomes [I | A^-1].",
          "Start:\n" + mstr(aug, n), "", steps(log), "", "A^-1 ="]
    L.append(mstr([r[n:] for r in R]))
    return "\n".join(L)


def f_rank(c):
    A = getM(c)[0]
    log = []
    R, piv = rref(A, log=log)
    r = len(piv)
    return "\n".join([
        "Matrix A:", mstr(A), "", "Row reduction:", steps(log), "",
        "Reduced row echelon form:", mstr(R), "",
        f"Pivot columns: {', '.join(str(p+1) for p in piv) or 'none'}",
        f"Rank(A) = number of pivots = {r}",
        f"Nullity(A) = n - rank = {len(A[0])} - {r} = {len(A[0]) - r}   (rank-nullity theorem)",
        "A has full rank." if r == min(len(A), len(A[0])) else "A does not have full rank."])


def f_null(c):
    A = getM(c)[0]
    R, piv = rref(A)
    ns = nullspace(A)
    L = ["Matrix A:", mstr(A), "", "RREF of A:", mstr(R), ""]
    if not ns:
        L.append("Only the trivial solution Ax = 0 has x = 0, so Null(A) = {0} and nullity = 0.")
    else:
        L.append(f"Free variables: {', '.join('x' + str(j+1) for j in range(len(A[0])) if j not in piv)}")
        L.append(f"Basis of Null(A) (nullity = {len(ns)}):")
        for v in ns:
            L.append("  " + vecstr(v))
    return "\n".join(L)


def f_col(c):
    A = getM(c)[0]
    R, piv = rref(A)
    cols = tr(A)
    L = ["Matrix A:", mstr(A), "", "RREF of A:", mstr(R), "",
         f"Pivot columns: {', '.join(str(p+1) for p in piv)}",
         f"Basis of Col(A) = the ORIGINAL columns of A at the pivot positions (dim = rank = {len(piv)}):"]
    L += ["  " + vecstr(cols[p]) for p in piv]
    L.append("Basis of Row(A) = the nonzero rows of the RREF:")
    L += ["  " + vecstr(R[i]) for i in range(len(piv))]
    return "\n".join(L)


def f_transpose(c):
    A = getM(c)[0]
    return "A =\n" + mstr(A) + "\n\nTranspose A^T (rows become columns):\n" + mstr(tr(A))


def f_trace(c):
    A = need_sq(getM(c)[0])
    return "A =\n" + mstr(A) + "\n\ntrace(A) = " + " + ".join(fmt(A[i][i]) for i in range(len(A))) + \
        f" = {fmt(sum(A[i][i] for i in range(len(A))))}"


def f_dot(c):
    u, v = two(c)
    d = dot(u, v)
    L = [f"u = {vecstr(u)}", f"v = {vecstr(v)}", "",
         "u . v = " + " + ".join(f"({fmt(a)})({fmt(b)})" for a, b in zip(u, v)) + f" = {fmt(d)}"]
    if d == 0:
        L.append("The dot product is 0, so u and v are orthogonal.")
    return "\n".join(L)


def f_cross(c):
    u, v = two(c)
    if len(u) != 3:
        raise Err("The cross product is only defined for 3-dimensional vectors.")
    r = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    return "\n".join([
        f"u = {vecstr(u)}", f"v = {vecstr(v)}", "",
        "u x v = (u2v3 - u3v2, u3v1 - u1v3, u1v2 - u2v1)",
        f"      = {vecstr(r)}", "",
        f"Check: (u x v).u = {fmt(dot(r, u))} and (u x v).v = {fmt(dot(r, v))}  (both 0, so it is perpendicular to u and v)",
        f"Area of the parallelogram = ||u x v|| = {rt(dot(r, r))}"])


def f_norm(c):
    if not c["V"]:
        raise Err("I need a vector, e.g. norm of (3,4).")
    L = []
    for v in c["V"]:
        s = dot(v, v)
        r = rt(s)
        line = (f"||{vecstr(v)}|| = sqrt(" + " + ".join(f"({fmt(x)})^2" for x in v) +
                f") = sqrt({fmt(s)}) = {r}")
        if r.startswith("sqrt"):
            line += f" ~ {math.sqrt(s):.4f}"
        L.append(line)
    return "\n".join(L)


def f_angle(c):
    u, v = two(c)
    nu, nv = dot(u, u), dot(v, v)
    if nu == 0 or nv == 0:
        raise Err("The angle is not defined for the zero vector.")
    cs = float(dot(u, v)) / (math.sqrt(nu) * math.sqrt(nv))
    th = math.degrees(math.acos(max(-1, min(1, cs))))
    return "\n".join([
        f"u = {vecstr(u)}, v = {vecstr(v)}", "",
        "cos(theta) = (u . v) / (||u|| ||v||)",
        f"u . v = {fmt(dot(u, v))},  ||u|| = {rt(nu)},  ||v|| = {rt(nv)}",
        f"cos(theta) = {cs:.4f}", f"theta = {th:.2f} degrees"])


def f_mul(c):
    A = getM(c)[0]
    if len(c["M"]) >= 2:
        B = c["M"][1]
    elif c["V"]:
        B = [[x] for x in c["V"][0]]
    else:
        raise Err("I need two matrices (or a matrix and a vector) to multiply.")
    if len(A[0]) != len(B):
        raise Err(f"Cannot multiply: A is {len(A)}x{len(A[0])} and B is {len(B)}x{len(B[0])}. "
                  "The number of columns of A must equal the number of rows of B.")
    P = mul(A, B)
    return "\n".join(["A =", mstr(A), "B =", mstr(B), "",
                      f"A is {len(A)}x{len(A[0])}, B is {len(B)}x{len(B[0])}, so AB is {len(P)}x{len(P[0])}.",
                      "(AB)_ij = (row i of A) . (column j of B)", "", "AB =", mstr(P)])


def f_addsub(c):
    A, B = getM(c, 2)
    if len(A) != len(B) or len(A[0]) != len(B[0]):
        raise Err("The matrices must have the same size.")
    sub = bool(re.search(r"subtract|minus|difference", c["t"]))
    R = [[a - b if sub else a + b for a, b in zip(r1, r2)] for r1, r2 in zip(A, B)]
    return "\n".join(["A =", mstr(A), "B =", mstr(B), "", "A - B =" if sub else "A + B =", mstr(R)])


def f_rref(c):
    A = getM(c)[0]
    log = []
    R, piv = rref(A, log=log)
    return "\n".join(["Matrix:", mstr(A), "", steps(log), "", "Reduced row echelon form:", mstr(R), "",
                      f"Rank = {len(piv)}"])


def solve_system(A, b, names=None):
    m, n = len(A), len(A[0])
    names = names or [f"x{i+1}" for i in range(n)]
    aug = [A[i] + [b[i]] for i in range(m)]
    log = []
    R, piv = rref(aug, aug=n, log=log)
    rA = len(piv)
    bad = any(all(v == 0 for v in R[i][:n]) and R[i][n] != 0 for i in range(m))
    L = ["Augmented matrix [A | b]:", mstr(aug, n), "", "Row reduction (Gauss-Jordan):", steps(log), "",
         "Reduced form:", mstr(R, n), "",
         f"rank(A) = {rA},  rank([A|b]) = {rA + (1 if bad else 0)},  unknowns n = {n}"]
    sol = None
    if bad:
        L.append("rank(A) < rank([A|b]), so the system is INCONSISTENT: there is NO solution.")
    elif rA == n:
        sol = [R[i][n] for i in range(n)]
        L.append("rank(A) = n, so there is a UNIQUE solution:")
        L += [f"  {names[i]} = {fmt(sol[i])}" for i in range(n)]
    else:
        free = [j for j in range(n) if j not in piv]
        p = [F(0)] * n
        for i, pc in enumerate(piv):
            p[pc] = R[i][n]
        ns = nullspace(A)
        L.append(f"rank(A) < n, so there are INFINITELY MANY solutions ({len(free)} free variable"
                 f"{'s' if len(free) > 1 else ''}: {', '.join(names[j] for j in free)}).")
        ts = [f"t{i+1}" if len(free) > 1 else "t" for i in range(len(free))]
        L.append("Let " + ", ".join(f"{names[j]} = {ts[i]}" for i, j in enumerate(free)) + ".")
        L.append("General solution:")
        L.append("  (" + ", ".join(names) + ") = " + vecstr(p) + "".join(f" + {ts[i]}*{vecstr(v)}" for i, v in enumerate(ns)))
    return "\n".join(L), sol


def f_solve(c):
    A, b, names = c["eq"] if (c["eq"] and not c["M"]) else get_Ab(c)
    return solve_system(A, b, names)[0]


def f_cramer(c):
    A, b, names = c["eq"] if (c["eq"] and not c["M"]) else get_Ab(c)
    need_sq(A)
    n = len(A)
    names = names or [f"x{i+1}" for i in range(n)]
    D = det(A)
    L = ["A =", mstr(A), f"b = {vecstr(b)}", "", f"det(A) = {fmt(D)}"]
    if D == 0:
        L.append("det(A) = 0, so Cramer's rule cannot be used (no unique solution). Try Gaussian elimination instead.")
        return "\n".join(L)
    L.append("Cramer's rule: x_i = det(A_i) / det(A), where A_i has column i replaced by b.")
    for i in range(n):
        Ai = [r[:] for r in A]
        for r in range(n):
            Ai[r][i] = b[r]
        Di = det(Ai)
        L.append(f"  det(A_{i+1}) = {fmt(Di)}   ->   {names[i]} = {fmt(Di)}/{fmt(D)} = {fmt(Di / D)}")
    return "\n".join(L)


def f_lstsq(c):
    if not c["M"] and len(c["V"]) >= 2 and all(len(v) == 2 for v in c["V"]):
        A = [[F(1), v[0]] for v in c["V"]]
        b = [v[1] for v in c["V"]]
        names, line = ["a", "b"], True
    else:
        A, b, _ = get_Ab(c)
        names, line = None, False
    m = len(A)
    At = tr(A)
    AtA = mul(At, A)
    Atb = [sum(r[i] * b[i] for i in range(m)) for r in At]
    L = []
    if line:
        L.append("Fit the line y = a + b*x. Each point (x, y) gives a row [1, x] of A and an entry y of b.")
    L += ["A =", mstr(A), f"b = {vecstr(b)}", "",
          "Normal equations:  (A^T A) x = A^T b", "A^T A =", mstr(AtA), f"A^T b = {vecstr(Atb)}", ""]
    text, sol = solve_system(AtA, Atb, names)
    L.append(text)
    if sol:
        p = [sum(a * x for a, x in zip(r, sol)) for r in A]
        e = [x - y for x, y in zip(b, p)]
        L += ["", f"Best approximation A*x = {vecstr(p)}", f"Error vector b - A*x = {vecstr(e)}",
              f"Squared error = {fmt(dot(e, e))}"]
        if line:
            L.append(f"Best fit line:  y = {fmt(sol[0])} + {fmt(sol[1])}*x")
    return "\n".join(L)


def f_gram(c):
    vs = vectors(c, 2)
    if len({len(v) for v in vs}) != 1:
        raise Err("All vectors must have the same number of entries.")
    L = ["Vectors:"] + [f"  v{i+1} = {vecstr(v)}" for i, v in enumerate(vs)]
    L += ["", "Gram-Schmidt:  u1 = v1,   u_k = v_k - sum_j [(v_k . u_j)/(u_j . u_j)] u_j", ""]
    us = []
    for i, v in enumerate(vs):
        u, parts = v[:], []
        for j, w in enumerate(us):
            k = dot(v, w) / dot(w, w)
            u = [a - k * b for a, b in zip(u, w)]
            parts.append(f"({fmt(k)})u{j+1}")
        if all(x == 0 for x in u):
            raise Err(f"v{i+1} is a combination of the earlier vectors, so the vectors are linearly dependent.")
        us.append(u)
        L.append(f"u{i+1} = v{i+1}" + (" - " + " - ".join(parts) if parts else "") + f" = {vecstr(u)}")
    L += ["", "Normalise: q_i = u_i / ||u_i||"]
    for i, u in enumerate(us):
        s = dot(u, u)
        q = [float(x) / math.sqrt(float(s)) for x in u]
        L.append(f"||u{i+1}|| = {rt(s)},  q{i+1} ~ {vecstr(q)}")
    return "\n".join(L)


def f_proj(c):
    t, its = c["t"], c["items"]
    k = t.find("onto")
    if k >= 0:
        before, after = [i for i in its if i[0] < k], [i for i in its if i[0] > k]
    else:
        before, after = its[:1], its[1:2]
    if not before or not after or before[0][1] != "V":
        raise Err("Write it like:  project (3,4) onto (1,0)")
    b, tgt = before[0][2], after[0]
    if tgt[1] == "V":
        a = tgt[2]
        d, n = dot(a, b), dot(a, a)
        if n == 0:
            raise Err("Cannot project onto the zero vector.")
        k = d / n
        p = [k * x for x in a]
        e = [x - y for x, y in zip(b, p)]
        return "\n".join([
            f"b = {vecstr(b)},  a = {vecstr(a)}", "", "proj_a(b) = (a . b / a . a) * a",
            f"a . b = {fmt(d)},   a . a = {fmt(n)}", f"scalar = {fmt(d)}/{fmt(n)} = {fmt(k)}",
            f"proj_a(b) = {vecstr(p)}", f"Orthogonal part b - proj = {vecstr(e)}",
            f"Check: (b - proj) . a = {fmt(dot(e, a))} (should be 0)"])
    A = tgt[2]
    AtA = mul(tr(A), A)
    Ai = inv(AtA)
    if Ai is None:
        raise Err("The columns of the matrix must be independent to project onto its column space.")
    P = mul(mul(A, Ai), tr(A))
    p = [sum(P[i][j] * b[j] for j in range(len(b))) for i in range(len(P))]
    return "\n".join(["Project b onto the column space of A:  P = A (A^T A)^-1 A^T", "A =", mstr(A), "",
                      "A^T A =", mstr(AtA), "", "Projection matrix P =", mstr(P), "",
                      f"b = {vecstr(b)}", f"projection = P b = {vecstr(p)}"])


def f_indep(c):
    vs = vectors(c, 1)
    A = tr(vs)
    R, piv = rref(A)
    L = ["Put the vectors as columns of a matrix and row reduce:", mstr(A), "", "RREF:", mstr(R), ""]
    if len(A) == len(A[0]):
        L.append(f"det = {fmt(det(A))}")
    if len(piv) == len(vs):
        L.append(f"Every column has a pivot (rank = {len(vs)} = number of vectors), so the vectors are LINEARLY INDEPENDENT.")
    else:
        ns = nullspace(A)[0]
        L.append(f"rank = {len(piv)} < {len(vs)} vectors, so the vectors are LINEARLY DEPENDENT.")
        L.append("A dependence relation: " + " + ".join(f"({fmt(x)})v{i+1}" for i, x in enumerate(ns)) + " = 0")
    return "\n".join(L)


def f_eigen(c):
    A = need_sq(getM(c)[0])
    n = len(A)
    cp, rats, others, ex = eig_data(A)
    L = ["Matrix A:", mstr(A), "", "Step 1: characteristic equation  det(A - lambda*I) = 0",
         "   " + pstr(cp) + " = 0", "", "Step 2: eigenvalues (roots)"]
    for lam, m in rats:
        L.append(f"   lambda = {fmt(lam)}   (algebraic multiplicity {m})")
    for o in others:
        L.append(f"   lambda ~ {fmt(o)}")
    if ex:
        L.append(f"   exact: lambda = {ex}")
    L += ["", "Step 3: eigenvectors, solve (A - lambda*I) v = 0"]
    for lam, m in rats:
        M = [[A[i][j] - (lam if i == j else 0) for j in range(n)] for i in range(n)]
        ns = [intvec(v) for v in nullspace(M)]
        L.append(f"For lambda = {fmt(lam)}:   A - lambda*I =")
        L.append(mstr(M, ind="    "))
        L.append("   eigenvector(s): " + ",  ".join(vecstr(v) for v in ns) + f"   (geometric multiplicity {len(ns)})")
    for o in others:
        if isinstance(o, float):
            M = [[float(A[i][j]) - (o if i == j else 0.0) for j in range(n)] for i in range(n)]
            ns = nullspace(M)
            if ns:
                L.append(f"For lambda ~ {fmt(o)}:   eigenvector ~ {vecstr(ns[0])}")
        else:
            L.append(f"For lambda ~ {fmt(o)}: the eigenvector is complex (not shown).")
    if not others:
        L += ["", f"Check: sum of eigenvalues = {fmt(sum(l * m for l, m in rats))} = trace(A) = {fmt(sum(A[i][i] for i in range(n)))}",
              f"       product of eigenvalues = {fmt(math.prod([l ** m for l, m in rats]))} = det(A) = {fmt(det(A))}"]
    return "\n".join(L)


def f_diag(c):
    A = need_sq(getM(c)[0])
    n = len(A)
    cp, rats, others, ex = eig_data(A)
    L = ["Matrix A:", mstr(A), "", "Characteristic equation:  " + pstr(cp) + " = 0"]
    if others:
        L.append("Eigenvalues: " + ", ".join([fmt(l) for l, _ in rats] + [fmt(o) for o in others]))
        if all(isinstance(o, float) for o in others):
            L.append("The eigenvalues are real but irrational, so A is diagonalizable if they are distinct "
                     "(P and D can be found numerically; use 'eigenvalues of' to see the eigenvectors).")
        else:
            L.append("Some eigenvalues are complex, so A is NOT diagonalizable over the real numbers.")
        return "\n".join(L)
    vecs, diag = [], []
    L.append("Eigenvalues: " + ", ".join(f"{fmt(l)} (x{m})" for l, m in rats))
    for lam, m in rats:
        M = [[A[i][j] - (lam if i == j else 0) for j in range(n)] for i in range(n)]
        ns = [intvec(v) for v in nullspace(M)]
        L.append(f"  lambda = {fmt(lam)}: eigenvectors " + ", ".join(vecstr(v) for v in ns))
        if len(ns) < m:
            L.append(f"  Geometric multiplicity {len(ns)} < algebraic multiplicity {m}.")
            L.append("So A does NOT have n independent eigenvectors: A is NOT diagonalizable.")
            return "\n".join(L)
        vecs += ns
        diag += [lam] * m
    P = tr(vecs)
    D = [[diag[i] if i == j else F(0) for j in range(n)] for i in range(n)]
    Pi = inv(P)
    L += ["", f"A has {n} independent eigenvectors, so A is diagonalizable:  A = P D P^-1",
          "P (columns = eigenvectors) =", mstr(P), "D (eigenvalues on the diagonal) =", mstr(D),
          "P^-1 =", mstr(Pi), "", "Check: P^-1 A P =", mstr(mul(mul(Pi, A), P))]
    return "\n".join(L)


def f_lu(c):
    A = need_sq(getM(c)[0])
    n = len(A)
    U, L_, P = [r[:] for r in A], ident(n), ident(n)
    notes = []
    for k in range(n):
        p = next((i for i in range(k, n) if U[i][k] != 0), None)
        if p is None:
            continue
        if p != k:
            U[k], U[p] = U[p], U[k]
            P[k], P[p] = P[p], P[k]
            L_[k][:k], L_[p][:k] = L_[p][:k], L_[k][:k]
            notes.append(f"swap R{k+1} <-> R{p+1}")
        for i in range(k + 1, n):
            f = U[i][k] / U[k][k]
            L_[i][k] = f
            U[i] = [a - f * b for a, b in zip(U[i], U[k])]
            if f != 0:
                notes.append(f"l{i+1}{k+1} = {fmt(f)}   (R{i+1} -> R{i+1} - ({fmt(f)})*R{k+1})")
    swapped = P != ident(n)
    out = ["Matrix A:", mstr(A), "", "Gaussian elimination (multipliers go into L):"]
    out += ["  " + s for s in notes] or ["  (no row operations needed)"]
    out += ["", ("PA = LU" if swapped else "A = LU")]
    if swapped:
        out += ["P =", mstr(P)]
    out += ["L =", mstr(L_), "U =", mstr(U), "", "Check: L*U =", mstr(mul(L_, U))]
    return "\n".join(out)


OPS = [
    (r"cramer", f_cramer),
    (r"least square|best fit|regression|line of fit|fit a line|fit line", f_lstsq),
    (r"gram|orthonormali[sz]|orthogonali[sz]", f_gram),
    (r"project", f_proj),
    (r"diagonali[sz]", f_diag),
    (r"eigen|characteristic", f_eigen),
    (r"\blu\b", f_lu),
    (r"independen|dependen", f_indep),
    (r"null ?space|kernel|nullity", f_null),
    (r"column space|col space|\bbasis\b", f_col),
    (r"\brank\b", f_rank),
    (r"determinant|\bdet\b", f_det),
    (r"inverse|invert|\binv\b", f_inv),
    (r"transpose", f_transpose),
    (r"\btrace\b", f_trace),
    (r"\bdot\b|inner product|scalar product", f_dot),
    (r"cross|vector product", f_cross),
    (r"\bangle\b", f_angle),
    (r"norm|length|magnitude|modulus", f_norm),
    (r"multipl|product|times|\*", f_mul),
    (r"\badd\b|\bsum\b|plus|subtract|minus|difference", f_addsub),
    (r"rref|echelon|row reduc|\breduce\b", f_rref),
    (r"solve|system|equation|simultaneous|gauss", f_solve),
]


# --------------------------------------------------------------- parsing
def parse_group(g):
    inner = g.strip()[1:-1]

    def row(s):
        return [num(x) for x in re.split(r"[,\s]+", s.strip()) if x]

    if "[" in inner:
        M = [row(r) for r in re.findall(r"\[([^\[\]]*)\]", inner)]
    elif ";" in inner:
        M = [row(r) for r in inner.split(";") if r.strip()]
    else:
        return "V", row(inner)
    if not M or any(len(r) != len(M[0]) for r in M) or not M[0]:
        raise Err("All rows of a matrix must have the same number of entries.")
    return "M", M


def parse_eq(text):
    t = re.sub(r"[a-z]*'[a-z]+", " ", text.lower())
    t = re.sub(r"\b[a-z]{2,}\b", " ", t)
    if not re.search(r"\d", t):
        return None
    eqs = [s for s in re.split(r"[,;\n]+", t) if "=" in s]
    if not eqs:
        return None
    rows, names = [], set()
    for e in eqs:
        if e.count("=") != 1:
            return None
        co, k = {}, F(0)
        for side, sg in zip(e.split("="), (1, -1)):
            side = side.replace("*", "").replace(" ", "")
            for m in re.finditer(r"([+-]?)(\d+\.?\d*(?:/\d+)?)?([a-z])?", side):
                s, n_, v = m.groups()
                if not n_ and not v:
                    continue
                val = F(n_) if n_ else F(1)
                val = (-val if s == "-" else val) * sg
                if v:
                    co[v] = co.get(v, F(0)) + val
                    names.add(v)
                else:
                    k -= val
        rows.append((co, k))
    if not names:
        return None
    names = sorted(names)
    return [[co.get(v, F(0)) for v in names] for co, _ in rows], [k for _, k in rows], names


def build(text):
    items, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        if ch == "[":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "]" and depth > 0:
            depth -= 1
            if depth == 0:
                kind, val = parse_group(text[start:i + 1])
                items.append((start, kind, val))
    rest = list(text)
    for m in re.finditer(r"\[[^\]]*\]+", text):
        for j in range(m.start(), m.end()):
            rest[j] = " "
    for m in re.finditer(r"\(([^()]*)\)", "".join(rest)):
        toks = [x for x in re.split(r"[,\s]+", m.group(1).strip()) if x]
        if len(toks) >= 2 and all(re.fullmatch(r"[-+]?\d+(\.\d+)?(/\d+)?", x) for x in toks):
            items.append((m.start(), "V", [num(x) for x in toks]))
    items.sort(key=lambda x: x[0])
    return {"t": text.lower(), "items": items,
            "M": [v for _, k, v in items if k == "M"],
            "V": [v for _, k, v in items if k == "V"],
            "eq": None if items else parse_eq(text)}


def solve(text):
    """Return a step-by-step solution string, or None if this is not a numerical question."""
    t = text.lower()
    op = next((fn for pat, fn in OPS if re.search(pat, t)), None)
    try:
        c = build(text)
        if not c["items"]:
            if not c["eq"]:
                return None
            return (f_cramer if "cramer" in t else f_solve)(c)
        if op is None and c["M"] and c["V"] and "=" in t:
            op = f_solve
        return op(c) if op else None
    except Err as e:
        return f"Problem: {e}\n\n{HELP}" if op else None
    except (ZeroDivisionError, ValueError, IndexError, TypeError):
        return f"Sorry, I could not solve that.\n\n{HELP}" if op else None


if __name__ == "__main__":
    print(HELP)
