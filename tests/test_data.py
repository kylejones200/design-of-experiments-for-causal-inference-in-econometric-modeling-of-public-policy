"""Tests for the seeded generator and loader."""

from dataclasses import replace

import pandas as pd
import pytest

from doe_policy.config import COLUMNS, DATA_PATH, TREATMENT, DataConfig
from doe_policy.data import generate_student_rows, load_students, write_students_csv


def test_generator_reproduces_bundled_csv_byte_for_byte(tmp_path):
    written = write_students_csv(DataConfig(), tmp_path / "students.csv")
    assert written.read_bytes() == DATA_PATH.read_bytes()


def test_generator_respects_size_and_columns():
    rows = generate_student_rows(replace(DataConfig(), n_students=25))
    assert len(rows) == 25
    assert tuple(rows[0]) == COLUMNS
    assert {row[TREATMENT] for row in rows} <= {0, 1}


def test_load_students_rejects_missing_treatment(tmp_path):
    path = tmp_path / "no_treatment.csv"
    load_students(DATA_PATH).drop(columns=[TREATMENT]).to_csv(path, index=False)
    with pytest.raises(ValueError, match=TREATMENT):
        load_students(path)


def test_load_students_reads_bundled_dataset():
    frame = load_students(DATA_PATH)
    assert isinstance(frame, pd.DataFrame)
    assert len(frame) == DataConfig().n_students
