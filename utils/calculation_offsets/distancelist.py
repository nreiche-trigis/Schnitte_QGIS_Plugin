"""
DistanceList: Strategien, um Werte in den Bereich [0, maxdistance] umzuordnen.

Aufruf mit Parametern (keine Instanz-Attribute noetig):

    list_offsets = list_distances.mingapspacing(maxdistance, minspace, anchor_ends=True)
    list_offsets = list_distances.uniformlinearspacing(maxdistance, anchor_ends=True)

Parameter:
    maxdistance   oberer Rand des Zielbereichs (unterer Rand ist 0).
    minspace      Mindestabstand zwischen den Punkten (nur mingapspacing, erforderlich > 0).
    anchor_ends   True:  Anfang und Ende werden HART auf ihre Zielpositionen gezwungen.
                         mingapspacing:        die realen Originalwerte (kleinster/groesster
                                               Wert der Gruppe) - Start/Ende bleiben exakt.
                         uniformlinearspacing: 0 bzw. maxdistance.
                  False: Endpunkte bleiben, wo die Strategie sie berechnet; bei mingapspacing
                         koennen sie durch den erzwungenen Mindestabstand leicht wandern.
                  Hinweis: Ist die reale Ausdehnung der Gruppe kleiner als (n-1)*minspace,
                  kollidiert das harte Festnageln mit dem Mindestabstand - dann gewinnt das
                  Anchoring (die Randabstaende koennen minspace unterschreiten).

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

    # Verankerung wirkt auf die SORTIERTE Ausgabe: Rang 0 wird hart auf lo gezwungen,
    # Rang n-1 hart auf hi. Welche Endwerte das sind, entscheidet der Aufrufer
    # (mingapspacing: die realen Originalwerte; uniformlinearspacing: 0 / maxdistance).
    def _anchor(self, sorted_out: list, lo: float, hi: float, anchor_ends: bool) -> list:
        if anchor_ends and len(sorted_out) >= 2:
            sorted_out[0] = float(lo)
            sorted_out[-1] = float(hi)
        return sorted_out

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
            return [float(self[0])]   # ein einzelner Punkt bleibt an seiner realen Position
        order = self._order()
        out = [i * maxdistance / (n - 1) for i in range(n)]
        out = self._anchor(out, 0.0, maxdistance, anchor_ends)
        return self._scatter(out, order)

    # Min-Gap Spacing - minimale Verschiebung unter Mindestabstand (PAVA).
    # Erzwingt Abstand minspace > 0 zwischen ALLEN Punkten -> duplikatfrei,
    # auch bei doppelten/identischen Eingabewerten. Cluster werden symmetrisch
    # um ihren Schwerpunkt aufgespreizt; passende Punkte bleiben liegen.
    def mingapspacing(self, maxdistance: float, minspace: float,
                      anchor_ends: bool = True) -> list[float]:
        n = len(self)
        if n == 0:
            return []
        if n == 1:
            return [float(self[0])]   # ein einzelner Punkt bleibt an seiner realen Position
        D = float(maxdistance)
        g = float(minspace)

        # Machbarkeit: passen n Punkte mit Abstand g in [0, D]?
        if (n - 1) * g > D:
            # nicht erfuellbar -> Mindestabstand stauchen (gleichmaessig ueber [0, D])
            return self.uniformlinearspacing(D, anchor_ends)

        order = self._order()
        vals = [self[i] for i in order]           # aufsteigend sortiert
        # Ziellage = die realen Werte selbst (nicht auf [0, D] gestreckt). Die Substitution
        # tp[i] = vals[i] - i*g wandelt die Mindestabstands- in eine Monotoniebedingung.
        tp = [vals[i] - i * g for i in range(n)]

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
        # anchor_ends: Anfang/Ende hart auf ihre REALEN Originalwerte (vals[0]/vals[-1]).
        out = self._anchor(out, vals[0], vals[-1], anchor_ends)
        return self._scatter(out, order)          # zurueck in Originalreihenfolge
