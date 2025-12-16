import os
import time
import logging
from typing import Set

import praw
from telebot import TeleBot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ==================== CONFIGURATION ====================
# All sensitive data is loaded from environment variables

REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_REFRESH_TOKEN = os.getenv("REDDIT_REFRESH_TOKEN")  # Obtained once via OAuth flow
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "script:mod_queue_notifier:v1.0 (by /u/your_username)")

SUBREDDIT_NAME = os.getenv("SUBREDDIT_NAME", "your_subreddit")  # without r/

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = int(os.getenv("TELEGRAM_CHAT_ID", "0"))  # Private group/chat ID (negative for supergroups)

CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "60"))  # Seconds between checks

# ======================================================

# Basic logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

if not all([REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_REFRESH_TOKEN, TELEGRAM_BOT_TOKEN]):
    raise ValueError("One or more required environment variables are missing!")

# Initialize Reddit instance using refresh token (no password needed)
reddit = praw.Reddit(
    client_id=REDDIT_CLIENT_ID,
    client_secret=REDDIT_CLIENT_SECRET,
    refresh_token=REDDIT_REFRESH_TOKEN,
    user_agent=REDDIT_USER_AGENT,
)

# Test authentication
try:
    logging.info(f"Authenticated as: {reddit.user.me()}")
except Exception as e:
    logging.error(f"Reddit authentication failed: {e}")
    raise

subreddit = reddit.subreddit(SUBREDDIT_NAME)
bot = TeleBot(TELEGRAM_BOT_TOKEN)

# Store processed submission IDs to avoid duplicates
processed_submission_ids: Set[str] = set()


def create_action_buttons(submission_id: str) -> InlineKeyboardMarkup:
    """Create inline keyboard with moderation actions."""
    keyboard = InlineKeyboardMarkup()
    approve_btn = InlineKeyboardButton("✅ Approve", callback_data=f"approve_{submission_id}")
    remove_btn = InlineKeyboardButton("❌ Remove", callback_data=f"remove_{submission_id}")
    spam_btn = InlineKeyboardButton("🚫 Spam", callback_data=f"spam_{submission_id}")
    keyboard.row(approve_btn, remove_btn)
    keyboard.row(spam_btn)
    return keyboard


def send_submission_to_telegram(submission: praw.models.Submission):
    """Send a pending submission notification to the Telegram chat."""
    title = submission.title
    author = submission.author.name if submission.author else "[deleted]"
    url = f"https://reddit.com{submission.permalink}"

    text = (
        f"<b>New post in moderation queue</b>\n\n"
        f"<b>Title:</b> {title}\n"
        f"<b>Author:</b> u/{author}\n"
        f"<b>Link:</b> <a href='{url}'>Open on Reddit</a>"
    )

    if submission.selftext:
        preview = submission.selftext[:500]
        if len(submission.selftext) > 500:
            preview += "..."
        text += f"\n\n<b>Text preview:</b>\n{preview}"

    keyboard = create_action_buttons(submission.id)

    bot.send_message(
        chat_id=TELEGRAM_CHAT_ID,
        text=text,
        parse_mode="HTML",
        disable_web_page_preview=False,
        reply_markup=keyboard,
    )


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    """Handle inline button presses (approve/remove/spam)."""
    try:
        action, submission_id = call.data.split("_", 1)
        submission = reddit.submission(id=submission_id)

        if action == "approve":
            submission.mod.approve()
            bot.answer_callback_query(call.id, "Post approved ✅")
        elif action == "remove":
            submission.mod.remove()
            bot.answer_callback_query(call.id, "Post removed ❌")
        elif action == "spam":
            submission.mod.remove(spam=True)
            bot.answer_callback_query(call.id, "Post marked as spam 🚫")
        else:
            bot.answer_callback_query(call.id, "Unknown action")
            return

        # Remove buttons after action
        bot.edit_message_reply_markup(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            reply_markup=None,
        )
        logging.info(f"Action '{action}' performed on submission {submission_id}")

    except Exception as e:
        logging.error(f"Error handling callback {call.data}: {e}")
        bot.answer_callback_query(call.id, "Error performing action")


def main_loop():
    """Main monitoring loop."""
    logging.info("Bot started. Monitoring moderation queue...")

    while True:
        try:
            # Check unmoderated submissions (posts awaiting approval)
            for submission in subreddit.mod.unmoderated(limit=20):
                if submission.id not in processed_submission_ids:
                    send_submission_to_telegram(submission)
                    processed_submission_ids.add(submission.id)
                    logging.info(f"Sent notification for submission {submission.id}")

            # Also check general modqueue (reported posts, etc.)
            for item in subreddit.mod.modqueue(limit=20):
                if isinstance(item, praw.models.Submission) and item.id not in processed_submission_ids:
                    send_submission_to_telegram(item)
                    processed_submission_ids.add(item.id)
                    logging.info(f"Sent notification for modqueue item {item.id}")

        except Exception as e:
            logging.error(f"Error in main loop: {e}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    # Start Telegram polling in a separate thread
    import threading

    telegram_thread = threading.Thread(target=bot.infinity_polling, daemon=True)
    telegram_thread.start()

    # Run the main monitoring loop
    main_loop()
