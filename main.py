# feedback_bot.py
import re
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.fsm.storage.memory import MemoryStorage

# ===========================
# ВАЖНО! ПРЯМО ЗДЕСЬ УКАЗАНЫ ВАШИ ДАННЫЕ
# ===========================
BOT_TOKEN = "7569437264:AAGR5vDM0VvrvSfw6UqTdTDw6WwINlmNTfk"  # Ваш токен
ADMIN_ID = 8433260016  # Ваш Telegram ID (обязательно число без кавычек)

# Инициализация
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

def escape_markdown_v2(text: str) -> str:
    """Экранирует спецсимволы для MarkdownV2"""
    if not text:
        return ""
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    return re.sub(f'([{re.escape(escape_chars)}])', r'\\\1', text)

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    welcome_text = (
        "👋 *Добро пожаловать в предложку «Подслушано Гимназия»!*\n\n"
        "⚠️ *Бот является гарантией вашей безопасности и безопасности администрации канала.*\n"
        "Ваша личная информация \\(Telegram ID, username и проч\\.\\) *не хранится* и *не передаётся* администрации канала и третьим лицам, всё что Вы отправляете в предложку публикуется в канале и ваших персональных данных не содержит!\n\n"
        "📰 Для того, чтобы ваша новость была опубликована в нашем канале отправьте её сюда\n\n"
        "🆕 Бот принимает фотографии, видеосообщения \\(кружки\\) и голосовые сообщения!"
    )
    
    keyboard = types.InlineKeyboardMarkup(
        inline_keyboard=[
            [types.InlineKeyboardButton(text="🚀 Предложить новость", callback_data="submit_news")]
        ]
    )
    
    await message.answer(welcome_text, reply_markup=keyboard, parse_mode="MarkdownV2")

@dp.callback_query(lambda c: c.data == "submit_news")
async def process_submit_news(callback_query: types.CallbackQuery):
    instruction_text = (
        "👍 *Отлично. Вы почти у цели...*\n\n"
        "💬 *Для публикации новости в канале - просто пришлите её сюда!*\n\n"
        "*Бот принимает фотографии, видеосообщения \\(кружки\\) и голосовые сообщения*"
    )
    
    await callback_query.message.answer(instruction_text, parse_mode="MarkdownV2")
    await callback_query.answer()

@dp.message()
async def handle_all_messages(message: types.Message):
    # Защита от рекурсии (админ не получает подтверждение)
    if message.from_user.id == ADMIN_ID:
        return
    
    try:
        # Подтверждение пользователю
        confirmation_text = (
            "✅ *Ваша новость отправлена на модерацию!*\n\n"
            "⏳ *Администрация проверит её в ближайшее время.*\n"
            "📬 *Вы получите уведомление, когда новость будет опубликована.*"
        )
        await message.answer(confirmation_text, parse_mode="MarkdownV2")
        
        # Формирование сообщения для админа
        username = message.from_user.username
        user_info = (
            "🥳 *Новое сообщение от пользователя!*\n"
            f"👨‍💻 *{'@' + escape_markdown_v2(username) if username else 'без username'}* | ID: *{message.from_user.id}*"
        )
        
        await bot.send_message(ADMIN_ID, user_info, parse_mode="MarkdownV2")
        
        # Обработка медиа
        if message.text:
            escaped_text = escape_markdown_v2(message.text)
            await bot.send_message(ADMIN_ID, f"*Текстовое сообщение:*\n{escaped_text}", parse_mode="MarkdownV2")
        
        if message.photo:
            photo = message.photo[-1]
            caption = "*Фотография*" if not message.caption else f"*Фотография*\n{escape_markdown_v2(message.caption)}"
            await bot.send_photo(ADMIN_ID, photo=photo.file_id, caption=caption, parse_mode="MarkdownV2")
        
        if message.voice:
            caption = "*Голосовое сообщение*" if not message.caption else f"*Голосовое сообщение*\n{escape_markdown_v2(message.caption)}"
            await bot.send_voice(ADMIN_ID, voice=message.voice.file_id, caption=caption, parse_mode="MarkdownV2")
        
        if message.video_note:
            await bot.send_video_note(ADMIN_ID, video_note=message.video_note.file_id)
            await bot.send_message(ADMIN_ID, "*Видеосообщение (кружок)*", parse_mode="MarkdownV2")
        
        if message.video:
            caption = "*Видео*" if not message.caption else f"*Видео*\n{escape_markdown_v2(message.caption)}"
            await bot.send_video(ADMIN_ID, video=message.video.file_id, caption=caption, parse_mode="MarkdownV2")
        
        if message.document:
            caption = "*Документ*" if not message.caption else f"*Документ*\n{escape_markdown_v2(message.caption)}"
            await bot.send_document(ADMIN_ID, document=message.document.file_id, caption=caption, parse_mode="MarkdownV2")
            
        if message.sticker:
            await bot.send_message(ADMIN_ID, "*Стикер*", parse_mode="MarkdownV2")
            await bot.send_sticker(ADMIN_ID, sticker=message.sticker.file_id)
            
        if message.animation:
            caption = "*Гифка*" if not message.caption else f"*Гифка*\n{escape_markdown_v2(message.caption)}"
            await bot.send_animation(ADMIN_ID, animation=message.animation.file_id, caption=caption, parse_mode="MarkdownV2")
            
    except Exception as e:
        error_msg = f"❌ Ошибка: {str(e)[:200]}"
        print(error_msg)
        
        try:
            system_info = (
                f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"💻 Система: {platform.system()}\n"
                f"🐍 Python: {sys.version.split()[0]}"
            )
            await bot.send_message(
                ADMIN_ID,
                f"⚠️ *Системная ошибка*\n`{escape_markdown_v2(str(e)[:100])}`\n\n{system_info}",
                parse_mode="MarkdownV2"
            )
        except:
            pass
        
        try:
            await message.answer(
                "⚠️ *Произошла временная ошибка. Администратор уже уведомлен.*\n"
                "Пожалуйста, попробуйте отправить новость позже.",
                parse_mode="MarkdownV2"
            )
        except:
            pass

async def main():
    print("="*50)
    print("🚀 Запуск бота обратной связи")
    print(f"📱 Бот: @{(await bot.get_me()).username}")
    print(f"🛡️ Администратор: {ADMIN_ID}")
    print(f"🔗 Тестовый URL: https://t.me/{(await bot.get_me()).username}")
    print("="*50)
    print("✅ Бот запущен и готов к работе!")
    print("ℹ️ Для остановки нажмите CTRL+C")
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Бот остановлен пользователем")
    except Exception as e:
        print(f"❌ Критическая ошибка: {str(e)}")
        print("Проверьте правильность BOT_TOKEN и ADMIN_ID")
        exit(1)
