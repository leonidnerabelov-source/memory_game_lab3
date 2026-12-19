from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from application.game_service import GameService
from infrastructure.json_score_repository import JsonScoreRepository
from presentation.gui import MemoryGameApp


def main() -> None:
    root = tk.Tk()
    try:
        score_repository = JsonScoreRepository(
            Path(__file__).parent / "data" / "records.json"
        )
        service = GameService(score_repository)
        MemoryGameApp(root, service)
        root.mainloop()
    except Exception as error:
        messagebox.showerror("Ошибка запуска", f"Не удалось запустить игру:\n{error}")
        root.destroy()


if __name__ == "__main__":
    main()
