import tkinter as tk
from tkinter import messagebox
import threading
import time
import requests
from io import BytesIO
from PIL import Image, ImageTk, ImageDraw
import pygame
import os

# --- НАСТРОЙКА ЗВУКА ---
pygame.mixer.init()


def play_music():
    """Фоновая музыка"""
    try:
        pygame.mixer.music.load("sounds/fon.mp3")

        # Устанавливаем громкость фоновой музыки на 30%
        pygame.mixer.music.set_volume(0.3)

        pygame.mixer.music.play(-1)  # -1 для бесконечного повтора
    except Exception:
        print("⚠️ Музыка не найдена (sounds/noir_music.mp3)")
        pass


def play_click():
    """Звук клика (или дождя)"""
    try:
        sound = pygame.mixer.Sound("sounds/dojd.mp3")

        # Устанавливаем громкость: 0.2 — это 20% от максимума
        # Вы можете менять это число от 0.0 до 1.0
        sound.set_volume(0.2)

        sound.play()
    except Exception as e:
        print(f"Ошибка воспроизведения: {e}")

# --- НАДЁЖНАЯ ЗАГРУЗКА ФОНОВ ---


def load_image(keyword, filename):
    """Загружает или создаёт фон (использует picsum.photos, чтобы всегда получить картинку)."""
    if not os.path.exists("images"):
        os.makedirs("images")

    filepath = f"images/{filename}.jpg"
    if os.path.exists(filepath):
        return filepath

    url = f"https://picsum.photos/1280/720?random={keyword.replace(' ', '_')}"
    print(f"🔎 Загружаю фон: {keyword}...")

    try:
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            img = Image.open(BytesIO(r.content))
            img.save(filepath)
            print(f"✅ Фон сохранён: {filepath}")
            return filepath
        else:
            raise ValueError("Ответ не является изображением")
    except Exception as e:
        print(f"⚠️ Не удалось загрузить фон для {filename}: {e}")
        img = Image.new("RGB", (1280, 720), (30, 30, 30))
        draw = ImageDraw.Draw(img)
        draw.text((40, 40), f"Фон: {keyword}", fill=(200, 200, 200))
        img.save(filepath)
        return filepath


# --- СЦЕНЫ ИГРЫ ---
scenes = {
    "start": {
        "text": "— ТАЙНА НАБЕРЕЖНОЙ —",
        "choices": [
            ("Начать игру", "start2"),
            ("Выйти", "exit"),
        ],
        "bg": load_image("city night rain detective", "start")
    },
    "start2": {
        "text": "Поздний вечер. Дождь стучит по окнам. Вы — частный детектив Алекс Рейн. На телефоне мигает вызов от полиции.",
        "choices": [
            ("Поехать на место преступления", "crime_scene", ),
            ("Игнорировать звонок и лечь спать", "sleep"),
        ],
        "bg": load_image("city night rain detective", "start2")

    },
    "sleep": {
        "text": "Вы решили остаться дома. Утром в новостях: 'Неизвестный убийца скрылся с места преступления'.",
        "choices": [("Начать заново", "start")],
        "bg": load_image("bedroom night noir", "sleep")
    },
    "crime_scene": {
        "text": "Вы прибываете на набережную. Полицейские лениво курят. На асфальте лежит тело мужчины в плаще.",
        "choices": [
            ("Осмотреть тело", "inspect_body"),
            ("Поговорить с офицером", "talk_officer")
        ],
        "bg": load_image("river night police", "crime_scene")
    },
    "inspect_body": {
        "text": "На шее следы удушения. В руке обрывок визитки — буквы 'А.Б.'. Кажется, кто-то хотел уничтожить улики.",
        "choices": [
            ("Осмотреть место вокруг", "search_area"),
            ("Спросить офицера про визитку", "ask_card")
        ],
        "bg": load_image("crime scene closeup noir", "body")
    },
    "talk_officer": {
        "text": "Офицер Ким: 'Этот журналист копал под кого-то важного. Перед смертью он часто бывал в баре «Атланта».'",
        "choices": [
            ("Поехать в бар «Атланта»", "bar"),
            ("Осмотреть тело", "inspect_body")
        ],
        "bg": load_image("police officer noir", "officer")
    },
    "ask_card": {
        "text": "Ким говорит: 'А.Б.? Это, похоже, Артур Белкин — владелец бара «Атланта».'",
        "choices": [
            ("Отправиться в бар «Атланта»", "bar"),
            ("Осмотреть место вокруг", "search_area")
        ],
        "bg": load_image("business card noir", "card")
    },
    "search_area": {
        "text": "Вы находите следы шин. Кто-то уезжал в спешке. Колеи ведут в сторону центра.",
        "choices": [
            ("Поехать в бар «Атланта»", "bar")
        ],
        "bg": load_image("street night noir", "tracks")
    },
    "bar": {
        "text": "Бар «Атланта» пахнет виски и усталостью. Бармен смотрит на вас настороженно.",
        "choices": [
            ("Поговорить с барменом", "talk_barman"),
            ("Осмотреть бар", "look_bar")
        ],
        "bg": load_image("bar noir", "bar")
    },
    "talk_barman": {
        "text": "Бармен: 'Я ничего не знаю! Хотя... вчера он спорил с Артуром Белкиным.'",
        "choices": [
            ("Потребовать рассказать всё", "pressure_barman"),
            ("Осмотреть бар", "look_bar")
        ],
        "bg": load_image("barman noir", "barman")
    },
    "pressure_barman": {
        "text": "Бармен дрожит: 'Да, они ругались. Артур ушёл, а журналист пошёл за ним. Больше я его не видел…'",
        "choices": [
            ("Поехать к Артуру Белкину домой", "arthur_home"),
            ("Осмотреть бар", "look_bar")
        ],
        "bg": load_image("interrogation noir", "pressure")
    },
    "look_bar": {
        "text": "На стойке — та самая визитка с инициалами 'А.Б.'. Теперь сомнений нет.",
        "choices": [
            ("Ехать к Артуру Белкину домой", "arthur_home")
        ],
        "bg": load_image("bar counter noir", "barcard")
    },
    "arthur_home": {
        "text": "Вы находите Артура в роскошной квартире. Он шепчет: 'Я не хотел... это была самооборона!'",
        "choices": [
            ("Арестовать Артура", "ending_guilty"),
            ("Поверить ему", "ending_innocent")
        ],
        "bg": load_image("apartment night noir", "arthur")
    },
    "ending_guilty": {
        "text": "Вы арестовали Артура. Город снова спокоен, но дождь всё так же стучит по крышам.",
        "choices": [("Сыграть снова", "start")],
        "bg": load_image("city rain noir", "guilty")
    },
    "ending_innocent": {
        "text": "Вы поверили Артуру. Через день нашли новое тело. Возможно, вы ошиблись...",
        "choices": [("Сыграть снова", "start")],
        "bg": load_image("dark alley noir", "innocent")
    }
}

# --- КЛАСС ИГРЫ ---


class DetectiveGame:
    def __init__(self, root):
        self.root = root
        self.root.title("🕵️ Тайна набережной")
        self.root.geometry("900x600")
        self.root.resizable(False, False)
        self.current_scene = "start"

        self.bg_label = tk.Label(root)
        self.bg_label.pack(fill=tk.BOTH, expand=True)

        # --- без прозрачности ---
        self.text_label = tk.Label(
            root,
            text="",
            wraplength=800,
            justify="left",
            font=("Consolas", 14),
            bg="#111111",
            fg="#F0F0F0",
            bd=3,
            relief="ridge"
        )
        self.text_label.place(relx=0.5, rely=0.83,
                              anchor="center", width=860, height=80)

        self.buttons_frame = tk.Frame(root, bg="#111111", bd=2, relief="ridge")
        self.buttons_frame.place(relx=0.5, rely=0.95, anchor="center")

        play_music()
        self.load_scene(self.current_scene)

    def type_text(self, full_text):
        """Эффект машинописного текста"""
        self.text_label.configure(text="")

        def run():
            for char in full_text:
                current_text = self.text_label.cget("text")
                self.text_label.config(text=current_text + char)
                time.sleep(0.05)
            play_click()
        threading.Thread(target=run, daemon=True).start()

    def load_scene(self, scene_name):
        # ПРОВЕРКА НА ВЫХОД С ПОДТВЕРЖДЕНИЕМ
        if scene_name == "exit":
            # show_confirm вернет True, если нажато "Да"
            confirm = messagebox.askyesno(
                "Выход", "Вы действительно хотите покинуть игру?")
            if confirm:
                print("👋 Игра закрывается...")
                self.root.destroy()
            return
        play_click()
        scene = scenes[scene_name]
        # ПРОВЕРКА ДЛЯ КРАСИВОГО ЗАГОЛОВКА
        if scene_name == "start":
            # Делаем шрифт крупным, жирным и меняем цвет на золотистый или белый
            self.text_label.configure(
                font=("Georgia", 28, "bold italic"),
                fg="#E0E0E0",
                justify="center"
            )
        else:
            # Возвращаем стандартный "печатный" шрифт для игры
            self.text_label.configure(
                font=("Consolas", 14),
                fg="#F0F0F0",
                justify="left"
            )

        self.current_scene = scene_name

        # фон
        try:
            img = Image.open(scene["bg"])
            img = img.resize((900, 600))
            bg = ImageTk.PhotoImage(img)
            self.bg_label.configure(image=bg)
            self.bg_label.image = bg
        except Exception:
            self.bg_label.configure(bg="black")

        # текст с эффектом
        self.type_text(scene["text"])

        # кнопки
        for widget in self.buttons_frame.winfo_children():
            widget.destroy()

        for choice_text, next_scene in scene["choices"]:
            btn = tk.Button(self.buttons_frame, text=choice_text, font=("Arial", 11, "bold"),
                            command=lambda ns=next_scene: self.load_scene(ns))
            btn.pack(side=tk.LEFT, padx=10, pady=10)


# --- ЗАПУСК ---
if __name__ == "__main__":
    root = tk.Tk()
    game = DetectiveGame(root)
    root.mainloop()
