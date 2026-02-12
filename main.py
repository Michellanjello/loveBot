from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import os

# ================ КОНФИГУРАЦИЯ ================
TOKEN = os.environ['BOT_TOKEN']

# ================ FILE ID ИЗ TELEGRAM ================
# СЮДА ВСТАВЛЯЙТЕ ВАШИ FILE ID (ТОЛЬКО 2 ЗНАЧЕНИЯ!)
IMAGES = {
    "img1": ("AgACAgIAAxkBAAMbaY3c6QPCYboHh0j1tNlMPuiAeccAAi8RaxuMdXBI35BM0tlr0oABAAMCAAN5AAM6BA", "photo"),  # (file_id, тип)
    "img2": ("CgACAgIAAxkBAAMfaY3dQOz_Mu7qU4Qi-QcpFm2Z4TkAAt2TAAKlfHBIzWABSg-0qmE6BA", "animation"),
    "img3": ("AgACAgIAAxkBAAMiaY3dRzIhqeyRGydz2qmKTC5hPloAAi0RaxuMdXBIEKiRy27AuqABAAMCAAN5AAM6BA", "photo"),
}

# ================ СЦЕНАРИЙ ================
SCENARIO = {
    "start": {
        "text": "✨ Привет! Это послание, которое я готовил специально для тебя...",
        "media": "img1",
        "buttons": [
            ("💌 Что это?", "step2"),
            ("🎁 Открыть", "step2")
        ]
    },
    
    "step2": {
        "text": "Чтобы открыть конверт, ответь на вопрос: Какой твой любимый цвет?",
        "buttons": [
            ("💙 Синий", "step3_blue"),
            ("💗 Розовый", "step3_pink"),
            ("💜 Фиолетовый", "step3_violet"),
            ("💛 Золотой", "step3_gold")
        ]
    },
    
    "step3_blue": {
        "text": "Синий — как небо в тот день, когда мы познакомились. Ты помнишь?",
        "buttons": [
            ("🌙 Да, помню...", "step4"),
            ("🫣 Расскажи ещё", "step4")
        ]
    },
    
    "step3_pink": {
        "text": "Розовый — как закат, под которым мы гуляли. Это был особенный вечер...",
        "buttons": [
            ("✨ Это было красиво", "step4"),
            ("💫 Хочу повторить", "step4")
        ]
    },
    
    "step3_violet": {
        "text": "Фиолетовый — загадочный, как ты. Мне нравится разгадывать тебя ❤️",
        "buttons": [
            ("😊 Продолжай", "step4"),
            ("🤔 Что дальше?", "step4")
        ]
    },
    
    "step3_gold": {
        "text": "Золотой — драгоценный, как моменты, проведённые с тобой.",
        "buttons": [
            ("❤️ Это мило", "step4"),
            ("🥰 Спасибо", "step4")
        ]
    },
    
    "step4": {
        "text": "А теперь — самое главное. Это стихотворение только для тебя...",
        "media": "img2",
        "buttons": [
            ("📜 Прочитать", "step5")
        ]
    },
    
    "step5": {
        "text": "✨ ТВОЁ СТИХОТВОРЕНИЕ ✨\n\n"
                "Твои глаза — два океана,\n"
                "В которых тону без следа.\n"
                "Твой смех — как утро тумана,\n"
                "С тобой я счастлив всегда.\n\n"
                "❤️ Только для тебя ❤️",
        "buttons": [
            ("💝 Сохранить в сердце", "final")
        ]
    },
    
    "final": {
        "text": "Спасибо, что прошла этот маленький квест. "
                "Это стихотворение навсегда твоё. 🌹\n\n"
                "P.S. Ты — лучшее, что со мной случалось.",
        "buttons": []
    }
}

# ================ КОД БОТА ================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало диалога"""
    print("✅ Получена команда /start")
    await send_step(update, context, "start")

async def send_step(update, context, step_name):
    """Отправка шага"""
    try:
        step = SCENARIO[step_name]
        chat_id = update.effective_chat.id
        
        # Отправляем медиа по file_id
        if "media" in step:
            media_key = step["media"]
            file_id, media_type = IMAGES[media_key]
            
            if media_type == "photo":
                await context.bot.send_photo(
                    chat_id=chat_id,
                    photo=file_id,
                    caption=step["text"]
                )
            elif media_type == "animation":
                await context.bot.send_animation(
                    chat_id=chat_id,
                    animation=file_id,
                    caption=step["text"]
                )
        else:
            await context.bot.send_message(
                chat_id=chat_id,
                text=step["text"]
            )
        
        # Отправляем кнопки
        if step.get("buttons"):
            keyboard = []
            for btn_text, btn_next in step["buttons"]:
                keyboard.append([InlineKeyboardButton(btn_text, callback_data=btn_next)])
            
            await context.bot.send_message(
                chat_id=chat_id,
                text="👇 Выбери действие:",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            
    except KeyError as e:
        print(f"❌ Ошибка: ключ {e} не найден в SCENARIO или IMAGES")
    except ValueError as e:
        print(f"❌ Ошибка распаковки: {e}")
        print(f"   Проверь формат IMAGES[{media_key}] - должно быть (file_id, тип)")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка кнопок"""
    query = update.callback_query
    await query.answer()
    print(f"✅ Нажата кнопка: {query.data}")
    await send_step(update, context, query.data)

def main():
    """Запуск"""
    print("🚀 Запуск бота с file_id...")
    
    # Проверяем структуру IMAGES
    for key, value in IMAGES.items():
        if not isinstance(value, tuple) or len(value) != 2:
            print(f"❌ Ошибка в IMAGES[{key}]: должно быть кортежем из 2 элементов")
            print(f"   Сейчас: {value}")
            return
        print(f"✅ {key}: {value[1]} - OK")
    
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    
    print("✨ Бот запущен и готов к работе!")
    app.run_polling()

if __name__ == "__main__":
    main()
