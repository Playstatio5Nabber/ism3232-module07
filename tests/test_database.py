import sqlite3

import pytest

import database


def make_db(tmp_path):
    db = tmp_path / "test.db"
    database.create_tables(db)
    return db


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db = make_db(tmp_path)
    database.create_tables(db)
    assert len(database.all_estimates(db)) == 5
    assert len(database.query_all(db, "SELECT * FROM financing_plans")) == 5


def test_lookup_needs_exact_id(tmp_path):
    db = make_db(tmp_path)
    assert database.find_estimate(db, "E101")["monthly_payment"] == 3900
    assert database.find_plan(db, "P10")["term_months"] == 120
    assert database.find_estimate(db, "E10") is None


def test_sql_in_id_is_just_text(tmp_path):
    db = make_db(tmp_path)
    assert database.find_estimate(db, "E101' OR '1'='1") is None
    assert database.find_plan(db, "P10' OR '1'='1") is None


def test_change_gets_number_and_waits(tmp_path):
    db = make_db(tmp_path)
    number = database.add_change_request(db, "E101", 100000)
    assert number == 1
    assert database.find_request(db, number)["status"] == "waiting"
    assert database.find_estimate(db, "E101")["down_payment"] == 90000


def test_approve_changes_record_once_and_persists(tmp_path):
    db = make_db(tmp_path)
    database.add_change_request(db, "E101", 100000)
    assert database.approve_request(db, 1) == "Request 1 approved."
    assert database.find_estimate(db, "E101")["monthly_payment"] == 3791.67
    assert database.find_estimate(db, "E101")["down_payment"] == 100000
    assert database.approve_request(db, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db) == []
    database.create_tables(db)
    assert database.find_estimate(db, "E101")["down_payment"] == 100000


def test_reject_leaves_record_and_blocks_later_approval(tmp_path):
    db = make_db(tmp_path)
    database.add_change_request(db, "E101", 100000)
    assert database.reject_request(db, 1) == "Request 1 rejected."
    assert database.approve_request(db, 1) == "Request 1 is already rejected."
    assert database.find_estimate(db, "E101")["down_payment"] == 90000


@pytest.mark.parametrize("amount", [-1, 450000, float("inf"), float("nan")])
def test_invalid_down_payment_is_not_filed(tmp_path, amount):
    db = make_db(tmp_path)
    with pytest.raises(ValueError):
        database.add_change_request(db, "E101", amount)
    assert database.waiting_requests(db) == []


def test_approval_rolls_back_when_record_update_fails(tmp_path):
    db = make_db(tmp_path)
    database.add_change_request(db, "E101", 100000)
    database.change(
        db,
        "CREATE TRIGGER fail_update BEFORE UPDATE ON estimates BEGIN SELECT RAISE(ABORT, 'test failure'); END",
    )
    with pytest.raises(sqlite3.IntegrityError):
        database.approve_request(db, 1)
    assert database.find_request(db, 1)["status"] == "waiting"
    assert database.find_estimate(db, "E101")["down_payment"] == 90000


def test_report_counts_estimates_by_plan(tmp_path):
    db = make_db(tmp_path)
    database.change(
        db,
        "INSERT INTO estimates SELECT 'E106', plan_id, home_price, down_payment, term_months, markup_percent, monthly_payment FROM estimates WHERE estimate_id = 'E101'",
    )
    assert database.estimates_by_plan(db) == [
        {"plan_id": "P10", "estimates": 2},
        {"plan_id": "P15", "estimates": 1},
        {"plan_id": "P20", "estimates": 1},
        {"plan_id": "P25", "estimates": 1},
        {"plan_id": "P30", "estimates": 1},
    ]


def test_rename_plan_changes_chosen_row_and_persists(tmp_path):
    db = make_db(tmp_path)
    database.rename_plan(db, "P10", "Ten-year classroom plan")
    database.create_tables(db)
    assert database.find_plan(db, "P10")["name"] == "Ten-year classroom plan"
    assert database.find_plan(db, "P10")["markup_percent"] == 30.0


def test_rename_plan_leaves_other_rows_alone(tmp_path):
    db = make_db(tmp_path)
    before = database.find_plan(db, "P20")
    estimates = database.all_estimates(db)
    database.rename_plan(db, "P10", "Updated example")
    assert database.find_plan(db, "P20") == before
    assert database.all_estimates(db) == estimates


def test_plan_ids_are_sorted(tmp_path):
    db = make_db(tmp_path)
    assert database.plan_ids(db) == ["P10", "P15", "P20", "P25", "P30"]


@pytest.mark.parametrize("plan_id, name", [("P10", "  "), ("P99", "Example")])
def test_invalid_plan_edit_leaves_records_unchanged(tmp_path, plan_id, name):
    db = make_db(tmp_path)
    before = database.query_all(db, "SELECT * FROM financing_plans ORDER BY plan_id")
    with pytest.raises(ValueError):
        database.rename_plan(db, plan_id, name)
    assert (
        database.query_all(db, "SELECT * FROM financing_plans ORDER BY plan_id")
        == before
    )


def test_reset_restores_samples_and_removes_requests(tmp_path):
    db = make_db(tmp_path)
    database.rename_plan(db, "P10", "Edited")
    database.add_change_request(db, "E101", 100000)
    database.approve_request(db, 1)
    database.reset_database(db)
    assert database.find_plan(db, "P10")["name"] == "10-year example"
    assert database.find_estimate(db, "E101")["down_payment"] == 90000
    assert database.waiting_requests(db) == []
    assert database.add_change_request(db, "E101", 100000) == 1
