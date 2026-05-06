# -*- coding: utf-8 -*-
"""
Генератор постов для социальных сетей на основе карточки товара.
Flask-приложение, запускается локально. Без API и баз данных.
"""

import random
import re
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


# ============================================================
# НАСТРОЙКИ ГОЛОСА (VOICE) — редактируйте под свои нужды
# Здесь задаются общие параметры генерации постов.
# Также см. файл voice.md для детального описания.
# ============================================================

# Количество эмодзи для каждого тона
EMOJI_COUNTS = {
    "expert": 2,      # экспертный — сдержанно
    "friendly": 4,    # дружелюбный — побольше
    "short": 2,       # короткий — минимум
    "humor": 5,       # с юмором — щедро
}

# Доступные наборы эмодзи по категориям
EMOJI_SETS = {
    "product": ["📦", "🛍️", "🎁", "💎", "⭐", "✨"],
    "price": ["💰", "💸", "🏷️", "💵", "🔥"],
    "action": ["👉", "👇", "🚀", "💫", "🎯"],
    "friendly_extra": ["😊", "💛", "🤗", "💕", "😍"],
    "humor_extra": ["😂", "🤣", "😎", "🤪", "💅", "🙌"],
}


# ============================================================
# ШАБЛОНЫ ПОСТОВ ПО ТОНАМ
# Каждый тон — это набор правил для формирования заголовка,
# вступления, призыва к действию (CTA) и хештегов.
# ============================================================

def generate_post(name, description, price, tone):
    """
    Главная функция генерации поста.
    Принимает: название, описание, цену и тон.
    Возвращает: словарь с полями готового поста.
    """

    # --- Заголовок ---
    # Стиль заголовка зависит от выбранного тона
    if tone == "expert":
        title = f"Обзор: {name}"
    elif tone == "friendly":
        title = f"Смотри, что у нас есть — {name}! 👀"
    elif tone == "short":
        title = name
    elif tone == "humor":
        title = f"Осторожно, {name} — вызывает зависимость 😏"
    else:
        title = name  # fallback по умолчанию

    # --- Вступление ---
    # Формируется из описания товара с учётом тона
    if tone == "expert":
        intro = description
        # Экспертный тон: сухо, по фактам
        if price:
            intro += f"\nЦена: {price}."
    elif tone == "friendly":
        # Дружелюбный: обращаемся на «ты», добавляем теплоты
        friendly_phrases = [
            f"Хочу рассказать тебе про {name}. ",
            f"Кстати, у нас появился {name} — штука классная! ",
            f"Знакомься, это {name} — точно стоит внимания. ",
        ]
        intro = random.choice(friendly_phrases) + description.lower()
        # Делаем первое слово заглавным после фразы
        intro = intro[0].upper() + intro[1:]
        if price:
            intro += f"\nЦена приятная — всего {price} 😉"
    elif tone == "short":
        # Короткий: только суть, минимум слов
        intro = description
        if price:
            intro = f"{price} — {description}"
    elif tone == "humor":
        # С юмором: лёгкий, неформальный стиль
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
    # Генерируются из названия товара
    # Убираем спецсимволы, делаем lowercase
    clean_name = re.sub(r'[^\w\s]', '', name).lower()
    words = clean_name.split()
    hashtags = [f"#{w}" for w in words if len(w) > 2]
    # Добавляем общие теги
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
    # Подбираем нужное количество эмодзи по тону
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
    # Обрезаем до нужного количества
    emojis = emojis[:emoji_count]

    # --- Собираем финальный пост ---
    # Формат: заголовок, эмодзи, вступление, CTA, хештеги
    post_parts = []
    post_parts.append(title)
    post_parts.append("")  # пустая строка для разделения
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
# МАРШРУТЫ (ROUTES)
# ============================================================

@app.route("/")
def index():
    """Главная страница с формой ввода данных товара."""
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    """
    Обработка формы: принимает данные товара и тон,
    вызывает генерацию поста и возвращает результат.
    """
    data = request.get_json()

    name = data.get("name", "").strip()
    description = data.get("description", "").strip()
    price = data.get("price", "").strip()
    tone = data.get("tone", "friendly")

    # --- Проверка: описание обязательно ---
    if not description:
        return jsonify({
            "error": "Пожалуйста, заполните поле «Описание товара»."
        }), 400

    # Генерируем пост
    result = generate_post(name, description, price, tone)
    return jsonify(result)


# ============================================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ============================================================
if __name__ == "__main__":
    # Запуск локального сервера
    # Откройте в браузере: http://127.0.0.1:5000
    app.run(debug=True, host="127.0.0.1", port=5000)
