"""Write the data file the article's code reads: ``educational_intervention.csv``.

The post calls ``pd.read_csv("educational_intervention.csv")`` from the working directory.
The dataset is bundled at ``data/educational_intervention.csv``; this copies it under the
article's name so the post's code runs from the repo root:

    uv run python -m doe_policy.article_data
"""

import argparse
import logging
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

from doe_policy.config import DATA_PATH, REPO_ROOT

ARTICLE_FILE_NAME = "educational_intervention.csv"  # the name the post's read_csv call uses
LOG_FORMAT = "%(message)s"

logger = logging.getLogger(__name__)


def write_article_data(dest_dir: Path, source: Path = DATA_PATH) -> Path:
    """Copy the bundled dataset into ``dest_dir`` under the article's file name.

    Args:
        dest_dir: Directory the article's code runs from (the repo root).
        source: Bundled CSV to copy.

    Returns:
        Path of the written CSV.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    path = dest_dir / ARTICLE_FILE_NAME
    partial = path.with_suffix(".csv.partial")
    shutil.copyfile(source, partial)
    partial.replace(path)
    return path


def main(argv: Sequence[str] | None = None) -> None:
    """Write ``educational_intervention.csv`` into ``--dest-dir`` (default: current directory).

    Args:
        argv: Command line arguments (defaults to ``sys.argv[1:]``).
    """
    parser = argparse.ArgumentParser(
        prog="python -m doe_policy.article_data",
        description=f"Write {ARTICLE_FILE_NAME}, the file the article's code reads.",
    )
    parser.add_argument(
        "--dest-dir",
        type=Path,
        default=Path("."),
        help="directory to write into; run the article's code from here (default: .)",
    )
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT, stream=sys.stdout)
    path = write_article_data(args.dest_dir)
    logger.info("Wrote %s (copy of %s)", path, DATA_PATH.relative_to(REPO_ROOT))


if __name__ == "__main__":
    main()
