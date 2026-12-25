import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from analysis import (  # noqa: E402
    GROUPINGS, add_groups, compare_methods, deposit_rate, drop_columns, fill_values, load_clients, missing_values,
)


@pytest.fixture(scope="module")
def clients():
    return load_clients()


def test_unknown_is_read_as_missing(clients):
    assert missing_values(clients)["missing"].to_dict() == {"contact": 2346, "education": 497, "job": 70}


def test_fill_uses_median_and_most_common_value():
    data = pd.DataFrame({"age": [20, 30, 100, None], "job": ["a", "a", None, "b"]})
    assert fill_values(data).to_dict("list") == {"age": [20, 30, 100, 30], "job": ["a", "a", "a", "b"]}


def test_columns_over_the_limit_are_dropped():
    data = pd.DataFrame({"kept": [1, 2, None, 4], "dropped": [None, None, 3, 4]})
    assert list(drop_columns(data)) == ["kept"]


def test_dropping_rows_shifts_the_result_and_filling_does_not(clients):
    table = compare_methods(clients)
    original = table.loc["Original", "deposit_rate"]
    assert table.loc["Drop rows with missing values", "deposit_rate"] > original + 0.05
    assert table.loc["Fill with median or most common", "deposit_rate"] == original


def test_every_client_is_counted_once(clients):
    grouped = add_groups(clients)
    for column in ("age_group", "call_length", "month", "contacted_before"):
        assert deposit_rate(grouped, column)["clients"].sum() == len(clients)


def test_dashboard_shows_every_comparison():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not app.exception
    for choice in GROUPINGS:
        app.selectbox[0].set_value(choice).run()
        assert not app.exception
