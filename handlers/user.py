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


@router.chat_join_request()
async def join_request(request: ChatJoinRequest, repo: Repo, bot: Bot, state: FSMContext):
    user_id = request.from_user.id
    first_name = request.from_user.first_name
    fullname = request.from_user.full_name
    username = request.from_user.username
    options: Option = await repo.get_options()
    user: User = await repo.get_user(user_id)
    requests: Request = await repo.get_request(user_id)
    try:
        if options.captcha:
            if user == None:
                await repo.add_user(user_id, first_name, fullname, username)
                logger.info(f"Реєстрація нового користувача[{user_id}]")
            if requests == None:
                await repo.add_request(user_id)
                logger.info(f"Новий запит від користувача[{user_id}]")
            else:
                requests.creation_date = datetime.datetime.now()
                requests.received = False
                await repo.commit(requests)
                logger.info(f"Перезапис запиту від користувача[{user_id}]")
            delay = options.first_greeting_delay or 0
            await asyncio.sleep(delay)
            keyboard = ""
            if options.captcha_keyboard:
                keyboard = ", reply_markup=ReplyKeyboardMarkup(keyboard=pickle.loads(options.captcha_keyboard), resize_keyboard=True)"
            if options.captcha_file:
                file_type = options.captcha_type
                msg: Message = await eval(f"""bot.send_{file_type}(chat_id=user_id, {file_type}=options.captcha_file, caption=options.captcha_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Капча | Відправлено користувачу[{user_id}]")
            elif options.captcha_text:
                msg: Message = await eval(f"""bot.send_message(chat_id=user_id, text=options.captcha_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Капча | Відправлено користувачу[{user_id}]")
        if options.first_greeting and options.first_greeting_before and options.captcha == False:
            delay = options.first_greeting_delay or 0
            await asyncio.sleep(delay)
            keyboard = ""
            if options.first_greeting_keyboard:
                keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.first_greeting_keyboard))"
            if options.first_greeting_file:
                file_type = options.first_greeting_type
                msg: Message = await eval(f"""bot.send_{file_type}(chat_id=user_id, {file_type}=options.first_greeting_file, caption=options.first_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Перше привітання | Відправлено користувачу[{user_id}]")
            elif options.first_greeting_text:
                msg: Message = await eval(f"""bot.send_message(chat_id=user_id, text=options.first_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Перше привітання | Відправлено користувачу[{user_id}]")
        if options.second_greeting and options.captcha == False:
            delay = options.second_greeting_delay or 0
            await asyncio.sleep(delay)
            keyboard = ""
            if options.second_greeting_keyboard:
                keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.second_greeting_keyboard))"
            if options.second_greeting_file:
                file_type = options.second_greeting_type
                msg: Message = await eval(
                    f"""bot.send_{file_type}(chat_id=user_id, {file_type}=options.second_greeting_file, caption=options.second_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Друге привітання | Відправлено користувачу[{user_id}]")
            elif options.second_greeting_text:
                msg: Message = await eval(
                    f"""bot.send_message(chat_id=user_id, text=options.second_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Друге привітання | Відправлено користувачу[{user_id}]")
    except TelegramBadRequest:
        try:
            user.blocked = True
            user.blocked_date = datetime.datetime.now()
            await repo.commit(user)
            logger.info(f"Привітання | Бот заблокований користувачем[{user_id}]")
        except Exception as e:
            print(e)
            if user == None:
                await repo.add_user(user_id, first_name, fullname, username, blocked=True, blocked_date=datetime.datetime.now())
    except TelegramForbiddenError:
        logger.info(f"Привітання | TelegramForbiddenError з користувачем[{user_id}]")


@router.message()
async def answer_message(message: Message, repo: Repo, bot: Bot, state: FSMContext):
    user = await repo.get_user(message.from_user.id)
    if user == None:
        await repo.add_user(message.from_user.id, message.from_user.first_name, message.from_user.full_name,
                                message.from_user.username)
        logger.info(f"Реєстрація користувача[{message.from_user.id}] за повідомленням")
    user_id = message.from_user.id
    first_name = message.from_user.first_name
    fullname = message.from_user.full_name
    username = message.from_user.username
    options: Option = await repo.get_options()
    user: User = await repo.get_user(user_id)
    try:
        if options.captcha_filter and message.text in options.captcha_filter:
            msg_id = await repo.get_last_message(message.from_user.id)
            try:
                await message.delete()
                await bot.delete_message(chat_id=message.from_user.id, message_id=msg_id)
            except Exception:
                pass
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
            if options.first_greeting and options.first_greeting_before:
                delay = options.first_greeting_delay or 0
                await asyncio.sleep(delay)
                keyboard = ""
                if options.first_greeting_keyboard:
                    keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.first_greeting_keyboard))"
                if options.first_greeting_file:
                    file_type = options.first_greeting_type
                    msg: Message = await eval(f"""bot.send_{file_type}(chat_id=user_id, {file_type}=options.first_greeting_file, caption=options.first_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
                    await repo.add_message(msg.message_id, msg.chat.id)
                    logger.info(f"Перше привітання | Відправлено користувачу[{user_id}]")
                elif options.first_greeting_text:
                    msg: Message = await eval(f"""bot.send_message(chat_id=user_id, text=options.first_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
                    await repo.add_message(msg.message_id, msg.chat.id)
                    logger.info(f"Перше привітання | Відправлено користувачу[{user_id}]")
            if options.second_greeting:
                delay = options.second_greeting_delay or 0
                await asyncio.sleep(delay)
                keyboard = ""
                if options.second_greeting_keyboard:
                    keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.second_greeting_keyboard))"
                if options.second_greeting_file:
                    file_type = options.second_greeting_type
                    msg: Message = await eval(
                        f"""bot.send_{file_type}(chat_id=user_id, {file_type}=options.second_greeting_file, caption=options.second_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
                    await repo.add_message(msg.message_id, msg.chat.id)
                    logger.info(f"Друге привітання | Відправлено користувачу[{user_id}]")
                elif options.second_greeting_text:
                    msg: Message = await eval(
                        f"""bot.send_message(chat_id=user_id, text=options.second_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
                    await repo.add_message(msg.message_id, msg.chat.id)
                    logger.info(f"Друге привітання | Відправлено користувачу[{user_id}]")
            user.active = True
            await repo.commit(user)
        else:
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


@router.chat_member(ChatMemberUpdatedFilter(member_status_changed=MEMBER))
async def user_promoted(event: ChatMemberUpdated, repo: Repo, bot: Bot):
    user_id = event.new_chat_member.user.id
    first_name = event.new_chat_member.user.first_name
    fullname = event.new_chat_member.user.full_name
    options: Option = await repo.get_options()
    user: User = await repo.get_user(user_id)
    requests: Request = await repo.get_request(user_id)
    try:
        try:
            requests.received = True
            await repo.commit(requests)
        except AttributeError:
            logger.info(f"Запит не знайдено | Користувач[{user_id}]")
        if options.first_greeting and options.first_greeting_before == False and requests != None:
            await asyncio.sleep(0.04)
            keyboard = ""
            if options.first_greeting_keyboard:
                keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.first_greeting_keyboard))"
            if options.first_greeting_file:
                file_type = options.first_greeting_type
                msg: Message = await eval(f"""bot.send_{file_type}(chat_id=user_id, {file_type}=options.first_greeting_file, caption=options.first_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Перше привітання(після прийому) | Відправлено користувачу[{user_id}]")
            elif options.first_greeting_text:
                msg: Message = await eval(f"""bot.send_message(chat_id=user_id, text=options.first_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Перше привітання(після прийому) | Відправлено користувачу[{user_id}]")
            if user.blocked:
                user.blocked = False
                user.blocked_date = None
            await repo.commit(user)
    except TelegramBadRequest:
        if user.blocked == False:
            user.blocked = True
            user.blocked_date = datetime.datetime.now()
            await repo.commit(user)
            logger.info(f"Перше привітання(після прийому) | Бот заблокований користувачем[{user_id}]")
    except TelegramForbiddenError:
        logger.info(f"Перше привітання(після прийому) | TelegramForbiddenError з користувачем[{user_id}]")
    except Exception as e:
        print(e)


@router.chat_member(ChatMemberUpdatedFilter(member_status_changed=LEFT))
async def admin_promoted(event: ChatMemberUpdated, repo: Repo, bot: Bot):
    user_id = event.from_user.id
    first_name = event.from_user.first_name
    fullname = event.from_user.full_name
    options: Option = await repo.get_options()
    user: User = await repo.get_user(user_id)
    try:
        logger.info(f"Користувач вийшов з каналу[{user_id}]")
        if options.farewell:
            keyboard = ""
            if options.farewell_keyboard:
                keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.farewell_keyboard))"
            if options.farewell_file:
                file_type = options.farewell_type
                msg: Message = await eval(f"""bot.send_{file_type}(chat_id=user_id, {file_type}=options.farewell_file, caption=options.farewell_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Прощання | Відправлено користувачу[{user_id}]")
            elif options.farewell_text:
                msg: Message = await eval(f"""bot.send_message(chat_id=user_id, text=options.farewell_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
                await repo.add_message(msg.message_id, msg.chat.id)
                logger.info(f"Прощання | Відправлено користувачу[{user_id}]")
    except TelegramBadRequest:
        if user.blocked == False:
            user.blocked = True
            user.blocked_date = datetime.datetime.now()
            await repo.commit(user)
            logger.info(f"Прощання | Бот заблокований користувачем[{user_id}]")
    except TelegramForbiddenError:
        logger.info(f"Прощання | TelegramForbiddenError з користувачем[{user_id}]")
    except Exception as e:
        print(e)


# @router.message()
# async def answer_message(message: Message, repo: Repo, bot: Bot):
#     user = await repo.get_user(message.from_user.id)
#     if user == None:
#         await repo.add_user(message.from_user.id, message.from_user.first_name, message.from_user.full_name,
#                             message.from_user.username)
#         logger.info(f"Реєстрація користувача[{message.from_user.id}] за повідомленням")
#     user_id = message.from_user.id
#     first_name = message.from_user.first_name
#     fullname = message.from_user.full_name
#     username = message.from_user.username
#     options: Option = await repo.get_options()
#     user: User = await repo.get_user(user_id)
#     try:
#         msg_id = await repo.get_last_message(message.from_user.id)
#         try:
#             await message.delete()
#             await bot.delete_message(chat_id=message.from_user.id, message_id=msg_id)
#         except Exception:
#             pass
#         if options.answer:
#             delay = options.answer_delay or 0
#             await asyncio.sleep(delay)
#             keyboard = ""
#             if options.answer_keyboard:
#                 keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.answer_keyboard))"
#             if options.answer_file:
#                 file_type = options.answer_type
#                 msg: Message = await eval(
#                     f"""message.answer_{file_type}({file_type}=options.answer_file, caption=options.answer_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
#                 await repo.add_message(msg.message_id, msg.chat.id)
#                 logger.info(f"Відповідь | Відправлено користувачу[{user_id}]")
#             elif options.answer_text:
#                 msg: Message = await eval(
#                     f"""message.answer(text=options.answer_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
#                 await repo.add_message(msg.message_id, msg.chat.id)
#                 logger.info(f"Відповідь | Відправлено користувачу[{user_id}]")
#         if options.first_greeting and options.first_greeting_before:
#             delay = options.first_greeting_delay or 0
#             await asyncio.sleep(delay)
#             keyboard = ""
#             if options.first_greeting_keyboard:
#                 keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.first_greeting_keyboard))"
#             if options.first_greeting_file:
#                 file_type = options.first_greeting_type
#                 msg: Message = await eval(f"""bot.send_{file_type}(chat_id=user_id, {file_type}=options.first_greeting_file, caption=options.first_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
#             elif options.first_greeting_text:
#                 msg: Message = await eval(f"""bot.send_message(chat_id=user_id, text=options.first_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
#             await repo.add_message(msg.message_id, msg.chat.id)
#             if msg:
#                 logger.info(f"Перше привітання | Відправлено користувачу[{user_id}]")
#         if options.second_greeting:
#             delay = options.second_greeting_delay or 0
#             await asyncio.sleep(delay)
#             keyboard = ""
#             if options.second_greeting_keyboard:
#                 keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=pickle.loads(options.second_greeting_keyboard))"
#             if options.second_greeting_file:
#                 file_type = options.second_greeting_type
#                 msg: Message = await eval(
#                     f"""bot.send_{file_type}(chat_id=user_id, {file_type}=options.second_greeting_file, caption=options.second_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})""")
#             elif options.second_greeting_text:
#                 msg: Message = await eval(
#                     f"""bot.send_message(chat_id=user_id, text=options.second_greeting_text.format(user_id=user_id, first_name=first_name, fullname=fullname, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})""")
#             await repo.add_message(msg.message_id, msg.chat.id)
#             if msg:
#                 logger.info(f"Друге привітання | Відправлено користувачу[{user_id}]")
#         user.active = True
#         await repo.commit(user)
#     except TelegramBadRequest:
#         try:
#             user.blocked = True
#             user.blocked_date = datetime.datetime.now()
#             await repo.commit(user)
#             logger.info(f"Відповідь | Бот заблокований користувачем[{user_id}]")
#         except Exception as e:
#             print(e)
#             await repo.add_user(user_id, first_name, fullname, username, blocked=True,
#                                 blocked_date=datetime.datetime.now())
#     except TelegramForbiddenError:
#         logger.info(f"Відповідь | TelegramForbiddenError з користувачем[{user_id}]")

