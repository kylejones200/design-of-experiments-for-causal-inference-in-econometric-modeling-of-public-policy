"""Command line entry point: reproduce the article's balance checks, ATE, and re-labeling."""

import argparse
import logging
import sys
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

from doe_policy.analysis import (
    check_balance,
    estimate_ate,
    simulate_post_hoc_relabels,
    split_by_treatment,
)
from doe_policy.config import (
    DATA_PATH,
    FIGURE_PATH,
    OUTPUT_LOG,
    REPO_ROOT,
    AnalysisConfig,
    DataConfig,
    RunConfig,
)
from doe_policy.data import load_students, write_students_csv
from doe_policy.plotting import plot_relabel_vs_assignment

LOG_FORMAT = "%(message)s"  # bare report lines, no timestamps, so output.log is reproducible
PERCENT = 100

logger = logging.getLogger(__name__)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command line options; every default is the article's value.

    Args:
        argv: Arguments to parse; ``sys.argv[1:]`` when None.

    Returns:
        Parsed options.
    """
    data_defaults, analysis_defaults = DataConfig(), AnalysisConfig()
    parser = argparse.ArgumentParser(prog="doe_policy", description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_PATH, help="dataset CSV to analyze")
    parser.add_argument(
        "--regenerate",
        action="store_true",
        help="write the dataset from the seeded generator to --data before analyzing",
    )
    parser.add_argument("--seed", type=int, default=data_defaults.seed)
    parser.add_argument("--n-students", type=int, default=data_defaults.n_students)
    parser.add_argument(
        "--true-effect",
        type=float,
        default=data_defaults.true_effect_points,
        help="effect built into the simulation, in post-test points",
    )
    parser.add_argument("--n-relabels", type=int, default=analysis_defaults.n_relabels)
    parser.add_argument("--relabel-seed", type=int, default=analysis_defaults.relabel_seed)
    parser.add_argument("--figure", type=Path, default=FIGURE_PATH, help="figure path")
    parser.add_argument("--no-figure", action="store_true", help="skip writing the figure")
    parser.add_argument(
        "--output-log",
        type=Path,
        default=OUTPUT_LOG,
        help=f"file that receives a copy of every reported line (default: {OUTPUT_LOG.name})",
    )
    return parser.parse_args(argv)


def build_config(args: argparse.Namespace) -> RunConfig:
    """Turn parsed options into a ``RunConfig``.

    Args:
        args: Output of ``parse_args``.

    Returns:
        Configuration with command line overrides applied.
    """
    defaults = RunConfig()
    return RunConfig(
        data=replace(
            defaults.data,
            seed=args.seed,
            n_students=args.n_students,
            true_effect_points=args.true_effect,
        ),
        analysis=replace(
            defaults.analysis, n_relabels=args.n_relabels, relabel_seed=args.relabel_seed
        ),
    )


def display_path(path: Path) -> Path:
    """Show a path relative to the repository root when it lies inside it.

    Args:
        path: Any path.

    Returns:
        ``path`` relative to ``REPO_ROOT``, or unchanged when outside it.
    """
    resolved = path.resolve()
    return resolved.relative_to(REPO_ROOT) if resolved.is_relative_to(REPO_ROOT) else path


def run_analysis(
    data_path: Path, config: RunConfig, figure_path: Path | None = None
) -> dict[str, float]:
    """Run every step of the article's case study and log the headline numbers.

    Args:
        data_path: Dataset CSV.
        config: Run settings.
        figure_path: Where to write the figure; skipped when None.

    Returns:
        Key numbers keyed by name.
    """
    data = load_students(data_path)
    treated, control = split_by_treatment(data)
    logger.info("Data: %s", display_path(data_path))
    logger.info("  n=%d treated=%d control=%d", len(data), len(treated), len(control))

    logger.info("Balance checks")
    for row in check_balance(data):
        logger.info(
            "  %-16s SMD = %+.3f  %s p = %.3f", row.covariate, row.smd, row.test, row.p_value
        )

    estimate = estimate_ate(data, config.analysis)
    level = config.analysis.confidence_level * PERCENT
    logger.info("Treatment effect (real assignment)")
    logger.info("  Estimated ATE: %+.3f", estimate.ate_points)
    logger.info(
        "  %.0f%% CI: %+.3f to %+.3f", level, estimate.ci_low_points, estimate.ci_high_points
    )
    logger.info("  Welch t = %.3f, p = %.3g", estimate.t_stat, estimate.p_value)

    relabels = simulate_post_hoc_relabels(data, config.analysis)
    logger.info("Post-hoc random re-labeling (%d draws)", config.analysis.n_relabels)
    logger.info("  Mean effect: %+.3f", relabels.mean_effect_points)
    logger.info(
        "  Significant at %.0f%%: %.1f%% of draws",
        config.analysis.significance_level * PERCENT,
        relabels.share_significant * PERCENT,
    )

    if figure_path is not None:
        written = plot_relabel_vs_assignment(
            relabels, estimate, config.data.true_effect_points, figure_path
        )
        logger.info("Figure: %s", display_path(written))

    return {
        "ate": estimate.ate_points,
        "ci_low": estimate.ci_low_points,
        "ci_high": estimate.ci_high_points,
        "t_stat": estimate.t_stat,
        "p_value": estimate.p_value,
        "relabel_mean": relabels.mean_effect_points,
        "relabel_share_significant": relabels.share_significant,
    }


def configure_logging(output_log: Path) -> logging.FileHandler:
    """Send report lines to stdout and to ``output_log`` (rewritten each run).

    Library warnings use the ``warnings`` module and go to stderr, so they stay
    out of the file.

    Args:
        output_log: File that receives a copy of every reported line.

    Returns:
        The file handler, for the caller to remove and close when the run ends.
    """
    output_log.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(output_log, mode="w", encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    logging.basicConfig(
        level=logging.INFO,
        format=LOG_FORMAT,
        handlers=[logging.StreamHandler(sys.stdout), file_handler],
    )
    root = logging.getLogger()
    if file_handler not in root.handlers:  # basicConfig is a no-op once root has handlers
        root.addHandler(file_handler)
    return file_handler


def main(argv: Sequence[str] | None = None) -> None:
    """Run the article's case study from the command line.

    Args:
        argv: Arguments to parse; ``sys.argv[1:]`` when None.
    """
    args = parse_args(argv)
    config = build_config(args)
    file_handler = configure_logging(args.output_log)
    try:
        if args.regenerate:
            written = write_students_csv(config.data, args.data)
            logger.info("Wrote %s (%d rows)", display_path(written), config.data.n_students)
        run_analysis(args.data, config, None if args.no_figure else args.figure)
    finally:
        logging.getLogger().removeHandler(file_handler)
        file_handler.close()


if __name__ == "__main__":
    main()
