"""TSP / QUBO challenge solver with a dual execution backend (mirrors qcge).

Desktop ("dwave" backend): builds the TSP QUBO with pyqubo and samples it with
D-Wave's ``neal`` simulated annealer (or a real D-Wave QPU when a cloud token is
supplied) - the original game's quantum-annealing solve, unchanged.

Browser ("pysim" backend): a dependency-free, pure-Python simulated annealer
solves the same TSP QUBO. Required because dwave-system / dimod / neal / pyqubo
have no Pyodide wheels, and importing numpy inside a pygbag build breaks the SDL
display - so the web path stays pure standard library (plus pygame).

Both backends render the city graphs with pygame (see :mod:`tsp_render`); the
original matplotlib/networkx PNG step is gone (no Pyodide wheels either, and it
needed a filesystem the browser lacks).

The backend auto-selects: the D-Wave stack if it imports, else the pure-Python
sim. Override with env ``QUANTAVANIA_QUBO_BACKEND`` ("dwave" | "pysim").
"""

import math
import os
import random
import warnings

# pyqubo's own docstrings use non-raw strings with LaTeX (\sum etc), which emit
# harmless SyntaxWarnings on import. Silence them so the game console stays clean.
warnings.filterwarnings("ignore", category=SyntaxWarning, module=r"pyqubo.*")


# ---------------------------------------------------------------------------
# Backend selection
# ---------------------------------------------------------------------------
def _dwave_available():
    """True if the desktop annealing stack (pyqubo + neal) is importable."""
    try:
        import neal  # noqa: F401
        import pyqubo  # noqa: F401

        return True
    except Exception:
        return False


def get_qubo_backend():
    forced = os.environ.get("QUANTAVANIA_QUBO_BACKEND")
    if forced:
        return forced.lower()
    return "dwave" if _dwave_available() else "pysim"


QUBO_BACKEND = get_qubo_backend()


# ---------------------------------------------------------------------------
# Shared, dependency-free TSP helpers (numpy-free so the web path is clean)
# ---------------------------------------------------------------------------
def parse_tsp_file(file_name):
    """Parse a TSPLIB ``NODE_COORD_SECTION`` into ``[[id, x, y], ...]`` floats."""
    with open(file_name) as file:
        lines = file.readlines()

    in_section = False
    node_matrix = []
    for line in lines:
        if line.startswith("NODE_COORD_SECTION"):
            in_section = True
            continue
        if line.startswith("EOF"):
            break
        if in_section:
            parts = line.split()
            if len(parts) < 3:
                continue
            node_matrix.append([float(parts[0]), float(parts[1]), float(parts[2])])
    return node_matrix


def _cities_from_nodes(node_matrix, num_cities):
    """``[(label, (x, y)), ...]`` for the first ``num_cities`` nodes."""
    n = min(num_cities, len(node_matrix))
    return [(str(node_matrix[i][0]), (node_matrix[i][1], node_matrix[i][2])) for i in range(n)]


def _edge_dist(cities, i, j):
    (x1, y1), (x2, y2) = cities[i][1], cities[j][1]
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def _decode_order(x, n):
    """City index visited at each time step, from a binary assignment x[t][c]."""
    order = []
    for t in range(n):
        row = x[t]
        order.append(max(range(n), key=lambda c: row[c]))
    return order


def _broken_feasible(x, n):
    """(#broken constraints, is_feasible) for the time/city one-hot constraints."""
    broken = 0
    for t in range(n):
        if sum(x[t]) != 1:
            broken += 1
    for c in range(n):
        if sum(x[t][c] for t in range(n)) != 1:
            broken += 1
    return broken, broken == 0


# ---------------------------------------------------------------------------
# Pure-Python simulated-annealing backend (browser-safe)
# ---------------------------------------------------------------------------
# QUBO: binary x[t][c] == "visit city c at time t".
#   distance  = sum_{k,i,j} d(i,j) * x[k][i] * x[(k+1)%n][j]   (tour length)
#   time_pen  = sum_t (sum_c x[t][c] - 1)^2                    (one city / step)
#   city_pen  = sum_c (sum_t x[t][c] - 1)^2                    (each city once)
#   H = distance + A * (time_pen + city_pen)
# The annealer uses an O(n) incremental energy delta per single-bit flip.
def _full_energy(x, D, A, n):
    dist_term = 0.0
    for k in range(n):
        kn = (k + 1) % n
        for i in range(n):
            if x[k][i]:
                row_kn = x[kn]
                Di = D[i]
                for j in range(n):
                    if row_kn[j]:
                        dist_term += Di[j]
    pen = 0
    for t in range(n):
        s = sum(x[t])
        pen += (s - 1) ** 2
    for c in range(n):
        s = sum(x[t][c] for t in range(n))
        pen += (s - 1) ** 2
    return dist_term + A * pen


def _simulated_anneal(cities, A, num_reads=48, num_sweeps=150):
    """Return ``[(energy, broken, feasible, x), ...]`` over independent restarts."""
    n = len(cities)
    D = [[_edge_dist(cities, i, j) for j in range(n)] for i in range(n)]
    samples = []

    for _ in range(num_reads):
        # Start from a random permutation (feasible) to give SA a sane basin.
        perm = list(range(n))
        random.shuffle(perm)
        x = [[0] * n for _ in range(n)]
        for t in range(n):
            x[t][perm[t]] = 1
        row = [sum(x[t]) for t in range(n)]
        col = [sum(x[t][c] for t in range(n)) for c in range(n)]
        energy = _full_energy(x, D, A, n)

        T0 = max(A, 1.0) * n
        T1 = 0.01
        denom = max(1, num_sweeps - 1)
        for sweep in range(num_sweeps):
            T = T0 * (T1 / T0) ** (sweep / denom)
            for _ in range(n * n):
                t = random.randrange(n)
                c = random.randrange(n)
                old = x[t][c]
                dx = 1 - 2 * old  # +1 turning on, -1 turning off

                tp = (t + 1) % n
                tm = (t - 1) % n
                nbr = 0.0
                row_tp = x[tp]
                row_tm = x[tm]
                Dc = D[c]
                for j in range(n):
                    if row_tp[j]:
                        nbr += Dc[j]
                    if row_tm[j]:
                        nbr += D[j][c]
                d_dist = dx * nbr
                d_time = A * (((row[t] + dx) - 1) ** 2 - (row[t] - 1) ** 2)
                d_city = A * (((col[c] + dx) - 1) ** 2 - (col[c] - 1) ** 2)
                de = d_dist + d_time + d_city

                if de <= 0 or random.random() < math.exp(-de / max(T, 1e-9)):
                    x[t][c] = old ^ 1
                    row[t] += dx
                    col[c] += dx
                    energy += de

        broken, feasible = _broken_feasible(x, n)
        samples.append((energy, broken, feasible, x))
    return samples


def _solve_pysim(node_matrix, relaxation_parameter, num_cities=10):
    cities = _cities_from_nodes(node_matrix, num_cities)
    n = len(cities)
    samples = _simulated_anneal(cities, relaxation_parameter)
    samples.sort(key=lambda s: s[0])
    best_e, best_broken, _best_feasible, best_x = samples[0]

    total = len(samples)
    feasible_ct = sum(1 for s in samples if s[2])
    P_f = feasible_ct / total
    energies = [s[0] for s in samples]
    E_avg = sum(energies) / total
    E_std = math.sqrt(sum((E_avg - e) ** 2 for e in energies) / total)
    order = _decode_order(best_x, n)
    return cities, order, best_broken, P_f, E_avg, E_std, best_e


# ---------------------------------------------------------------------------
# D-Wave / pyqubo backend (desktop; behaviour preserved from the original)
# ---------------------------------------------------------------------------
def _solve_dwave(node_matrix, relaxation_parameter, num_cities=10, token=None, token_given=False):
    import neal
    from pyqubo import Array, Constraint, Placeholder

    cities = _cities_from_nodes(node_matrix, num_cities)
    n = len(cities)
    x = Array.create('c', (n, n), 'BINARY')

    # Visit exactly one city at each time step.
    time_const = 0.0
    for i in range(n):
        time_const += Constraint((sum(x[i, j] for j in range(n)) - 1) ** 2, label=f"time{i}")

    # Visit each city exactly once.
    city_const = 0.0
    for j in range(n):
        city_const += Constraint((sum(x[i, j] for i in range(n)) - 1) ** 2, label=f"city{j}")

    distance = 0.0
    for i in range(n):
        for j in range(n):
            d_ij = _edge_dist(cities, i, j)
            for k in range(n):
                distance += d_ij * x[k, i] * x[(k + 1) % n, j]

    A = Placeholder("A")
    H = distance + A * (time_const + city_const)
    model = H.compile()
    feed_dict = {'A': relaxation_parameter}
    bqm = model.to_bqm(feed_dict=feed_dict)

    if token_given:
        from dwave.system import DWaveCliqueSampler

        sampler = DWaveCliqueSampler()
    else:
        sampler = neal.SimulatedAnnealingSampler()

    sampleset = sampler.sample(bqm, num_reads=128, num_sweeps=128)
    decoded_samples = model.decode_sampleset(sampleset, feed_dict=feed_dict)
    best_sample = min(decoded_samples, key=lambda s: s.energy)

    num_broken = len(best_sample.constraints(only_broken=True))
    infeasible = sum(1 for s in decoded_samples if len(s.constraints(only_broken=True)) > 0)
    P_f = (len(decoded_samples) - infeasible) / len(decoded_samples)
    energies = [s.energy for s in decoded_samples]
    E_avg = sum(energies) / len(energies)
    E_std = math.sqrt(sum((E_avg - e) ** 2 for e in energies) / len(energies))

    order = []
    for i in range(n):
        chosen = 0
        for j in range(n):
            if best_sample.array('c', (i, j)) == 1:
                chosen = j
                break
        order.append(chosen)
    return cities, order, num_broken, P_f, E_avg, E_std, best_sample.energy


# ---------------------------------------------------------------------------
# Public solver
# ---------------------------------------------------------------------------
class SolveQubo:
    """Solve a TSP instance as a QUBO. ``run`` returns ``(P_f, E_avg)``.

    After ``run``, ``last_cities`` holds ``[(label, (x, y)), ...]`` and
    ``last_order`` the visiting order (``None`` if the best sample was
    infeasible). Both the desktop and web minigame draw these with
    :mod:`tsp_render` (pygame), so no matplotlib/PNG step is needed.
    """

    def __init__(self, file_name, token_given=False, Token=None, backend=None):
        self.file_name = file_name
        self.Token = Token
        self.token_given = token_given
        self.backend = (backend or QUBO_BACKEND).lower()
        self.last_cities = None
        self.last_order = None

    def run(self, relaxation_parameter, num_cities=10):
        node_matrix = parse_tsp_file(self.file_name)

        if self.backend == "dwave":
            cities, order, num_broken, P_f, E_avg, E_std, E_min = _solve_dwave(
                node_matrix, relaxation_parameter, num_cities, self.Token, self.token_given
            )
        else:
            cities, order, num_broken, P_f, E_avg, E_std, E_min = _solve_pysim(
                node_matrix, relaxation_parameter, num_cities
            )

        self.last_cities = cities
        self.last_order = order if num_broken == 0 else None
        return P_f, E_avg
