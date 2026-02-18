import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Basic settings
TOKEN = os.getenv("TELEGRAM_TOKEN")
BARMAN_CHAT_ID = int(os.getenv("BARMAN_CHAT_ID"))

# Paths
USERS_FILE = "data/users.json"
MENU_FILE = "data/menu.json"
IMAGES_DIR = "data/images"
LOGS_DIR = "logs/bot.log"

# Menu settings
MAX_MEDIA_GROUP_SIZE = 10  # Maximum number of media in one album
BUTTONS_TIMEOUT = 30  # The time in seconds after which the buttons will be removed