"""Tkinter chat window for interacting with the rule-based chatbot."""

from __future__ import annotations

import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox
from typing import Optional

from chatbot.engine import ChatbotEngine


class ChatWindow:
    """Modern dark-themed Tkinter chat interface."""

    BG_DARK = "#181825"
    BG_PANEL = "#1E1E2E"
    BG_BOT_BUBBLE = "#2A2A3C"
    BG_USER_BUBBLE = "#2B3A4A"
    BG_INPUT = "#313244"
    BG_HOVER = "#45475A"
    FG_TEXT = "#CDD6F4"
    FG_MUTED = "#A6ADC8"
    ACCENT = "#89B4FA"
    ACCENT_HOVER = "#74C7EC"
    USER_COLOR = "#A6E3A1"
    BOT_COLOR = "#89B4FA"
    ONLINE_COLOR = "#A6E3A1"
    BTN_TEXT = "#11111B"

    PLACEHOLDER = "Type a message... (Enter to send, ↑/↓ for history)"
    QUICK_PROMPTS: tuple[str, ...] = (
        "Help",
        "Time",
        "Date",
        "Joke",
        "25 * 4 + 10",
        "Clear history",
    )

    def __init__(self, engine: Optional[ChatbotEngine] = None) -> None:
        self.engine = engine or ChatbotEngine()
        self._input_history: list[str] = []
        self._history_index: int = -1
        self._has_placeholder: bool = False
        self._bubble_labels: list[tk.Label] = []

        self.root = tk.Tk()
        self.root.title(f"{self.engine.bot_name} - Rule-Based Chatbot")
        self.root.geometry("700x760")
        self.root.minsize(480, 540)
        self.root.configure(bg=self.BG_DARK)

        self._build_ui()
        self.root.bind("<Control-l>", lambda _e: self._clear_chat())

        self._append_bot_message(
            f"Hi! I'm {self.engine.bot_name}. Type a message below or click 'Help' to get started."
        )
        self._update_status()

    def _build_ui(self) -> None:
        # Header
        header = tk.Frame(self.root, bg=self.BG_PANEL, pady=12, padx=16)
        header.pack(fill=tk.X)

        title_col = tk.Frame(header, bg=self.BG_PANEL)
        title_col.pack(side=tk.LEFT)

        title_row = tk.Frame(title_col, bg=self.BG_PANEL)
        title_row.pack(anchor="w")

        tk.Label(
            title_row,
            text=self.engine.bot_name,
            font=("Segoe UI", 14, "bold"),
            bg=self.BG_PANEL,
            fg=self.FG_TEXT,
        ).pack(side=tk.LEFT)

        tk.Label(
            title_row,
            text="  ● Online",
            font=("Segoe UI", 9, "bold"),
            bg=self.BG_PANEL,
            fg=self.ONLINE_COLOR,
        ).pack(side=tk.LEFT, pady=(2, 0))

        tk.Label(
            title_col,
            text="Rule-Based Assistant",
            font=("Segoe UI", 9),
            bg=self.BG_PANEL,
            fg=self.FG_MUTED,
        ).pack(anchor="w")

        btn_group = tk.Frame(header, bg=self.BG_PANEL)
        btn_group.pack(side=tk.RIGHT)

        export_btn = self._make_button(btn_group, "Export", self._export_chat)
        export_btn.pack(side=tk.LEFT, padx=(0, 8))

        clear_btn = self._make_button(btn_group, "Clear", self._clear_chat)
        clear_btn.pack(side=tk.LEFT)

        # Scrollable chat area
        chat_container = tk.Frame(self.root, bg=self.BG_DARK, padx=12, pady=10)
        chat_container.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(
            chat_container,
            bg=self.BG_PANEL,
            highlightthickness=0,
            bd=0,
        )
        self.scrollbar = tk.Scrollbar(
            chat_container, orient=tk.VERTICAL, command=self.canvas.yview
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.messages_frame = tk.Frame(self.canvas, bg=self.BG_PANEL, padx=12, pady=12)
        self._canvas_window = self.canvas.create_window(
            (0, 0), window=self.messages_frame, anchor="nw"
        )

        self.messages_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Quick prompt chips
        quick_frame = tk.Frame(self.root, bg=self.BG_DARK, padx=12)
        quick_frame.pack(fill=tk.X, pady=(0, 6))

        for prompt in self.QUICK_PROMPTS:
            chip = self._make_button(
                quick_frame,
                prompt,
                lambda p=prompt: self._send_text(p),
                font=("Segoe UI", 9),
                padx=10,
                pady=3,
            )
            chip.pack(side=tk.LEFT, padx=(0, 6))

        # Input bar
        input_frame = tk.Frame(self.root, bg=self.BG_DARK, padx=12)
        input_frame.pack(fill=tk.X, pady=(2, 8))

        self.entry = tk.Entry(
            input_frame,
            font=("Segoe UI", 11),
            bg=self.BG_INPUT,
            fg=self.FG_TEXT,
            insertbackground=self.FG_TEXT,
            relief=tk.FLAT,
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=9, padx=(0, 8))
        self.entry.bind("<Return>", self._on_enter)
        self.entry.bind("<Up>", self._on_history_up)
        self.entry.bind("<Down>", self._on_history_down)
        self.entry.bind("<FocusIn>", self._clear_placeholder)
        self.entry.bind("<FocusOut>", self._restore_placeholder)
        self._set_placeholder()

        send_btn = tk.Button(
            input_frame,
            text="Send",
            command=self._on_send_click,
            font=("Segoe UI", 10, "bold"),
            bg=self.ACCENT,
            fg=self.BTN_TEXT,
            activebackground=self.ACCENT_HOVER,
            activeforeground=self.BTN_TEXT,
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2",
        )
        send_btn.pack(side=tk.RIGHT)
        send_btn.bind("<Enter>", lambda _e: send_btn.configure(bg=self.ACCENT_HOVER))
        send_btn.bind("<Leave>", lambda _e: send_btn.configure(bg=self.ACCENT))

        # Status bar
        status_bar = tk.Frame(self.root, bg=self.BG_PANEL, padx=14, pady=5)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)

        self.status_label = tk.Label(
            status_bar,
            text="",
            font=("Segoe UI", 8),
            bg=self.BG_PANEL,
            fg=self.FG_MUTED,
            anchor="w",
        )
        self.status_label.pack(side=tk.LEFT)

        tk.Label(
            status_bar,
            text="Ctrl+L: Clear",
            font=("Segoe UI", 8),
            bg=self.BG_PANEL,
            fg=self.FG_MUTED,
            anchor="e",
        ).pack(side=tk.RIGHT)

    def _make_button(
        self,
        parent: tk.Widget,
        text: str,
        command: object,
        *,
        font: tuple[str, ...] = ("Segoe UI", 9, "bold"),
        padx: int = 12,
        pady: int = 4,
    ) -> tk.Button:
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=font,
            bg=self.BG_INPUT,
            fg=self.FG_TEXT,
            activebackground=self.ACCENT,
            activeforeground=self.BTN_TEXT,
            relief=tk.FLAT,
            padx=padx,
            pady=pady,
            cursor="hand2",
        )
        btn.bind("<Enter>", lambda _e: btn.configure(bg=self.BG_HOVER))
        btn.bind("<Leave>", lambda _e: btn.configure(bg=self.BG_INPUT))
        return btn

    def _set_placeholder(self) -> None:
        self.entry.delete(0, tk.END)
        self.entry.insert(0, self.PLACEHOLDER)
        self.entry.configure(fg=self.FG_MUTED)
        self._has_placeholder = True

    def _clear_placeholder(self, _event: tk.Event) -> None:
        if self._has_placeholder:
            self.entry.delete(0, tk.END)
            self.entry.configure(fg=self.FG_TEXT)
            self._has_placeholder = False

    def _restore_placeholder(self, _event: tk.Event) -> None:
        if not self.entry.get().strip():
            self._set_placeholder()

    def _on_frame_configure(self, _event: tk.Event) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self.canvas.itemconfigure(self._canvas_window, width=event.width)
        max_wrap = max(220, int(event.width * 0.72))
        for lbl in self._bubble_labels:
            lbl.configure(wraplength=max_wrap)

    def _on_mousewheel(self, event: tk.Event) -> None:
        if event.delta:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_enter(self, _event: tk.Event) -> str:
        self._on_send_click()
        return "break"

    def _on_history_up(self, _event: tk.Event) -> str:
        if not self._input_history:
            return "break"
        if self._history_index == -1:
            self._history_index = len(self._input_history) - 1
        elif self._history_index > 0:
            self._history_index -= 1
        self._replace_entry(self._input_history[self._history_index])
        return "break"

    def _on_history_down(self, _event: tk.Event) -> str:
        if not self._input_history or self._history_index == -1:
            return "break"
        if self._history_index < len(self._input_history) - 1:
            self._history_index += 1
            self._replace_entry(self._input_history[self._history_index])
        else:
            self._history_index = -1
            self._replace_entry("")
        return "break"

    def _replace_entry(self, text: str) -> None:
        self._has_placeholder = False
        self.entry.configure(fg=self.FG_TEXT)
        self.entry.delete(0, tk.END)
        self.entry.insert(0, text)

    def _on_send_click(self) -> None:
        if self._has_placeholder:
            return
        text = self.entry.get().strip()
        if not text:
            return
        self._input_history.append(text)
        self._history_index = -1
        self.entry.delete(0, tk.END)
        self._send_text(text)

    def _send_text(self, text: str) -> None:
        had_history = len(self.engine.history) > 0
        self._append_message("You", text, is_user=True)
        reply = self.engine.get_response(text)

        if had_history and len(self.engine.history) == 0:
            self._clear_messages_ui()
        self._append_bot_message(reply)
        self._update_status()

    def _append_bot_message(self, text: str) -> None:
        self._append_message(self.engine.bot_name, text, is_user=False)

    def _append_message(self, sender: str, text: str, *, is_user: bool) -> None:
        timestamp = datetime.now().strftime("%H:%M")
        row = tk.Frame(self.messages_frame, bg=self.BG_PANEL)
        row.pack(fill=tk.X, pady=4)

        bubble_bg = self.BG_USER_BUBBLE if is_user else self.BG_BOT_BUBBLE
        sender_fg = self.USER_COLOR if is_user else self.BOT_COLOR
        side = tk.RIGHT if is_user else tk.LEFT

        bubble = tk.Frame(row, bg=bubble_bg, padx=12, pady=8)
        bubble.pack(side=side, anchor="e" if is_user else "w")

        meta_row = tk.Frame(bubble, bg=bubble_bg)
        meta_row.pack(fill=tk.X, pady=(0, 3))

        tk.Label(
            meta_row,
            text=sender,
            font=("Segoe UI", 9, "bold"),
            bg=bubble_bg,
            fg=sender_fg,
        ).pack(side=tk.LEFT)

        tk.Label(
            meta_row,
            text=f"  {timestamp}",
            font=("Segoe UI", 8),
            bg=bubble_bg,
            fg=self.FG_MUTED,
        ).pack(side=tk.LEFT)

        canvas_width = self.canvas.winfo_width()
        wrap = max(220, int((canvas_width if canvas_width > 100 else 660) * 0.72))
        msg_label = tk.Label(
            bubble,
            text=text,
            font=("Segoe UI", 10),
            bg=bubble_bg,
            fg=self.FG_TEXT,
            justify=tk.LEFT,
            wraplength=wrap,
        )
        msg_label.pack(anchor="w")
        self._bubble_labels.append(msg_label)

        self.root.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def _clear_messages_ui(self) -> None:
        for child in self.messages_frame.winfo_children():
            child.destroy()
        self._bubble_labels.clear()

    def _clear_chat(self) -> None:
        self.engine.reset()
        self._clear_messages_ui()
        self._append_bot_message("Chat cleared. How can I help you?")
        self._update_status()

    def _export_chat(self) -> None:
        if not self.engine.history:
            messagebox.showinfo("Export Chat", "No conversation history to export yet.")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            title="Export Conversation",
        )
        if not file_path:
            return
        lines: list[str] = []
        for user_msg, bot_reply in self.engine.history:
            lines.append(f"You: {user_msg}")
            lines.append(f"{self.engine.bot_name}: {bot_reply}\n")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        messagebox.showinfo("Export Chat", "Conversation exported successfully.")

    def _update_status(self) -> None:
        user = self.engine.user_name or "Guest"
        turns = len(self.engine.history)
        self.status_label.configure(text=f"User: {user}  |  Messages: {turns}")

    def run(self) -> None:
        """Start the Tkinter main event loop."""
        self.root.mainloop()
