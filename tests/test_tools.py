import database
from tools import SpokewellTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SpokewellTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_made_up_ticket_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_repair", {"ticket_id": "R201"}, customer("Where is R200?")
    )
    assert "has not given that repair ticket ID" in reply


def test_known_repair_is_found(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_repair",
        {"ticket_id": "R200"},
        customer("What is the status of R200?"),
    )
    assert "in repair" in reply.lower()


def test_waiting_request_does_not_change_pickup_date(tmp_path):
    tools = make_tools(tmp_path)
    original = database.find_repair(tools.db_file, "R200")["pickup_date"]

    database.add_change_request(tools.db_file, "R200", "2026-12-20")

    assert database.find_repair(tools.db_file, "R200")["pickup_date"] == original


def test_unknown_request_cannot_be_approved(tmp_path):
    tools = make_tools(tmp_path)
    assert database.approve_request(tools.db_file, 999) is False


def test_unknown_request_cannot_be_rejected(tmp_path):
    tools = make_tools(tmp_path)
    assert database.reject_request(tools.db_file, 999) is False


def test_new_database_has_no_waiting_requests(tmp_path):
    tools = make_tools(tmp_path)
    assert database.waiting_requests(tools.db_file) == []


def test_unknown_repair_does_not_exist(tmp_path):
    tools = make_tools(tmp_path)
    assert database.find_repair(tools.db_file, "R999") is None
