import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import SpokewellTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Sunny", "Be friendly.", SpokewellTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_repair", {"ticket_id": "R200"}),
            {"text": "Your bike R200 is in repair."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("What is the repair status of R200?")
    assert "in repair" in bot.history[1]["content"].lower()


def test_made_up_pickup_date_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "file_change",
                {"ticket_id": "R200", "new_pickup_date": "2026-12-15"},
            ),
            {"text": "What is the new pickup date?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the pickup date for R200")
    assert database.waiting_requests(bot.tools.db_file) == []
