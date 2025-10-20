import logging
import os
from telegram import Update, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler

# Получаем данные из переменных окружения
TOKEN = "8369809235:AAF5gKSyPMkAgyCb3a08gfjPye0dz0-zKOU"
ADMIN_CHAT_ID = 1060377514

# Проверка переменных
if not TOKEN:
    logging.error("Не установлена переменная TELEGRAM_TOKEN!")
    exit(1)
if not ADMIN_CHAT_ID:
    logging.error("Не установлена переменная ADMIN_CHAT_ID!")
    exit(1)

try:
    ADMIN_CHAT_ID = int(ADMIN_CHAT_ID)
except ValueError:
    logging.error("ADMIN_CHAT_ID должен быть числом!")
    exit(1)

# Этапы разговора
DESCRIPTION, CONTACT = range(2)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        'Здравствуйте! Это служба поддержки Охта.\n'
        'Опишите, пожалуйста, вашу проблему подробно.',
        reply_markup=ReplyKeyboardRemove()
    )
    return DESCRIPTION

async def get_description(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.message.from_user
    context.user_data['description'] = update.message.text
    context.user_data['user_name'] = user.first_name
    context.user_data['user_username'] = f"@{user.username}" if user.username else "Не указан"

    await update.message.reply_text(
        'Спасибо! Теперь укажите ваш номер телефона или имя для связи.'
    )
    return CONTACT

async def get_contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['contact'] = update.message.text

    # Формируем сообщение для админа
    admin_message = (
        "📨 *Новая заявка в IT-поддержку!*\n"
        f"👤 *От:* {context.user_data['user_name']}\n"
        f"📱 *Username:* {context.user_data['user_username']}\n"
        f"📞 *Контакт:* {context.user_data['contact']}\n"
        f"🖥️ *Описание проблемы:*\n{context.user_data['description']}"
    )

    # Отправляем сообщение админу
    await context.bot.send_message(
        chat_id=ADMIN_CHAT_ID,
        text=admin_message,
        parse_mode='Markdown'
    )

    # Подтверждаем пользователю
    await update.message.reply_text(
        'Спасибо! Ваша заявка принята. Мы свяжемся с вами в ближайшее время.',
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        'Заявка отменена. Если возникнут проблемы, вы знаете, где нас найти!',
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END

def main() -> None:
    # Создаем приложение и передаем ему токен бота
    application = Application.builder().token(TOKEN).build()

    # Обработчик диалога
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_description)],
            CONTACT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_contact)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )

    application.add_handler(conv_handler)

    # Запускаем бота
    application.run_polling()

if __name__ == '__main__':
    main()
