import asyncio
import datetime
import logging
import pickle

import keyboards as kb

from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramNotFound
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup

from config import Bot
from db import Repo

logger = logging.getLogger(__name__)


class Mailing():
    def __init__(self):
        self.successed = 0
        self.blocked = 0
        self.start_time = datetime.datetime.now()
        self.tasks = {}

    async def mailing_task(self, message: Message, db_pool, bot: Bot, id: int, users):
        async with db_pool() as session:
            repo = Repo(session)
            options = await repo.get_options()
            keyboard = ""
            if options.mailing_keyboard:
                keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.mailing_keyboard))"
            if options.mailing_file:
                for user in users:
                    try:
                        file_type = options.mailing_type
                        msg: Message = await eval(
                            f"""bot.send_{file_type}(chat_id=user.id, {file_type}=options.mailing_file, caption=options.mailing_text.format(user_id=user.id, first_name=user.first_name, fullname=user.fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
                        self.successed += 1
                        await repo.add_message(msg.message_id, msg.chat.id)
                    except (TelegramBadRequest, TelegramForbiddenError, TelegramNotFound):
                        user.blocked = True
                        user.blocked_date = datetime.datetime.now()
                        await repo.commit(user)
                        self.blocked += 1
                    except Exception as e:
                        print(e)

                    await asyncio.sleep(0.035)
            elif options.mailing_text:
                for user in users:
                    try:
                        msg: Message = await eval(
                            f"""bot.send_message(chat_id=user.id, text=options.mailing_text.format(user_id=user.id, first_name=user.first_name, fullname=user.fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
                        self.successed += 1
                        await repo.add_message(msg.message_id, msg.chat.id)
                    except (TelegramBadRequest, TelegramForbiddenError, TelegramNotFound):
                        user.blocked = True
                        user.blocked_date = datetime.datetime.now()
                        await repo.commit(user)
                        self.blocked += 1
                    except Exception as e:
                        print(e)

                    await asyncio.sleep(0.035)
            self.tasks[id] = True
            if False in self.tasks.values():
                pass
            else:
                end_date = datetime.datetime.now()
                logger.info(f"Розсилка | Цикл завершено")
                try:
                    await message.delete()
                    await message.answer("<b>✅ Розсилку завершено</b>:\n"
                                         f"<b>🔘 Успішно</b>: {self.successed}\n"
                                         f"<b>🔘 Заблокували</b>: {self.blocked}\n\n"
                                         f"<b>⏳ Початок</b>: {self.start_time.strftime('%m-%d-%Y, %H:%M:%S')}\n"
                                         f"<b>⌛️ Кінець</b>: {end_date.strftime('%m-%d-%Y, %H:%M:%S')}\n"
                                         f"<b>⏱ Тривалість</b>: {(end_date - self.start_time).seconds} сек.",
                                         reply_markup=kb.admin.back())
                except TelegramBadRequest as e:
                    print(e)

    def create_task(self, message: Message, db_pool, bot: Bot, id: int, users):
        asyncio.create_task(self.mailing_task(message, db_pool, bot, id, users))
        self.tasks[id] = False
