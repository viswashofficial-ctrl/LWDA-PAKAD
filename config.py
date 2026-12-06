import os

# Telegram API Credentials (Get from my.telegram.org)
API_ID = int(os.getenv("API_ID", 33408290))
API_HASH = os.getenv("API_HASH", ""11a1083b250018c7b1a11b466eac7d84")

# Controller Bot Token (Get from @BotFather)
BOT_TOKEN = os.getenv("BOT_TOKEN", "9035717596:AAFjtF0DFcX0t4y9g6Nc1W7AxjPAA5gGqNQ")

# Owner User ID
OWNER_ID = int(os.getenv("OWNER_ID", 7302758798))

# Assistant String Sessions (Pyrogram v2 String Sessions)
# Session 1 is primary; add up to 5 sessions for /pro mode
SESSION_1 = os.getenv("SESSION_1", "your_pyrogram_string_session_1")
SESSION_2 = os.getenv("SESSION_2", "")
SESSION_3 = os.getenv("SESSION_3", "")
SESSION_4 = os.getenv("SESSION_4", "")
SESSION_5 = os.getenv("SESSION_5", "")
