import asyncio
import datetime
import logging

import keyboards as kb

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery

from config import Bot
from db import Repo

logger = logging.getLogger(__name__)


class MCleaning():

    def __init__(self):
        self.successed = 0
        self.deleted = 0
        self.errors = 0
        self.start_time = datetime.datetime.now()
        self.tasks = {}

    async def cleaning_task(self, db_pool, bot: Bot, messages, id: int, query: CallbackQuery):
        async with db_pool() as session:
            repo = Repo(session)
            for message in messages:
                try:
                    await bot.delete_message(message.user_id, message.message_id)
                    await repo.delete_message(message.message_id)
                    self.successed += 1
                    await asyncio.sleep(0.02)
                except TelegramBadRequest:
                    await repo.delete_message(message.message_id)
                    self.deleted += 1
                except Exception as e:
                    print(e)
                    await repo.delete_message(message.message_id)
                    self.errors += 1
            self.tasks[id] = True
            if False in self.tasks.values():
                pass
            else:
                end_date = datetime.datetime.now()
                logger.info(f"Чистка повідомлень | Цикл завершено")
                await query.message.answer("<b>✅ Очистку повідомлень завершено</b>:\n"
                                           f"<b>🔘 Успішно</b>: {self.successed}\n"
                                           f"<b>🔘 Були видалені</b>: {self.deleted}\n"
                                           f"<b>🔘 Помилкові</b>: {self.errors}\n\n"
                                           f"<b>⏳ Початок</b>: {self.start_time.strftime('%m-%d-%Y, %H:%M:%S')}\n"
                                           f"<b>⌛️ Кінець</b>: {end_date.strftime('%m-%d-%Y, %H:%M:%S')}\n"
                                           f"<b>⏱ Тривалість</b>: {(end_date - self.start_time).seconds} сек.",
                                           reply_markup=kb.admin.back())

    def create_task(self, db_pool, bot: Bot, messages, id: int, query: CallbackQuery):
        asyncio.create_task(self.cleaning_task(db_pool, bot, messages, id, query))
        self.tasks[id] = False


class UCleaning():

    def __init__(self):
        self.successed = 0
        self.errors = 0
        self.start_time = datetime.datetime.now()

    async def cleaning_task(self, db_pool, blocked, query: CallbackQuery):
        async with db_pool() as session:
            repo = Repo(session)
            for user in blocked:
                try:
                    await repo.delete_user(user.id)
                    self.successed += 1
                except Exception as e:
                    print(e)
                    self.errors += 1
            end_date = datetime.datetime.now()
            logger.info(f"Чистка заблокованих | Цикл завершено")
            await query.message.answer("<b>✅ Очистку заблокованих завершено</b>:\n"
                                           f"<b>🔘 Успішно</b>: {self.successed}\n"
                                           f"<b>🔘 Помилкові</b>: {self.errors}\n\n"
                                           f"<b>⏳ Початок</b>: {self.start_time.strftime('%m-%d-%Y, %H:%M:%S')}\n"
                                           f"<b>⌛️ Кінець</b>: {end_date.strftime('%m-%d-%Y, %H:%M:%S')}\n"
                                           f"<b>⏱ Тривалість</b>: {(end_date - self.start_time).seconds} сек.",
                                           reply_markup=kb.admin.back())


