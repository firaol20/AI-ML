"""Unit tests for the rule-based chatbot engine."""

import unittest

from chatbot.engine import ChatbotEngine


class TestChatbotEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.bot = ChatbotEngine(bot_name="PyBot")

    def test_empty_input(self) -> None:
        reply = self.bot.get_response("   ")
        self.assertIn("Please type a message", reply)

    def test_greeting_and_identity(self) -> None:
        self.assertIn("Hello!", self.bot.get_response("hello"))
        self.assertIn("PyBot", self.bot.get_response("who are you?"))

    def test_user_name_memory(self) -> None:
        self.assertIn("haven't told me", self.bot.get_response("what is my name?"))
        reply = self.bot.get_response("My name is alice")
        self.assertIn("Alice", reply)
        self.assertIn("Alice", self.bot.get_response("what is my name?"))
        self.assertIn("Alice", self.bot.get_response("hello"))

    def test_help_and_small_talk(self) -> None:
        self.assertIn("Here's what I can do", self.bot.get_response("help"))
        self.assertIn("running smoothly", self.bot.get_response("how are you?"))
        self.assertIn("welcome", self.bot.get_response("thank you").lower())

    def test_time_and_date(self) -> None:
        self.assertIn("current time", self.bot.get_response("what time is it?"))
        self.assertIn("Today is", self.bot.get_response("what date is it?"))

    def test_joke(self) -> None:
        reply = self.bot.get_response("tell me a joke")
        self.assertIn(reply, self.bot.JOKES)

    def test_safe_math(self) -> None:
        self.assertEqual(self.bot.get_response("2 + 3 * 4"), "The result of 2 + 3 * 4 is 14.")
        self.assertEqual(self.bot.get_response("calculate (10 - 2) / 4"), "The result of (10 - 2) / 4 is 2.")
        self.assertIn("divide by zero", self.bot.get_response("5 / 0").lower())

    def test_farewell_and_reset(self) -> None:
        self.bot.get_response("My name is Bob")
        self.assertIn("Goodbye, Bob!", self.bot.get_response("bye"))
        self.bot.reset()
        self.assertIsNone(self.bot.user_name)
        self.assertEqual(len(self.bot.history), 0)

    def test_clear_history_rule(self) -> None:
        self.bot.get_response("hello")
        self.bot.get_response("2 + 2")
        self.assertEqual(len(self.bot.history), 2)

        reply = self.bot.get_response("clear conversation history")
        self.assertEqual(reply, "Conversation history cleared.")
        self.assertEqual(self.bot.history, [])

    def test_custom_rule_priority(self) -> None:
        self.bot.add_rule("custom_ping", r"\bping\b", lambda _m: "pong!", priority=200)
        self.assertEqual(self.bot.get_response("ping"), "pong!")

    def test_fallback(self) -> None:
        reply = self.bot.get_response("xyzzy unknown phrase")
        self.assertIn(reply, self.bot.FALLBACKS)


if __name__ == "__main__":
    unittest.main()
