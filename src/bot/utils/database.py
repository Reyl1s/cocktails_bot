import json
import logging
import os
from src.config import USERS_FILE

logger = logging.getLogger(__name__)

def load_users():
    """Loads users data from a file"""
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return {}
                data = json.loads(content)
                return {int(k): v for k, v in data.items()}
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Error loading users.json: {e}")
            return {}
    return {}

def save_users(users):
    """Saves users data to a file"""
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump({str(k): v for k, v in users.items()}, f, ensure_ascii=False, indent=2)
    except IOError as e:
        logger.error(f"Error saving users.json: {e}")

def create_user():
    """Returns fields for a new user"""
    return {
        "name": None,
        "waiting": False,
        "orders": {}
    } 