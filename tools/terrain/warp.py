# The warp: where each point of the real plane goes in the game. The unknown is F, real to game, on a grid of lines in
# the real plane that is coarse at sea and fine over the hero places. F is chosen so that everywhere its slope is as
# near as it can be to "north up, at this ground's scale" (zones.py says which scale and how much it matters): the sum
# over the grid of weight * |grad F - scale * I|^2 is made small. With the weights fixed that is two plain sparse
# least-squares problems, one for east and one for north, each solved exactly. Each rigid core's nodes are tied to a
# single shift, so a core is a true copy of the ground; the box's four edges are tied to straight lines, so the game
# world is an exact rectangle.
#
# The sea takes the strain, and one-sidedly: stretching it is cheap, squeezing it past SEA_MAX_RATIO is not, and nothing
# may be sheared into a sliver. Those are not things a least-squares problem knows, so it is solved again and again
# with the weights moved: a triangle at its limit is held there, harder the further past it has gone. And because a
# least-squares answer will happily fold the map over to save a little elsewhere, the map is never moved all the way to
# an answer that would fold it: it starts as the plainest map there is (everything at the sea's scale), the zones'
# scales are brought in by stages, and each solve is only somewhere to go toward (Fit.run). The stages are run on a
# grid twice as coarse, which is cheap, and the answer is then settled on the full grid.
#
# What is shipped is not F but a table G made from it: on a regular grid in GAME space, the real point under each node.
# Game to real is then a straight-line lookup in G, and real to game walks the same cells and inverts the same
# straight-line rule, so the two directions cannot disagree.
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from scipy import ndimage as ndi
import config as C, project as P


def lines(lo, hi, wants, base):
    """Grid lines from lo to hi: `base` apart, closer where `wants` [(from, to, spacing)] asks, and never changing
    from one gap to the next by more than GRID_GROW."""
    x = np.arange(lo, hi + 25.0, 25.0)
    h = np.full(x.shape, base)
    for a, b, s in wants: h[(x >= a) & (x <= b)] = np.minimum(h[(x >= a) & (x <= b)], s)
    g = (C.GRID_GROW - 1) * 25.0                       # how much the spacing may grow per 25 m
    for k in range(1, len(h)): h[k] = min(h[k], h[k - 1] + g)
    for k in range(len(h) - 2, -1, -1): h[k] = min(h[k], h[k + 1] + g)
    n = np.concatenate([[0], np.cumsum(25.0 / h[:-1])])
    cells = int(np.ceil(n[-1]))
    out = np.interp(np.arange(cells + 1) * n[-1] / cells, n, x)
    out[0], out[-1] = lo, hi
    return out


class Fit:
    """The grid, the fields on it and the two least-squares problems. coarse: how many times coarser than config's
    spacings; halve: build the grid by cutting every gap of that fit's grid in two; size: the game world's (width,
    depth) if the region fixes it; top: how many times coarser the first grid of the run was (this one, if not given);
    opts: the region's own settings for the fit (passes, passes_finer, hold_stages)."""

    def __init__(self, rect, zones, say=print, coarse=1, halve=None, size=None, top=None, opts=None):
        self.rect, self.zones, self.say, self.coarse, self.size = rect, zones, say, coarse, size
        self.top, self.opts = top or coarse, opts or {}
        # a rigid core's grid is never made more than twice as coarse as config asks (a core is small, and on a coarser
        # grid the nodes held rigid round it would reach far past it): so on a run that starts 4 times coarser, cores
        # start at twice their spacing and end at half of it
        core_x = min(self.top, 2) / self.top
        E0, N0, E1, N1 = rect
        if halve is None:
            wE, wN = [], []
            for z in zones.zones:
                if z['grid'] >= C.GRID_SEA_M: continue
                g = z['grid'] * coarse * (core_x if z.get('rigid') else 1)
                b, m = z['bbox'], 3 * g
                wE.append((b[0] - m, b[2] + m, g)); wN.append((b[1] - m, b[3] + m, g))
            self.Eg, self.Ng = lines(E0, E1, wE, C.GRID_SEA_M * coarse), lines(N0, N1, wN, C.GRID_SEA_M * coarse)
        else:      # every gap of a coarser fit's grid cut in two: each triangle here lies inside one triangle there
            mid = lambda g: np.sort(np.r_[g, (g[:-1] + g[1:]) / 2])
            self.Eg, self.Ng = mid(halve.Eg), mid(halve.Ng)
        nE, nN = len(self.Eg), len(self.Ng)
        self.nE, self.nN = nE, nN
        dE, dN = np.diff(self.Eg), np.diff(self.Ng)
        # the fields, averaged over four points in each cell
        Es = (self.Eg[:-1, None] + dE[:, None] * np.array([0.25, 0.75])[None, :]).ravel()
        Ns = (self.Ng[:-1, None] + dN[:, None] * np.array([0.25, 0.75])[None, :]).ravel()
        w = np.zeros((nN - 1, nE - 1)); ws = np.zeros_like(w); sea = np.zeros_like(w)
        for j0 in range(0, len(Ns), 256):                # (in bands, to keep the memory down)
            EE, NN = np.meshgrid(Es, Ns[j0:j0 + 256])
            f = zones.fields(EE, NN)
            fold = lambda a: a.reshape(a.shape[0] // 2, 2, nE - 1, 2).sum((1, 3))
            w[j0 // 2:j0 // 2 + EE.shape[0] // 2] = fold(f['w']) / 4
            ws[j0 // 2:j0 // 2 + EE.shape[0] // 2] = fold(f['w'] / f['ratio']) / 4
            sea[j0 // 2:j0 // 2 + EE.shape[0] // 2] = fold(f['sea']) / 4
        self.A = dN[:, None] * dE[None, :] / 1e6         # cell areas in km2 (keeps the numbers of a sensible size)
        self.cell_w, self.cell_s, self.cell_sea = w, ws / w, sea
        # held triangles are held by their squeeze measured against the limit: weight * (limit / thinness - 1)^2, per game
        # area like every other weight here, which in the solver's own terms is this (the scale over the limit, squared)
        self.cell_stiff = (w * C.LAND_STIFF + (C.W_SEA_STIFF - w * C.LAND_STIFF) * sea) * (self.cell_s / self._smin(1.0)) ** 2

        idx = np.arange(nN * nE).reshape(nN, nE)
        def diff(a, b, L):
            m = a.size
            return sp.csr_matrix((np.r_[-1 / L, 1 / L], (np.r_[np.arange(m), np.arange(m)], np.r_[a, b])), shape=(m, nN * nE))
        self.DE = diff(idx[:, :-1].ravel(), idx[:, 1:].ravel(), np.broadcast_to(dE, (nN, nE - 1)).ravel())
        self.DN = diff(idx[:-1, :].ravel(), idx[1:, :].ravel(), np.broadcast_to(dN[:, None], (nN - 1, nE)).ravel())

        # rigid cores: every node within a cell and a half of the shape, so every point of the shape is in a rigid cell
        # (on a coarser grid, wider by enough that the finer grid's rigid nodes all fall in its rigid cells: what it hands
        # down is then already exactly rigid there)
        EE, NN = np.meshgrid(self.Eg, self.Ng)
        self.core = np.full((nN, nE), -1, np.int32); self.core_ref = []
        for c, z in enumerate(zones.cores):
            m = zones.dist(z, EE, NN) <= 1.5 * z['grid'] * core_x * (2 * coarse - 1)
            if (self.core[m] >= 0).any(): raise ValueError(f"core {z['id']} runs into another core")
            if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any(): raise ValueError(f"core {z['id']} touches the box's edge")
            self.core[m] = c
            Ec, Nc = EE[m].mean(), NN[m].mean()
            k = float(P.k(P.inverse(Ec, Nc)[0]))         # the plane is this much longer than the ground here: take it out
            self.core_ref.append((Ec, Nc, 1 / (k * z['h'])))
        self.EE, self.NN = EE, NN
        # pins (config.PINS): two sites asked to be so far apart in the game. Each end is a point in a cell of the grid.
        self.pins = []
        for pin in C.PINS:
            if pin['a'] not in zones.sites or pin['b'] not in zones.sites: continue
            row = np.zeros(nN * nE); ends = []
            for sgn, sid in ((-1.0, pin['a']), (1.0, pin['b'])):
                e_, n_ = zones.sites[sid]['E'], zones.sites[sid]['N']
                i = int(np.clip(np.searchsorted(self.Eg, e_) - 1, 0, nE - 2)); j = int(np.clip(np.searchsorted(self.Ng, n_) - 1, 0, nN - 2))
                a = (e_ - self.Eg[i]) / dE[i]; b = (n_ - self.Ng[j]) / dN[j]
                for (jj, ii, wt) in ((j, i, (1 - a) * (1 - b)), (j, i + 1, a * (1 - b)), (j + 1, i, (1 - a) * b), (j + 1, i + 1, a * b)): row[jj * nE + ii] += sgn * wt
                ends.append((e_, n_))
            dEp, dNp = ends[1][0] - ends[0][0], ends[1][1] - ends[0][1]
            self.pins.append(dict(row=sp.csr_matrix(row), real=float(np.hypot(dEp, dNp)), east=dEp / np.hypot(dEp, dNp), north=dNp / np.hypot(dEp, dNp), metres=pin['metres'], w=pin['w'], true=bool(pin.get('true_bearing'))))
        say(f'  fit grid: {nE} x {nN} lines ({nE * nN:,} nodes), {int((self.core >= 0).sum()):,} of them rigid in {len(zones.cores)} cores')

    # ---- the unknowns ---------------------------------------------------------------------------------------------
    def _tie(self, axis, free):
        """Which unknown each node's coordinate is (-1: none, it is fixed). axis 0: east (u), 1: north (v). The near edge
        (west for u, north for v) is fixed at 0; the far edge is one unknown while `free`, else fixed; a core's nodes
        share one unknown (its shift). -> selection matrix P, so that coordinate = P a + offsets."""
        nN, nE = self.nN, self.nE
        un = np.full((nN, nE), -2, np.int64)
        n = len(self.core_ref)
        for c in range(n): un[self.core == c] = c
        un[(slice(None), 0) if axis == 0 else (-1, slice(None))] = -1
        farE = (slice(None), -1) if axis == 0 else (0, slice(None))
        if free: un[farE] = n; n += 1
        else: un[farE] = -1
        m = un == -2
        un[m] = n + np.arange(int(m.sum())); n += int(m.sum())
        un = un.ravel(); keep = un >= 0
        Pm = sp.csr_matrix((np.ones(int(keep.sum())), (np.nonzero(keep)[0], un[keep])), shape=(nN * nE, n))
        return Pm, (self.DE @ Pm).tocsr(), (self.DN @ Pm).tocsr()

    def _offsets(self, axis, far, t):
        """The fixed part of a coordinate: each core's own shape at its scale for this stage t, and the far edge."""
        off = np.zeros((self.nN, self.nE))
        for c, (Ec, Nc, sc) in enumerate(self.core_ref):
            m = self.core == c
            off[m] = ((self.EE if axis == 0 else self.NN)[m] - (Ec if axis == 0 else Nc)) * self._at(sc, t)
        if far is not None: off[(slice(None), -1) if axis == 0 else (0, slice(None))] = far
        return off.ravel()

    def _toward(self, loose, share):
        """The box's size this share of the way (in proportion) from what it was left free to what the region asks."""
        return tuple(float(np.exp((1 - share) * np.log(a) + share * np.log(b))) for a, b in zip(loose, self.size))

    def _at(self, s, t):
        """A scale at stage t of the way from "everything at the sea's scale" (0) to what the zones ask (1)."""
        return np.exp((1 - t) * np.log(1 / C.SEA_RATIO) + t * np.log(s))

    def _smin(self, t):
        """The squeeze limit of each cell at stage t, as a scale: land may be squeezed to LAND_SQUEEZE_MAX times its own
        ratio, the sea to SEA_MAX_RATIO."""
        r = 1 / self._at(self.cell_s, t)
        return 1 / (r * C.LAND_SQUEEZE_MAX + (np.maximum(C.SEA_MAX_RATIO, r) - r * C.LAND_SQUEEZE_MAX) * self.cell_sea)

    def _edges(self, fLL, fUR, s):
        """Fold what the two triangles of every cell ask for onto the grid's edges. Each triangle has one east-west
        edge and one north-south edge (lower-left: the cell's bottom and left; upper-right: its top and right), and
        asks that the game's slope along its own axis be the cell's scale s and across it nothing, with the cell's
        weight times its area times f (f < 1 where the sea is being stretched: cheap).
        -> (WE, WE * target, WN, WN * target): E-edges (nN, nE-1), N-edges (nN-1, nE), flattened."""
        wa = self.cell_w * self.A / 2
        ll, ur = wa * fLL, wa * fUR
        z0, z1 = np.zeros_like(ll[:1]), np.zeros_like(ll[:, :1])
        E = lambda lo, hi: (np.concatenate([lo, z0], 0) + np.concatenate([z0, hi], 0)).ravel()      # bottom of the cell above, top of the cell below
        N = lambda lo, hi: (np.concatenate([lo, z1], 1) + np.concatenate([z1, hi], 1)).ravel()      # left of the cell to the right, right of the cell to the left
        return E(ll, ur), E(ll * s, ur * s), N(ll, ur), N(ll * s, ur * s)

    def _grads(self, U, V):
        """The game's slopes in each triangle: (uE, uN, vE, vN) for the lower-left ones, then the upper-right."""
        dE, dN = np.diff(self.Eg)[None, :], np.diff(self.Ng)[:, None]
        ll = ((U[:-1, 1:] - U[:-1, :-1]) / dE, (U[1:, :-1] - U[:-1, :-1]) / dN, (V[:-1, 1:] - V[:-1, :-1]) / dE, (V[1:, :-1] - V[:-1, :-1]) / dN)
        ur = ((U[1:, 1:] - U[1:, :-1]) / dE, (U[1:, 1:] - U[:-1, 1:]) / dN, (V[1:, 1:] - V[1:, :-1]) / dE, (V[1:, 1:] - V[:-1, 1:]) / dN)
        return ll, ur

    @staticmethod
    def _stretch(g):
        """The two principal stretches of a slope (the smaller one negative where the triangle is folded), and the
        directions of the smaller: d in the real plane, and where it points in the game."""
        a, b, c, d = g
        e, f, gg, h = (a + d) / 2, (a - d) / 2, (c + b) / 2, (c - b) / 2
        q, r = np.hypot(e, h), np.hypot(f, gg)
        a1, a2 = np.arctan2(gg, f), np.arctan2(h, e)
        th, ph = (a2 - a1) / 2, (a2 + a1) / 2
        return q + r, q - r, (np.sin(th), np.cos(th)), (-np.sin(ph), np.cos(ph))

    def _solve(self, axis, tie, off, WE, bE, WN, bN, R, wR, tR, pins):
        """One coordinate, exactly. WE, WN: edge weights; bE, bN: weight * target; R, wR, tR: rows that ask for a slope
        along a slanted direction in the stiffened triangles, with their weights and targets; pins: (row, weight, how
        far apart along this axis) for each pin."""
        Pm, AE, AN = tie
        M = AE.T @ sp.diags(WE) @ AE + AN.T @ sp.diags(WN) @ AN
        rhs = AE.T @ (bE - WE * (self.DE @ off)) + AN.T @ (bN - WN * (self.DN @ off))
        for row, wp, want in pins:
            Ap = (row @ Pm).tocsr()
            M = M + wp * (Ap.T @ Ap)
            rhs = rhs + wp * (Ap.T @ np.array([want - (row @ off)[0]]))
        if R is not None:
            AR = (R @ Pm).tocsr()
            M = M + AR.T @ sp.diags(wR) @ AR
            rhs = rhs + AR.T @ (wR * (tR - R @ off))
        a = spl.splu(M.tocsc(), permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0.0, options=dict(SymmetricMode=True)).solve(rhs)
        return (Pm @ a + off).reshape(self.nN, self.nE)

    def areas(self, U, V):
        """Signed areas of the two triangles in every cell, in game space (positive: not folded)."""
        a = (U[:-1, 1:] - U[:-1, :-1]) * (V[1:, :-1] - V[:-1, :-1]) - (U[1:, :-1] - U[:-1, :-1]) * (V[:-1, 1:] - V[:-1, :-1])
        b = (U[1:, 1:] - U[1:, :-1]) * (V[1:, 1:] - V[:-1, 1:]) - (U[1:, 1:] - U[:-1, 1:]) * (V[1:, 1:] - V[1:, :-1])
        return a, b

    def run(self, start=None):
        """-> self, with U, V (game east and north of every node; z = -V) and the world's size W, D.

        The map is never allowed to fold on the way. It starts as the plainest map there is, everything at the sea's
        scale, and the zones' scales are brought in by stages. At each stage the least-squares answer is a place to go
        toward: the map moves as far that way as it can without any triangle being squeezed to nothing; triangles near
        their squeeze limit are held (ever harder the thinner they are), and it is solved again. With `start` (a
        finished fit on a coarser grid) the stages are skipped: it only settles that answer on this grid."""
        from concurrent.futures import ThreadPoolExecutor
        say = self.say
        nN, nE = self.nN, self.nE
        idx = np.arange(nN * nE).reshape(nN, nE)
        dE, dN = np.broadcast_to(np.diff(self.Eg)[None, :], (nN - 1, nE - 1)), np.broadcast_to(np.diff(self.Ng)[:, None], (nN - 1, nE - 1))
        # each triangle: its right-angle corner, the corner along E, the corner along N, and +1 or -1 for which way they lie
        corner = dict(ll=(idx[:-1, :-1], idx[:-1, 1:], idx[1:, :-1], 1.0), ur=(idx[1:, 1:], idx[1:, :-1], idx[:-1, 1:], -1.0))
        ties = {}
        pool = ThreadPoolExecutor(2)
        s0 = 1 / C.SEA_RATIO
        if start is None:
            U = s0 * (self.EE - self.Eg[0]); V = s0 * (self.NN - self.Ng[-1])
            t, fixed = 0.0, None
        else:
            x, z = start.forward(self.EE, self.NN, exact=True)
            U, V = x, -z
            t, fixed = 1.0, (start.W, start.D)
        # (handed a finished fit, everything is already in place: the cores rigid, the edges straight, the box at its size)
        done, moved, name = start is not None and start.arrived, np.inf, 'full grid' if self.coarse == 1 else f'grid {self.coarse}x coarser'
        size = None
        # a region may ask for its size to be come to by steps rather than at once (a large box, held much smaller than
        # it would be left free, will not take the squeeze in one)
        steps, at, loose = self.opts.get('hold_stages', 1), 0, None
        finer = self.opts.get('passes_finer', C.FIT_PASSES_FINER)
        passes = self.opts.get('passes', C.FIT_PASSES) if start is None else finer.get(self.coarse, C.FIT_PASSES_FINER) if isinstance(finer, dict) else finer
        # and, once the scales are all in, for each solve to be asked to stay near where the map is (damp: how hard to
        # start with, and the least and most it may be): a step that had to be cut short doubles it, a full one halves
        # it. Without it a large map's answers can lie kilometres away while its box is brought to size, and it creeps
        # toward them a twentieth of the way at a time and never gets there.
        damp = self.opts.get('damp')
        mu = damp[0] if damp else 0.0
        hard = {k: np.zeros((nN - 1, nE - 1)) for k in corner}      # how hard each triangle is held (0: not at all)
        for it in range(passes):
            t_new = min(1.0, t + 1.0 / C.FIT_STAGES)
            s = self._at(self.cell_s, t_new); smin = self._smin(t_new)
            # where the map stands: how thin each triangle is against its limit and which way, and where the sea is stretched
            grads = dict(zip(('ll', 'ur'), self._grads(U, V)))
            rows, f, now = [], {}, np.inf
            for k, (p, pe, pn, sign) in corner.items():
                s1, s2, d, g = self._stretch(grads[k])
                lim = np.maximum(smin, s1 / C.FIT_ASPECT_MAX)      # no thinner than its squeeze limit, nor than a share of its own long way
                r = s2 / lim
                now = min(now, float(r.min()))
                ease = np.clip(((s1 + s2) / 2 / s - 1) / 0.3, 0, 1); ease = ease * ease * (3 - 2 * ease)
                f[k] = 1 + (C.W_SEA_STRETCH / C.W_SEA - 1) * self.cell_sea * ease
                # a triangle near its limit: its slope along its most squeezed direction d is asked to stay what it is,
                # pointing the way it points (g), or to come back to the limit if it is past it; the thinner, the harder
                # (and only half of the way from how hard it was held last time, or the holds chase each other round).
                # d . grad is a row over the triangle's three corners.
                rr = np.maximum(r, 1e-9)
                want = np.where(rr < 1, np.minimum(1 / rr, C.FIT_HARDEN_MAX) ** C.FIT_HARDEN, np.where(rr < C.FIT_WATCH, rr ** -C.FIT_FADE, 0.0))
                hard[k] = want if it == 0 else 0.5 * (hard[k] + want)
                m = hard[k] > 1e-3
                aim = np.maximum(s2[m], lim[m])
                rows.append((p[m], pe[m], pn[m], sign * d[0][m] / dE[m], sign * d[1][m] / dN[m], (self.cell_stiff * self.A / 2)[m] * hard[k][m], aim * g[0][m], aim * g[1][m]))
            if now <= 0: raise ValueError('the fit was handed a folded map to start from')
            n = sum(len(r_[0]) for r_ in rows)
            R = wR = tu = tv = None
            if n:
                p, pe, pn, cE, cN, wR, tu, tv = (np.concatenate([r_[q] for r_ in rows]) for q in range(8))
                kk = np.arange(n)
                R = sp.csr_matrix((np.r_[-cE - cN, cE, cN], (np.r_[kk, kk, kk], np.r_[p, pe, pn])), shape=(n, nN * nE))
            WE, bE, WN, bN = self._edges(f['ll'], f['ur'], s)
            zE, zN = np.zeros_like(WE), np.zeros_like(WN)
            # the box's far edges are free until the scales are all in; then they are held at the region's size, or, if
            # it gives none, at the size the box has settled to
            held = fixed
            free = held is None
            if free not in ties: ties[free] = [self._tie(0, free), self._tie(1, free)]
            offs = [self._offsets(0, None if free else held[0], t_new), self._offsets(1, None if free else -held[1], t_new)]
            # pins: so far apart (coming in by stages like every scale, from the sea's scale to what is asked), along the
            # line the two sites are on now, or their true bearing if the pin says so
            pu, pv = [], []
            for p in self.pins:
                far_ = np.exp((1 - t_new) * np.log(p['real'] * s0) + t_new * np.log(p['metres']))
                du, dv = (p['row'] @ U.ravel())[0], (p['row'] @ V.ravel())[0]
                ex, ey = (p['east'], p['north']) if p['true'] else (du / np.hypot(du, dv), dv / np.hypot(du, dv))
                pu.append((p['row'], p['w'], far_ * ex)); pv.append((p['row'], p['w'], far_ * ey))
            damped = bool(damp) and t >= 1.0
            if damped:      # (every edge also asked, mu times as hard, to keep the slope it has)
                k1 = 1 + mu
                ju = pool.submit(self._solve, 0, ties[free][0], offs[0], WE * k1, bE + mu * WE * (self.DE @ U.ravel()), WN * k1, mu * WN * (self.DN @ U.ravel()), R, wR, tu, pu)
                jv = pool.submit(self._solve, 1, ties[free][1], offs[1], WE * k1, mu * WE * (self.DE @ V.ravel()), WN * k1, bN + mu * WN * (self.DN @ V.ravel()), R, wR, tv, pv)
            else:
                ju = pool.submit(self._solve, 0, ties[free][0], offs[0], WE, bE, WN, zN, R, wR, tu, pu)
                jv = pool.submit(self._solve, 1, ties[free][1], offs[1], WE, zE, WN, bN, R, wR, tv, pv)
            Us, Vs = ju.result(), jv.result()
            # as far toward it as keeps every triangle the right way round and no thinner than a share of its limit
            floor = min(C.FIT_FLOOR, 0.9 * now)
            want_moved = float(max(np.abs(Us - U).max(), np.abs(Vs - V).max()))
            step = C.FIT_RELAX if done else 1.0          # (once everything is in place, half steps: it settles instead of circling)
            full = step
            for _ in range(24):
                Un, Vn = U + step * (Us - U), V + step * (Vs - V)
                worst = np.inf
                for gq in self._grads(Un, Vn):
                    q1, q2 = self._stretch(gq)[:2]
                    worst = min(worst, float((q2 / np.maximum(smin, q1 / C.FIT_ASPECT_MAX)).min()))
                if worst >= floor: break
                step *= 0.6
            else: step, worst = 0.0, now
            if step > 0: U, V = Un, Vn
            moved = want_moved
            W, D = float(U[:, -1].mean()), float(-V[0].mean())
            say(f'  fit ({name}) pass {it + 1}: stage {t_new:.2f}, step {step:.3f}, world {W:,.0f} x {D:,.0f} m{"" if free else " (held)"}, '
                f'{n:,} triangles held, thinnest {worst:.2f} of its limit, {moved:,.1f} m from where it wants to be' + (f' (damped {mu:g})' if damped else ''))
            if damped: mu = max(mu / 2, damp[1]) if step == full else min(mu * 2, damp[2])
            if step == full:
                if done and moved <= C.FIT_SETTLE_M: break
                t = t_new
                if t >= 1.0 and fixed is None:
                    # all the scales are in. Now the box: held at the region's size if it gives one; otherwise, once its
                    # size has stopped moving, at that size rounded to whole table cells and samples. Either way the map
                    # is not finished until it has made a full step with its edges held.
                    if self.size is not None: loose, at = (W, D), 1; fixed = self._toward(loose, at / steps)
                    elif size is not None and abs(W - size[0]) <= C.SIZE_SETTLE_M and abs(D - size[1]) <= C.SIZE_SETTLE_M:
                        fixed = (round(W / C.SIZE_SNAP) * C.SIZE_SNAP, round(D / C.SIZE_SNAP) * C.SIZE_SNAP)
                    size = (W, D); continue
                if t >= 1.0 and 0 < at < steps:      # the next step of the way to the region's size
                    at += 1; fixed = self._toward(loose, at / steps); continue
                if t >= 1.0: done = True
        pool.shutdown()
        self.U, self.V = U, V
        self.W, self.D = (fixed if fixed else (W, D))
        self.passes, self.held, self.arrived, self.thinnest = it + 1, n, bool(done), worst
        if not done: say('  the fit did NOT arrive: the zones\' scales are not all in, or the box is not at its size (the tests will say where)')
        return self

    def forward(self, E, N, exact=False):
        """Real -> game (x, z) straight from the fit's grid. Smooth across each cell by default (a first guess for the
        table's own inverse); `exact` follows the fit's own two triangles in each cell, which is the map itself."""
        i = np.clip(np.searchsorted(self.Eg, E) - 1, 0, self.nE - 2); j = np.clip(np.searchsorted(self.Ng, N) - 1, 0, self.nN - 2)
        s = (E - self.Eg[i]) / (self.Eg[i + 1] - self.Eg[i]); t = (N - self.Ng[j]) / (self.Ng[j + 1] - self.Ng[j])
        if exact:
            lower = s + t <= 1
            f = lambda A: np.where(lower, A[j, i] + s * (A[j, i + 1] - A[j, i]) + t * (A[j + 1, i] - A[j, i]),
                                   A[j + 1, i + 1] + (1 - s) * (A[j + 1, i] - A[j + 1, i + 1]) + (1 - t) * (A[j, i + 1] - A[j + 1, i + 1]))
        else: f = lambda A: (A[j, i] * (1 - s) + A[j, i + 1] * s) * (1 - t) + (A[j + 1, i] * (1 - s) + A[j + 1, i + 1] * s) * t
        return f(self.U), -f(self.V)


def fit(rect, zones, say=print, size=None, coarse=None, finest=1, opts=None):
    """The whole fit: the stages on a coarser grid (cheap), then that answer settled on grids twice as fine until the
    full one. size: the world's (width, depth) in game metres if the region fixes it; None lets the fit find it.
    coarse: how many times coarser the first grid is (a power of two; GRID_COARSE if not given). finest: stop at a
    grid this many times coarser than the full one (for trying things out). opts: the region's settings for the fit."""
    top = coarse or C.GRID_COARSE
    f = Fit(rect, zones, say, top, size=size, opts=opts).run()
    while f.coarse > finest: f = Fit(rect, zones, say, f.coarse // 2, halve=f, top=top, opts=opts).run(f)
    return f


class Table:
    """G: on a regular grid in game space (node [row, column] at z = row * cell, x = column * cell, from the north-west
    corner), the real (E, N) under it."""

    def __init__(self, fit, say=print):
        self.fit, self.cell, self.W, self.D = fit, C.TABLE_CELL, fit.W, fit.D
        cell = self.cell
        nx, nz = int(round(fit.W / cell)) + 1, int(round(fit.D / cell)) + 1
        self.nx, self.nz = nx, nz
        G = np.full((nz, nx, 2), np.nan)
        X, Z = fit.U, -fit.V
        # every triangle of the fit, in game space, with the real points at its corners
        def tris(sl):
            (a, b, c) = sl
            return [np.stack([A[a].ravel(), A[b].ravel(), A[c].ravel()], 1) for A in (X, Z, fit.EE, fit.NN)]
        s0, s1 = slice(None, -1), slice(1, None)
        lower = tris(((s0, s0), (s0, s1), (s1, s0)))
        upper = tris(((s1, s1), (s1, s0), (s0, s1)))
        tx, tz, tE, tN = (np.concatenate([l, u]) for l, u in zip(lower, upper))
        eps = 1e-9
        i0 = np.maximum(np.ceil(tx.min(1) / cell - eps).astype(np.int64), 0); i1 = np.minimum(np.floor(tx.max(1) / cell + eps).astype(np.int64), nx - 1)
        j0 = np.maximum(np.ceil(tz.min(1) / cell - eps).astype(np.int64), 0); j1 = np.minimum(np.floor(tz.max(1) / cell + eps).astype(np.int64), nz - 1)
        kx, kz = i1 - i0 + 1, j1 - j0 + 1
        live = (kx > 0) & (kz > 0)
        key = kx * 100000 + kz
        for kval in np.unique(key[live]):
            sel = np.nonzero(live & (key == kval))[0]
            a, b = int(kval // 100000), int(kval % 100000)
            ox, oz = np.meshgrid(np.arange(a), np.arange(b))
            ox, oz = ox.ravel()[None, :], oz.ravel()[None, :]
            for q0 in range(0, len(sel), max(1, 4_000_000 // (a * b))):
                t = sel[q0:q0 + max(1, 4_000_000 // (a * b))]
                ix, iz = i0[t, None] + ox, j0[t, None] + oz
                px, pz = ix * cell, iz * cell
                ax, az = tx[t, 0:1], tz[t, 0:1]
                bx, bz, cx, cz = tx[t, 1:2] - ax, tz[t, 1:2] - az, tx[t, 2:3] - ax, tz[t, 2:3] - az
                det = bx * cz - cx * bz
                ok = np.abs(det) > 1e-12
                det = np.where(ok, det, 1)
                l1 = ((px - ax) * cz - cx * (pz - az)) / det
                l2 = (bx * (pz - az) - (px - ax) * bz) / det
                l0 = 1 - l1 - l2
                m = ok & (l0 >= -1e-7) & (l1 >= -1e-7) & (l2 >= -1e-7)
                G[iz[m], ix[m], 0] = (l0 * tE[t, 0:1] + l1 * tE[t, 1:2] + l2 * tE[t, 2:3])[m]
                G[iz[m], ix[m], 1] = (l0 * tN[t, 0:1] + l1 * tN[t, 1:2] + l2 * tN[t, 2:3])[m]
        self.missed = int(np.isnan(G[..., 0]).sum())
        if self.missed:       # (nodes no triangle claimed: only ever a handful on a seam; given their nearest neighbour's)
            jj, ii = ndi.distance_transform_edt(np.isnan(G[..., 0]), return_distances=False, return_indices=True)
            G = G[jj, ii]
        self.G = G
        self.mended, self.mend_m, left = self._mend()
        say(f'  table G: {nx} x {nz} nodes at {cell:g} m' + (f', {self.missed} nodes filled from a neighbour' if self.missed else '')
            + (f'; {self.mended} nodes in sheared ground eased toward their neighbours (by {self.mend_m:.0f} real m at most)' if self.mended else '')
            + (f'; {left} cells still bent back on themselves' if left else ''))

    def bent(self):
        """Cells of G with a corner whose two edges turn the wrong way (the cell's straight-line rule would not be one to
        one there)."""
        e, n = self.G[..., 0], self.G[..., 1]
        ex0, ex1, nx0, nx1 = e[:-1, 1:] - e[:-1, :-1], e[1:, 1:] - e[1:, :-1], n[:-1, 1:] - n[:-1, :-1], n[1:, 1:] - n[1:, :-1]      # along x: north edge, south edge
        ez0, ez1, nz0, nz1 = e[1:, :-1] - e[:-1, :-1], e[1:, 1:] - e[:-1, 1:], n[1:, :-1] - n[:-1, :-1], n[1:, 1:] - n[:-1, 1:]      # along z: west edge, east edge
        return (ex0 * nz0 - nx0 * ez0 >= 0) | (ex0 * nz1 - nx0 * ez1 >= 0) | (ex1 * nz0 - nx1 * ez0 >= 0) | (ex1 * nz1 - nx1 * ez1 >= 0)

    def _mend(self):
        """The fit is made of flat triangles, and where it shears the ground hard its creases can bend a cell of G back on
        itself though no triangle is folded. Such cells' corners are eased toward the mean of their neighbours, a little
        at a time, until none is bent. Never a node inside a rigid core, nor on the box's edge.
        -> (nodes moved, furthest any moved in real metres, cells still bent)."""
        G0 = self.G.copy()
        fixed = np.zeros(self.G.shape[:2], bool)
        fixed[[0, -1], :] = True; fixed[:, [0, -1]] = True
        for z in self.fit.zones.cores: fixed |= self.fit.zones.dist(z, G0[..., 0], G0[..., 1]) <= 1.5 * z['grid']
        touched = np.zeros(self.G.shape[:2], bool)
        for _ in range(C.TABLE_MEND_PASSES):
            bad = self.bent()
            if not bad.any(): break
            node = np.zeros(self.G.shape[:2], bool)
            node[:-1, :-1] |= bad; node[:-1, 1:] |= bad; node[1:, :-1] |= bad; node[1:, 1:] |= bad
            node = ndi.binary_dilation(node, iterations=1) & ~fixed
            mean = (np.roll(self.G, 1, 0) + np.roll(self.G, -1, 0) + np.roll(self.G, 1, 1) + np.roll(self.G, -1, 1)) / 4
            self.G[node] += 0.5 * (mean[node] - self.G[node])
            touched |= node
        return int(touched.sum()), float(np.hypot(*(self.G - G0).transpose(2, 0, 1)).max()), int(self.bent().sum())

    def game_to_real(self, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); one = x.ndim == 0 and z.ndim == 0      # (one point may be asked for as two plain numbers)
        c = [np.atleast_1d(z) / self.cell, np.atleast_1d(x) / self.cell]
        E, N = ndi.map_coordinates(self.G[..., 0], c, order=1, mode='nearest'), ndi.map_coordinates(self.G[..., 1], c, order=1, mode='nearest')
        return (E[0], N[0]) if one else (E, N)

    def real_to_game(self, E, N, G=None, cell=None):
        """Walk G's cells from the fit's guess and invert the straight-line rule in the one the point is in.
        -> x, z, found (False where the point is outside the map)."""
        G = self.G if G is None else G; cell = self.cell if cell is None else cell
        nz, nx = G.shape[:2]
        E, N = np.atleast_1d(np.asarray(E, float)), np.atleast_1d(np.asarray(N, float))
        x, z = self.fit.forward(E, N)
        i = np.clip(np.floor(x / cell).astype(np.int64), 0, nx - 2); j = np.clip(np.floor(z / cell).astype(np.int64), 0, nz - 2)
        s, t = np.clip(x / cell - i, 0, 1), np.clip(z / cell - j, 0, 1)
        found = np.zeros(E.shape, bool)
        act = np.arange(E.size)
        for _ in range(120):
            if act.size == 0: break
            ia, ja, sa, ta = i[act], j[act], s[act], t[act]
            p00, p10, p01, p11 = G[ja, ia], G[ja, ia + 1], G[ja + 1, ia], G[ja + 1, ia + 1]
            f = p00 * ((1 - sa) * (1 - ta))[:, None] + p10 * (sa * (1 - ta))[:, None] + p01 * ((1 - sa) * ta)[:, None] + p11 * (sa * ta)[:, None]
            rE, rN = f[:, 0] - E[act], f[:, 1] - N[act]
            inside = (sa >= -1e-9) & (sa <= 1 + 1e-9) & (ta >= -1e-9) & (ta <= 1 + 1e-9)
            good = inside & (np.hypot(rE, rN) < 1e-6)            # in this cell, and the cell's rule gives the point back
            found[act[good]] = True
            act, ia, ja, sa, ta, rE, rN, p00, p10, p01, p11 = (v[~good] for v in (act, ia, ja, sa, ta, rE, rN, p00, p10, p01, p11))
            if act.size == 0: break
            ds = (p10 - p00) * (1 - ta)[:, None] + (p11 - p01) * ta[:, None]
            dt = (p01 - p00) * (1 - sa)[:, None] + (p11 - p10) * sa[:, None]
            det = ds[:, 0] * dt[:, 1] - ds[:, 1] * dt[:, 0]
            det = np.where(np.abs(det) < 1e-12, 1e-12, det)
            sa = sa - np.clip((rE * dt[:, 1] - rN * dt[:, 0]) / det, -4, 4)       # one step of the cell's rule toward the point,
            ta = ta - np.clip((ds[:, 0] * rN - ds[:, 1] * rE) / det, -4, 4)
            di, dj = np.floor(sa).astype(np.int64), np.floor(ta).astype(np.int64)  # and on into the next cell if it leads out of this one
            ni, nj = np.clip(ia + di, 0, nx - 2), np.clip(ja + dj, 0, nz - 2)
            s[act], t[act] = sa - (ni - ia), ta - (nj - ja)
            i[act], j[act] = ni, nj
            off = (s[act] < -0.5) | (s[act] > 1.5) | (t[act] < -0.5) | (t[act] > 1.5)       # still outside at the rim: not on the map
            act = act[~off]
        lost = np.nonzero(~found)[0]
        if lost.size and G is self.G:      # the walk can circle in badly sheared cells: look those few up the slow, sure way
            for q in lost:
                hit = self._find(E[q], N[q])
                if hit is not None: i[q], j[q], s[q], t[q] = hit; found[q] = True
        return (i + np.clip(s, 0, 1)) * cell, (j + np.clip(t, 0, 1)) * cell, found

    def _find(self, E, N):
        """One real point, the sure way: the cells round the nearest node of G, each tested for holding the point.
        -> (i, j, s, t) or None when it is not on the map."""
        from scipy.spatial import cKDTree
        if not hasattr(self, '_tree'): self._tree = cKDTree(self.G.reshape(-1, 2))
        G = self.G
        j0, i0 = divmod(int(self._tree.query([E, N])[1]), self.nx)
        for ring in range(1, 9):
            for j in range(max(0, j0 - ring), min(self.nz - 1, j0 + ring)):
                for i in range(max(0, i0 - ring), min(self.nx - 1, i0 + ring)):
                    quad = (G[j, i], G[j, i + 1], G[j + 1, i + 1], G[j + 1, i])
                    side = [(b[0] - a[0]) * (N - a[1]) - (b[1] - a[1]) * (E - a[0]) for a, b in zip(quad, quad[1:] + quad[:1])]
                    if not (all(v <= 1e-9 for v in side) or all(v >= -1e-9 for v in side)): continue
                    p00, p10, p11, p01 = quad
                    s, t = 0.5, 0.5
                    for _ in range(30):
                        f = p00 * (1 - s) * (1 - t) + p10 * s * (1 - t) + p01 * (1 - s) * t + p11 * s * t - np.array([E, N])
                        ds, dt = (p10 - p00) * (1 - t) + (p11 - p01) * t, (p01 - p00) * (1 - s) + (p11 - p10) * s
                        det = ds[0] * dt[1] - ds[1] * dt[0]
                        if abs(det) < 1e-12: break
                        s = min(1.5, max(-0.5, s - (f[0] * dt[1] - f[1] * dt[0]) / det)); t = min(1.5, max(-0.5, t - (ds[0] * f[1] - ds[1] * f[0]) / det))
                    if -1e-6 <= s <= 1 + 1e-6 and -1e-6 <= t <= 1 + 1e-6: return i, j, s, t
        return None

    def jacobian(self):
        """Per cell of G: d(real)/d(game) as (Ex, Ez, Nx, Nz) from the cell's edges, averaged."""
        G, c = self.G, self.cell
        dx = (G[:-1, 1:] - G[:-1, :-1] + G[1:, 1:] - G[1:, :-1]) / (2 * c)
        dz = (G[1:, :-1] - G[:-1, :-1] + G[1:, 1:] - G[:-1, 1:]) / (2 * c)
        return dx[..., 0], dz[..., 0], dx[..., 1], dz[..., 1]

    def ratio(self):
        """Real metres to a game metre at every node of G (the square root of the area ratio)."""
        Ex, Ez, Nx, Nz = self.jacobian()
        r = np.sqrt(np.abs(Ex * Nz - Ez * Nx))
        out = np.zeros((self.nz, self.nx)); cnt = np.zeros((self.nz, self.nx))
        for a in (slice(None, -1), slice(1, None)):
            for b in (slice(None, -1), slice(1, None)):
                out[a, b] += r; cnt[a, b] += 1
        return out / cnt

    def shipped(self):
        """The table at TABLE_SHIP metres, as float32 pairs (E, N), row-major from the north-west. Where the world's size
        is not a whole number of these cells, one more row or column lies past the edge, carrying the last slope on, so
        that the straight-line lookup works right up to the edge."""
        c = C.TABLE_SHIP
        nx, nz = int(np.ceil(self.W / c - 1e-9)) + 1, int(np.ceil(self.D / c - 1e-9)) + 1
        x, z = np.arange(nx) * c, np.arange(nz) * c
        xi, zi = np.minimum(x, self.W), np.minimum(z, self.D)
        XX, ZZ = np.meshgrid(xi, zi)
        E, N = self.game_to_real(XX, ZZ)
        out = np.stack([E, N], -1)
        if x[-1] > self.W + 1e-6:      # carry on along x from the last two nodes that are on the map
            Ea, Na = self.game_to_real(np.full(nz, x[-2]), zi)
            out[:, -1, 0] = Ea + (out[:, -1, 0] - Ea) * c / (self.W - x[-2]); out[:, -1, 1] = Na + (out[:, -1, 1] - Na) * c / (self.W - x[-2])
        if z[-1] > self.D + 1e-6:
            prev = out[-2]
            out[-1] = prev + (out[-1] - prev) * c / (self.D - z[-2])
        return np.ascontiguousarray(out).astype('<f4')
