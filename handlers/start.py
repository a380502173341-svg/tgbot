import asyncio
import datetime
import logging
import pickle

from aiogram import Router, Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.filters import CommandStart, ChatMemberUpdatedFilter, MEMBER, LEFT
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, Update, InputMediaPhoto, InlineKeyboardButton, InlineKeyboardMarkup, \
    ChatJoinRequest, ChatMemberUpdated, ReplyKeyboardMarkup, KeyboardButton
from sqlalchemy.exc import IntegrityError

from FSM.states import UserStates
from config import Config
from db import Repo
from db.models import Option, User, Request
from filters.user import NewUserFilter

router = Router()
logger = logging.getLogger(__name__)


@router.message(CommandStart(), NewUserFilter())
async def start(message: Message, repo: Repo):
    user_id = message.from_user.id
    first_name = message.from_user.first_name
    fullname = message.from_user.full_name
    username = message.from_user.username
    user: User = await repo.get_user(user_id)
    if user == None:
        await repo.add_user(user_id, first_name, fullname, username)
    logger.info(f"Реєстрація користувача[{message.from_user.id}] за командою /start")
    options: Option = await repo.get_options()
    try:
        if options.answer:
            delay = options.answer_delay or 0
            await asyncio.sleep(delay)
            keyboard = ""
            if options.answer_keyboard:
                keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.answer_keyboard))"
            if options.answer_file:
                file_type = options.answer_type
                msg: Message = await eval(
                    f"""message.answer_{file_type}({file_type}=options.answer_file, caption=options.answer_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Відповідь | Відправлено користувачу[{user_id}]")
            elif options.answer_text:
                msg: Message = await eval(
                    f"""message.answer(text=options.answer_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Відповідь | Відправлено користувачу[{user_id}]")
        user.active = True
        await repo.commit(user)
    except TelegramBadRequest:
        try:
            user.blocked = True
            user.blocked_date = datetime.datetime.now()
            await repo.commit(user)
            logger.info(f"Відповідь | Бот заблокований користувачем[{user_id}]")
        except Exception as e:
            print(e)
            if user == None:
                await repo.add_user(user_id, first_name, fullname, username, blocked=True,
                                    blocked_date=datetime.datetime.now())
    except TelegramForbiddenError:
        logger.info(f"Відповідь | TelegramForbiddenError з користувачем[{user_id}]")

    except Exception:
        pass