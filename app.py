# -*- coding: utf-8 -*-
"""
Генератор постов для социальных сетей на основе карточки товара.
Flask-приложение, запускается локально.
Поддерживает: генерацию постов, публикацию ВКонтакте,
отложенные посты и избранное.
"""

import json
import os
import random
import re
import threading
import time
from datetime import datetime
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# ============================================================
# ПУТИ К ФАЙЛАМ ДАННЫХ (JSON вместо базы данных)
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VK_CONFIG_PATH = os.path.join(BASE_DIR, "vk_config.json")
FAVORITES_PATH = os.path.join(BASE_DIR, "favorites.json")
SCHEDULED_PATH = os.path.join(BASE_DIR, "scheduled.json")


# ============================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ДЛЯ РАБОТЫ С JSON-ФАЙЛАМИ
# ============================================================

def load_json(filepath, default=None):
    """Загружает данные из JSON-файла. Если файла нет — возвращает default."""
    if default is None:
        default = []
    if not os.path.exists(filepath):
        return default
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return default


def save_json(filepath, data):
    """Сохраняет данные в JSON-файл."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_vk_config():
    """Загружает конфигурацию ВКонтакте (токен и ID группы)."""
    config = load_json(VK_CONFIG_PATH, {})
    return {
        "access_token": config.get("access_token", ""),
        "group_id": config.get("group_id", ""),
    }


# ============================================================
# НАСТРОЙКИ ГОЛОСА (VOICE)
# См. файл voice.md для детального описания.
# ============================================================

EMOJI_COUNTS = {
    "expert": 2,
    "friendly": 4,
    "short": 2,
    "humor": 5,
}

EMOJI_SETS = {
    "product": ["📦", "🛍️", "🎁", "💎", "⭐", "✨"],
    "price": ["💰", "💸", "🏷️", "💵", "🔥"],
    "action": ["👉", "👇", "🚀", "💫", "🎯"],
    "friendly_extra": ["😊", "💛", "🤗", "💕", "😍"],
    "humor_extra": ["😂", "🤣", "😎", "🤪", "💅", "🙌"],
}


# ============================================================
# ГЕНЕРАЦИЯ ПОСТА
# ============================================================

def generate_post(name, description, price, tone):
    """
    Главная функция генерации поста.
    Принимает: название, описание, цену и тон.
    Возвращает: словарь с полями готового поста.
    """

    # --- Заголовок ---
    if tone == "expert":
        title = f"Обзор: {name}"
    elif tone == "friendly":
        title = f"Смотри, что у нас есть — {name}! 👀"
    elif tone == "short":
        title = name
    elif tone == "humor":
        title = f"Осторожно, {name} — вызывает зависимость 😏"
    else:
        title = name

    # --- Вступление ---
    if tone == "expert":
        intro = description
        if price:
            intro += f"\nЦена: {price}."
    elif tone == "friendly":
        friendly_phrases = [
            f"Хочу рассказать тебе про {name}. ",
            f"Кстати, у нас появился {name} — штука классная! ",
            f"Знакомься, это {name} — точно стоит внимания. ",
        ]
        intro = random.choice(friendly_phrases) + description.lower()
        intro = intro[0].upper() + intro[1:]
        if price:
            intro += f"\nЦена приятная — всего {price} 😉"
    elif tone == "short":
        intro = description
        if price:
            intro = f"{price} — {description}"
    elif tone == "humor":
        humor_openers = [
            f"Если ты ещё не знаешь, что такое {name}, — самое время узнать 😄",
            f"{name} — вещь, без которой ты жил зря 🤷",
            f"Спойлер: {name} — это то, что тебе нужно прямо сейчас 😎",
        ]
        intro = random.choice(humor_openers) + " " + description.lower()
        if price:
            intro += f"\nА цена — {price}. Меньше, чем нервных клеток 💸"
    else:
        intro = description

    # --- Призыв к действию (CTA) ---
    if tone == "expert":
        cta = "Перейдите по ссылке для оформления заказа."
    elif tone == "friendly":
        cta_options = [
            "Загляни по ссылке — не пожалеешь!",
            "Жми на ссылку и забирай себе!",
            "Переходи по ссылке, расскажу всё подробнее 👇",
        ]
        cta = random.choice(cta_options)
    elif tone == "short":
        cta = "Ссылка в описании. 👉"
    elif tone == "humor":
        cta_options = [
            "Не благодари — просто переходи по ссылке 😎",
            "Ты ещё тут? Бегом по ссылке! 🏃",
            "Жми ссылку, пока товар не убежал 🏃‍♂️💨",
        ]
        cta = random.choice(cta_options)
    else:
        cta = "Перейдите по ссылке."

    # --- Хештеги ---
    clean_name = re.sub(r'[^\w\s]', '', name).lower()
    words = clean_name.split()
    hashtags = [f"#{w}" for w in words if len(w) > 2]
    hashtags.append("#товар")
    hashtags.append("#покупка")
    if tone == "expert":
        hashtags.append("#обзор")
    elif tone == "friendly":
        hashtags.append("#рекомендую")
    elif tone == "short":
        hashtags.append("#коротко")
    elif tone == "humor":
        hashtags.append("#юмор")
        hashtags.append("#musthave")

    # --- Эмодзи ---
    emoji_count = EMOJI_COUNTS.get(tone, 3)
    emojis = []
    emojis.append(random.choice(EMOJI_SETS["product"]))
    if price:
        emojis.append(random.choice(EMOJI_SETS["price"]))
    emojis.append(random.choice(EMOJI_SETS["action"]))
    if tone == "friendly":
        emojis.append(random.choice(EMOJI_SETS["friendly_extra"]))
    elif tone == "humor":
        emojis.append(random.choice(EMOJI_SETS["humor_extra"]))
        emojis.append(random.choice(EMOJI_SETS["humor_extra"]))
    emojis = emojis[:emoji_count]

    # --- Собираем финальный пост ---
    post_parts = []
    post_parts.append(title)
    post_parts.append("")
    post_parts.append(" ".join(emojis))
    post_parts.append("")
    post_parts.append(intro)
    post_parts.append("")
    post_parts.append(cta)
    post_parts.append("")
    post_parts.append(" ".join(hashtags))

    full_post = "\n".join(post_parts)

    return {
        "title": title,
        "intro": intro,
        "cta": cta,
        "hashtags": " ".join(hashtags),
        "emojis": " ".join(emojis),
        "full_post": full_post,
    }


# ============================================================
# ПУБЛИКАЦИЯ В КОНТАКТЕ (VK API)
# ============================================================

def publish_to_vk(post_text, schedule_time=None):
    """
    Отправляет пост в сообщество ВКонтакте через API.
    Если schedule_time задан — пост будет отложенным.
    Возвращает: (success: bool, message: str, post_id: int или None)
    """
    import requests  # импортируем здесь, чтобы не ломать запуск без requests

    config = load_vk_config()
    access_token = config["access_token"]
    group_id = config["group_id"]

    if not access_token or not group_id:
        return False, "Не настроены access_token или group_id. См. vk_config.json.", None

    url = "https://api.vk.com/method/wall.post"
    params = {
        "owner_id": f"-{group_id}",  # минус для сообщества
        "message": post_text,
        "access_token": access_token,
        "v": "5.199",  # версия API
    }

    # Если указано время — делаем отложенный пост
    if schedule_time:
        params["publish_date"] = int(schedule_time.timestamp())

    try:
        response = requests.post(url, data=params, timeout=10)
        data = response.json()

        if "response" in data:
            post_id = data["response"].get("post_id")
            if schedule_time:
                return True, f"Отложенный пост создан (ID: {post_id}). Публикация: {schedule_time.strftime('%d.%m.%Y %H:%M')}.", post_id
            else:
                return True, f"Пост опубликован! ID поста: {post_id}.", post_id
        elif "error" in data:
            error_msg = data["error"].get("error_msg", "Неизвестная ошибка VK API")
            return False, f"Ошибка VK: {error_msg}", None
        else:
            return False, f"Неожиданный ответ от VK: {data}", None

    except requests.exceptions.RequestException as e:
        return False, f"Ошибка сети: {e}", None


# ============================================================
# ФОНОВЫЙ ПЛАНИРОВЩИК ОТЛОЖЕННЫХ ПОСТОВ
# Проверяет scheduled.json каждую минуту и публикует посты,
# время которых наступило.
# ============================================================

def scheduler_loop():
    """Фоновый поток, который публикует отложенные посты по расписанию."""
    while True:
        try:
            scheduled = load_json(SCHEDULED_PATH, [])
            now = time.time()
            updated = []

            for post in scheduled:
                if post.get("publish_timestamp", 0) <= now:
                    # Время пришло — публикуем
                    success, msg, post_id = publish_to_vk(post["full_post"])
                    post["status"] = "published" if success else "failed"
                    post["published_at"] = datetime.now().isoformat()
                    post["vk_message"] = msg
                    post["vk_post_id"] = post_id
                    # Перемещаем в опубликованные (оставляем в истории)
                    updated.append(post)
                else:
                    # Ещё не время
                    updated.append(post)

            save_json(SCHEDULED_PATH, updated)
        except Exception as e:
            print(f"[Scheduler error] {e}")

        time.sleep(60)  # проверяем каждую минуту


# Запускаем планировщик в отдельном потоке при старте
scheduler_thread = threading.Thread(target=scheduler_loop, daemon=True)
scheduler_thread.start()


# ============================================================
# МАРШРУТЫ (ROUTES)
# ============================================================

@app.route("/")
def index():
    """Главная страница с формой ввода данных товара."""
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    """Генерация поста по данным товара."""
    data = request.get_json()

    name = data.get("name", "").strip()
    description = data.get("description", "").strip()
    price = data.get("price", "").strip()
    tone = data.get("tone", "friendly")

    if not description:
        return jsonify({
            "error": "Пожалуйста, заполните поле «Описание товара»."
        }), 400

    result = generate_post(name, description, price, tone)
    return jsonify(result)


# --- Публикация в ВКонтакте ---

@app.route("/vk/publish-now", methods=["POST"])
def vk_publish_now():
    """Опубликовать пост в ВК прямо сейчас."""
    data = request.get_json()
    post_text = data.get("post_text", "").strip()

    if not post_text:
        return jsonify({"error": "Текст поста пустой."}), 400

    success, message, post_id = publish_to_vk(post_text)
    return jsonify({
        "success": success,
        "message": message,
        "post_id": post_id,
    })


@app.route("/vk/schedule", methods=["POST"])
def vk_schedule():
    """Создать отложенный пост в ВК."""
    data = request.get_json()
    post_text = data.get("post_text", "").strip()
    schedule_datetime = data.get("schedule_datetime", "").strip()

    if not post_text:
        return jsonify({"error": "Текст поста пустой."}), 400
    if not schedule_datetime:
        return jsonify({"error": "Не указано время публикации."}), 400

    # Парсим время (формат: YYYY-MM-DDTHH:MM)
    try:
        schedule_time = datetime.strptime(schedule_datetime, "%Y-%m-%dT%H:%M")
    except ValueError:
        return jsonify({"error": "Неверный формат времени. Используйте ГГГГ-ММ-ДД ЧЧ:ММ."}), 400

    if schedule_time <= datetime.now():
        return jsonify({"error": "Время публикации должно быть в будущем."}), 400

    # Публикуем через VK API с параметром publish_date
    success, message, post_id = publish_to_vk(post_text, schedule_time)

    # Сохраняем в локальный список отложенных постов
    scheduled = load_json(SCHEDULED_PATH, [])
    scheduled.append({
        "id": len(scheduled) + 1,
        "full_post": post_text,
        "schedule_time": schedule_time.isoformat(),
        "publish_timestamp": int(schedule_time.timestamp()),
        "status": "scheduled",
        "created_at": datetime.now().isoformat(),
        "vk_message": message,
        "vk_post_id": post_id,
    })
    save_json(SCHEDULED_PATH, scheduled)

    return jsonify({
        "success": success,
        "message": message,
        "post_id": post_id,
        "schedule_time": schedule_time.strftime("%d.%m.%Y %H:%M"),
    })


# --- Избранное ---

@app.route("/favorites", methods=["GET"])
def get_favorites():
    """Получить список избранных постов."""
    favorites = load_json(FAVORITES_PATH, [])
    return jsonify(favorites)


@app.route("/favorites", methods=["POST"])
def add_favorite():
    """Добавить пост в избранное."""
    data = request.get_json()
    post_text = data.get("post_text", "").strip()

    if not post_text:
        return jsonify({"error": "Текст поста пустой."}), 400

    favorites = load_json(FAVORITES_PATH, [])
    new_id = len(favorites) + 1
    favorites.append({
        "id": new_id,
        "full_post": post_text,
        "created_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
    })
    save_json(FAVORITES_PATH, favorites)

    return jsonify({
        "success": True,
        "message": "Пост добавлен в избранное.",
        "id": new_id,
    })


@app.route("/favorites/<int:post_id>", methods=["DELETE"])
def delete_favorite(post_id):
    """Удалить пост из избранного."""
    favorites = load_json(FAVORITES_PATH, [])
    favorites = [f for f in favorites if f.get("id") != post_id]
    save_json(FAVORITES_PATH, favorites)
    return jsonify({"success": True, "message": "Пост удалён из избранного."})


# --- Отложенные посты (локальный список) ---

@app.route("/scheduled", methods=["GET"])
def get_scheduled():
    """Получить список отложенных постов."""
    scheduled = load_json(SCHEDULED_PATH, [])
    return jsonify(scheduled)


@app.route("/scheduled/<int:post_id>", methods=["DELETE"])
def delete_scheduled(post_id):
    """Удалить отложенный пост."""
    scheduled = load_json(SCHEDULED_PATH, [])
    scheduled = [s for s in scheduled if s.get("id") != post_id]
    save_json(SCHEDULED_PATH, scheduled)
    return jsonify({"success": True, "message": "Отложенный пост удалён."})


# ============================================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ============================================================
if __name__ == "__main__":
    # Запуск локального сервера
    # Откройте в браузере: 
    app.run(debug=True, host="127.0.0.1", port=5000)
