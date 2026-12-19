import tkinter as tk
from tkinter import messagebox

from application.game_service import GameService

class MemoryGameApp:

    BACKGROUND = "#eef2f7"
    CARD_COLOR = "#345995"
    OPEN_COLOR = "#ffffff"
    MATCH_COLOR = "#b7e4c7"

    def __init__(self, root: tk.Tk, service: GameService) -> None:
        self.root = root
        self.service = service
        self.buttons: list[tk.Button] = []
        self._build_window()
        self._build_menu()
        self._build_layout()
        self._render_board()

    def _build_window(self) -> None:
        self.root.title("Найди пару — Мемори")
        self.root.geometry("620x700")
        self.root.minsize(380, 460)
        self.root.configure(bg=self.BACKGROUND)
        self.root.resizable(True, True)

    def _build_menu(self) -> None:
        menu_bar = tk.Menu(self.root)

        game_menu = tk.Menu(menu_bar, tearoff=0)
        game_menu.add_command(label="Новая игра", command=self.new_game)
        game_menu.add_separator()
        game_menu.add_command(label="Лёгкая (2×2)", command=lambda: self.new_game("Лёгкая (2×2)"))
        game_menu.add_command(label="Средняя (4×4)", command=lambda: self.new_game("Средняя (4×4)"))
        game_menu.add_command(label="Сложная (6×6)", command=lambda: self.new_game("Сложная (6×6)"))
        game_menu.add_separator()
        game_menu.add_command(label="Выход", command=self.root.destroy)
        menu_bar.add_cascade(label="Игра", menu=game_menu)

        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="Правила", command=self.show_rules)
        help_menu.add_command(label="О программе", command=self.show_about)
        menu_bar.add_cascade(label="Справка", menu=help_menu)

        self.root.config(menu=menu_bar)

    def _build_layout(self) -> None:
        header = tk.Frame(self.root, bg=self.BACKGROUND, padx=16, pady=14)
        header.pack(fill="x")

        tk.Label(
            header, text="НАЙДИ ПАРУ", font=("Arial", 22, "bold"),
            bg=self.BACKGROUND, fg="#1d3557"
        ).pack()

        self.info_label = tk.Label(
            header, text="", font=("Arial", 11),
            bg=self.BACKGROUND, fg="#34495e"
        )
        self.info_label.pack(pady=(8, 0))

        controls = tk.Frame(self.root, bg=self.BACKGROUND)
        controls.pack(fill="x", padx=16, pady=6)

        tk.Button(
            controls, text="Новая игра", command=self.new_game,
            font=("Arial", 10, "bold"), bg="#457b9d", fg="white",
            activebackground="#1d3557", relief="flat", padx=12, pady=7
        ).pack(side="left")

        self.difficulty_var = tk.StringVar(value=self.service.difficulty)
        difficulty_menu = tk.OptionMenu(
            controls, self.difficulty_var, *self.service.DIFFICULTIES.keys(),
            command=self._difficulty_changed
        )
        difficulty_menu.config(font=("Arial", 9), bg="white", relief="flat")
        difficulty_menu.pack(side="right")

        self.board = tk.Frame(self.root, bg=self.BACKGROUND, padx=12, pady=12)
        self.board.pack(expand=True, fill="both")

        self.status_label = tk.Label(
            self.root, text="", font=("Arial", 10),
            bg=self.BACKGROUND, fg="#34495e", pady=10
        )
        self.status_label.pack(fill="x")

    def _difficulty_changed(self, selected: str) -> None:
        self.new_game(selected)

    def new_game(self, difficulty: str | None = None) -> None:
        try:
            selected = difficulty or self.difficulty_var.get()
            self.service.new_game(selected)
            self.difficulty_var.set(self.service.difficulty)
            self._render_board()
        except (ValueError, OSError) as error:
            messagebox.showerror("Ошибка", str(error), parent=self.root)

    def _render_board(self) -> None:
        for widget in self.board.winfo_children():
            widget.destroy()
        self.buttons.clear()

        game = self.service.game
        for row in range(game.rows):
            self.board.grid_rowconfigure(row, weight=1, uniform="row")
        for column in range(game.columns):
            self.board.grid_columnconfigure(column, weight=1, uniform="column")

        for index, card in enumerate(game.cards):
            button = tk.Button(
                self.board,
                text="?",
                font=("Arial", 22, "bold"),
                bg=self.CARD_COLOR,
                fg="white",
                activebackground="#1d3557",
                relief="raised",
                bd=2,
                command=lambda card_index=index: self._on_card_click(card_index),
            )
            button.grid(
                row=index // game.columns,
                column=index % game.columns,
                sticky="nsew",
                padx=5,
                pady=5,
            )
            self.buttons.append(button)

        self._update_labels()
        self._update_cards()

    def _on_card_click(self, index: int) -> None:
        try:
            result = self.service.open_card(index)
            self._update_cards()
            self._update_labels()

            if result == "mismatch":
                self.root.after(850, self._hide_mismatched_cards)
            elif result == "match" and self.service.game.is_finished:
                self._finish_game()
        except (IndexError, ValueError, OSError) as error:
            messagebox.showerror("Ошибка", str(error), parent=self.root)
        except Exception as error:
            messagebox.showerror(
                "Непредвиденная ошибка",
                f"Не удалось выполнить действие:\n{error}",
                parent=self.root,
            )

    def _hide_mismatched_cards(self) -> None:
        try:
            self.service.close_pending_pair()
            self._update_cards()
            self._update_labels()
        except Exception as error:
            messagebox.showerror("Ошибка", str(error), parent=self.root)

    def _update_cards(self) -> None:
        for index, card in enumerate(self.service.game.cards):
            button = self.buttons[index]
            if card.is_matched:
                button.config(
                    text=card.symbol, state="disabled",
                    bg=self.MATCH_COLOR, fg="#1b4332",
                    disabledforeground="#1b4332",
                )
            elif card.is_open:
                button.config(
                    text=card.symbol, state="disabled",
                    bg=self.OPEN_COLOR, fg="#1d3557",
                    disabledforeground="#1d3557",
                )
            else:
                button.config(
                    text="?", state="normal",
                    bg=self.CARD_COLOR, fg="white",
                )

    def _update_labels(self) -> None:
        game = self.service.game
        best = self.service.get_best_score()
        best_text = str(best) if best is not None else "—"
        self.info_label.config(
            text=f"Ходы: {game.moves}    Найдено пар: "
                 f"{game.matched_pairs}/{game.total_pairs}"
        )
        self.status_label.config(
            text=f"Сложность: {self.service.difficulty}    "
                 f"Лучший результат: {best_text} ходов"
        )

    def _finish_game(self) -> None:
        is_record = self.service.save_result_if_best()
        self._update_labels()
        message = (
            f"Поздравляем! Вы нашли все пары за {self.service.game.moves} ходов."
        )
        if is_record:
            message += "\nЭто новый лучший результат!"
        messagebox.showinfo("Игра завершена", message, parent=self.root)

    def show_rules(self) -> None:
        messagebox.showinfo(
            "Правила игры",
            "На поле расположены закрытые карточки.\n"
            "Открывайте по две карточки за ход.\n"
            "Если символы совпали, пара остаётся открытой.\n"
            "Если не совпали, карточки закроются через мгновение.\n"
            "Нужно найти все пары за минимальное количество ходов.",
            parent=self.root,
        )

    def show_about(self) -> None:
        messagebox.showinfo(
            "О программе",
            "Игра «Найди пару» (Мемори).\n"
            "Лабораторная работа №3 «Приложения с графическим интерфейсом».\n"
            "Python, Tkinter.",
            parent=self.root,
        )
