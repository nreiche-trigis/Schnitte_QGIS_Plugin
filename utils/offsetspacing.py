"""
OffsetSpacing: strategies for redistributing values into the range [0, maxdistance].

Called with parameters (no instance attributes needed):

    list_offsets = list_distances.mingapspacing(maxdistance, minspace, anchor_ends=True)
    list_offsets = list_distances.uniformlinearspacing(maxdistance, anchor_ends=True)

Parameters:
    maxdistance   upper bound of the target range (the lower bound is 0).
    minspace      minimum spacing between the points (mingapspacing only, required > 0).
    anchor_ends   True:  start and end are forced HARD onto their target positions.
                         mingapspacing:        the real original values (smallest/largest
                                               value of the group) - start/end stay exact.
                         uniformlinearspacing: 0 resp. maxdistance.
                  False: the end points stay where the strategy computes them; with
                         mingapspacing they may drift slightly because of the enforced
                         minimum spacing.
                  Note: if the real extent of the group is smaller than (n-1)*minspace,
                  the hard pinning collides with the minimum spacing - anchoring then
                  wins (the spacing at the edges may fall below minspace).

Properties:
  - The output is GUARANTEED duplicate-free (strictly increasing by rank).
  - Unsorted input is sorted internally, computed on, and written back into the
    original order. Output[i] belongs to Input[i].

Dependency-free (standard library only).
"""

class OffsetSpacing(list):

    # ------------------------------------------------------------------ #
    # internal helpers                                                    #
    # ------------------------------------------------------------------ #

    # Stable sort indices (ascending by value).
    def _order(self) -> list[int]:
        return sorted(range(len(self)), key=lambda i: self[i])

    # sorted_out (in sorted order) back into the original order.
    def _scatter(self, sorted_out: list, order: list[int]) -> list[float]:
        out = [0.0] * len(order)
        for pos, orig in enumerate(order):
            out[orig] = sorted_out[pos]
        return out

    # Anchoring acts on the SORTED output: rank 0 is forced hard onto lo, rank n-1
    # hard onto hi. Which end values these are is decided by the caller
    # (mingapspacing: the real original values; uniformlinearspacing: 0 / maxdistance).
    def _anchor(self, sorted_out: list, lo: float, hi: float, anchor_ends: bool) -> list:
        if anchor_ends and len(sorted_out) >= 2:
            sorted_out[0] = float(lo)
            sorted_out[-1] = float(hi)
        return sorted_out

    # ------------------------------------------------------------------ #
    # public strategies (guaranteed duplicate-free)                       #
    # ------------------------------------------------------------------ #

    # Uniform Linear Spacing - evenly by rank, ignores the actual distances.
    def uniformlinearspacing(self, maxdistance: float,
                             anchor_ends: bool = True) -> list[float]:
        n = len(self)
        if n == 0:
            return []
        if n == 1:
            return [float(self[0])]   # a single point stays at its real position
        order = self._order()
        out = [i * maxdistance / (n - 1) for i in range(n)]
        out = self._anchor(out, 0.0, maxdistance, anchor_ends)
        return self._scatter(out, order)

    # Min-Gap Spacing - minimal displacement subject to a minimum spacing (PAVA).
    # Enforces a spacing of minspace > 0 between ALL points -> duplicate-free, even
    # for duplicate/identical input values. Clusters are spread out symmetrically
    # around their centroid; points that already fit stay where they are.
    def mingapspacing(self, maxdistance: float, minspace: float,
                      anchor_ends: bool = True) -> list[float]:
        n = len(self)
        if n == 0:
            return []
        if n == 1:
            return [float(self[0])]   # a single point stays at its real position
        D = float(maxdistance)
        g = float(minspace)

        # Feasibility: do n points with spacing g fit into [0, D]?
        if (n - 1) * g > D:
            # not satisfiable -> compress the minimum spacing (evenly across [0, D])
            return self.uniformlinearspacing(D, anchor_ends)

        order = self._order()
        vals = [self[i] for i in order]           # sorted ascending
        # Target position = the real values themselves (not stretched onto [0, D]). The
        # substitution tp[i] = vals[i] - i*g turns the minimum-spacing condition into a
        # monotonicity condition.
        tp = [vals[i] - i * g for i in range(n)]

        # PAVA: monotone L2 fit; pool adjacent violators.
        means, counts = [], []
        for x in tp:
            m, c = x, 1
            while means and means[-1] > m:
                pm, pc = means.pop(), counts.pop()
                m = (pm * pc + m * c) / (pc + c)
                c += pc
            means.append(m)
            counts.append(c)
        h = []
        for m, c in zip(means, counts):
            h.extend([m] * c)

        # Box clamp: h within [0, M] keeps the result within [0, D]. M = D - (n-1)*g.
        M = D - (n - 1) * g
        h = [0.0 if x < 0.0 else (M if x > M else x) for x in h]

        out = [h[i] + i * g for i in range(n)]    # back-substitution
        # anchor_ends: start/end forced hard onto their REAL original values (vals[0]/vals[-1]).
        out = self._anchor(out, vals[0], vals[-1], anchor_ends)
        return self._scatter(out, order)          # back into the original order
