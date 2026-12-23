"""Rule-based chatbot engine using regex pattern matching and safe evaluation."""

from __future__ import annotations

import ast
import operator
import random
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Optional, Sequence


_BINARY_OPS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPS: dict[type[ast.unaryop], Callable[[float], float]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _safe_eval_expr(expr: str) -> Optional[float]:
    """Safely evaluate a basic arithmetic expression using AST."""
    try:
        node = ast.parse(expr.strip(), mode="eval")
    except SyntaxError:
        return None

    def _eval(n: ast.AST) -> float:
        if isinstance(n, ast.Expression):
            return _eval(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return float(n.value)
        if isinstance(n, ast.BinOp) and type(n.op) in _BINARY_OPS:
            left = _eval(n.left)
            right = _eval(n.right)
            if isinstance(n.op, (ast.Div, ast.FloorDiv, ast.Mod)) and right == 0:
                raise ZeroDivisionError("division by zero")
            if isinstance(n.op, ast.Pow) and abs(right) > 100:
                raise ValueError("exponent too large")
            return _BINARY_OPS[type(n.op)](left, right)
        if isinstance(n, ast.UnaryOp) and type(n.op) in _UNARY_OPS:
            return _UNARY_OPS[type(n.op)](_eval(n.operand))
        raise ValueError("unsupported expression")

    return _eval(node)


@dataclass(frozen=True)
class Rule:
    """A single pattern-matching rule for the chatbot."""

    name: str
    pattern: re.Pattern[str]
    handler: Callable[[re.Match[str]], str]
    priority: int = 0


class ChatbotEngine:
    """Extensible rule-based chatbot engine."""

    JOKES: tuple[str, ...] = (
        "Why do programmers prefer dark mode? Because light attracts bugs.",
        "There are 10 types of people in the world: those who understand binary and those who don't.",
        "Why did the Python programmer get bitten? Because they didn't use try/except!",
        "A SQL query walks into a bar, walks up to two tables and asks: 'Can I join you?'",
    )

    FALLBACKS: tuple[str, ...] = (
        "I'm not sure I understand that yet. Type 'help' to see what I can do!",
        "Interesting! Could you rephrase that, or type 'help' for supported topics?",
        "I don't have a rule for that yet. Ask me for 'help', the 'time', a 'joke', or simple math!",
    )

    def __init__(self, bot_name: str = "PyBot") -> None:
        self.bot_name = bot_name
        self.user_name: Optional[str] = None
        self.history: list[tuple[str, str]] = []
        self._rules: list[Rule] = []
        self._register_default_rules()

    def add_rule(
        self,
        name: str,
        pattern: str,
        handler: Callable[[re.Match[str]], str],
        *,
        priority: int = 0,
        flags: int = re.IGNORECASE,
    ) -> None:
        """Register a new regex rule; higher priority rules are evaluated first."""
        compiled = re.compile(pattern, flags)
        self._rules.append(Rule(name=name, pattern=compiled, handler=handler, priority=priority))
        self._rules.sort(key=lambda r: r.priority, reverse=True)

    def reset(self) -> None:
        """Clear stored user context and conversation history."""
        self.user_name = None
        self.history.clear()

    def get_response(self, user_input: str) -> str:
        """Match user input against registered rules and return a response."""
        cleaned = user_input.strip()
        if not cleaned:
            return "Please type a message so I can help you."

        response: Optional[str] = None
        matched_rule: Optional[str] = None
        for rule in self._rules:
            match = rule.pattern.search(cleaned)
            if match:
                matched_rule = rule.name
                response = rule.handler(match)
                break

        if response is None:
            response = random.choice(self.FALLBACKS)

        if matched_rule != "clear_history":
            self.history.append((cleaned, response))
        return response

    def _register_default_rules(self) -> None:
        self.add_rule(
            "empty_help",
            r"^\s*(help|\?|commands|what can you do)\b",
            self._handle_help,
            priority=100,
        )
        self.add_rule(
            "clear_history",
            r"\b(?:clear|reset|delete|erase)\s+(?:the\s+)?(?:conversation\s+history|chat\s+history|history|conversation|chat)\b",
            self._handle_clear_history,
            priority=95,
        )
        self.add_rule(
            "set_name",
            r"\b(?:my name is|i am|i'm|call me)\s+([a-zA-Z][a-zA-Z0-9_-]{0,29})\b",
            self._handle_set_name,
            priority=90,
        )
        self.add_rule(
            "get_user_name",
            r"\b(?:what is my name|what's my name|do you know my name)\b",
            self._handle_get_user_name,
            priority=85,
        )
        self.add_rule(
            "greeting",
            r"^\s*(?:hi|hello|hey|greetings|good\s+(?:morning|afternoon|evening))\b",
            self._handle_greeting,
            priority=80,
        )
        self.add_rule(
            "farewell",
            r"\b(?:bye|goodbye|see you|exit|quit)\b",
            self._handle_farewell,
            priority=80,
        )
        self.add_rule(
            "thanks",
            r"\b(?:thanks|thank you|thx|appreciate it)\b",
            self._handle_thanks,
            priority=75,
        )
        self.add_rule(
            "bot_identity",
            r"\b(?:who are you|what is your name|what's your name|your name)\b",
            self._handle_bot_identity,
            priority=70,
        )
        self.add_rule(
            "how_are_you",
            r"\b(?:how are you|how's it going|how are things)\b",
            self._handle_how_are_you,
            priority=65,
        )
        self.add_rule(
            "time",
            r"\b(?:what time is it|current time|tell me the time|time)\b",
            self._handle_time,
            priority=60,
        )
        self.add_rule(
            "date",
            r"\b(?:what date is it|today's date|what day is it|date)\b",
            self._handle_date,
            priority=60,
        )
        self.add_rule(
            "joke",
            r"\b(?:joke|make me laugh|funny)\b",
            self._handle_joke,
            priority=55,
        )
        self.add_rule(
            "math",
            r"(?:calculate|compute|what is|solve)?\s*([-+*/().\d\s]{3,})",
            self._handle_math,
            priority=50,
        )

    def _handle_help(self, _match: re.Match[str]) -> str:
        return (
            f"I'm {self.bot_name}, a rule-based chatbot. Here's what I can do:\n"
            "• Greet you and remember your name (e.g., 'My name is Alex')\n"
            "• Tell the current time or date ('time', 'date')\n"
            "• Solve basic math expressions (e.g., '2 + 3 * 4' or 'calculate (10 - 2) / 4')\n"
            "• Tell a programming joke ('tell me a joke')\n"
            "• Clear conversation history ('clear history')\n"
            "• Respond to small talk, thanks, and farewells"
        )

    def _handle_clear_history(self, _match: re.Match[str]) -> str:
        self.history.clear()
        return "Conversation history cleared."

    def _handle_set_name(self, match: re.Match[str]) -> str:
        name = match.group(1).strip().capitalize()
        self.user_name = name
        return f"Nice to meet you, {name}! I'll remember your name."

    def _handle_get_user_name(self, _match: re.Match[str]) -> str:
        if self.user_name:
            return f"Your name is {self.user_name}!"
        return "You haven't told me your name yet. Say 'My name is ...' so I can remember it."

    def _handle_greeting(self, _match: re.Match[str]) -> str:
        if self.user_name:
            return f"Hello again, {self.user_name}! How can I help you today?"
        return f"Hello! I'm {self.bot_name}. How can I help you today?"

    def _handle_farewell(self, _match: re.Match[str]) -> str:
        if self.user_name:
            return f"Goodbye, {self.user_name}! Have a great day!"
        return "Goodbye! Have a great day!"

    def _handle_thanks(self, _match: re.Match[str]) -> str:
        return "You're welcome! Let me know if there's anything else I can help with."

    def _handle_bot_identity(self, _match: re.Match[str]) -> str:
        return f"I'm {self.bot_name}, a Python rule-based chatbot."

    def _handle_how_are_you(self, _match: re.Match[str]) -> str:
        return "I'm running smoothly and ready to chat! How are you doing?"

    def _handle_time(self, _match: re.Match[str]) -> str:
        now = datetime.now().strftime("%I:%M %p").lstrip("0")
        return f"The current time is {now}."

    def _handle_date(self, _match: re.Match[str]) -> str:
        today = datetime.now().strftime("%A, %B %d, %Y")
        return f"Today is {today}."

    def _handle_joke(self, _match: re.Match[str]) -> str:
        return random.choice(self.JOKES)

    def _handle_math(self, match: re.Match[str]) -> str:
        expr = match.group(1).strip()
        if not any(op in expr for op in ("+", "-", "*", "/", "%")):
            return random.choice(self.FALLBACKS)
        try:
            result = _safe_eval_expr(expr)
        except ZeroDivisionError:
            return "I can't divide by zero!"
        except ValueError:
            return "That math expression is a bit too complex or invalid for me."

        if result is None:
            return random.choice(self.FALLBACKS)

        formatted = int(result) if result.is_integer() else round(result, 6)
        return f"The result of {expr} is {formatted}."

    @property
    def rules(self) -> Sequence[Rule]:
        """Return registered rules in evaluation order."""
        return tuple(self._rules)
