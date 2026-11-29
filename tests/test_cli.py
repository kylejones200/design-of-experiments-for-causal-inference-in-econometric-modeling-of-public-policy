"""Tests for the command line entry point."""

import logging

from doe_policy.cli import build_config, main, parse_args


def test_cli_logs_article_numbers(caplog, tmp_path):
    caplog.set_level(logging.INFO)
    main(["--output-log", str(tmp_path / "output.log"), "--figure", str(tmp_path / "fig.png")])
    out = caplog.text
    # Article: "recovers about +4.7 points (95% CI roughly +3.8 to +5.5)".
    assert "Estimated ATE: +4.66" in out
    assert "95% CI: +3.8" in out
    assert "to +5.5" in out
    assert (tmp_path / "fig.png").stat().st_size > 0


def test_cli_writes_reported_lines_to_output_log(caplog, tmp_path):
    caplog.set_level(logging.INFO)
    output_log = tmp_path / "logs" / "output.log"
    main(["--output-log", str(output_log), "--no-figure", "--n-relabels", "20"])
    text = output_log.read_text(encoding="utf-8")
    assert "Treatment effect (real assignment)" in text
    assert "Data: data/educational_intervention.csv" in text
    assert text == "".join(f"{record.getMessage()}\n" for record in caplog.records)


def test_cli_regenerate_writes_dataset(caplog, tmp_path):
    caplog.set_level(logging.INFO)
    data = tmp_path / "students.csv"
    main(
        [
            "--regenerate",
            "--data",
            str(data),
            "--n-students",
            "200",
            "--n-relabels",
            "10",
            "--no-figure",
            "--output-log",
            str(tmp_path / "output.log"),
        ]
    )
    assert len(data.read_text(encoding="utf-8").splitlines()) == 201
    assert "n=200" in caplog.text


def test_cli_overrides_reach_config():
    cfg = build_config(parse_args(["--seed", "7", "--true-effect", "2.5", "--n-relabels", "9"]))
    assert cfg.data.seed == 7
    assert cfg.data.true_effect_points == 2.5
    assert cfg.analysis.n_relabels == 9
