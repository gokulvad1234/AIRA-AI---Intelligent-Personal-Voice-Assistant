from app.database import init_db, create_chat, save_message, get_chat_messages


def test_database_initialization():
    init_db()


def test_create_chat():
    init_db()
    chat_id = create_chat("Test Conversation")
    assert chat_id is not None


def test_save_and_retrieve_messages():
    init_db()
    chat_id = create_chat("Message Test")

    save_message(chat_id, "user", "Hello AIRA")
    save_message(chat_id, "assistant", "Hello! How can I help you?")

    messages = get_chat_messages(chat_id)

    assert len(messages) == 2
    assert messages[0]["content"] == "Hello AIRA"
    assert messages[1]["content"] == "Hello! How can I help you?"
