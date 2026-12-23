# Rule-Based Chatbot (Python + Tkinter)

A clean, extensible rule-based chatbot built with Python's standard library and Tkinter.

## Features

- **Pattern-Matched Rules**: Prioritized regex rules for greetings, farewells, thanks, help, identity, time, date, and programming jokes.
- **User Name Memory**: Remembers your name when you say `"My name is <name>"` or `"Call me <name>"`.
- **Safe Math Evaluator**: Evaluates arithmetic expressions (e.g., `25 * 4 + 10`, `(10 - 2) / 4`) using Python's `ast` module without `eval()`.
- **Tkinter GUI**: Dark-themed chat window with timestamps, quick-prompt buttons, Enter-to-send, and a Clear button.
- **Optional CLI Mode**: Run in the terminal with `python main.py --cli`.

## Project Structure

```text
rule-based-chatbot/
├── main.py
├── requirements.txt
├── README.md
├── chatbot/
│   ├── __init__.py
│   └── engine.py
├── gui/
│   ├── __init__.py
│   └── chat_window.py
└── test/
    └── test_chatbot.py
```

## Running the App

```bash
python main.py
```

For CLI mode:

```bash
python main.py --cli
```

## Running Tests

```bash
python -m unittest discover -s test -v
```
