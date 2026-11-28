from pathlib import Path

from config.settings import get_settings
from database.loader import EXPECTED_FILES, check_dataset_files


def test_settings_defaults_are_bounded():
    settings = get_settings()

    assert 1 <= settings.max_rows <= 10000
    assert 1 <= settings.sql_timeout_seconds <= 60


def test_dataset_check_reports_missing_files(tmp_path: Path):
    missing = check_dataset_files(tmp_path)

    assert set(missing) == set(EXPECTED_FILES.values())


def test_dataset_check_empty_when_files_present(tmp_path: Path):
    for filename in EXPECTED_FILES.values():
        (tmp_path / filename).touch()

    assert check_dataset_files(tmp_path) == []