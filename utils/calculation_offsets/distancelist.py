"""
DistanceList: Strategien, um Werte in den Bereich [0, maxdistance] umzuordnen.

Aufruf mit Parametern (keine Instanz-Attribute noetig):

    list_offsets = list_distances.mingapspacing(maxdistance, minspace, anchor_ends=True)
    list_offsets = list_distances.uniformlinearspacing(maxdistance, anchor_ends=True)

Parameter:
    maxdistance   oberer Rand des Zielbereichs (unterer Rand ist 0).
    minspace      Mindestabstand zwischen den Punkten (nur mingapspacing);
                  None oder <= 0 -> automatisch (halber Uniform-Abstand).
    anchor_ends   True: kleinste Zahl hart auf 0, groesste hart auf maxdistance.

Eigenschaften:
  - Output ist GARANTIERT duplikatfrei (strikt aufsteigend nach Rang).
  - Unsortierte Eingaben werden intern sortiert, gerechnet und in die
    Originalreihenfolge zurueckgeschrieben. Output[i] gehoert zu Input[i].

Dependency-frei (nur Standardbibliothek).
"""


class DistanceList(list):

    # ------------------------------------------------------------------ #
    # interne Helfer                                                      #
    # ------------------------------------------------------------------ #

    # Stabile Sortier-Indizes (aufsteigend nach Wert).
    def _order(self) -> list[int]:
        return sorted(range(len(self)), key=lambda i: self[i])

    # sorted_out (in sortierter Reihenfolge) zurueck in Originalreihenfolge.
    def _scatter(self, sorted_out: list, order: list[int]) -> list[float]:
        out = [0.0] * len(order)
        for pos, orig in enumerate(order):
            out[orig] = sorted_out[pos]
        return out

    # Verankerung wirkt auf die SORTIERTE Ausgabe (Rang 0 -> 0, Rang n-1 -> D).
    def _anchor(self, sorted_out: list, maxdistance: float, anchor_ends: bool) -> list:
        if anchor_ends and len(sorted_out) >= 2:
            sorted_out[0] = 0.0
            sorted_out[-1] = float(maxdistance)
        return sorted_out

    # Proportionale Min-Max-Lage auf bereits sortierten Werten (privat).
    def _rescale(self, vals: list, maxdistance: float) -> list[float]:
        n = len(vals)
        lo, hi = vals[0], vals[-1]         # vals ist sortiert -> min, max
        if hi == lo:
            return [0.0] * n
        span = hi - lo
        return [(v - lo) / span * maxdistance for v in vals]

    # ------------------------------------------------------------------ #
    # oeffentliche Strategien (garantiert duplikatfrei)                   #
    # ------------------------------------------------------------------ #

    # Uniform Linear Spacing - gleichmaessig nach Rang, ignoriert Abstaende.
    def uniformlinearspacing(self, maxdistance: float,
                             anchor_ends: bool = True) -> list[float]:
        n = len(self)
        if n == 0:
            return []
        if n == 1:
            return [0.0]
        order = self._order()
        out = [i * maxdistance / (n - 1) for i in range(n)]
        out = self._anchor(out, maxdistance, anchor_ends)
        return self._scatter(out, order)

    # Min-Gap Spacing - minimale Verschiebung unter Mindestabstand (PAVA).
    # Erzwingt Abstand minspace > 0 zwischen ALLEN Punkten -> duplikatfrei,
    # auch bei doppelten/identischen Eingabewerten. Cluster werden symmetrisch
    # um ihren Schwerpunkt aufgespreizt; passende Punkte bleiben liegen.
    def mingapspacing(self, maxdistance: float, minspace: float = None,
                      anchor_ends: bool = True) -> list[float]:
        n = len(self)
        if n == 0:
            return []
        if n == 1:
            return [0.0]
        D = float(maxdistance)
        g = minspace
        if g is None or g <= 0:            # ohne positiven Abstand keine Garantie
            g = 0.5 * D / (n - 1)
        # Machbarkeit: passen n Punkte mit Abstand g in [0, D]?
        if (n - 1) * g > D:
            # nicht erfuellbar -> maximal moeglicher (gleichmaessiger) Abstand
            return self.uniformlinearspacing(D, anchor_ends)

        order = self._order()
        vals = [self[i] for i in order]           # aufsteigend sortiert
        t = self._rescale(vals, D)                # proportionale Ziellage
        tp = [t[i] - i * g for i in range(n)]     # Substitution -> Isotonie

        # PAVA: monotone L2-Anpassung; benachbarte Verletzer poolen.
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

        # Box-Clamp: h in [0, M] haelt Ergebnis in [0, D]. M = D - (n-1)*g.
        M = D - (n - 1) * g
        h = [0.0 if x < 0.0 else (M if x > M else x) for x in h]

        out = [h[i] + i * g for i in range(n)]    # Ruecksubstitution
        out = self._anchor(out, D, anchor_ends)
        return self._scatter(out, order)          # zurueck in Originalreihenfolge
