import random

# ===========================================================
# TODO ВИЗУАЛЬЩИКУ:
# Все print() - места для визуала. Замени на свои рендеры.
# Новые фичи помечены отдельно в комментариях.
# ===========================================================


# ---------------------- СУЩЕСТВА ----------------------
class Creature:
    def __init__(self, name, hp, damage, armor=0):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.damage = damage
        self.armor = armor

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, dmg):
        blocked = dmg * self.armor / 100
        real = int(dmg - blocked)
        if real < 1:
            real = 1
        self.hp -= real
        if self.hp < 0:
            self.hp = 0
        return real

    def attack(self, target):
        dmg = random.randint(self.damage - 2, self.damage + 2)
        if dmg < 1:
            dmg = 1
        real = target.take_damage(dmg)
        print(f"{self.name} атакует {target.name} и наносит {real} урона")
        return real


class Player(Creature):
    def __init__(self, name="Герой"):
        super().__init__(name, 100, 5, 0)
        self.level = 1
        self.exp = 0
        self.exp_next = 30
        self.potions = 3
        self.weapon = {"name": "Ржавый меч", "damage": 5}
        self.armor_item = {"name": "Обноски", "armor": 0}
        self.defending = False  # <-- ФИЧА 2: защита

    def get_total_damage(self):
        return self.damage + self.weapon["damage"]

    def get_total_armor(self):
        return self.armor + self.armor_item["armor"]

    def attack(self, target):
        total = self.get_total_damage()
        dmg = random.randint(total - 2, total + 2)
        if dmg < 1:
            dmg = 1
        real = target.take_damage(dmg)
        print(f"Вы бьёте {target.name} на {real} урона")
        return real

    def take_damage(self, dmg):
        blocked = dmg * self.get_total_armor() / 100
        real = int(dmg - blocked)
        if real < 1:
            real = 1
        # <-- ФИЧА 2: блок режет урон вдвое
        if self.defending:
            real = real // 2
            if real < 1:
                real = 1
            # TODO визуал: анимация щита / "дзынь"
            print("  (стойка: урон снижен вдвое)")
        self.hp -= real
        if self.hp < 0:
            self.hp = 0
        return real

    # <-- ФИЧА 2: действие "защититься"
    def defend(self):
        self.defending = True
        # TODO визуал: анимация поднятия щита
        print("Вы встаёте в защитную стойку (следующий удар вдвое слабее)")

    def use_potion(self):
        if self.potions <= 0:
            print("У вас нет зелий!")
            return False
        if self.hp >= self.max_hp:
            print("Вы и так полны сил")
            return False
        self.potions -= 1
        self.hp += 40
        if self.hp > self.max_hp:
            self.hp = self.max_hp
        print(f"Вы выпили зелье (+40 хп). Теперь {self.hp}/{self.max_hp}")
        return True

    def gain_exp(self, amount):
        self.exp += amount
        print(f"Получено {amount} опыта")
        while self.exp >= self.exp_next:
            self.exp -= self.exp_next
            self.level += 1
            self.exp_next += 10
            self.max_hp += 20
            self.hp = self.max_hp
            print(f"*** УРОВЕНЬ {self.level}! *** (макс ХП {self.max_hp})")
            # <-- ФИЧА 7: перк на чётных уровнях
            if self.level % 2 == 0:
                choose_perk(self)

    def equip_weapon(self, weapon):
        if weapon["damage"] <= self.weapon["damage"]:
            return
        self.weapon = weapon
        print(f"Экипировано: {weapon['name']} (урон +{weapon['damage']})")

    def equip_armor(self, armor):
        if armor["armor"] <= self.armor_item["armor"]:
            return
        self.armor_item = armor
        print(f"Надето: {armor['name']} (защита {armor['armor']}%)")

    def show_stats(self):
        # <-- ФИЧА 16: прогресс-бар до следующего уровня
        pct = int(self.exp / self.exp_next * 100)
        filled = pct // 5
        bar = "#" * filled + "." * (20 - filled)
        # TODO визуал: это HUD слева сверху
        print(f"--- {self.name} | Ур.{self.level} | ХП {self.hp}/{self.max_hp} | "
              f"Зелья: {self.potions} | Урон: {self.get_total_damage()} | "
              f"Броня: {self.get_total_armor()}% ---")
        print(f"   [{bar}] {pct}% до ур.{self.level + 1}")


class Enemy(Creature):
    def __init__(self, name, hp, damage, armor, exp_reward):
        super().__init__(name, hp, damage, armor)
        self.exp_reward = exp_reward
        self.next_move = None  # <-- ФИЧА 1: интент

    # <-- ФИЧА 1: враг выбирает намерение
    def choose_move(self):
        # 25% шанс что замахнётся на тяжёлый удар (он будет показан игроку)
        if random.random() < 0.25:
            self.next_move = {"type": "heavy"}
        else:
            self.next_move = {"type": "attack"}

    # <-- ФИЧА 1: текст интента для игрока
    def intent_text(self):
        if self.next_move is None:
            return "..."
        if self.next_move["type"] == "heavy":
            return "готовит ТЯЖЁЛЫЙ удар (x1.8 урона)"
        return "готовится ударить"

    # <-- ФИЧА 1: выполняет именно то что было показано
    def execute_move(self, target):
        if self.next_move is None:
            self.choose_move()
        t = self.next_move
        if t["type"] == "heavy":
            base = int(self.damage * 1.8)
            dmg = random.randint(base - 2, base + 2)
            if dmg < 1:
                dmg = 1
            real = target.take_damage(dmg)
            # TODO визуал: тряска экрана, крупный текст "ТЯЖЁЛЫЙ УДАР"
            print(f"{self.name} обрушивает ТЯЖЁЛЫЙ удар на {target.name}: {real} урона!")
        else:
            self.attack(target)
        self.next_move = None


# <-- ФИЧА 9: босс с фазой ярости
class Boss(Enemy):
    def __init__(self, name, hp, damage, armor, exp_reward):
        super().__init__(name, hp, damage, armor, exp_reward)
        self.enraged = False

    def execute_move(self, target):
        if not self.enraged and self.hp <= self.max_hp / 2:
            self.enraged = True
            self.damage = int(self.damage * 1.5)
            # TODO визуал: смена спрайта босса, красное свечение, ярость
            print("\n!!! ПРИСЛУЖНИК ВОЙНЫ ВПАДАЕТ В ЯРОСТЬ !!!")
            print("Его глаза загораются красным. Удары стали злее.")
        super().execute_move(target)


# ---------------------- ВРАГИ ----------------------
def make_rat():        return Enemy("Гигантская крыса", 30, 5, 0, 35)
def make_skeleton():   return Enemy("Скелет", 60, 10, 10, 65)
def make_goblin():     return Enemy("Гоблин", 70, 12, 5, 75)
def make_warrior():    return Enemy("Воин", 110, 18, 20, 110)
def make_war_spirit(): return Enemy("Дух войны", 150, 25, 25, 160)
def make_boss():       return Boss("Прислужник войны", 400, 35, 30, 500)


# ---------------------- ОРУЖИЕ / БРОНЯ ----------------------
WEAPONS = [
    {"name": "Ржавый меч",           "damage": 5,  "lvl": 1},
    {"name": "Железный меч",         "damage": 10, "lvl": 2},
    {"name": "Секира",               "damage": 15, "lvl": 4},
    {"name": "Стальной меч",         "damage": 20, "lvl": 6},
    {"name": "Сабля",                "damage": 25, "lvl": 8},
    {"name": "Катана",               "damage": 30, "lvl": 10},
    {"name": "Клеймора",             "damage": 35, "lvl": 12},
    {"name": "Меч из кости дракона", "damage": 45, "lvl": 14},
    {"name": "Меч войны",            "damage": 60, "lvl": 15},
]

ARMORS = [
    {"name": "Обноски",                 "armor": 0,  "lvl": 1},
    {"name": "Кожаный доспех",          "armor": 5,  "lvl": 2},
    {"name": "Кольчуга",                "armor": 10, "lvl": 4},
    {"name": "Стальной доспех",         "armor": 15, "lvl": 6},
    {"name": "Доспех стражи",           "armor": 20, "lvl": 8},
    {"name": "Солдатский доспех",       "armor": 25, "lvl": 10},
    {"name": "Капитанский доспех",      "armor": 30, "lvl": 12},
    {"name": "Доспех из чешуи дракона", "armor": 35, "lvl": 14},
    {"name": "Доспехи войны",           "armor": 45, "lvl": 15},
]


# ---------------------- ФИЧА 7: ПЕРКИ ----------------------
def choose_perk(player):
    options = ["hp", "dmg", "armor", "potion"]
    picked = random.sample(options, 2)
    labels = {
        "hp":     "+12 макс HP (и лечимся на 12)",
        "dmg":    "+2 к урону",
        "armor":  "+4% к броне",
        "potion": "+1 зелье в сумку",
    }
    print(f"\n=== ВЫБЕРИТЕ ПЕРК (уровень {player.level}) ===")
    # TODO визуал: экран с двумя карточками перков
    for i, key in enumerate(picked, 1):
        print(f"{i}. {labels[key]}")
    while True:
        ch = input("> ").strip()
        if ch in ("1", "2"):
            break
        print("Введите 1 или 2")
    pick = picked[int(ch) - 1]
    if pick == "hp":
        player.max_hp += 12
        player.hp += 12
    elif pick == "dmg":
        player.damage += 2
    elif pick == "armor":
        player.armor += 4
    elif pick == "potion":
        player.potions += 1
    print(f"Получен перк: {labels[pick]}")


# ---------------------- СПАВН ----------------------
def spawn_enemy(player):
    lvl = player.level
    pool = []
    if lvl <= 5:         pool.append(make_rat)
    if 5 <= lvl <= 7:    pool.append(make_skeleton)
    if 6 <= lvl <= 7:    pool.append(make_goblin)
    if 7 <= lvl <= 12:   pool.append(make_warrior)
    if 10 <= lvl <= 14:  pool.append(make_war_spirit)
    if not pool:
        pool.append(make_war_spirit)
    return random.choice(pool)()


# ---------------------- ФИЧА 4: КАРТОЧКИ НАГРАД ----------------------
def give_reward(player):
    better_w = [w for w in WEAPONS
                if w["lvl"] <= player.level and w["lvl"] < 15
                and w["damage"] > player.weapon["damage"]]
    better_a = [a for a in ARMORS
                if a["lvl"] <= player.level and a["lvl"] < 15
                and a["armor"] > player.armor_item["armor"]]

    cards = []
    if better_w:
        w = random.choice(better_w)
        cards.append({"type": "weapon", "data": w,
                      "label": f"Оружие: {w['name']} (+{w['damage']} урона)"})
    if better_a:
        a = random.choice(better_a)
        cards.append({"type": "armor", "data": a,
                      "label": f"Броня: {a['name']} ({a['armor']}% защиты)"})

    # добиваем карточками зелий чтобы было ровно 3
    potion_vals = [2, 3, 4]
    idx = 0
    while len(cards) < 3:
        n = potion_vals[idx % 3]
        idx += 1
        cards.append({"type": "potion", "data": n, "label": f"Зелья x{n}"})

    random.shuffle(cards)

    # TODO визуал: экран наград с 3 карточками, иконки
    print("\n=== ВЫБЕРИТЕ НАГРАДУ ===")
    for i, c in enumerate(cards, 1):
        print(f"{i}. {c['label']}")
    while True:
        ch = input("> ").strip()
        if ch in ("1", "2", "3"):
            break
        print("Введите 1, 2 или 3")
    c = cards[int(ch) - 1]
    if c["type"] == "weapon":
        player.equip_weapon(c["data"])
    elif c["type"] == "armor":
        player.equip_armor(c["data"])
    else:
        player.potions += c["data"]
        print(f"Получено зелий: {c['data']} (теперь {player.potions})")


# ---------------------- БОЙ ----------------------
def battle(player, enemy):
    print(f"\n=== {enemy.name} преграждает путь! ===")
    turn = 1
    while player.is_alive() and enemy.is_alive():
        # <-- ФИЧА 1: в начале хода враг загадывает намерение
        if enemy.next_move is None:
            enemy.choose_move()

        print(f"\n--- Ход {turn} ---")
        player.show_stats()
        print(f"ВРАГ: {enemy.name}  HP {enemy.hp}/{enemy.max_hp}  броня {enemy.armor}%")
        # <-- ФИЧА 1: показываем интент
        # TODO визуал: иконка над врагом (меч / скрещённые мечи)
        print(f"  Намерение: {enemy.intent_text()}")

        print("1. Атаковать")
        print("2. Выпить зелье")
        print("3. Защититься")
        choice = input("> ").strip()

        if choice == "1":
            player.attack(enemy)
        elif choice == "2":
            player.use_potion()
        elif choice == "3":
            player.defend()
        else:
            print("Непонятный выбор, вы растерялись")

        if enemy.is_alive():
            enemy.execute_move(player)

        # сбрасываем стойку в конце хода
        player.defending = False
        turn += 1
    return player.is_alive()


# ---------------------- КАТСЦЕНА 15 УР ----------------------
def cutscene_15(player):
    print("\n" + "=" * 55)
    print("       ВЫ ДОСТИГЛИ 15 УРОВНЯ")
    print("=" * 55)
    print("Старинная зала. Факелы горят тускло.")
    print("В центре стоит стойка для брони.")
    print("На ней: МЕЧ ВОЙНЫ и ДОСПЕХИ ВОЙНЫ.")
    print("Но чувствуете - взять можно только одно.")
    print("\nЧто возьмёте?")
    print("1. Меч войны        (+60 урона)")
    print("2. Доспехи войны    (45% защиты)")
    choice = input("> ").strip()

    if choice == "1":
        player.equip_weapon({"name": "Меч войны", "damage": 60})
        print("\nВы хватаете Меч войны. Он тяжёлый, но рука сама знает как держать.")
        print("Вы не успеваете забрать Доспехи войны -")
        print("сзади кто-то пришёл!")
    else:
        player.equip_armor({"name": "Доспехи войны", "armor": 45})
        print("\nВы накидываете Доспехи войны. Они как влитые.")
        print("Вы не успеваете забрать Меч войны -")
        print("сзади кто-то пришёл!")

    print("\nВы оборачиваетесь...")
    print("В дверях стоит ОН. Прислужник войны.")
    print("'Ты оказался достоин... но не настолько.'")
    input("\n[Нажмите Enter чтобы начать финальный бой]")


# ---------------------- ГЛАВНЫЙ ЦИКЛ ----------------------
def main():
    print("=" * 55)
    print("        ПУТЬ К ПРИСЛУЖНИКУ ВОЙНЫ")
    print("=" * 55)
    name = input("Как вас зовут? ").strip()
    player = Player(name if name else "Герой")

    boss_defeated = False
    cutscene_done = False

    while player.is_alive() and not boss_defeated:
        if player.level >= 15 and not cutscene_done:
            cutscene_15(player)
            cutscene_done = True
            boss = make_boss()
            if battle(player, boss):
                print("\n" + "=" * 55)
                print("ПОБЕДА! Прислужник войны пал на колени.")
                print("Над залой разносится тишина...")
                print("Вы победили.")
                print("=" * 55)
                boss_defeated = True
            break

        enemy = spawn_enemy(player)
        if battle(player, enemy):
            print(f"\n*** {enemy.name} повержен! ***")
            give_reward(player)
            player.gain_exp(enemy.exp_reward)
        else:
            break

    if not player.is_alive():
        print("\n" + "=" * 55)
        print("Вы пали в бою... Игра окончена.")
        print("=" * 55)
    elif boss_defeated:
        print("\nСпасибо за игру!")


if __name__ == "__main__":
    main()