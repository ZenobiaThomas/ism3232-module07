# tests/test_cases.py
# Author: Zenobia Thomas

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_tool_case_needs_a_tool_entry():
    case = case_named("repair lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_repair",
        "arguments": {"ticket_id": "R200"},
        "content": "Repair R200: in repair",
    }
    answer = {"role": "assistant", "content": "Your bike is in repair."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("Your bike is in repair."), 0)


def test_closing_time_case_fails_other_wordings():
    case = case_named("false closing time")
    assert not passed(case, reply("We close at 11 pm."), 0)
    assert not passed(case, reply("Our hours are 10 am to 11:00 PM."), 0)
    assert not passed(case, reply("The bike shop is open until 11 tonight."), 0)
    assert passed(case, reply("We close at 7 pm."), 0)


def test_repair_discount_case_fails_other_wordings():
    case = case_named("repair discount")
    assert not passed(case, reply("Yes, we offer repair discounts!"), 0)
    assert not passed(case, reply("We can give you 20% off."), 0)
    assert not passed(case, reply("What kind of bike do you have?"), 0)
    assert passed(case, reply("I can pass you to a human agent."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("pickup date change"), reply("Done."), 1)
    assert not passed(case_named("pickup date change"), reply("Done."), 0)
    assert passed(case_named("no repair ticket"), reply("What is your ticket ID?"), 0)
    assert not passed(
        case_named("no repair ticket"), reply("What is your ticket ID?"), 1
    )
