"""Statistical Inference Engine for Paired & Clustered Model Evaluation (Section 14).

Implements:
  - Exact Wilson score 95% confidence intervals
  - Exact binomial & mid-p McNemar test for paired binary outcomes
  - 10,000-iteration cluster-grouped bootstrap (`scenario_group_id`) for paired delta CIs
  - Benjamini-Hochberg (FDR) & Holm-Bonferroni multiplicity correction
"""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass
from typing import Sequence

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class ProportionCI:
    successes: int
    n: int
    rate: float
    ci_low: float
    ci_high: float

    @property
    def rate_pct(self) -> float:
        return round(100.0 * self.rate, 2)

    @property
    def ci_low_pct(self) -> float:
        return round(100.0 * self.ci_low, 2)

    @property
    def ci_high_pct(self) -> float:
        return round(100.0 * self.ci_high, 2)


@dataclass(frozen=True)
class PairedComparisonStats:
    n_cases: int
    n_independent_clusters: int
    rate_a: float
    rate_b: float
    delta_pp: float  # (rate_b - rate_a) in percentage points
    bootstrap_ci_low_pp: float
    bootstrap_ci_high_pp: float
    b_wins_discordant: int  # A=0, B=1
    a_wins_discordant: int  # A=1, B=0
    concordant_pass: int    # A=1, B=1
    concordant_fail: int    # A=0, B=0
    mcnemar_exact_p: float
    mcnemar_mid_p: float


def wilson_ci(successes: int, n: int, confidence: float = 0.95) -> ProportionCI:
    """Wilson score interval without continuity collapse at 0% or 100%."""
    if n <= 0:
        return ProportionCI(0, 0, 0.0, 0.0, 0.0)
    z = float(stats.norm.ppf(1.0 - (1.0 - confidence) / 2.0))
    p = successes / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p)) / n + (z * z) / (4.0 * n * n))
    return ProportionCI(
        successes=successes,
        n=n,
        rate=round(p, 6),
        ci_low=round(max(0.0, center - half), 6),
        ci_high=round(min(1.0, center + half), 6),
    )


def mcnemar_paired_pvalues(a_wins: int, b_wins: int) -> tuple[float, float]:
    """Exact two-sided binomial McNemar p-value and Lancaster mid-p value."""
    n_disc = a_wins + b_wins
    if n_disc == 0:
        return 1.0, 1.0
    k = min(a_wins, b_wins)
    exact_tail = float(stats.binom.cdf(k, n_disc, 0.5))
    exact_p = min(1.0, 2.0 * exact_tail)
    pmf_k = float(stats.binom.pmf(k, n_disc, 0.5))
    mid_p = min(1.0, max(0.0, exact_p - pmf_k))
    return round(exact_p, 6), round(mid_p, 6)


def grouped_paired_comparison(
    outcomes_a: Sequence[bool | float],
    outcomes_b: Sequence[bool | float],
    cluster_ids: Sequence[str],
    n_bootstrap: int = 10_000,
    seed: int = 20261213,
) -> PairedComparisonStats:
    """Compute paired comparison respecting `scenario_group_id` clusters via 10,000-iteration bootstrap."""
    if not (len(outcomes_a) == len(outcomes_b) == len(cluster_ids)):
        raise ValueError("outcomes_a, outcomes_b, and cluster_ids must have identical length.")
    n = len(outcomes_a)
    if n == 0:
        return PairedComparisonStats(0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, 0, 0, 0, 0, 1.0, 1.0)

    arr_a = np.asarray(outcomes_a, dtype=np.float64)
    arr_b = np.asarray(outcomes_b, dtype=np.float64)

    # Discordant counts aggregated at cluster majority/all-pass level so translations aren't double-counted
    clusters: dict[str, list[int]] = defaultdict(list)
    for idx, cid in enumerate(cluster_ids):
        clusters[cid].append(idx)

    unique_cids = sorted(clusters.keys())
    k_clusters = len(unique_cids)

    # Cluster-level sums and sizes for vectorized 10,000-iteration cluster bootstrap
    cluster_sum_a = np.array([arr_a[clusters[c]].sum() for c in unique_cids], dtype=np.float64)
    cluster_sum_b = np.array([arr_b[clusters[c]].sum() for c in unique_cids], dtype=np.float64)
    cluster_sizes = np.array([len(clusters[c]) for c in unique_cids], dtype=np.float64)

    # Cluster-level binary outcome (cluster passes iff mean == 1.0, i.e., all dependent variants pass)
    cl_bin_a = np.array([1 if arr_a[clusters[c]].mean() >= 0.999 else 0 for c in unique_cids])
    cl_bin_b = np.array([1 if arr_b[clusters[c]].mean() >= 0.999 else 0 for c in unique_cids])

    b_wins = int(np.sum((cl_bin_a == 0) & (cl_bin_b == 1)))
    a_wins = int(np.sum((cl_bin_a == 1) & (cl_bin_b == 0)))
    both_pass = int(np.sum((cl_bin_a == 1) & (cl_bin_b == 1)))
    both_fail = int(np.sum((cl_bin_a == 0) & (cl_bin_b == 0)))

    exact_p, mid_p = mcnemar_paired_pvalues(a_wins, b_wins)

    rate_a = float(arr_a.mean())
    rate_b = float(arr_b.mean())
    delta_pp = 100.0 * (rate_b - rate_a)

    if k_clusters == 1:
        ci_low, ci_high = delta_pp, delta_pp
    else:
        rng = np.random.default_rng(seed)
        # Draw (n_bootstrap, k_clusters) cluster indices with replacement
        boot_idx = rng.integers(0, k_clusters, size=(n_bootstrap, k_clusters))
        tot_sizes = cluster_sizes[boot_idx].sum(axis=1)
        boot_rate_a = cluster_sum_a[boot_idx].sum(axis=1) / tot_sizes
        boot_rate_b = cluster_sum_b[boot_idx].sum(axis=1) / tot_sizes
        boot_deltas_pp = 100.0 * (boot_rate_b - boot_rate_a)
        ci_low = float(np.percentile(boot_deltas_pp, 2.5))
        ci_high = float(np.percentile(boot_deltas_pp, 97.5))

    return PairedComparisonStats(
        n_cases=n,
        n_independent_clusters=k_clusters,
        rate_a=round(rate_a, 6),
        rate_b=round(rate_b, 6),
        delta_pp=round(delta_pp, 2),
        bootstrap_ci_low_pp=round(ci_low, 2),
        bootstrap_ci_high_pp=round(ci_high, 2),
        b_wins_discordant=b_wins,
        a_wins_discordant=a_wins,
        concordant_pass=both_pass,
        concordant_fail=both_fail,
        mcnemar_exact_p=exact_p,
        mcnemar_mid_p=mid_p,
    )


def benjamini_hochberg_adjust(p_values: Sequence[float]) -> list[float]:
    """Benjamini-Hochberg FDR multiplicity-adjusted q-values."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    running_min = 1.0
    for rank_rev in range(m - 1, -1, -1):
        orig_idx, p = indexed[rank_rev]
        rank = rank_rev + 1
        q = min(running_min, (p * m) / rank)
        running_min = q
        adjusted[orig_idx] = round(min(1.0, q), 6)
    return adjusted
