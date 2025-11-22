import sys
import asyncio
from src.sql import init_db, close_con
from src.telegram import bot

async def main():
    await init_db()
    try:
        await bot.polling(skip_pending=True)
    finally:
        await close_con()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
