import asyncio
import os
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from app.handlers import router

async def main():
    # Создаем необходимые папки
    for folder in ['assets', 'temp', 'storage/raw', 'storage/previews', 'storage/clean']:
        os.makedirs(folder, exist_ok=True)

    bot = Bot(token=os.environ.get("BOT_TOKEN"))
    # MemoryStorage нужен для хранения состояний и списка фото
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    print("🚀 LuxFrame Engine запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())