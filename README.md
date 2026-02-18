# Cocktail Order Bot

This repository contains a Telegram bot for ordering cocktails in a bar. It provides a simple menu with images, lets users place and manage orders, and notifies staff when orders are made.

## Features

- Browse cocktail menu with images (stored in `data/images/`)
- Place, update and cancel orders
- Notifications to a bar staff chat (configured via env)
- Simple JSON-backed data files for menu and users (in `data/`)

## Requirements

- Python 3.10+ (project shows compiled .pyc for Python 3.13 but 3.10+ is recommended)
- See `requirements.txt` for Python dependencies

## Installation

Clone the repository and install dependencies:

PowerShell (Windows):

```powershell
git clone <your-repo-url> .
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

POSIX (Linux / macOS):

```bash
git clone <your-repo-url> .
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration (environment)

Create a `.env` file in the project root with at least the Telegram token and the staff/barman chat id. Example:

```ini
TELEGRAM_TOKEN=your_bot_token_here
BARMAN_CHAT_ID=your_barman_chat_id_here
# Optional: other env keys used in src/config.py
```

The project uses `src/config.py` to load configuration. Review that file if you need additional keys.

## Run the bot

From the project root (with the virtualenv activated):

PowerShell:

```powershell
python main.py
```

POSIX:

```bash
python main.py
```

The bot will start and connect to Telegram using the token from the environment.

## Project structure (current)

```
.
├── main.py                # application entry point
├── requirements.txt       # Python dependencies
├── README.md
├── .gitignore
├── data/
│   ├── menu.json         # menu data used by the bot
│   ├── users.json        # simple users DB
│   └── images/           # images referenced by menu.json
├── logs/
│   └── bot.log           # runtime logs
└── src/
	├── config.py         # configuration loader
	└── bot/
		├── handlers/     # callbacks, commands and message handlers
		│   ├── callbacks.py
		│   ├── commands.py
		│   └── messages.py
		├── keyboards/    # keyboard/menu builders
		│   └── menu.py
		└── utils/        # helpers (database, menu parsing, etc.)
			├── database.py
			├── menu_data.py
			└── menu.py
```

## Data and images

- `data/menu.json` stores the menu structure and references images from `data/images/`.
- `data/users.json` is a lightweight JSON file used as a simple datastore for users/orders.

If you add images, keep them in `data/images/` and update `menu.json` accordingly.

### Example `menu.json`

The project's `data/menu.json` uses string keys for item IDs and stores each item as an object. Here's a small example that matches the current format used in the repository:

```json
{
	"1": {
		"name": "Gin and Tonic",
		"description": "A refreshing cocktail with the slightly bitter taste of gin balanced by the acidity of tonic.",
		"price": 60,
		"is_enabled": 1
	},
	"2": {
		"name": "Electric lemonade",
		"description": "Bright and refreshing, with a sweet and sour lemon flavor.",
		"price": 60,
		"is_enabled": 1
	}
}
```

Notes:
- Item IDs are keys in the top-level object (strings like "1", "2").
- `price` is a number (integer or float).
- `is_enabled` is used as a boolean flag where `1` means enabled and `0` means disabled.

## Development notes

- Use a virtual environment to avoid polluting the system Python.
- The project already contains a `.gitignore` configured to ignore Python bytecode and `__pycache__/` directories. That prevents new `__pycache__` folders from being accidentally committed.

## Logging

Runtime logs are written to `logs/bot.log`. Ensure the `logs/` directory is writable by the process running the bot.

## Troubleshooting

- If the bot does not start, check `logs/bot.log` and ensure `TELEGRAM_TOKEN` is set.
- If menu images do not show, check that paths in `data/menu.json` match `data/images/` filenames.

## License

MIT 