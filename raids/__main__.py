"""Register Discord handlers before opening a gateway connection."""

from . import administration, commands, events  # noqa: F401
from .client import bot
from .settings import TOKEN

if __name__ == "__main__":
    bot.run(TOKEN)
