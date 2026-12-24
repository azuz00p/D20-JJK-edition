import math
import random
import tkinter as tk
from tkinter import font as tkfont


CLASSES = {
    "Защитник (как Годжо)": {
        "hp": 34, "ac": 18, "str": 1, "dex": 2, "int": 4,
        "weapon": "Бесконечность + техника", "die": 10, "stat": "int",
        "color": "#3b82f6", "desc": "Мощные барьеры и контроль поля. Высокий AC."
    },
    "Боец (как Юдзи)": {
        "hp": 38, "ac": 14, "str": 4, "dex": 3, "int": 1,
        "weapon": "Ближний бой (1d12)", "die": 12, "stat": "str",
        "color": "#f56565", "desc": "Высокая выживаемость и стремительные атаки."
    },
    "Техник (как Мегуми)": {
        "hp": 28, "ac": 15, "str": 2, "dex": 4, "int": 3,
        "weapon": "Призывные техники (1d8)", "die": 8, "stat": "dex",
        "color": "#c77dff", "desc": "Гибкость, скрытые атаки и разнообразные техники."
    },
}

MONSTERS = [
    {"name": "Слабое проклятие", "type": "weak", "hp": 14, "max_hp": 14, "ac": 12, "atk": 3, "dmg": 5, "xp": 25, "crystals": 12},
    {"name": "Костяное проклятие", "type": "bone", "hp": 19, "max_hp": 19, "ac": 13, "atk": 4, "dmg": 7, "xp": 35, "crystals": 18},
    {"name": "Берсерк-проклятие", "type": "berserk", "hp": 25, "max_hp": 25, "ac": 14, "atk": 5, "dmg": 9, "xp": 50, "crystals": 25},
    {"name": "Слуга Махито", "type": "distorted", "hp": 21, "max_hp": 21, "ac": 13, "atk": 5, "dmg": 8, "xp": 45, "crystals": 22},
]

BOSS = {"name": "РЁМЕН СУКУНА", "type": "sukuna", "hp": 45, "max_hp": 45, "ac": 17, "atk": 6, "dmg": 12, "xp": 150, "crystals": 100}


class AnimatedDungeonApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Подземелье 2d20 — Магическая битва")
        self.root.geometry("1260x720")
        self.root.configure(bg="#0f0f1a")
        self.root.resizable(False, False)

        self.bg_main = "#0f0f1a"
        self.bg_panel = "#1a1a2e"
        self.bg_card = "#252838"
        self.fg_text = "#e6e8f0"
        self.fg_muted = "#8b92a8"
        self.accent_purple = "#c77dff"
        self.accent_red = "#e53935"
        self.accent_blue = "#3b82f6"
        self.accent_pink = "#f56565"
        self.accent_neon = "#00f2ff"

        self.font_title = tkfont.Font(family="Georgia", size=17, weight="bold")
        self.font_sub = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.font_body = tkfont.Font(family="Segoe UI", size=10)
        self.font_log = tkfont.Font(family="Consolas", size=10)

        self.player = None
        self.room = 1
        self.room_type = "combat"
        self.enemy = None
        self.room_cleared = False
        self.rolling = False

        self.tick = 0
        self.hero_offset_x = 0.0
        self.enemy_offset_x = 0.0
        self.enemy_shake = 0
        self.hero_shake = 0
        self.room_transition_alpha = 0.0
        self.vfx_list = []
        self.floating_texts = []
        self.particles = []

        self.dice_angle_1 = 0.0
        self.dice_angle_2 = 0.4
        self.dice_val_1 = 10
        self.dice_val_2 = 10
        self.dice_color_1 = self.accent_purple
        self.dice_color_2 = self.accent_purple

        self.show_class_selection()
        self.animation_loop()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # ЭКРАН ВЫБОРА КЛАССА
    def show_class_selection(self):
        self.player = None  # сбрасываем героя, чтобы цикл не рисовал на уничтоженном холсте
        self.room_type = ""
        self.gaster_room_active = False
        self.clear_window()
        frame = tk.Frame(self.root, bg=self.bg_main)
        frame.pack(expand=True, fill="both", padx=40, pady=35)

        tk.Label(
            frame, text="⚔ ПОДЗЕМЕЛЬЕ 2D20 ⚔", font=self.font_title, fg=self.accent_pink, bg=self.bg_main
        ).pack(pady=(0, 8))
        tk.Label(
            frame, text="Выберите мага-экзорциста (сумма двух печатей d20):", font=self.font_body, fg=self.fg_muted, bg=self.bg_main
        ).pack(pady=(0, 25))

        cards_frame = tk.Frame(frame, bg=self.bg_main)
        cards_frame.pack(expand=True, fill="both")

        for cls_name, data in CLASSES.items():
            card = tk.Frame(
                cards_frame, bg=self.bg_panel, highlightbackground=data["color"], highlightthickness=2,
                padx=18, pady=18
            )
            card.pack(side="left", expand=True, fill="both", padx=10)

            tk.Label(card, text=cls_name, font=self.font_title, fg=data["color"], bg=self.bg_panel).pack(pady=(0, 10))
            tk.Label(
                card, text=f"HP: {data['hp']} | AC: {data['ac']} | Оружие: {data['weapon']}\nСИЛ: +{data['str']} | ЛОВ: +{data['dex']} | ИНТ: +{data['int']}",
                font=self.font_sub, fg=self.fg_text, bg=self.bg_panel, justify="center"
            ).pack(pady=8)
            tk.Label(card, text=data["desc"], font=self.font_body, fg=self.fg_muted, bg=self.bg_panel, wraplength=220, justify="center").pack(pady=10)
            tk.Button(
                card, text="Вступить в бой", font=self.font_sub, bg=data["color"], fg="#0f0f1a", relief="flat",
                padx=15, pady=8, cursor="hand2", command=lambda c=cls_name: self.start_game(c)
            ).pack(side="bottom", fill="x", pady=(10, 0))

    # ИНИЦИАЛИЗАЦИЯ
    def start_game(self, cls_name):
        base = CLASSES[cls_name]
        self.player = {
            "class": cls_name, "hp": base["hp"], "max_hp": base["hp"], "ac": base["ac"],
            "str": base["str"], "dex": base["dex"], "int": base["int"], "die": base["die"],
            "stat": base["stat"], "weapon": base["weapon"], "color": base["color"],
            "level": 1, "xp": 0, "next_xp": 60, "crystals": 15, "potions": 2, "roulettes": 0
        }
        self.room = 1
        self.rolling = False
        self.vfx_list.clear(); self.floating_texts.clear(); self.particles.clear()
        self.build_game_ui()
        self.generate_room(first=True)

    def build_game_ui(self):
        self.clear_window()

        top_bar = tk.Frame(self.root, bg=self.bg_panel, pady=8, padx=16)
        top_bar.pack(fill="x")
        self.lbl_hero = tk.Label(top_bar, font=self.font_sub, fg=self.accent_pink, bg=self.bg_panel)
        self.lbl_hero.pack(side="left")
        self.lbl_stats = tk.Label(top_bar, font=self.font_body, fg=self.fg_text, bg=self.bg_panel)
        self.lbl_stats.pack(side="right")

        body = tk.Frame(self.root, bg=self.bg_main)
        body.pack(expand=True, fill="both", padx=14, pady=10)

        left_col = tk.Frame(body, bg=self.bg_main, width=630)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.scene_canvas = tk.Canvas(left_col, width=630, height=270, bg="#121220", highlightbackground="#2c3144", highlightthickness=2)
        self.scene_canvas.pack()

        action_box = tk.Frame(left_col, bg=self.bg_panel, padx=14, pady=12)
        action_box.pack(fill="both", expand=True, pady=(10, 0))

        self.lbl_room_title = tk.Label(action_box, font=self.font_title, fg=self.accent_pink, bg=self.bg_panel, anchor="w")
        self.lbl_room_title.pack(fill="x")
        self.lbl_room_desc = tk.Label(action_box, font=self.font_body, fg=self.fg_text, bg=self.bg_panel, wraplength=590, justify="left", anchor="w")
        self.lbl_room_desc.pack(fill="x", pady=(6, 12))

        self.btn_frame = tk.Frame(action_box, bg=self.bg_panel)
        self.btn_frame.pack(fill="x", side="bottom")

        right_col = tk.Frame(body, bg=self.bg_panel, width=290, padx=12, pady=10)
        right_col.pack(side="right", fill="y")
        right_col.pack_propagate(False)

        tk.Label(right_col, text="ПЕЧАТИ 2D20 (СУММА)", font=self.font_sub, fg=self.accent_pink, bg=self.bg_panel).pack()

        self.dice_canvas = tk.Canvas(right_col, width=266, height=130, bg=self.bg_panel, highlightthickness=0)
        self.dice_canvas.pack(pady=4)

        self.lbl_dice_formula = tk.Label(right_col, text="Готово к броску 2d20", font=self.font_sub, fg=self.fg_muted, bg=self.bg_panel, wraplength=260)
        self.lbl_dice_formula.pack(pady=(0, 8))

        tk.Label(right_col, text="ЖУРНАЛ", font=self.font_sub, fg=self.fg_muted, bg=self.bg_panel, anchor="w").pack(fill="x")
        self.log_box = tk.Text(right_col, bg="#0e1017", fg=self.fg_text, font=self.font_log, relief="flat", wrap="word", state="disabled", padx=8, pady=8)
        self.log_box.pack(expand=True, fill="both", pady=(4, 0))
        for tag, col in [("crit", self.accent_pink), ("fail", self.accent_red), ("info", self.accent_blue), ("crystals", self.accent_purple)]:
            self.log_box.tag_config(tag, foreground=col)

    def log(self, text, tag=None):
        if not self.log_box.winfo_exists():
            return
        self.log_box.configure(state="normal")
        self.log_box.insert("end", text + "\n", tag)
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def update_hud(self):
        p = self.player
        self.lbl_hero.configure(text=f"{p['class']} (Ур. {p['level']}) | HP: {p['hp']}/{p['max_hp']} | AC: {p['ac']}")
        self.lbl_stats.configure(text=f"СИЛ +{p['str']} | ЛОВ +{p['dex']} | ИНТ +{p['int']} | Кристаллы: {p['crystals']} | Зелья: {p['potions']} | Рулетки: {p['roulettes']}")

    # КОМНАТЫ
    def generate_room(self, first=False):
        self.room_cleared = False
        self.enemy = None
        self.gaster_room_active = False
        self.hero_offset_x = -80.0 if not first else 0.0
        self.enemy_offset_x = 80.0
        self.room_transition_alpha = 1.0 if not first else 0.0
        self.particles.clear()

        if self.room % 5 == 0:
            self.room_type = "combat"
            self.enemy = BOSS.copy()
            self.enemy["hp"] = int(self.enemy["hp"] * 1.7)
            self.enemy["max_hp"] = self.enemy["hp"]
            self.enemy["ac"] += 8
            self.lbl_room_title.configure(text=f"Комната {self.room}: Тронный зал Сукуны")
            self.lbl_room_desc.configure(text=f"Перед вами парит {self.enemy['name']} (HP {self.enemy['hp']}, AC {self.enemy['ac']}). Проклятая энергия искажает пространство.")
            self.log(f"=== КОМНАТА {self.room}: БОСС {self.enemy['name']} ===", "fail")
        elif self.room % 4 == 3:
            self.room_type = "shop"
            self.lbl_room_title.configure(text=f"Комната {self.room}: Игровой зал «Пачинко Хакари»")
            self.lbl_room_desc.configure(text="КОГАНЕ: «Добро пожаловать в игровой зал Хакари!» Вокруг гудит неон и крутятся барабаны. На прилавке: 🧪 Зелье — 20 💎 и 🎰 Рулетка судьбы — 50 💎.")
            self.log(f"--- Комната {self.room}: Магазин Когане (стиль Хакари) ---", "crystals")
            
        elif random.random() < 0.15:
            self.room_type = "gaster"
            self.lbl_room_title.configure(text=f"Комната {self.room}: ???")
            self.lbl_room_desc.configure(text="Пространство трещит по швам. Между складками реальности парит силуэт в белой маске. Он молча смотрит на вас.")
            self.log("…фшшш… (радиопомехи)… В.Д. ГАСТЕР ЗДЕСЬ.", "fail")
            self.spawn_particles(445, 150, "#00f2ff", 10)
            self.root.after(1700, self.gaster_phase1)
            self.root.after(3400, self.gaster_nuke)
        else:
            self.room_type = random.choices(["combat", "chest", "trap", "altar"], weights=[55, 18, 15, 12])[0]
            if self.room_type == "combat":
                base = random.choice(MONSTERS).copy()
                scale = (self.room - 1) // 3
                base["hp"] = int(base["hp"] * 1.6) + scale * 7
                base["max_hp"] = base["hp"]
                base["ac"] += 8 + min(4, scale)
                base["dmg"] += scale
                self.enemy = base
                self.lbl_room_title.configure(text=f"Комната {self.room}: Засада в коридоре")
                self.lbl_room_desc.configure(text=f"Из темноты появляется {self.enemy['name']} (HP {self.enemy['hp']}, AC {self.enemy['ac']}).")
                self.log(f"--- Комната {self.room}: Враг {self.enemy['name']} ---", "fail")
            elif self.room_type == "chest":
                self.lbl_room_title.configure(text=f"Комната {self.room}: Запертый артефакт")
                self.lbl_room_desc.configure(text="Сундук с древней печатью. Сложность вскрытия — DC 22.")
                self.log(f"--- Комната {self.room}: Запертый артефакт ---", "crystals")
            elif self.room_type == "trap":
                self.lbl_room_title.configure(text=f"Комната {self.room}: Зал с шипами и проклятыми плитами")
                self.lbl_room_desc.configure(text="Плиты зловеще трещат. Нужен спасбросок Ловкости (DC 22).")
                self.log(f"--- Комната {self.room}: Ловушка! ---", "fail")
            else:
                self.lbl_room_title.configure(text=f"Комната {self.room}: Рунический алтарь")
                self.lbl_room_desc.configure(text="Обелиск пульсирует фиолетовым. Проверка Интеллекта (DC 20) откроет новую технику.")
                self.log(f"--- Комната {self.room}: Алтарь ---", "info")

        self.update_hud()
        self.render_buttons()

    def render_buttons(self):
        if not self.btn_frame.winfo_exists():
            return
        for w in self.btn_frame.winfo_children():
            w.destroy()
        state = "disabled" if self.rolling else "normal"

        if self.player and self.player["hp"] <= 0:
            tk.Button(self.btn_frame, text="Новый поход", font=self.font_sub, bg=self.accent_red, fg="#0f0f1a", relief="flat", padx=14, pady=8, command=self.show_class_selection).pack(side="left")
            return

        if self.room_cleared:
            tk.Button(self.btn_frame, text="Идти дальше ➔", font=self.font_sub, bg=self.accent_blue, fg="#0f0f1a", relief="flat", padx=16, pady=8, state=state, command=self.next_room).pack(side="left", padx=(0, 8))
        else:
            if self.room_type == "gaster":
                tk.Button(self.btn_frame, text="…не двигаться…", font=self.font_body, bg=self.bg_card, fg=self.fg_muted, relief="flat", padx=12, pady=8, state=state, command=self.action_gaster_stare).pack(side="left", padx=(0, 8))
            elif self.room_type == "combat":
                tk.Button(self.btn_frame, text=f"⚔ Выпустить технику ({self.player['weapon']})", font=self.font_sub, bg=self.accent_red, fg="#0f0f1a", relief="flat", padx=14, pady=8, state=state, command=self.action_attack).pack(side="left", padx=(0, 8))
            elif self.room_type == "chest":
                tk.Button(self.btn_frame, text="🔓 Вскрыть печать (ЛОВ, DC 22)", font=self.font_sub, bg=self.accent_purple, fg="#0f0f1a", relief="flat", padx=14, pady=8, state=state, command=self.action_chest).pack(side="left", padx=(0, 8))
                tk.Button(self.btn_frame, text="Пройти мимо", font=self.font_body, bg=self.bg_card, fg=self.fg_text, relief="flat", padx=12, pady=8, state=state, command=self.skip_room).pack(side="left", padx=(0, 8))
            elif self.room_type == "trap":
                tk.Button(self.btn_frame, text="⚡ Спасбросок Ловкости (DC 22)", font=self.font_sub, bg=self.accent_blue, fg="#0f0f1a", relief="flat", padx=14, pady=8, state=state, command=self.action_trap).pack(side="left", padx=(0, 8))
            elif self.room_type == "altar":
                tk.Button(self.btn_frame, text="📖 Изучить руны (ИНТ, DC 20)", font=self.font_sub, bg=self.accent_purple, fg="#0f0f1a", relief="flat", padx=14, pady=8, state=state, command=self.action_altar).pack(side="left", padx=(0, 8))
                tk.Button(self.btn_frame, text="Не трогать", font=self.font_body, bg=self.bg_card, fg=self.fg_text, relief="flat", padx=12, pady=8, state=state, command=self.skip_room).pack(side="left", padx=(0, 8))
            elif self.room_type == "shop":
                self.render_shop_buttons(state)

        if self.player and self.player["potions"] > 0 and self.player["hp"] < self.player["max_hp"]:
            tk.Button(self.btn_frame, text=f"🧪 Зелье ({self.player['potions']})", font=self.font_body, bg=self.bg_card, fg=self.accent_blue, relief="flat", padx=12, pady=8, state=state, command=self.use_potion).pack(side="right")
        if self.player and self.player["roulettes"] > 0:
            tk.Button(self.btn_frame, text=f"🎰 ({self.player['roulettes']})", font=self.font_body, bg=self.bg_card, fg=self.accent_pink, relief="flat", padx=12, pady=8, state=state, command=self.action_roulette).pack(side="right")

    # ПЕЧАТИ 2D20
    def _die_color(self, val):
        if val == 20: return self.accent_pink
        if val == 1:  return self.accent_red
        return self.accent_purple

    def roll_d20_animated(self, mod, target_dc, label, callback):
        self.rolling = True
        self.render_buttons()
        f1 = random.randint(1, 20); f2 = random.randint(1, 20)
        dice_sum = f1 + f2
        total = dice_sum + mod
        steps = 16

        def step(i):
            if not self.root.winfo_exists():
                return
            if i < steps:
                self.dice_val_1 = random.randint(1, 20)
                self.dice_val_2 = random.randint(1, 20)
                spin = 0.55 * (1.0 - i / (steps + 3))
                self.dice_angle_1 += spin
                self.dice_angle_2 -= spin * 1.15
                self.dice_color_1 = self.accent_blue
                self.dice_color_2 = self.accent_purple
                self.lbl_dice_formula.configure(text=f"{label} (2d20)...", fg=self.fg_muted)
                delay = int(28 + (i ** 1.6) * 2.5)
                self.root.after(delay, lambda: step(i + 1))
            else:
                self.dice_val_1 = f1; self.dice_val_2 = f2
                self.dice_color_1 = self._die_color(f1)
                self.dice_color_2 = self._die_color(f2)
                sign = f"+{mod}" if mod >= 0 else str(mod)
                is_super = (f1 == 20 and f2 == 20)
                rc = self.accent_pink if (total >= target_dc or is_super) else self.accent_red
                if f1 == 1 and f2 == 1: rc = self.accent_red
                self.lbl_dice_formula.configure(text=f"({f1} + {f2}) {sign} = {total}  [Цель: {target_dc}]", fg=rc)
                self.rolling = False
                callback(f1, f2, total, is_super)
                self.render_buttons()

        step(0)

    # ДЕЙСТВИЯ
    def spawn_vfx(self, x, y, kind, color):
        self.vfx_list.append({"x": x, "y": y, "kind": kind, "color": color, "life": 14, "max_life": 14})

    def spawn_particles(self, x, y, color, count=10):
        for _ in range(count):
            self.particles.append({"x": x, "y": y, "dx": random.uniform(-1, 1), "dy": random.uniform(0.5, 1.5), "color": color, "life": 30})

    def spawn_floating_text(self, x, y, text, color):
        self.floating_texts.append({"x": x, "y": y, "text": text, "color": color, "life": 28})

    def action_attack(self):
        p = self.player
        mod = p[p["stat"]]
        ac = self.enemy["ac"]

        def on_roll(r1, r2, total, is_super):
            self.hero_offset_x = 55.0
            if r1 == 1 and r2 == 1:
                self.log("Двойной провал (1+1)! Вы споткнулись и промахнулись.", "fail")
                self.spawn_floating_text(440, 120, "ПРОМАХ!", self.accent_red)
                self.root.after(450, self.enemy_turn)
                return

            if is_super:
                dmg_1 = random.randint(1, p["die"]) + mod
                dmg_2 = random.randint(1, p["die"]) + mod
                dmg = int((dmg_1 + dmg_2) * 2.5)
                self.log(f"🔥 РАСШИРЕНИЕ ТЕРРИТОРИИ! Урон: {dmg_1} + {dmg_2} → {dmg}!", "crit")
                self.spawn_vfx(445, 165, "territory", self.accent_red)
                self.spawn_particles(445, 165, self.accent_red, 25)
                self.spawn_floating_text(445, 95, f"МЕГА-УДАР -{dmg}", self.accent_pink)
            else:
                dmg = random.randint(1, p["die"]) + mod
                if r1 == 20 or r2 == 20:
                    dmg = int(dmg * 1.5)
                    self.log(f"Критическая техника ({total} vs AC {ac})! Урон: {dmg}.", "crit")
                    self.spawn_vfx(445, 165, "magic", self.player["color"])
                    self.spawn_floating_text(445, 110, f"-{dmg}", self.accent_pink)
                else:
                    self.log(f"Техника ({total} vs AC {ac}): урон {dmg}.", "info")
                    self.spawn_vfx(445, 165, "magic", self.player["color"])
                    self.spawn_floating_text(445, 110, f"-{dmg}", self.accent_blue)

            if is_super or total >= ac:
                self.enemy["hp"] = max(0, self.enemy["hp"] - dmg)
                self.enemy_shake = 12
                if self.enemy["hp"] <= 0:
                    self.win_combat()
                else:
                    self.root.after(550, self.enemy_turn)
            else:
                self.log(f"Промах ({total} против AC {ac}). Барьер выдержал.", "info")
                self.spawn_floating_text(445, 115, "БЛОК", self.fg_muted)
                self.root.after(450, self.enemy_turn)

        self.roll_d20_animated(mod, ac, "Техника", on_roll)

    def enemy_turn(self):
        if not self.root.winfo_exists():
            return
        if not self.enemy or self.enemy["hp"] <= 0 or self.player["hp"] <= 0:
            return
        self.enemy_offset_x = -55.0
        roll = random.randint(1, 20)
        total = roll + self.enemy["atk"]
        if roll == 20 or (roll != 1 and total >= self.player["ac"]):
            dmg = random.randint(2, self.enemy["dmg"])
            if roll == 20:
                dmg = int(dmg * 1.5)
                self.log(f"{self.enemy['name']} использует особую технику и наносит {dmg} урона!", "fail")
            self.player["hp"] = max(0, self.player["hp"] - dmg)
            self.hero_shake = 10
            self.spawn_vfx(185, 165, "curse", self.accent_red)
            self.spawn_floating_text(185, 110, f"-{dmg}", self.accent_red)
            self.log(f"{self.enemy['name']} бьёт ({total} vs AC {self.player['ac']}) на {dmg}.", "fail")
        else:
            self.spawn_floating_text(185, 115, "УКЛОНЕНИЕ", self.accent_blue)
            self.log(f"{self.enemy['name']} промахнулся.", "info")

        self.update_hud()
        if self.player["hp"] <= 0:
            self.lbl_room_title.configure(text="ПОРАЖЕНИЕ")
            self.lbl_room_desc.configure(text=f"Герой пал на {self.room}-й комнате от {self.enemy['name']}.")
            self.log("Ваш герой пал...", "fail")
        self.render_buttons()

    def win_combat(self):
        self.player["xp"] += self.enemy["xp"]
        self.player["crystals"] += self.enemy["crystals"]
        self.log(f"Победа! +{self.enemy['xp']} XP и +{self.enemy['crystals']} кристаллов.", "crystals")
        self.spawn_floating_text(445, 95, f"+{self.enemy['crystals']} кристаллов", self.accent_purple)
        self.check_level_up()
        self.room_cleared = True
        self.lbl_room_desc.configure(text=f"{self.enemy['name']} побеждён. Путь открыт.")
        self.update_hud()
        self.render_buttons()

    def action_chest(self):
        mod = self.player["dex"]
        def on_roll(r1, r2, total, is_super):
            self.hero_offset_x = 40.0
            if r1 == 20 or r2 == 20 or total >= 22:
                gold = random.randint(20, 40)
                self.player["crystals"] += gold
                self.spawn_vfx(445, 180, "magic", self.accent_purple)
                self.spawn_particles(445, 180, self.accent_purple, 12)
                self.spawn_floating_text(445, 120, f"+{gold} кристаллов!", self.accent_purple)
                if random.random() < 0.45:
                    self.player["potions"] += 1
                    self.log(f"Печать взломана ({total})! Найдено {gold} кристаллов и зелье.", "crit")
                else:
                    self.log(f"Печать взломана ({total}). Внутри {gold} кристаллов.", "crystals")
            elif r1 == 1 and r2 == 1:
                dmg = random.randint(3, 6)
                self.player["hp"] = max(0, self.player["hp"] - dmg)
                self.hero_shake = 10
                self.spawn_vfx(185, 165, "curse", self.accent_red)
                self.spawn_floating_text(185, 110, f"-{dmg}", self.accent_red)
                self.log(f"Критический провал (1+1)! Сработала ловушка: -{dmg} HP.", "fail")
            else:
                self.log(f"Не получилось ({total} vs DC 22). Печать устойчива.", "info")
            self.room_cleared = True; self.update_hud(); self.render_buttons()
        self.roll_d20_animated(mod, 22, "Вскрытие печати", on_roll)

    def action_trap(self):
        mod = self.player["dex"]
        def on_roll(r1, r2, total, is_super):
            self.hero_offset_x = 45.0
            if r1 == 20 or r2 == 20 or total >= 22:
                self.spawn_floating_text(220, 110, "ЛОВКИЙ РЫВОК!", self.accent_pink)
                self.log(f"Успех ({total} vs DC 22). Вы избежали ловушки.", "crit")
            else:
                dmg = random.randint(4, 9)
                self.player["hp"] = max(0, self.player["hp"] - dmg)
                self.hero_shake = 12
                self.spawn_vfx(220, 165, "curse", self.accent_red)
                self.spawn_floating_text(220, 110, f"-{dmg} HP", self.accent_red)
                self.log(f"Провал ({total} vs DC 22). Шипы задели вас.", "fail")
            self.room_cleared = True; self.update_hud(); self.render_buttons()
        self.roll_d20_animated(mod, 22, "Спасбросок Ловкости", on_roll)

    def action_altar(self):
        mod = self.player["int"]
        def on_roll(r1, r2, total, is_super):
            if r1 == 20 or r2 == 20 or total >= 20:
                heal = random.randint(8, 14)
                self.player["hp"] = min(self.player["max_hp"], self.player["hp"] + heal)
                self.player["xp"] += 25
                self.spawn_vfx(185, 160, "magic", self.accent_purple)
                self.spawn_particles(185, 160, self.accent_purple, 12)
                self.spawn_floating_text(185, 105, f"+{heal} HP / +25 XP", self.accent_purple)
                self.log(f"Руны раскрыты ({total})! Восстановлено {heal} HP и получена новая техника (+25 XP).", "crit")
                self.check_level_up()
            else:
                self.log(f"Символы неясны ({total} vs DC 20). Алтарь молчит.", "info")
            self.room_cleared = True; self.update_hud(); self.render_buttons()
        self.roll_d20_animated(mod, 20, "Тайные знания", on_roll)

    def use_potion(self):
        if self.player["potions"] <= 0: return
        self.player["potions"] -= 1
        heal = random.randint(1, 8) + 4
        self.player["hp"] = min(self.player["max_hp"], self.player["hp"] + heal)
        self.spawn_vfx(185, 165, "magic", self.accent_blue)
        self.spawn_floating_text(185, 105, f"+{heal} HP", self.accent_blue)
        self.log(f"Выпили зелье. Восстановлено {heal} HP.", "crit")
        self.update_hud()
        self.render_buttons()

    def render_shop_buttons(self, state):
        # Кнопки покупки: только цена, без надписи (товары перечислены в описании зала)
        tk.Button(self.btn_frame, text="20 💎", font=self.font_title, bg=self.accent_blue, fg="#0f0f1a", relief="flat", padx=22, pady=8, state=state, command=self.buy_potion).pack(side="left", padx=(0, 10))
        tk.Button(self.btn_frame, text="50 💎", font=self.font_title, bg=self.accent_pink, fg="#0f0f1a", relief="flat", padx=22, pady=8, state=state, command=self.buy_roulette).pack(side="left", padx=(0, 10))
        tk.Button(self.btn_frame, text="Уйти", font=self.font_body, bg=self.bg_card, fg=self.fg_text, relief="flat", padx=12, pady=8, state=state, command=self.skip_room).pack(side="left", padx=(0, 8))

    def buy_potion(self):
        p = self.player
        if p["crystals"] >= 20:
            p["crystals"] -= 20
            p["potions"] += 1
            self.log("Купили зелье за 20 кристаллов.", "crystals")
            self.spawn_floating_text(445, 110, "+1 зелье", self.accent_blue)
        else:
            self.log("КОГАНЕ: «На зелье не хватает кристаллов» (нужно 20).", "fail")
        self.update_hud()
        self.render_buttons()

    def buy_roulette(self):
        p = self.player
        if p["crystals"] >= 50:
            p["crystals"] -= 50
            p["roulettes"] += 1
            self.log("Купили Рулетку судьбы за 50 кристаллов. КОГАНЕ: «Удачи!»", "crystals")
            self.spawn_floating_text(445, 110, "+1 рулетка", self.accent_pink)
        else:
            self.log("КОГАНЕ: «Для рулетки нужно 50 кристаллов».", "fail")
        self.update_hud()
        self.render_buttons()

    def action_roulette(self):
        p = self.player
        if p["roulettes"] <= 0:
            return
        x, y = 445, 130

        def on_roll(r1, r2, total, is_super):
            p["roulettes"] -= 1
            s = r1 + r2
            if s >= 38:
                p["crystals"] += 60
                p["hp"] = p["max_hp"]
                self.spawn_vfx(x, y, "territory", self.accent_pink)
                self.spawn_particles(x, y, self.accent_pink, 25)
                self.spawn_floating_text(x, y - 18, "ДЖЕКПОТ!", self.accent_pink)
                self.log(f"ДЖЕКПОТ ({r1}+{r2})! Полное восстановление и +60 кристаллов!", "crit")
            elif s >= 30:
                p["crystals"] += 30
                self.spawn_floating_text(x, y, "+30 кристаллов", self.accent_purple)
                self.log(f"Крупный выигрыш ({r1}+{r2}): +30 кристаллов.", "crystals")
            elif s >= 20:
                heal = random.randint(8, 16)
                p["hp"] = min(p["max_hp"], p["hp"] + heal)
                self.spawn_floating_text(x, y, f"+{heal} HP", self.accent_blue)
                self.log(f"Небольшой выигрыш ({r1}+{r2}): +{heal} HP.", "crit")
            elif s >= 9:
                self.log(f"Рулетка ({r1}+{r2}): пусто. КОГАНЕ хихикает.", "info")
            else:
                p["crystals"] = max(0, p["crystals"] - 10)
                self.spawn_floating_text(x, y, "-10 кристаллов", self.accent_red)
                self.log(f"Рулетка ({r1}+{r2}): неудача. КОГАНЕ забирает 10 кристаллов.", "fail")
            self.update_hud()
            self.render_buttons()

        self.roll_d20_animated(0, 20, "Рулетка Хакари", on_roll)

    # ПОСХАЛКА: В.Д. ГАСТЕР
    def action_gaster_stare(self):
        lines = [
            "Из тени доносится лишь статический шум…",
            "В.Д. ГАСТЕР: «DON'T FORGET»",
            "Воздух густеет от проклятой энергии.",
            "Руны на стенах гаснут одна за другой.",
        ]
        self.log(random.choice(lines), "fail")
        self.spawn_particles(445, 150, "#c77dff", 6)

    def gaster_phase1(self):
        if not self.root.winfo_exists() or self.room_type != "gaster":
            return
        self.log("В.Д. ГАСТЕР: «ВЫ СЛЫШАЛИ ПРОРОЧЕСТВО?»", "fail")
        self.enemy_shake = 8
        self.spawn_particles(445, 150, "#00f2ff", 14)

    def gaster_nuke(self):
        if not self.root.winfo_exists() or self.room_type != "gaster":
            return
        self.log("В.Д. ГАСТЕР ПОДНИМАЕТ РУКИ. ТЬМА ВСПОМИНАЕТ ВАС.", "fail")
        self.spawn_vfx(445, 150, "territory", "#ffffff")
        self.spawn_vfx(445, 150, "crit", "#c77dff")
        self.spawn_particles(445, 140, "#ffffff", 40)
        self.spawn_particles(445, 140, self.accent_red, 25)
        self.spawn_floating_text(445, 100, "☢ ЯДЕРНАЯ ПЕЧАТЬ ☢", "#ffffff")
        self.spawn_floating_text(445, 118, "-999999", self.accent_red)
        self.hero_shake = 25
        self.enemy_shake = 25
        self.player["hp"] = 0
        self.update_hud()
        self.log("ОДИН УДАР. HP ОБНУЛЕНО. (-999999)", "fail")
        self.root.after(1100, self.show_gaster_bsod)

    def show_gaster_bsod(self):
        if not self.root.winfo_exists():
            return
        self.gaster_room_active = False
        bsod = tk.Frame(self.root, bg="#0078d7")
        bsod.place(x=0, y=0, relwidth=1, relheight=1)
        inner = tk.Frame(bsod, bg="#0078d7")
        inner.place(relx=0.12, rely=0.14, relwidth=0.76)
        f_big = tkfont.Font(family="Segoe UI", size=52, weight="bold")
        f_title = tkfont.Font(family="Segoe UI", size=24, weight="bold")
        f_body = tkfont.Font(family="Segoe UI", size=12)
        f_small = tkfont.Font(family="Consolas", size=10)
        tk.Label(inner, text=":(", font=f_big, bg="#0078d7", fg="#ffffff").pack(anchor="w")
        tk.Label(inner, text="ПРОРОЧЕСТВО СБЫЛОСЬ", font=f_title, bg="#0078d7", fg="#ffffff").pack(anchor="w", pady=(18, 10))
        tk.Label(inner, text="Ваше подземелье столкнулось с проблемой, и его необходимо перезагрузить.",
                 font=f_body, bg="#0078d7", fg="#ffffff", wraplength=520, justify="left").pack(anchor="w")
        lbl_pct = tk.Label(inner, text="Сбор данных об ошибке: 0%", font=f_body, bg="#0078d7", fg="#ffffff")
        lbl_pct.pack(anchor="w", pady=(14, 0))
        qr = tk.Canvas(inner, width=88, height=88, bg="#ffffff", highlightthickness=0)
        qr.pack(anchor="w", pady=(14, 0))
        for qx in range(0, 88, 8):
            for qy in range(0, 88, 8):
                if random.random() < 0.45:
                    qr.create_rectangle(qx, qy, qx + 8, qy + 8, fill="#0078d7", outline="")
        tk.Label(inner, text="STOP CODE: GASTER_BLASTER_NUKE  |  Модуль: wd_gaster.sys",
                 font=f_small, bg="#0078d7", fg="#ffffff").pack(anchor="w", pady=(10, 0))
        tk.Label(inner, text="Если вы видите этот экран снова и снова — не смотрите Гастеру в глаз.",
                 font=f_small, bg="#0078d7", fg="#cfe3ff").pack(anchor="w")
        restart_btn = tk.Button(inner, text="⟳ Перезагрузить подземелье", font=self.font_sub,
                                bg="#ffffff", fg="#0078d7", relief="flat", padx=18, pady=8,
                                command=lambda: (bsod.destroy(), self.show_class_selection()))
        pct = [0]

        def tick_pct():
            if not bsod.winfo_exists():
                return
            pct[0] = min(100, pct[0] + random.randint(3, 9))
            lbl_pct.configure(text=f"Сбор данных об ошибке: {pct[0]}%")
            if pct[0] < 100:
                bsod.after(220, tick_pct)
            else:
                restart_btn.pack(anchor="w", pady=(18, 0))

        bsod.after(400, tick_pct)

    def draw_gaster(self, c, x, y, t):
        bob = math.sin(t * 0.12) * 8 - 26
        glow = 46 + math.sin(t * 0.25) * 5
        c.create_oval(x - glow, y - 100 + bob - glow, x + glow, y - 100 + bob + glow, outline="#1a1030", width=2)
        c.create_polygon(x - 16, y - 30 + bob, x + 16, y - 30 + bob, x + 8, y - 96 + bob, x - 8, y - 96 + bob, fill="#050505", outline="#1a1030")
        c.create_oval(x - 15, y - 122 + bob, x + 15, y - 96 + bob, fill="#f5f6fa", outline="#0f0f1a", width=2)
        c.create_oval(x - 11, y - 118 + bob, x - 3, y - 110 + bob, fill="#0f0f1a", outline="")
        c.create_line(x + 4, y - 120 + bob, x + 9, y - 112 + bob, fill="#8b92a8", width=1)
        c.create_line(x + 9, y - 112 + bob, x + 5, y - 106 + bob, fill="#8b92a8", width=1)
        c.create_oval(x + 1, y - 114 + bob, x + 8, y - 106 + bob, fill=self.accent_neon, outline="#ffffff")
        for side in (-1, 1):
            hx = x + side * (34 + math.sin(t * 0.2) * 4)
            hy = y - 70 + bob + math.cos(t * 0.17) * 6
            c.create_oval(hx - 8, hy - 6, hx + 8, hy + 8, fill="#f5f6fa", outline="#0f0f1a")
            c.create_oval(hx - 2, hy - 1, hx + 2, hy + 3, fill="#0f0f1a", outline="")
        c.create_text(x, y - 142 + bob, text="В. Д. ГАСТЕР", font=("Georgia", 10, "bold"), fill="#00f2ff")

    def skip_room(self):
        self.room_cleared = True
        self.log("Вы решили не рисковать и пойти дальше.", "info")
        self.render_buttons()

    def next_room(self):
        self.room += 1
        self.generate_room(first=False)

    def check_level_up(self):
        p = self.player
        if p["xp"] >= p["next_xp"]:
            p["xp"] -= p["next_xp"]
            p["level"] += 1
            p["next_xp"] = int(p["next_xp"] * 1.5)
            p["max_hp"] += 6
            p["hp"] = p["max_hp"]
            p[p["stat"]] += 1
            self.spawn_vfx(185, 155, "crit", self.accent_purple)
            self.spawn_floating_text(185, 85, "НОВЫЙ УРОВЕНЬ!", self.accent_pink)
            self.log(f"★ Уровень {p['level']}! Макс. HP +6, основная характеристика +1.", "crystals")

    # ЦИКЛ
    def animation_loop(self):
        if not self.root.winfo_exists():
            return
        self.tick += 1
        self.hero_offset_x *= 0.78
        self.enemy_offset_x *= 0.78
        if abs(self.hero_offset_x) < 0.3: self.hero_offset_x = 0.0
        if abs(self.enemy_offset_x) < 0.3: self.enemy_offset_x = 0.0

        if self.enemy_shake > 0: self.enemy_shake -= 1
        if self.hero_shake > 0: self.hero_shake -= 1
        if self.room_transition_alpha > 0: self.room_transition_alpha = max(0.0, self.room_transition_alpha - 0.08)

        for v in self.vfx_list: v["life"] -= 1
        self.vfx_list = [v for v in self.vfx_list if v["life"] > 0]

        for ft in self.floating_texts:
            ft["y"] -= 1.3; ft["life"] -= 1
        self.floating_texts = [ft for ft in self.floating_texts if ft["life"] > 0]

        # Частицы (проклятая энергия)
        for p in self.particles:
            p["x"] += p["dx"]; p["y"] += p["dy"]; p["life"] -= 1
        self.particles = [p for p in self.particles if p["life"] > 0]

        if self.player is not None and hasattr(self, "scene_canvas") \
                and self.scene_canvas.winfo_exists() and self.dice_canvas.winfo_exists():
            self.draw_scene()
            self.draw_d20()

        self.root.after(33, self.animation_loop)

    # СЦЕНА
    def draw_scene(self):
        c = self.scene_canvas
        c.delete("all")
        w, h = 630, 270

        c.create_rectangle(0, 0, w, h, fill="#121220")
        # Коридор с «трещинами»
        for i in range(0, w, 60):
            c.create_line(i, 0, i, h, fill="#2a2a4a", width=3)
        for i in range(-20, w, 40):
            c.create_line(i, 30, i + 20, 30, fill="#3a3a5a", width=2)
            c.create_line(i, 240, i + 20, 240, fill="#3a3a5a", width=2)

        # Светящиеся руны вместо факелов
        for idx, (tx, ty) in enumerate([(100, 100), (530, 100)]):
            flicker = math.sin(self.tick * 0.3 + idx) * 3
            gr = 38 + flicker
            c.create_oval(tx - gr, ty - gr, tx + gr, ty + gr, fill="#1a1a3a", outline="")
            c.create_rectangle(tx - 3, ty, tx + 3, ty + 24, fill="#4a3b2a", outline="")
            c.create_text(tx, ty - 10, text="✦", font=("Segoe UI", 14), fill=self.accent_neon)

        for ax in (160, 315, 470):
            c.create_arc(ax - 55, 35, ax + 55, 210, start=0, extent=180, fill="#10121b", outline="#32384d", width=3)
            c.create_rectangle(ax - 55, 120, ax + 55, 215, fill="#10121b", outline="")

        c.create_rectangle(0, 215, w, h, fill="#1f2330", outline="#32384d", width=2)

        shake_hx = random.randint(-5, 5) if self.hero_shake > 0 else 0
        hx = 185 + self.hero_offset_x + shake_hx
        hy = 215
        self.draw_hero(c, hx, hy, self.tick)

        shake_ex = random.randint(-6, 6) if self.enemy_shake > 0 else 0
        ex = 445 + self.enemy_offset_x + shake_ex
        ey = 215

        if self.room_type == "combat" and self.enemy and self.enemy["hp"] > 0:
            self.draw_enemy(c, ex, ey, self.enemy, self.tick)
        elif self.room_type == "chest":
            self.draw_chest(c, ex, ey, self.room_cleared)
        elif self.room_type == "trap":
            self.draw_trap(c, 355, ey, self.tick)
        elif self.room_type == "altar":
            self.draw_altar(c, ex, ey, self.tick, self.room_cleared)
        elif self.room_type == "shop":
            self.draw_shop(c, ex, ey, self.tick)
        elif self.room_type == "gaster":
            self.draw_gaster(c, ex, ey, self.tick)

        # VFX
        for v in self.vfx_list:
            ratio = v["life"] / v["max_life"]
            r = (1 - ratio) * 48 + 10
            vx, vy = v["x"], v["y"]
            if v["kind"] == "territory":
                # Прозрачность в tk.Canvas не поддерживается — имитируем затухание тонкими концентрическими кольцами
                rings = max(2, int(ratio * 6))
                for k in range(rings):
                    rr = r * 2 * (1 - k / (rings * 1.6))
                    if rr < 2: continue
                    c.create_oval(vx - rr, vy - rr, vx + rr, vy + rr, outline=self.accent_red, width=max(1, int(3 * ratio)))
            elif v["kind"] == "magic":
                c.create_oval(vx - r, vy - r, vx + r, vy + r, outline=v["color"], width=max(1, int(4 * ratio)))
            elif v["kind"] == "curse":
                c.create_line(vx - r, vy - r, vx + r, vy + r, fill=v["color"], width=max(1, int(5 * ratio)))
                c.create_line(vx - r * 0.6, vy + r * 0.6, vx + r * 0.6, vy - r * 0.6, fill=self.accent_red, width=max(1, int(2 * ratio)))
            else:
                for a in range(0, 360, 45):
                    rad = math.radians(a + self.tick * 8)
                    c.create_line(vx, vy, vx + math.cos(rad) * r * 1.3, vy + math.sin(rad) * r * 1.3, fill=v["color"], width=3)

        # Частицы
        for p in self.particles:
            c.create_oval(p["x"] - 1, p["y"] - 1, p["x"] + 1, p["y"] + 1, fill=p["color"], outline="")

        for ft in self.floating_texts:
            c.create_text(ft["x"], ft["y"], text=ft["text"], font=self.font_sub, fill=ft["color"])

        if self.room_transition_alpha > 0:
            bw = int(w * 0.45 * self.room_transition_alpha)
            c.create_rectangle(0, 0, bw, h, fill="#090a0f", outline="")
            c.create_rectangle(w - bw, 0, w, h, fill="#090a0f", outline="")

    def draw_hero(self, c, x, y, t):
        bob = math.sin(t * 0.16) * 3.0
        col = self.player["color"]
        c.create_oval(x - 24, y - 6, x + 24, y + 6, fill="#0f0f1a")

        # Магический круг под ногами с вращающимися рунами
        c.create_oval(x - 36, y - 16, x + 36, y + 10, outline="#24304d", width=2)
        for k in range(8):
            ang = math.radians(k * 45 + self.tick * 1.2)
            rx = x + 34 * math.cos(ang)
            ry = y - 3 + 12 * math.sin(ang)
            c.create_oval(rx - 2, ry - 2, rx + 2, ry + 2, fill=self.accent_neon, outline="")

        # Аура проклятой энергии — вращающиеся дуги цвета класса
        c.create_arc(x - 40, y - 120 + bob, x + 40, y - 28 + bob, start=(t * 5) % 360, extent=90, style="arc", outline=col, width=3)
        c.create_arc(x - 44, y - 124 + bob, x + 44, y - 24 + bob, start=(180 - t * 7) % 360, extent=70, style="arc", outline=self.accent_neon, width=2)

        # Плащ-мантия мага
        c.create_polygon(x - 12, y - 64 + bob, x - 30 + math.sin(t * 0.3) * 5, y - 10, x + 8, y - 12, x - 2, y - 40 + bob, fill="#1a1a2e")

        # Ноги
        c.create_line(x - 8, y - 28 + bob, x - 10, y - 2, fill="#abb2bf", width=5)
        c.create_line(x + 8, y - 28 + bob, x + 10, y - 2, fill="#abb2bf", width=5)

        # Мантия с магической вышивкой
        c.create_rectangle(x - 14, y - 64 + bob, x + 14, y - 28 + bob, fill=col, outline="#0f0f1a", width=2)
        c.create_text(x, y - 48 + bob, text="✦", font=("Segoe UI", 8), fill="#ffffff")

        # Голова
        c.create_oval(x - 12, y - 88 + bob, x + 12, y - 64 + bob, fill="#f0d5b8", outline="#0f0f1a", width=2)

        if self.player["class"] == "Защитник (как Годжо)":
            c.create_arc(x - 13, y - 92 + bob, x + 13, y - 68 + bob, start=0, extent=180, fill="#3b82f6", outline="#0f0f1a", width=2)
            c.create_text(x, y - 80, text="∞", font=("Segoe UI", 10), fill="#3b82f6")
            c.create_line(x + 16, y - 44, x + 42, y - 72, fill="#3b82f6", width=4)
        elif self.player["class"] == "Боец (как Юдзи)":
            c.create_polygon(x - 15, y - 68 + bob, x, y - 96 + bob, x + 15, y - 68 + bob, fill="#3a1220")
            c.create_line(x + 15, y - 42, x + 34, y - 52, fill=self.accent_pink, width=3)
            c.create_line(x - 15, y - 42, x - 32, y - 48, fill=self.accent_pink, width=3)
        else:
            c.create_polygon(x - 18, y - 82 + bob, x + 18, y - 82 + bob, x - 2, y - 114 + bob, fill="#5a4a8a")
            c.create_line(x + 20, y - 4, x + 24, y - 86 + bob, fill="#8a6240", width=4)
            orb = 6 + math.sin(t * 0.25) * 2
            c.create_oval(x + 24 - orb, y - 90 + bob - orb, x + 24 + orb, y - 90 + bob + orb, fill=self.accent_purple, outline="#ffffff")

        # Светящиеся глаза мага
        c.create_oval(x - 7, y - 80 + bob, x - 3, y - 76 + bob, fill=col)
        c.create_oval(x + 3, y - 80 + bob, x + 7, y - 76 + bob, fill=col)

        self.draw_hp_bar(c, x, y - 118, self.player["hp"], self.player["max_hp"], self.accent_blue)

    def draw_enemy(self, c, x, y, e, t):
        bob = math.sin(t * 0.18 + 1.2) * 3.5
        c.create_oval(x - 26, y - 6, x + 26, y + 6, fill="#0f0f1a")

        # Ореол проклятой энергии вокруг врага
        halo = 40 + math.sin(t * 0.2) * 3
        c.create_oval(x - halo, y - 78 + bob - halo, x + halo, y - 78 + bob + halo, outline="#2a1a3a", width=2)
        for k in range(6):
            ang = math.radians(k * 60 - t * 1.5)
            px = x + (halo + 8) * math.cos(ang)
            py = y - 78 + bob + (halo + 8) * math.sin(ang) * 0.55
            c.create_oval(px - 2, py - 2, px + 2, py + 2, fill=self.accent_purple, outline="")

        if e["type"] == "weak":
            c.create_rectangle(x - 12, y - 50 + bob, x + 12, y - 20 + bob, fill="#3a1220")
            c.create_oval(x - 12, y - 72 + bob, x + 12, y - 48 + bob, fill="#5a4a8a", outline="#0f0f1a", width=2)
            c.create_oval(x - 5, y - 63 + bob, x - 3, y - 59 + bob, fill="#e53935")
            c.create_oval(x + 3, y - 63 + bob, x + 7, y - 59 + bob, fill="#e53935")
            c.create_line(x - 16, y - 36 + bob, x - 36, y - 54 + bob, fill="#6e4b2c", width=5)
        elif e["type"] == "bone":
            c.create_line(x, y - 58 + bob, x, y - 24 + bob, fill="#dcdde1", width=5)
            for ry in (52, 44, 36):
                c.create_line(x - 11, y - ry + bob, x + 11, y - ry + bob, fill="#dcdde1", width=3)
            c.create_line(x - 8, y - 24 + bob, x - 10, y - 2, fill="#dcdde1", width=4)
            c.create_line(x + 8, y - 24 + bob, x + 10, y - 2, fill="#dcdde1", width=4)
            c.create_oval(x - 11, y - 80 + bob, x + 11, y - 58 + bob, fill="#f5f6fa", outline="#0f0f1a", width=2)
            c.create_oval(x - 6, y - 72 + bob, x - 2, y - 68 + bob, fill="#e53935")
            c.create_oval(x + 2, y - 72 + bob, x + 6, y - 68 + bob, fill="#e53935")
        elif e["type"] == "berserk":
            c.create_rectangle(x - 19, y - 72 + bob, x + 19, y - 24 + bob, fill="#4b1c12")
            c.create_oval(x - 14, y - 96 + bob, x + 14, y - 70 + bob, fill="#6b3a2a", outline="#0f0f1a", width=2)
            c.create_line(x - 22, y - 16, x - 36, y - 88 + bob, fill="#8a4b2c", width=5)
            c.create_polygon(x - 46, y - 88 + bob, x - 24, y - 88 + bob, x - 35, y - 70 + bob, fill="#c77dff")
        elif e["type"] == "distorted":
            c.create_polygon(x - 20, y - 4, x + 20, y - 4, x + 12, y - 66 + bob, x - 12, y - 66 + bob, fill="#2a1a3a")
            c.create_polygon(x - 14, y - 64 + bob, x, y - 90 + bob, x + 14, y - 64 + bob, fill="#1a0f2a")
            c.create_oval(x - 24, y - 54 + bob, x - 14, y - 44 + bob, fill=self.accent_pink, outline="#ffffff")
        else:  # sukuna
            hover = math.sin(t * 0.14) * 7 - 12
            c.create_polygon(x - 28, y - 10 + hover, x + 28, y - 10 + hover, x + 16, y - 84 + hover, x - 16, y - 84 + hover, fill="#1a1a1a", outline=self.accent_red, width=2)
            c.create_line(x - 18, y - 20 + hover, x - 40, y - 55 + hover, fill=self.accent_red, width=4)
            c.create_line(x + 18, y - 20 + hover, x + 40, y - 55 + hover, fill=self.accent_red, width=4)
            c.create_line(x - 18, y - 20 + hover, x - 30, y + 2 + hover, fill=self.accent_red, width=4)
            c.create_line(x + 18, y - 20 + hover, x + 30, y + 2 + hover, fill=self.accent_red, width=4)
            c.create_oval(x - 14, y - 108 + hover, x + 14, y - 82 + hover, fill="#e6e8f0", outline="#0f0f1a", width=2)
            c.create_text(x, y - 95 + hover, text="SUKUNA", font=("Arial", 7, "bold"), fill=self.accent_red)
            for i in range(-1, 2):
                c.create_line(x + i * 6, y - 100 + hover, x + i * 6, y - 90 + hover, fill=self.accent_red, width=2)

        self.draw_hp_bar(c, x, y - 126, e["hp"], e["max_hp"], self.accent_red, e["name"])

    def draw_shop(self, c, x, y, t):
        bob = math.sin(t * 0.2) * 4
        # Неоновый свет зала
        c.create_oval(x - 70, y - 8, x + 70, y + 8, fill="#1b1030", outline="")
        pulse = math.sin(t * 0.3)
        # Вывеска-неон в стиле Хакари
        c.create_rectangle(x - 95, y - 214, x + 95, y - 152, fill="#12081f", outline=self.accent_pink, width=3)
        c.create_text(x, y - 194, text="ПАЧИНКО", font=("Georgia", 16, "bold"), fill=self.accent_pink)
        c.create_text(x, y - 170, text="JACKPOT ✦", font=("Consolas", 10, "bold"), fill=self.accent_neon)
        for sx in (x - 82, x + 82):
            r = 12 + pulse * 4
            halo_col = self.accent_neon if pulse > 0 else self.accent_pink
            c.create_oval(sx - r, y - 183 - r, sx + r, y - 183 + r, outline=halo_col, width=2)
        # Прилавок
        c.create_rectangle(x - 55, y - 70, x + 55, y, fill="#4a1030", outline=self.accent_pink, width=2)
        c.create_rectangle(x - 55, y - 70, x + 55, y - 62, fill="#c77dff", outline="")
        # Когане — маленькое золотое создание за прилавком
        ky = y - 100 + bob
        glow = 10 + math.sin(t * 0.25) * 3
        c.create_oval(x - glow, ky - glow, x + glow, ky + glow, fill="#3a2a08", outline="")
        c.create_oval(x - 16, ky - 22, x + 16, ky + 12, fill="#e8c547", outline="#8a6b12", width=2)
        c.create_oval(x - 9, ky - 12, x - 3, ky - 4, fill="#0f0f1a")
        c.create_oval(x + 3, ky - 12, x + 9, ky - 4, fill="#0f0f1a")
        c.create_arc(x - 6, ky + 1, x + 6, ky + 9, start=0, extent=-180, style="arc", outline="#8a6b12", width=2)
        c.create_line(x - 10, ky + 12, x - 12, ky + 20, fill="#e8c547", width=3)
        c.create_line(x + 10, ky + 12, x + 12, ky + 20, fill="#e8c547", width=3)
        c.create_text(x, ky - 34, text="КОГАНЕ", font=("Segoe UI", 8, "bold"), fill="#e8c547")
        # Рулетка на прилавке — крутится
        c.create_oval(x - 22, y - 44, x + 22, y - 16, fill="#1e2230", outline=self.accent_pink, width=2)
        for k in range(8):
            ang = math.radians(k * 45 + t * 4)
            c.create_line(x, y - 30, x + 18 * math.cos(ang), y - 30 + 14 * math.sin(ang), fill=self.accent_purple, width=1)
        c.create_oval(x - 5, y - 35, x + 5, y - 25, fill=self.accent_pink, outline="#00f2ff")

    def draw_chest(self, c, x, y, opened):
        c.create_oval(x - 32, y - 6, x + 32, y + 6, fill="#0f0f1a")
        c.create_rectangle(x - 28, y - 36, x + 28, y - 2, fill="#6e472b", outline=self.accent_purple, width=2)
        if opened:
            c.create_rectangle(x - 28, y - 54, x + 28, y - 36, fill="#4a2e1b", outline=self.accent_purple, width=2)
            c.create_oval(x - 14, y - 42, x + 14, y - 30, fill=self.accent_purple, outline="#00f2ff")
        else:
            c.create_arc(x - 28, y - 54, x + 28, y - 18, start=0, extent=180, fill="#855635", outline=self.accent_purple, width=2)
            c.create_rectangle(x - 5, y - 40, x + 5, y - 26, fill=self.accent_purple, outline="#0f0f1a")

    def draw_trap(self, c, x, y, t):
        swing = math.sin(t * 0.14) * 0.75
        bx = x + math.sin(swing) * 145
        by = 15 + math.cos(swing) * 145
        c.create_line(x, 10, bx, by, fill="#8b92a8", width=4)
        c.create_arc(bx - 26, by - 18, bx + 26, by + 24, start=200, extent=140, fill="#dcdde1", outline=self.accent_red, width=2)
        for sx in range(x - 45, x + 50, 18):
            c.create_polygon(sx - 6, y, sx, y - 16, sx + 6, y, fill="#abb2bf")

    def draw_altar(self, c, x, y, t, used):
        c.create_polygon(x - 22, y - 2, x + 22, y - 2, x + 14, y - 82, x - 14, y - 82, fill="#353b4f", outline=self.accent_purple, width=2)
        if not used:
            pulse = 10 + math.sin(t * 0.22) * 4
            c.create_oval(x - pulse, y - 98 - pulse, x + pulse, y - 98 + pulse, fill=self.accent_purple, outline="#00f2ff", width=2)

    def draw_hp_bar(self, c, x, y, hp, max_hp, color, label=None):
        w = 76
        r = max(0.0, min(1.0, hp / max_hp))
        if label:
            c.create_text(x, y - 12, text=label, font=("Segoe UI", 8, "bold"), fill=self.fg_text)
        c.create_rectangle(x - w // 2, y - 4, x + w // 2, y + 4, fill="#0f0f1a", outline="#32384d")
        if r > 0:
            c.create_rectangle(x - w // 2 + 1, y - 3, x - w // 2 + int((w - 2) * r), y + 3, fill=color, outline="")

    # ПЕЧАТИ
    def _draw_d20(self, c, cx, cy, val, angle, color):
        r_o, r_i = 48, 25
        ang = angle if self.rolling else 0.0
        outer = [(cx + r_o * math.cos(math.radians(i * 60 - 90) + ang), cy + r_o * math.sin(math.radians(i * 60 - 90) + ang)) for i in range(6)]
        inner = [(cx + r_i * math.cos(math.radians(i * 120 - 90) - ang * 0.6), cy + r_i * math.sin(math.radians(i * 120 - 90) - ang * 0.6)) for i in range(3)]
        flat_o = [coord for p in outer for coord in p]
        c.create_polygon(flat_o, fill="#1e2230", outline=color, width=3)
        for i in range(3):
            ix, iy = inner[i]
            for idx in ((i * 2) % 6, (i * 2 + 1) % 6, (i * 2 - 1) % 6):
                ox, oy = outer[idx]
                c.create_line(ix, iy, ox, oy, fill=color, width=2)
        flat_i = [coord for p in inner for coord in p]
        c.create_polygon(flat_i, fill="#282d40", outline=color, width=2)
        c.create_text(cx, cy + 2, text=str(val), font=("Georgia", 18, "bold"), fill=color)

    def draw_d20(self):
        c = self.dice_canvas
        c.delete("all")
        self._draw_d20(c, 68, 65, self.dice_val_1, self.dice_angle_1, self.dice_color_1)
        c.create_text(133, 65, text="+", font=("Georgia", 18, "bold"), fill=self.fg_muted)
        self._draw_d20(c, 198, 65, self.dice_val_2, self.dice_angle_2, self.dice_color_2)


if __name__ == "__main__":
    root = tk.Tk()
    app = AnimatedDungeonApp(root)
    root.mainloop()
