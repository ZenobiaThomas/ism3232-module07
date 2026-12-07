import database


def make_db(tmp_path):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    before = database.all_repairs(db_file)

    database.create_tables(db_file)
    after = database.all_repairs(db_file)

    assert len(before) > 0
    assert before == after


def test_find_repair_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    assert database.find_repair(db_file, "R200") is not None
    assert database.find_repair(db_file, "R20") is None


def test_sql_in_a_ticket_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)

    assert database.find_repair(db_file, "R200' OR '1'='1") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)

    first = database.add_change_request(db_file, "R200", "2026-12-05")
    second = database.add_change_request(db_file, "R200", "2026-12-06")

    assert first == 1
    assert second == 2
    assert database.find_request(db_file, first)["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 2


def test_approve_changes_the_pickup_date_once(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "R200", "2026-12-05")

    assert database.approve_request(db_file, 1) is True
    assert database.find_repair(db_file, "R200")["pickup_date"] == "2026-12-05"
    assert database.approve_request(db_file, 1) is False
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)

    original = database.find_repair(db_file, "R200")["pickup_date"]

    database.add_change_request(db_file, "R200", "2026-12-05")

    assert database.reject_request(db_file, 1) is True
    assert database.find_repair(db_file, "R200")["pickup_date"] == original
    assert database.approve_request(db_file, 1) is False
    assert database.find_request(db_file, 1)["status"] == "rejected"


def test_repairs_by_status_counts_correctly(tmp_path):
    db_file = make_db(tmp_path)
    report = database.repairs_by_status(db_file)
    repairs = database.all_repairs(db_file)

    expected = {}
    for repair in repairs:
        status = repair["status"]
        expected[status] = expected.get(status, 0) + 1

    assert report == [
        {"status": status, "repairs": count}
        for status, count in sorted(expected.items())
    ]


def test_set_part_stock(tmp_path):
    db_file = make_db(tmp_path)
    name = database.part_names(db_file)[0]

    database.set_part_stock(db_file, name, 15)

    assert database.find_part(db_file, name)["stock"] == 15


def test_set_part_stock_leaves_other_parts_alone(tmp_path):
    db_file = make_db(tmp_path)
    names = database.part_names(db_file)
    original = database.find_part(db_file, names[1])["stock"]

    database.set_part_stock(db_file, names[0], 15)

    assert database.find_part(db_file, names[1])["stock"] == original
