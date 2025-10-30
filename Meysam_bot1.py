import os
import random
import logging
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Dictionary to store game state for each user
# key: user_id, value: { 'secret_number': int, 'attempts': int }
user_games = {}

# --- Helper Functions ---
def start_new_game(user_id: int, min_val: int = 1, max_val: int = 100):
    """Starts a new game for a user."""
    secret_number = random.randint(min_val, max_val)
    user_games[user_id] = {
        'secret_number': secret_number,
        'attempts': 0,
        'min_val': min_val,
        'max_val': max_val
    }
    logger.info(f"New game started for user {user_id}. Number is {secret_number} in range [{min_val}-{max_val}].")

# --- Command Handlers ---
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a welcome message when the /start command is issued."""
    user = update.effective_user
    welcome_message = (
        f"سلام {user.mention_html('کاربر عزیز')}!\n\n"
        "به ربات «حدس عدد» خوش اومدی.\n\n"
        "برای شروع یک بازی جدید، دستور /newgame رو بزن.\n"
        "عدد بین ۱ تا ۱۰۰ انتخاب می‌شه.\n\n"
        "می‌تونی محدوده رو هم خودت مشخص کنی، مثلاً: `/newgame 1 500`"
    )
    await update.message.reply_html(welcome_message)

async def new_game_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Starts a new game of guess the number."""
    user_id = update.effective_user.id
    args = context.args

    min_val, max_val = 1, 100 # Default range

    try:
        if len(args) == 2:
            min_val = int(args[0])
            max_val = int(args[1])
            if min_val >= max_val:
                await update.message.reply_text("عدد شروع باید از عدد پایان کوچکتر باشه. لطفاً دوباره امتحان کن.")
                return
    except (ValueError, IndexError):
        # Ignore if arguments are not valid integers, use default range
        pass
    
    start_new_game(user_id, min_val, max_val)
    await update.message.reply_text(f"یک بازی جدید شروع شد! من یک عدد بین {min_val} و {max_val} انتخاب کردم. حدست رو بگو!")

async def handle_guess(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles the user's guess."""
    user_id = update.effective_user.id

    if user_id not in user_games:
        await update.message.reply_text("هنوز بازی‌ای رو شروع نکردی! لطفاً اول دستور /newgame رو بزن.")
        return

    try:
        guess = int(update.message.text)
    except ValueError:
        await update.message.reply_text("لطفاً فقط عدد ارسال کن.")
        return

    game = user_games[user_id]
    secret_number = game['secret_number']
    game['attempts'] += 1

    if guess < secret_number:
        await update.message.reply_text("برو بالاتر! ⬆️")
    elif guess > secret_number:
        await update.message.reply_text("بیا پایین‌تر! ⬇️")
    else:
        attempts = game['attempts']
        reply_message = (
            f"🎉 **درسته! خودشه!** 🎉\n\n"
            f"آفرین میثم، تو بعد از **{attempts} تلاش** عدد **{secret_number}** رو پیدا کردی.\n\n"
            "برای یک بازی جدید، دستور /newgame رو بزن."
        )
        await update.message.reply_text(reply_message, parse_mode='Markdown')
        # End the game by removing the user's data
        del user_games[user_id]

def main() -> None:
    """Start the bot."""
    # Get the token from environment variables
    # This is the secure way to handle your token
    token = os.getenv("TELEGRAM_TOKEN")
    if not token:
        raise ValueError("No TELEGRAM_TOKEN environment variable set!")

    application = Application.builder().token(token).build()

    # on different commands - answer in Telegram
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("newgame", new_game_command))

    # on non-command i.e message - handle the guess
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_guess))

    # Run the bot until the user presses Ctrl-C
    logger.info("Bot is running...")
    application.run_polling()

if __name__ == "__main__":
    main()
