"""Figure: post-hoc re-labeled effects against the estimate from the real assignment."""

from pathlib import Path

import matplotlib.style
from matplotlib.figure import Figure

from doe_policy.analysis import EffectEstimate, RelabelSummary

STYLE_PATH = Path(__file__).with_name("article.mplstyle")
HISTOGRAM_BINS = 30
HISTOGRAM_GRAY = "0.75"
REFERENCE_GRAY = "0.45"


def plot_relabel_vs_assignment(
    relabels: RelabelSummary,
    estimate: EffectEstimate,
    true_effect_points: float,
    path: Path,
) -> Path:
    """Histogram of re-labeled effects, the real-assignment ATE with its CI, and the truth.

    Args:
        relabels: Effects from post-hoc random labels.
        estimate: ATE from the treatment column assigned before the post-test.
        true_effect_points: Effect built into the simulation, in points.
        path: Output image path; parent folders are created.

    Returns:
        The path written.
    """
    # Figure without pyplot: no GUI backend is needed to write the file.
    matplotlib.style.use(STYLE_PATH)
    fig = Figure()
    ax = fig.subplots()
    counts, _, _ = ax.hist(
        relabels.effects_points,
        bins=HISTOGRAM_BINS,
        color=HISTOGRAM_GRAY,
        label=f"{relabels.effects_points.size:,} post-hoc re-labelings",
    )
    height = counts.max() / 2
    ax.errorbar(
        estimate.ate_points,
        height,
        xerr=[
            [estimate.ate_points - estimate.ci_low_points],
            [estimate.ci_high_points - estimate.ate_points],
        ],
        fmt="o",
        color="black",
        capsize=4,
        label=f"real assignment: {estimate.ate_points:+.1f}",
    )
    ax.axvline(
        true_effect_points,
        color=REFERENCE_GRAY,
        linestyle="--",
        label=f"true effect {true_effect_points:+.1f}",
    )
    ax.set_xlabel("estimated effect on post-test score (points)")
    ax.set_ylabel("re-labelings")
    ax.legend(loc="upper center")
    fig.tight_layout()

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    return path
