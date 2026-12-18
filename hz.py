import tkinter as tk
import random

# ─────────────────────────────────────────────
#  КАЗИНО «ТЁМНЫЙ ЗАМОК» — tkinter
#  Запуск: python dark_castle_casino.py
# ─────────────────────────────────────────────

BG_STONE    = "#1a1512"   # тёмный камень стен
BG_STONE_2  = "#241c17"   # камень чуть светлее (панели)
BG_PANEL    = "#2b211b"   # дубовые панели
GOLD        = "#d4a017"   # тусклое золото
GOLD_LIGHT  = "#f0c419"   # золото при выигрыше
BLOOD       = "#8b0000"   # кроваво-красный
BLOOD_LIGHT = "#c03030"   # красный при выигрыше
CANDLE      = "#e8c170"   # свет свечи (текст)
CANDLE_DIM  = "#8f7d5f"   # приглушённый текст
GHOST       = "#6b7a6b"   # призрачный зелёно-серый

SYMBOLS = ["🦇", "🕯️", "🗡️", "👑", "💀", "🧛"]

FONT_TITLE = ("Georgia", 26, "bold")
FONT_HEAD  = ("Georgia", 14, "bold")
FONT_BODY  = ("Georgia", 12)
FONT_SLOTS = ("Segoe UI Emoji", 28)


class DarkCastleCasino(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("☠ Казино «Тёмный Замок» ☠")
        self.geometry("720x560")
        self.resizable(False, False)
        self.configure(bg=BG_STONE)

        self.balance = 1000
        self.bet = tk.IntVar(value=50)
        self.spinning = False

        self.build_ui()
        self.update_balance_display()

    # ── Построение интерфейса ──────────────────────
    def build_ui(self):
        # Зубчатая стена сверху (кремель)
        crenel = tk.Canvas(self, height=26, bg=BG_STONE_2, highlightthickness=0)
        crenel.pack(fill="x")
        x = 0
        while x < 740:
            crenel.create_rectangle(x, 0, x + 22, 14, fill=BG_STONE_2, outline="")
            x += 44

        # Заголовок — герб замка
        header = tk.Frame(self, bg=BG_STONE)
        header.pack(fill="x", pady=(6, 0))
        tk.Label(header, text="⚔ ⸸ ТЁМНЫЙ ЗАМОК ⸸ ⚔",
                 font=FONT_TITLE, fg=GOLD, bg=BG_STONE).pack()
        tk.Label(header, text="— казино графа Носферату —",
                 font=("Georgia", 11, "italic"), fg=CANDLE_DIM, bg=BG_STONE).pack()

        # Разделительная «цепь»
        tk.Label(self, text="⛓" * 30, font=("Segoe UI Emoji", 8),
                 fg="#4a3f35", bg=BG_STONE).pack(pady=4)

        # Счётчик монет
        self.balance_label = tk.Label(self, text="", font=FONT_HEAD,
                                      fg=GOLD, bg=BG_STONE)
        self.balance_label.pack(pady=2)

        # Ставка
        bet_frame = tk.Frame(self, bg=BG_STONE)
        bet_frame.pack(pady=4)
        tk.Label(bet_frame, text="Ставка:", font=FONT_BODY,
                 fg=CANDLE, bg=BG_STONE).pack(side="left", padx=4)
        for amount in (10, 50, 100, 500):
            rb = tk.Radiobutton(bet_frame, text=str(amount), variable=self.bet,
                                value=amount, font=FONT_BODY,
                                fg=CANDLE, bg=BG_STONE_2, selectcolor=BG_STONE,
                                activebackground=BG_STONE_2,
                                activeforeground=GOLD,
                                indicatoron=False, width=5, padx=4,
                                relief="raised", bd=2)
            rb.pack(side="left", padx=3)

        # Слот-машина в «каменной раме»
        machine = tk.Frame(self, bg=BG_PANEL, bd=6, relief="groove")
        machine.pack(pady=14, padx=40)

        tk.Label(machine, text="🕯️ ГРОБОВЫЕ БАРАБАНЫ 🕯️",
                 font=FONT_HEAD, fg=BLOOD_LIGHT, bg=BG_PANEL).pack(pady=(4, 8))

        reels_frame = tk.Frame(machine, bg=BG_PANEL)
        reels_frame.pack(padx=12, pady=4)
        self.reels = []
        for i in range(3):
            lbl = tk.Label(reels_frame, text="🦇", font=FONT_SLOTS,
                           bg="#120d0a", fg=CANDLE, width=4, height=2,
                           relief="sunken", bd=4)
            lbl.grid(row=0, column=i, padx=8, pady=6)
            self.reels.append(lbl)

        # Кнопка «Крутить» — бордовый замковый камень
        self.spin_btn = tk.Button(self, text="☠  КРУТИТЬ  ☠",
                                  font=FONT_HEAD, fg=GOLD,
                                  bg=BLOOD, activebackground="#a01010",
                                  activeforeground=GOLD_LIGHT,
                                  relief="raised", bd=4, cursor="hand2",
                                  command=self.spin)
        self.spin_btn.pack(pady=10, ipadx=30, ipady=4)

        # Поле сообщений — «пергамент»
        self.message = tk.Label(self, text="Добро пожаловать, смертный...",
                                font=("Georgia", 12, "italic"),
                                fg=CANDLE, bg=BG_STONE_2,
                                wraplength=600, pady=8, padx=10)
        self.message.pack(fill="x", padx=30, pady=6)

        # Подвал-информация
        footer = tk.Label(self, text="🦇 3 совпадения — джекпот замка  •  2 совпадения — утешительная кровь",
                          font=("Georgia", 10), fg=CANDLE_DIM, bg=BG_STONE)
        footer.pack(side="bottom", pady=8)

    # ── Логика ─────────────────────────────────────
    def update_balance_display(self):
        self.balance_label.config(text=f"🩸 Ваша казна: {self.balance} кровавых монет")

    def say(self, text, color=CANDLE):
        self.message.config(text=text, fg=color)

    def spin(self):
        if self.spinning:
            return
        if self.balance < self.bet.get():
            self.say("В казне пусто, господин... банк не принимает ваших монет.", BLOOD_LIGHT)
            return

        self.balance -= self.bet.get()
        self.update_balance_display()
        self.spinning = True
        self.spin_btn.config(state="disabled")
        self._spin_tick(0)

    def _spin_tick(self, tick):
        # Эффект вращения барабанов
        for lbl in self.reels:
            lbl.config(text=random.choice(SYMBOLS))
        if tick < 15:
            self.after(80, self._spin_tick, tick + 1)
        else:
            self.finish_spin()

    def finish_spin(self):
        result = [random.choice(SYMBOLS) for _ in range(3)]
        for lbl, sym in zip(self.reels, result):
            lbl.config(text=sym)

        bet = self.bet.get()
        if result[0] == result[1] == result[2]:
            if result[0] == "👑":
                win = bet * 20   # королевский джекпот
                self.say(f"👑 ТРИ КОРОНЫ! Джекпот замка: +{win} монет! Граф в ярости!", GOLD_LIGHT)
            else:
                win = bet * 5
                self.say(f"Три совпадения! Мрак благоволит вам: +{win} монет.", GOLD_LIGHT)
        elif result[0] == result[1] or result[1] == result[2] or result[0] == result[2]:
            win = bet * 2
            self.say(f"Пара! Утешительная кровь: +{win} монет.", GHOST)
        else:
            win = 0
            self.say("Тени замка забрали вашу ставку... Попробуйте ещё, если решитесь.", CANDLE_DIM)

        self.balance += win
        self.update_balance_display()

        if self.balance <= 0:
            self.say("Казна опустела. Замок забрал всё... Возьмите 100 монет милосердия графа.", BLOOD_LIGHT)
            self.balance = 100
            self.update_balance_display()

        self.spinning = False
        self.spin_btn.config(state="normal")


if __name__ == "__main__":
    app = DarkCastleCasino()
    app.mainloop()
