import asyncio
import datetime
import logging
import pickle

from aiogram import Router, Bot, F
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramNotFound
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, Update, InputMediaPhoto, InlineKeyboardButton, InlineKeyboardMarkup, \
    ReplyKeyboardMarkup, KeyboardButton

from config import Config
from db import Repo
from db.models import Option
from filters.is_admin import IsAdminFilter
from callback_data.data import FgData, SgData, FwData, MaData, AnswData, CaData
from FSM.states import Admin
import keyboards as kb
from other import Mailing, MCleaning, UCleaning

router = Router()
router.message.filter(IsAdminFilter())
router.callback_query.filter(IsAdminFilter())
logger = logging.getLogger(__name__)


@router.callback_query(F.data.in_(["back", "restart"]))
@router.message(Command("admin"))
async def admin(event, bot: Bot, repo: Repo, state: FSMContext, session):
    await state.clear()
    config = Config()
    await repo.add_options()
    count_of_users = await repo.get_count_users() or 0
    count_of_active = await repo.get_active_users() or 0
    channel = await bot.get_chat(config.main_channel_id)
    users_today = await repo.get_count_users_by_period(period=1) or 0
    users_week = await repo.get_count_users_by_period(period=7) or 0
    blocked_today = await repo.get_count_blocked_p(period=1) or 0
    blocked = await repo.get_count_blocked() or 0
    not_received = await repo.get_not_received_requests() or 0
    text = (f"👑 <b>Панель адміністратора | {(await bot.get_me()).full_name}</b>\n\n"
            f"🎙 <b>Канал:</b> <code>{channel.title}</code> \n"
            f"☑️ <b>Неприйняті заявки:</b> {not_received}\n\n"
            f"► <b>Підписників:</b> {count_of_users}\n"
            f"► <b>Активних:</b> {count_of_active}\n"
            f"► <b>Мертвих:</b> {blocked}\n\n"
            f"🚷 <b>Не взаємодіяли:</b> {count_of_users - blocked - count_of_active}\n\n"
            f"► <b>Підписників за 24 год</b>: {users_today}\n"
            f"► <b>Заблоковано за 24 год</b>: {blocked_today}\n\n"
            f"〽️ <b>Підписників за 7 днів</b>: {users_week}\n\n"
            f"⚙️ <b>Технічна <a href='https://t.me/andy1907'>підтримка</a></b>\n"

            )
    try:
        await event.answer(text, reply_markup=kb.admin.admin(), disable_web_page_preview=True)
    except Exception:
        try:
            await event.message.edit_text(text, reply_markup=kb.admin.admin(), disable_web_page_preview=True)
        except TelegramBadRequest:
            await event.message.delete()
            await event.message.answer(text, reply_markup=kb.admin.admin(), disable_web_page_preview=True)


@router.callback_query(F.data == "first_greeting")
async def first_greeting(query: CallbackQuery, repo: Repo):
    options: Option = await repo.get_options()
    if options.first_greeting_text:
        await query.message.edit_text('Щоб переглянути привітання, натисніть "👀 Переглянути"', reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))

    else:
        await query.message.edit_text("<b>Ви ще не створили перше привітання</b>", reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))


@router.callback_query(FgData.filter())
async def first_greeting_method(query: CallbackQuery, state: FSMContext, repo: Repo, callback_data: FgData):
    options: Option = await repo.get_options()
    if callback_data.method == "disable":
        options.first_greeting = False
        logger.info(f"Перше привітання | Вимкнуто")
    elif callback_data.method == "enable":
        options.first_greeting = True
        logger.info(f"Перше привітання | Увімкнуто")
    if callback_data.method == "after":
        options.first_greeting_before = False
        logger.info(f"Перше привітання | До прийняття")
    elif callback_data.method == "before":
        options.first_greeting_before = True
        logger.info(f"Перше привітання | Після прийняття")
    if callback_data.method == "delete_yes":
        options.first_greeting = False
        options.first_greeting_before = True
        options.first_greeting_delay = None
        options.first_greeting_text = None
        options.first_greeting_type = None
        options.first_greeting_file = None
        options.first_greeting_keyboard = None
        logger.info(f"Перше привітання | Очищено")
    await repo.commit(options)
    if callback_data.method == "add":
        try:
            await query.message.edit_text('Відправте список URL-кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1 - http://example1.com</code>\n'
                                       '<code>Кнопка 2 - http://example2.com</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                                       '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay, current=callback_data.method), disable_web_page_preview=True)
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Відправте список URL-кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1 - http://example1.com</code>\n'
                                       '<code>Кнопка 2 - http://example2.com</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                                       '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay, current=callback_data.method), disable_web_page_preview=True)
        await state.set_state(Admin.fg_kb_state)
    elif callback_data.method == "delete_confirm":
        text = "<b>Очистити перше привітання повністю?</b>"
        try:
            await query.message.edit_text(text=text, reply_markup=kb.admin.first_greeting_delete("delete_yes"))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer(text=text, reply_markup=kb.admin.first_greeting_delete("delete_yes"))
    elif callback_data.method == "edit":
        try:
            await query.message.edit_text("<b>Введіть текст першого привітання(можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата", reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay, current=callback_data.method))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer("<b>Введіть текст першого привітання(можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата", reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay, current=callback_data.method))
        await state.set_state(Admin.fg_state)
    elif callback_data.method == "delay":
        try:
            await query.message.edit_text("<b>Оберіть затримку</b>:\n <u>Якщо не було взаємодії</u> з підписником, більше 120 не ставити.", reply_markup=kb.admin.first_greeting_delay(options.first_greeting_delay))
            await state.set_state(Admin.fg_delay_state)
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer("<b>Оберіть затримку</b>:\n <u>Якщо не було взаємодії</u> з підписником, більше 60 не ставити.", reply_markup=kb.admin.first_greeting_delay(options.first_greeting_delay))
            await state.set_state(Admin.fg_delay_state)
    elif callback_data.method == "clean_kb":
        text = "<b>Видалити кнопки першого привітання?</b>"
        try:
            await query.message.edit_text(text=text, reply_markup=kb.admin.first_greeting_delete("clean_kb_yes"))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer(text=text, reply_markup=kb.admin.first_greeting_delete("clean_kb_yes"))
    elif callback_data.method == "clean_kb_yes":
        options.first_greeting_keyboard = None
        await repo.commit(options)
        try:
            await query.message.edit_text('✅ Кнопки видалено',
                                          reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('✅ Кнопки видалено',
                                       reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))
        await state.clear()
        logger.info(f"Перше привітання | Кнопки видалено")
    elif callback_data.method == "preview":
        keyboard = ""
        if options.first_greeting_keyboard:
            buttons = pickle.loads(options.first_greeting_keyboard)
            buttons.append([InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')])
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)"
        else:
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')]])"
        if options.first_greeting_file:
            file_type = options.first_greeting_type
            await eval(f"query.message.answer_{file_type}(options.first_greeting_file, caption=options.first_greeting_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})")
        elif options.first_greeting_text:
            await eval(f"query.message.answer(options.first_greeting_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})")
    elif options.first_greeting_text:
        try:
            await query.message.edit_text('Щоб переглянути привітання, натисніть "👀 Переглянути"',
                                          reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Щоб переглянути привітання, натисніть "👀 Переглянути"',
                                       reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))

    else:
        try:
            await query.message.edit_text("<b>Ви ще не створили перше привітання</b>", reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))
        except TelegramBadRequest:
            pass


@router.message(Admin.fg_state)
async def first_greeting_text(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    text = message.html_text
    options.first_greeting_text = text
    if message.photo:
        file_id = message.photo[-1].file_id
        options.first_greeting_file, options.first_greeting_type = file_id, "photo"
        await message.answer_photo(file_id, caption=text+'\n\n✅ <b>Фото успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))
    elif message.animation:
        file_id = message.animation.file_id
        options.first_greeting_file, options.first_greeting_type = file_id, "animation"
        await message.answer_animation(file_id, caption=text+'\n\n✅ <b>Файл успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))
    elif message.video:
        file_id = message.video.file_id
        options.first_greeting_file, options.first_greeting_type = file_id, "video"
        await message.answer_video(file_id, caption=text+'\n\n✅ <b>Відео успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))
    else:
        await message.answer(text=text+'\n\n✅ <b>Текст успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay), disable_web_page_preview=True)
    logger.info(f"Перше привітання | Зміна тексту/файлу")
    await repo.commit(options)
    await state.clear()


@router.message(Admin.fg_kb_state)
async def first_greeting_kb(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    try:
        buttons = []
        for i in message.text.split('\n'):
            pack = []
            for n in i.split(' | '):
                for t, u in [n.split(' - ')]:
                    pack.append(InlineKeyboardButton(text=t, url=u))
            buttons.append(pack)
        options.first_greeting_keyboard = pickle.dumps(buttons)
        await repo.commit(options)
        await message.answer('✅ Кнопки успішно додано. \n\n<b> Щоб переглянути, натисніть "👀 Переглянути"</b>"', reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))
        await state.clear()
        logger.info(f"Перше привітання | Зміна кнопок")
    except (ValueError, AttributeError):
        await message.answer('Неправильно введено. Спробуй ще раз у наступному форматі:\n\n'
                             '<code>Кнопка 1 - http://example1.com</code>\n'
                             '<code>Кнопка 2 - http://example2.com</code>\n\n'
                             'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                             '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                             '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay, current="add")
                             )


@router.callback_query(Admin.fg_delay_state, F.data.in_(["0", "5", "10", "20", "30", "60", "120", "150", "180", "210", "240", "300", "600", "900"]))
async def second_greeting_delay(query: CallbackQuery, state: FSMContext, repo: Repo):
    delay = int(query.data)
    options: Option = await repo.get_options()
    options.first_greeting_delay = delay
    await repo.commit(options)
    await query.message.edit_text(f"✅ Затримку успішно додано.", reply_markup=kb.admin.first_greeting(options.first_greeting, options.first_greeting_before,
                                                                              options.first_greeting_delay))
    logger.info(f"Перше привітання | Зміна затримки")
    await state.clear()


@router.callback_query(F.data == "second_greeting")
async def second_greeting(query: CallbackQuery, repo: Repo, state: FSMContext):
    await state.clear()
    options: Option = await repo.get_options()
    if options.second_greeting_text:
        await query.message.edit_text('Щоб переглянути друге привітання, натисніть "👀 Переглянути"', reply_markup=kb.admin.second_greeting(options.second_greeting, options.second_greeting_delay))

    else:
        await query.message.edit_text("<b>Ви ще не створили друге привітання</b>", reply_markup=kb.admin.second_greeting(options.second_greeting, options.second_greeting_delay))


@router.callback_query(SgData.filter())
async def second_greeting_method(query: CallbackQuery, state: FSMContext, repo: Repo, callback_data: FgData):
    options: Option = await repo.get_options()
    if callback_data.method == "disable":
        options.second_greeting = False
        logger.info(f"Друге привітання | Вимкнуто")
    elif callback_data.method == "enable":
        options.second_greeting = True
        logger.info(f"Друге привітання | Увімкнуто")
    if callback_data.method == "delete_yes":
        options.second_greeting = False
        options.second_greeting_text = None
        options.second_greeting_delay = None
        options.second_greeting_type = None
        options.second_greeting_file = None
        options.second_greeting_keyboard = None
        logger.info(f"Друге привітання | Очищено")
    await repo.commit(options)
    if callback_data.method == "add":
        try:
            await query.message.edit_text('Відправте список URL-кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1 - http://example1.com</code>\n'
                                       '<code>Кнопка 2 - http://example2.com</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                                       '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.second_greeting(options.second_greeting, options.second_greeting_delay, current=callback_data.method), disable_web_page_preview=True)
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Відправте список URL-кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1 - http://example1.com</code>\n'
                                       '<code>Кнопка 2 - http://example2.com</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                                       '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.second_greeting(options.second_greeting, options.second_greeting_delay, current=callback_data.method), disable_web_page_preview=True)
        await state.set_state(Admin.sg_kb_state)
    elif callback_data.method == "delete_confirm":
        text = "<b>Очистити друге привітання повністю?</b>"
        try:
            await query.message.edit_text(text=text, reply_markup=kb.admin.second_greeting_delete("delete_yes"))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer(text=text, reply_markup=kb.admin.second_greeting_delete("delete_yes"))
    elif callback_data.method == "edit":
        try:
            await query.message.edit_text("<b>Введіть текст другого привітання(можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата"
                                          , reply_markup=kb.admin.second_greeting(options.second_greeting, options.second_greeting_delay, current=callback_data.method))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer("<b>Введіть текст другого привітання(можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата", reply_markup=kb.admin.second_greeting(options.second_greeting, options.second_greeting_delay, current=callback_data.method))
        await state.set_state(Admin.sg_state)
    elif callback_data.method == "delay":
        try:
            await query.message.edit_text("<b>Оберіть затримку</b>:\n <u>Якщо не було взаємодії</u> з підписником, більше 120 не ставити.", reply_markup=kb.admin.second_greeting_delay(options.second_greeting_delay))
            await state.set_state(Admin.sg_delay_state)
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer("<b>Оберіть затримку</b>:\n <u>Якщо не було взаємодії</u> з підписником, більше 120 не ставити.", reply_markup=kb.admin.second_greeting_delay(options.second_greeting_delay))
            await state.set_state(Admin.sg_delay_state)
    elif callback_data.method == "clean_kb":
        text = "<b>Видалити кнопки другого привітання?</b>"
        try:
            await query.message.edit_text(text=text, reply_markup=kb.admin.second_greeting_delete("clean_kb_yes"))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer(text=text, reply_markup=kb.admin.second_greeting_delete("clean_kb_yes"))
    elif callback_data.method == "clean_kb_yes":
        options.second_greeting_keyboard = None
        await repo.commit(options)
        try:
            await query.message.edit_text('✅ Кнопки видалено',
                                          reply_markup=kb.admin.second_greeting(options.second_greeting,
                                                                               options.second_greeting_delay))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('✅ Кнопки видалено',
                                       reply_markup=kb.admin.second_greeting(options.second_greeting,
                                                                            options.second_greeting_delay))
        await state.clear()
        logger.info(f"Друге привітання | Кнопки видалено")
    elif callback_data.method == "preview":
        keyboard = ""
        if options.second_greeting_keyboard:
            buttons = pickle.loads(options.second_greeting_keyboard)
            buttons.append([InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')])
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)"
        else:
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')]])"
        if options.second_greeting_file:
            file_type = options.second_greeting_type
            await eval(f"query.message.answer_{file_type}(options.second_greeting_file, caption=options.second_greeting_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})")
        elif options.second_greeting_text:
            await eval(f"query.message.answer(options.second_greeting_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})")
    elif options.second_greeting_text:
        try:
            await query.message.edit_text('Щоб переглянути привітання, натисніть "👀 Переглянути"',
                                          reply_markup=kb.admin.second_greeting(options.second_greeting,
                                                                               options.second_greeting_delay))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Щоб переглянути привітання, натисніть "👀 Переглянути"',
                                          reply_markup=kb.admin.second_greeting(options.second_greeting,
                                                                        options.second_greeting_delay))
    else:
        try:
            await query.message.edit_text("<b>Ви ще не створили друге привітання</b>", reply_markup=kb.admin.second_greeting(options.second_greeting, options.second_greeting_delay))
        except TelegramBadRequest:
            pass


@router.message(Admin.sg_state)
async def second_greeting_text(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    text = message.html_text
    options.second_greeting_text = text
    if message.photo:
        file_id = message.photo[-1].file_id
        options.second_greeting_file, options.second_greeting_type = file_id, "photo"
        await message.answer_photo(file_id, caption=text+'\n\n✅ <b>Фото успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.second_greeting(options.second_greeting,
                                                                              options.second_greeting_delay))
    elif message.animation:
        file_id = message.animation.file_id
        options.second_greeting_file, options.second_greeting_type = file_id, "animation"
        await message.answer_animation(file_id, caption=text+'\n\n✅ <b>Файл успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.second_greeting(options.second_greeting,
                                                                              options.second_greeting_delay))
    elif message.video:
        file_id = message.video.file_id
        options.second_greeting_file, options.second_greeting_type = file_id, "video"
        await message.answer_video(file_id, caption=text+'\n\n✅ <b>Відео успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.second_greeting(options.second_greeting,
                                                                              options.second_greeting_delay))
    else:
        await message.answer(text=text+'\n\n✅ <b>Текст успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.second_greeting(options.second_greeting,
                                                                              options.second_greeting_delay), disable_web_page_preview=True)
    logger.info(f"Друге привітання | Зміна тексту/файлу")
    await repo.commit(options)
    await state.clear()


@router.message(Admin.sg_kb_state)
async def second_greeting_kb(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    try:
        buttons = []
        for i in message.text.split('\n'):
            pack = []
            for n in i.split(' | '):
                for t, u in [n.split(' - ')]:
                    pack.append(InlineKeyboardButton(text=t, url=u))
            buttons.append(pack)
        options.second_greeting_keyboard = pickle.dumps(buttons)
        await repo.commit(options)
        await message.answer('✅ Кнопки успішно додано. \n\n<b> Щоб переглянути, натисніть "👀 Переглянути"</b>"', reply_markup=kb.admin.second_greeting(options.second_greeting,
                                                                                  options.second_greeting_delay))
        await state.clear()
        logger.info(f"Друге привітання | Зміна кнопок")
    except (ValueError, AttributeError):
        await message.answer('Неправильно введено. Спробуй ще раз у наступному форматі:\n\n'
                             '<code>Кнопка 1 - http://example1.com</code>\n'
                             '<code>Кнопка 2 - http://example2.com</code>\n\n'
                             'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                             '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                             '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.second_greeting(options.second_greeting, options.second_greeting_delay, current="add")
                             )


@router.callback_query(Admin.sg_delay_state, F.data.in_(["0", "5", "10", "20", "30", "60", "120", "150", "180", "210", "240", "300", "600", "900"]))
async def second_greeting_delay(query: CallbackQuery, state: FSMContext, repo: Repo):
    delay = int(query.data)
    options: Option = await repo.get_options()
    options.second_greeting_delay = delay
    await repo.commit(options)
    await query.message.edit_text(f"✅ Затримку успішно додано.", reply_markup=kb.admin.second_greeting(options.second_greeting,
                                                                              options.second_greeting_delay))
    logger.info(f"Друге привітання | Зміна затримки")
    await state.clear()


@router.callback_query(F.data == "farewell")
async def farewell_m(query: CallbackQuery, repo: Repo, state: FSMContext):
    await state.clear()
    options: Option = await repo.get_options()
    if options.farewell_text:
        await query.message.edit_text('Щоб переглянути прощання, натисніть "👀 Переглянути"', reply_markup=kb.admin.farewell(options.farewell))

    else:
        await query.message.edit_text("<b>Ви ще не створили прощання</b>", reply_markup=kb.admin.farewell(options.farewell))


@router.callback_query(FwData.filter())
async def farewell__method(query: CallbackQuery, state: FSMContext, repo: Repo, callback_data: FgData):
    options: Option = await repo.get_options()
    if callback_data.method == "disable":
        options.farewell = False
        logger.info(f"Прощання | Вимкнуто")
    elif callback_data.method == "enable":
        options.farewell = True
        logger.info(f"Прощання | Увімкнуто")
    if callback_data.method == "delete_yes":
        options.farewell = False
        options.farewell_text = None
        options.farewell_type = None
        options.farewell_file = None
        options.farewell_keyboard = None
        logger.info(f"Прощання | Очищено")
    await repo.commit(options)
    if callback_data.method == "add":
        try:
            await query.message.edit_text('Відправте список URL-кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1 - http://example1.com</code>\n'
                                       '<code>Кнопка 2 - http://example2.com</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                                       '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.farewell(options.farewell, current=callback_data.method), disable_web_page_preview=True)
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Відправте список URL-кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1 - http://example1.com</code>\n'
                                       '<code>Кнопка 2 - http://example2.com</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                                       '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.farewell(options.farewell, current=callback_data.method), disable_web_page_preview=True)
        await state.set_state(Admin.fw_kb_state)
    elif callback_data.method == "delete_confirm":
        text = "<b>Очистити прощання повністю?</b>"
        try:
            await query.message.edit_text(text=text, reply_markup=kb.admin.farewell_delete("delete_yes"))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer(text=text, reply_markup=kb.admin.farewell_delete("delete_yes"))
    elif callback_data.method == "edit":
        try:
            await query.message.edit_text("<b>Введіть текст прощання(можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата"
                                          , reply_markup=kb.admin.farewell(options.farewell, current=callback_data.method))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer("<b>Введіть текст прощання(можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата", reply_markup=kb.admin.farewell(options.farewell, current=callback_data.method))
        await state.set_state(Admin.fw_state)
    elif callback_data.method == "clean_kb":
        text = "<b>Видалити кнопки прощання?</b>"
        try:
            await query.message.edit_text(text=text, reply_markup=kb.admin.farewell_delete("clean_kb_yes"))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer(text=text, reply_markup=kb.admin.farewell_delete("clean_kb_yes"))
    elif callback_data.method == "clean_kb_yes":
        options.farewell_keyboard = None
        await repo.commit(options)
        try:
            await query.message.edit_text('✅ Кнопки видалено',
                                          reply_markup=kb.admin.farewell(options.farewell))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('✅ Кнопки видалено',
                                       reply_markup=kb.admin.farewell(options.farewell))
        await state.clear()
        logger.info(f"Прощання | Кнопки видалнео")
    elif callback_data.method == "preview":
        keyboard = ""
        if options.farewell_keyboard:
            buttons = pickle.loads(options.farewell_keyboard)
            buttons.append([InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')])
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)"
        else:
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')]])"
        if options.farewell_file:
            file_type = options.farewell_type
            await eval(f"query.message.answer_{file_type}(options.farewell_file, caption=options.farewell_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})")
        elif options.farewell_text:
            await eval(f"query.message.answer(options.farewell_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})")
    elif options.farewell_text:
        try:
            await query.message.edit_text('Щоб переглянути прощання, натисніть "👀 Переглянути"',
                                          reply_markup=kb.admin.farewell(options.farewell))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Щоб переглянути прощання, натисніть "👀 Переглянути"',
                                          reply_markup=kb.admin.farewell(options.farewell))
    else:
        try:
            await query.message.edit_text("<b>Ви ще не створили прощання</b>", reply_markup=kb.admin.farewell(options.farewell))
        except TelegramBadRequest:
            pass


@router.message(Admin.fw_state)
async def farewell_text(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    text = message.html_text
    options.farewell_text = text
    if message.photo:
        file_id = message.photo[-1].file_id
        options.farewell_file, options.farewell_type = file_id, "photo"
        await message.answer_photo(file_id, caption=text+'\n\n✅ <b>Фото успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.farewell(options.farewell))
    elif message.animation:
        file_id = message.animation.file_id
        options.farewell_file, options.farewell_type = file_id, "animation"
        await message.answer_animation(file_id, caption=text+'\n\n✅ <b>Файл успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.farewell(options.farewell))
    elif message.video:
        file_id = message.video.file_id
        options.farewell_file, options.farewell_type = file_id, "video"
        await message.answer_video(file_id, caption=text+'\n\n✅ <b>Відео успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.farewell(options.farewell))
    else:
        await message.answer(text=text+'\n\n✅ <b>Текст успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.farewell(options.farewell), disable_web_page_preview=True)
    await repo.commit(options)
    await state.clear()


@router.message(Admin.fw_kb_state)
async def farewell_kb(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    try:
        buttons = []
        for i in message.text.split('\n'):
            pack = []
            for n in i.split(' | '):
                for t, u in [n.split(' - ')]:
                    pack.append(InlineKeyboardButton(text=t, url=u))
            buttons.append(pack)
        options.farewell_keyboard = pickle.dumps(buttons)
        await repo.commit(options)
        await message.answer('✅ Кнопки успішно додано. \n\n<b> Щоб переглянути, натисніть "👀 Переглянути"</b>"', reply_markup=kb.admin.farewell(options.farewell))
        await state.clear()
        logger.info(f"Прощання | Зміна кнопок")
    except (ValueError, AttributeError):
        await message.answer('Неправильно введено. Спробуй ще раз у наступному форматі:\n\n'
                             '<code>Кнопка 1 - http://example1.com</code>\n'
                             '<code>Кнопка 2 - http://example2.com</code>\n\n'
                             'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                             '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                             '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.farewell(options.farewell, current="add")
                             )


@router.callback_query(F.data == "mailing")
async def mailing(query: CallbackQuery, repo: Repo):
    options: Option = await repo.get_options()
    options.mailing_text = None
    options.mailing_type = None
    options.mailing_file = None
    options.mailing_keyboard = None
    await repo.commit(options)
    await query.message.edit_text("<b>Меню розсилки:</b>", reply_markup=kb.admin.mailing())


@router.callback_query(MaData.filter())
async def mailing_method(query: CallbackQuery, state: FSMContext, repo: Repo, callback_data: MaData, db_pool, bot: Bot):
    options: Option = await repo.get_options()
    if callback_data.method == "add":
        try:
            await query.message.edit_text('Відправте список URL-кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1 - http://example1.com</code>\n'
                                       '<code>Кнопка 2 - http://example2.com</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                                       '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.mailing(current=callback_data.method), disable_web_page_preview=True)
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Відправте список URL-кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1 - http://example1.com</code>\n'
                                       '<code>Кнопка 2 - http://example2.com</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                                       '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.mailing(current=callback_data.method), disable_web_page_preview=True)
        await state.set_state(Admin.mailing_kb)
    elif callback_data.method == "edit":
        try:
            await query.message.edit_text("<b>Введіть текст розсилки(можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата", reply_markup=kb.admin.mailing(current=callback_data.method))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer("<b>Введіть текст розсилки(можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата", reply_markup=kb.admin.mailing(current=callback_data.method))
        await state.set_state(Admin.mailing_state)
    elif callback_data.method == "clean_kb":
        options.mailing_keyboard = None
        await repo.commit(options)
        try:
            await query.message.edit_text('✅ Кнопки видалено',
                                          reply_markup=kb.admin.mailing())
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('✅ Кнопки видалено',
                                       reply_markup=kb.admin.mailing())
        await state.clear()
    elif callback_data.method == "preview":
        keyboard = ""
        if options.mailing_keyboard:
            buttons = pickle.loads(options.mailing_keyboard)
            buttons.append([InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')])
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)"
        else:
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')]])"
        if options.mailing_file:
            file_type = options.mailing_type
            await eval(f"query.message.answer_{file_type}(options.mailing_file, caption=options.mailing_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})")
        elif options.mailing_text:
            await eval(f"query.message.answer(options.mailing_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})")
    elif callback_data.method == "start_mailing":
        if options.mailing_text == None and options.mailing_file == None:
            try:
                await query.message.edit_text("<b>Для запуску розсилки потрібно додати хочаб файл або текст</b>", reply_markup=kb.admin.mailing(current=callback_data.method))
            except TelegramBadRequest:
                await query.message.delete()
                await query.message.edit_text("<b>Для запуску розсилки потрібно додати хочаб файл або текст</b>", reply_markup=kb.admin.mailing(current=callback_data.method))
        else:
            try:
                await query.message.edit_text("<b>Запустити розсилку повідомлень?</b>", reply_markup=kb.admin.action_confirm())
                await state.set_state(Admin.mailing_confirm)
            except TelegramBadRequest:
                await query.message.delete()
                await query.message.answer("<b>Запустити розсилку повідомлень?</b>", reply_markup=kb.admin.action_confirm())
                await state.set_state(Admin.mailing_confirm)
    else:
        try:
            await query.message.edit_text("<b>Налаштування розсилки:</b>", reply_markup=kb.admin.mailing())
        except TelegramBadRequest:
            pass


@router.callback_query(Admin.mailing_confirm, F.data == "action_yes")
async def start_mailing(query: CallbackQuery, state: FSMContext, repo: Repo, db_pool, bot: Bot):
    await state.clear()
    await query.message.delete()
    msg: Message = await query.message.answer("<b>Розсилку запущено...</b>")
    logger.info(f"Розсилка | Запуск циклу")
    users = await repo.get_users_not_block()
    mailing = Mailing()
    for i in range(4):
        mailing.create_task(msg, db_pool, bot, i, users[i])


@router.message(Admin.mailing_state)
async def mailing_text(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    text = message.html_text
    options.mailing_text = text
    if message.photo:
        file_id = message.photo[-1].file_id
        options.mailing_file, options.mailing_type = file_id, "photo"
        await message.answer_photo(file_id, caption=text+'\n\n✅ <b>Фото успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.mailing())
    elif message.animation:
        file_id = message.animation.file_id
        options.mailing_file, options.mailing_type = file_id, "animation"
        await message.answer_animation(file_id, caption=text+'\n\n✅ <b>Файл успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.mailing())
    elif message.video:
        file_id = message.video.file_id
        options.mailing_file, options.mailing_type = file_id, "video"
        await message.answer_video(file_id, caption=text+'\n\n✅ <b>Відео успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.mailing())
    else:
        await message.answer(text=text+'\n\n✅ <b>Текст успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.mailing(), disable_web_page_preview=True)
    await repo.commit(options)
    await state.clear()


@router.message(Admin.mailing_kb)
async def farewell_kb(message: Message, repo: Repo, state: FSMContext):
    try:
        options: Option = await repo.get_options()
        buttons = []
        for i in message.text.split('\n'):
            pack = []
            for n in i.split(' | '):
                for t, u in [n.split(' - ')]:
                    pack.append(InlineKeyboardButton(text=t, url=u))
            buttons.append(pack)
        options.mailing_keyboard = pickle.dumps(buttons)
        await repo.commit(options)
        await message.answer('✅ Кнопки успішно додано. \n\n<b> Щоб переглянути, натисніть "👀 Переглянути"</b>"', reply_markup=kb.admin.mailing())
        await state.clear()
    except (ValueError, AttributeError):
        await message.answer('Неправильно введено. Спробуй ще раз у наступному форматі:\n\n'
                             '<code>Кнопка 1 - http://example1.com</code>\n'
                             '<code>Кнопка 2 - http://example2.com</code>\n\n'
                             'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                             '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                             '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.mailing(current="add")
                             )


@router.callback_query(F.data == "clean")
async def msg_clean(query: CallbackQuery, state: FSMContext):
    await state.clear()
    await query.message.edit_text("<b>Виберіть тип очистки:</b>", reply_markup=kb.admin.cleaning_type())


@router.callback_query(F.data == "cl_blocked")
async def cl_blocked_confirm(query: CallbackQuery, state: FSMContext):
    await query.message.edit_text("<b>Запускайте після прийому, інакше видалить з 'Неприйняті заявки' і будете приймати руками 😬</b>", reply_markup=kb.admin.action_confirm())
    await state.set_state(Admin.cl_blocked_confirm)


@router.callback_query(F.data == "cl_messages")
async def cl_blocked_confirm(query: CallbackQuery, state: FSMContext):
    await query.message.edit_text("<b>Запустити очистку повідомлень?</b>", reply_markup=kb.admin.action_confirm())
    await state.set_state(Admin.cl_messages_confirm)


@router.callback_query(Admin.cl_blocked_confirm, F.data == "action_yes")
async def start_blocked_cleaning(query: CallbackQuery, db_pool, state: FSMContext, repo: Repo):
    await state.clear()
    await query.message.edit_text("<b>Очистку заблокованих користувачів запущено, дочекайтесь завершення.</b>")
    logger.info(f"Чистка заблокованих | Запуск циклу")
    blocked = await repo.get_blocked_users()
    cleaning = UCleaning()
    await cleaning.cleaning_task(db_pool, blocked, query)


@router.callback_query(Admin.cl_messages_confirm, F.data == "action_yes")
async def start_messages_cleaning(query: CallbackQuery, bot: Bot, db_pool, state: FSMContext, repo: Repo):
    await state.clear()
    await query.message.edit_text("<b>Очистку повідомлень запущено, дочекайтесь завершення.</b>")
    logger.info(f"Чистка повідомлень | Запуск циклу")
    messages_len = await repo.get_messages_len()
    messages = await repo.get_messages(messages_len)
    cleaning = MCleaning()
    for i in range(3):
        cleaning.create_task(db_pool, bot, messages[i], i, query)


@router.callback_query(F.data == "accept_requests")
async def accept_requests(query: CallbackQuery, state: FSMContext):
    await query.message.edit_text("<b>Введіть кількість для прийому.</b>", reply_markup=kb.admin.back())
    await state.set_state(Admin.amount)


@router.message(Admin.amount)
async def requests_amount(message: Message, state: FSMContext, repo: Repo, db_pool, bot: Bot):
    try:
        max_amount = await repo.get_not_received_requests()
        amount = int(message.text)
        if 0 >= amount or max_amount < max_amount:
            raise ValueError
        else:
            asyncio.create_task(approving_task(message, db_pool, bot, amount))
            logger.info(f"Прийняття запитів | Цикл запущено")
            await message.answer("<b>Прийом заявок запущено</b>")
            await state.clear()
    except ValueError:
        await message.answer("<b>Неправильний формат введеного. Спробуй зе раз</b>", reply_markup=kb.admin.back())
        await state.set_state(Admin.amount)


async def approving_task(message: Message, db_pool, bot: Bot, amount: int):
    async with db_pool() as session:
        repo = Repo(session)
        requests = await repo.get_requests_list(amount)
        config = Config()
        chat_id = config.main_channel_id
        successed, errors = 0, 0
        start_time = datetime.datetime.now()
        for request in requests:
            try:
                await bot.approve_chat_join_request(chat_id, request.user_id)
                request.received = True
                await repo.commit(request)
                successed += 1
            except Exception as e:
                print(e)
                errors += 1
        end_date = datetime.datetime.now()
        not_received = await repo.get_not_received_requests()
        await message.delete()
        await message.answer("<b>✅ Прийняття заявок завершено</b>:\n"
                                f"<b>🔘 Кількість</b>: {amount}\n"
                                f"<b>🔘 Успішно</b>: {successed}\n"
                                f"<b>🔘 Помилкові</b>: {errors}\n"
                                f"<b>🔘 Залишилося не прийнятих</b>: {not_received}\n\n"
                                f"<b>⏳ Початок</b>: {start_time.strftime('%m-%d-%Y, %H:%M:%S')}\n"
                                f"<b>⌛️ Кінець</b>: {end_date.strftime('%m-%d-%Y, %H:%M:%S')}\n"
                                f"<b>⏱ Тривалість</b>: {(end_date - start_time).seconds} сек.", reply_markup=kb.admin.back())
        logger.info(f"Прийняття запитів | Цикл завершено")


@router.callback_query(F.data == "answer")
async def first_greeting(query: CallbackQuery, repo: Repo):
    options: Option = await repo.get_options()
    if options.answer_text:
        await query.message.edit_text('Щоб переглянути автовідповідач, натисніть "👀 Переглянути"\n\n Якщо використовуєте капчу, продумуйте порядок відправки 1 та 2 привітання, адже після капчі буде вмикатись запуск автовідповіді, тому що, капча це текст який користувач пише боту.', reply_markup=kb.admin.answer(options.answer, options.answer_delay))

    else:
        await query.message.edit_text("<b>Ви ще не створили автовідповідь</b>\n\n Якщо використовуєте капчу, продумуйте порядок відправки 1 та 2 привітання, адже після капчі буде вмикатись запуск автовідповіді, тому що, капча це текст який користувач пише боту.", reply_markup=kb.admin.answer(options.answer, options.answer_delay))


@router.callback_query(AnswData.filter())
async def answer_method(query: CallbackQuery, state: FSMContext, repo: Repo, callback_data: AnswData):
    options: Option = await repo.get_options()
    if callback_data.method == "disable":
        options.answer = False
        logger.info(f"Автовідповідач | Вимкнуто")
    elif callback_data.method == "enable":
        options.answer = True
        logger.info(f"Автовідповідач | Увімкнуто")
    if callback_data.method == "delete_yes":
        options.answer = False
        options.answer_text = None
        options.answer_delay = None
        options.answer_type = None
        options.answer_file = None
        options.answer_keyboard = None
        logger.info(f"Автовідповідач | Очищено")
    await repo.commit(options)
    if callback_data.method == "add":
        try:
            await query.message.edit_text('Відправте список URL-кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1 - http://example1.com</code>\n'
                                       '<code>Кнопка 2 - http://example2.com</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                                       '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.answer(options.answer, options.answer_delay, current=callback_data.method), disable_web_page_preview=True)
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Відправте список URL-кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1 - http://example1.com</code>\n'
                                       '<code>Кнопка 2 - http://example2.com</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                                       '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.answer(options.answer, options.answer_delay, current=callback_data.method), disable_web_page_preview=True)
        await state.set_state(Admin.answ_kb_state)
    elif callback_data.method == "delete_confirm":
        text = "<b>Очистити автовідповідач?</b>"
        try:
            await query.message.edit_text(text=text, reply_markup=kb.admin.answer_delete("delete_yes"))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer(text=text, reply_markup=kb.admin.answer_delete("delete_yes"))
    elif callback_data.method == "edit":
        try:
            await query.message.edit_text("<b>Введіть текст автовідповідачу (можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата"
                                          , reply_markup=kb.admin.answer(options.answer, options.answer_delay, current=callback_data.method))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer("<b>Введіть текст автовідповідачу (можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата", reply_markup=kb.admin.answer(options.answer, options.answer_delay, current=callback_data.method))
        await state.set_state(Admin.answ_state)
    elif callback_data.method == "delay":
        try:
            await query.message.edit_text("<b>Оберіть затримку</b>:", reply_markup=kb.admin.answer_delay(options.answer_delay))
            await state.set_state(Admin.answ_delay_state)
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer("<b>Оберіть затримку</b>:", reply_markup=kb.admin.answer_delay(options.answer_delay))
            await state.set_state(Admin.answ_delay_state)
    elif callback_data.method == "clean_kb":
        text = "<b>Видалити кнопки автовідповідача?</b>"
        try:
            await query.message.edit_text(text=text, reply_markup=kb.admin.answer_delete("clean_kb_yes"))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer(text=text, reply_markup=kb.admin.answer_delete("clean_kb_yes"))
    elif callback_data.method == "clean_kb_yes":
        options.answer_keyboard = None
        await repo.commit(options)
        try:
            await query.message.edit_text('✅ Кнопки видалено',
                                          reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('✅ Кнопки видалено',
                                       reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay))
        await state.clear()
        logger.info(f"Автовідповідач | Кнопки видалено")
    elif callback_data.method == "preview":
        keyboard = ""
        if options.answer_keyboard:
            buttons = pickle.loads(options.answer_keyboard)
            buttons.append([InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')])
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)"
        else:
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')]])"
        if options.answer_file:
            file_type = options.answer_type
            await eval(f"query.message.answer_{file_type}(options.answer_file, caption=options.answer_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})")
        elif options.answer_text:
            await eval(f"query.message.answer(options.answer_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})")
    elif options.answer_text:
        try:
            await query.message.edit_text('Щоб переглянути автовідповідач, натисніть "👀 Переглянути"',
                                          reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Щоб переглянути автовідповідач, натисніть "👀 Переглянути"',
                                          reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay))
    else:
        try:
            await query.message.edit_text("<b>Ви ще не створили автовідповідач</b>", reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay))
        except TelegramBadRequest:
            pass


@router.message(Admin.answ_state)
async def answer_text(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    text = message.html_text
    options.answer_text = text
    if message.photo:
        file_id = message.photo[-1].file_id
        options.answer_file, options.answer_type = file_id, "photo"
        await message.answer_photo(file_id, caption=text+'\n\n✅ <b>Фото успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay))
    elif message.animation:
        file_id = message.animation.file_id
        options.answer_file, options.answer_type = file_id, "animation"
        await message.answer_animation(file_id, caption=text+'\n\n✅ <b>Файл успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay))
    elif message.video:
        file_id = message.video.file_id
        options.answer_file, options.answer_type = file_id, "video"
        await message.answer_video(file_id, caption=text+'\n\n✅ <b>Відео успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay))
    else:
        await message.answer(text=text+'\n\n✅ <b>Текст успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay), disable_web_page_preview=True)
    logger.info(f"Автовідповідач | Зміна тексту/файлу")
    await repo.commit(options)
    await state.clear()


@router.message(Admin.answ_kb_state)
async def answer_kb(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    try:
        buttons = []
        for i in message.text.split('\n'):
            pack = []
            for n in i.split(' | '):
                for t, u in [n.split(' - ')]:
                    pack.append(InlineKeyboardButton(text=t, url=u))
            buttons.append(pack)
        options.answer_keyboard = pickle.dumps(buttons)
        await repo.commit(options)
        await message.answer('✅ Кнопки успішно додано. \n\n<b> Щоб переглянути, натисніть "👀 Переглянути"</b>"', reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay))
        await state.clear()
        logger.info(f"Автовідповідач | Зміна кнопок")
    except (ValueError, AttributeError):
        await message.answer('Неправильно введено. Спробуй ще раз у наступному форматі:\n\n'
                             '<code>Кнопка 1 - http://example1.com</code>\n'
                             '<code>Кнопка 2 - http://example2.com</code>\n\n'
                             'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                             '<code>Кнопка 1 - http://example1.com | Кнопка 2 - http://example2.com</code>\n'
                             '<code>Кнопка 3 - http://example3.com | Кнопка 4 - http://example4.com</code>', reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay, current="add")
                             )


@router.callback_query(Admin.answ_delay_state, F.data.in_(["0", "5", "10", "20", "30", "60", "120", "150", "180", "210", "240", "300", "600", "900"]))
async def answer_delay(query: CallbackQuery, state: FSMContext, repo: Repo):
    delay = int(query.data)
    options: Option = await repo.get_options()
    options.answer_delay = delay
    await repo.commit(options)
    await query.message.edit_text(f"✅ Затримку успішно додано.", reply_markup=kb.admin.answer(options.answer,
                                                                               options.answer_delay))
    logger.info(f"Автовідповідач | Зміна затримки")
    await state.clear()


@router.callback_query(F.data == "captcha")
async def captcha(query: CallbackQuery, repo: Repo):
    options: Option = await repo.get_options()
    if options.captcha_text:
        await query.message.edit_text('Щоб переглянути капчу, натисніть "👀 Переглянути"\n\n Капча допоможе Вам взаємодіяти з користувачем, не забудьте поставити кнопки, при натисканні на які користувач відправить текст який ви встановите.', reply_markup=kb.admin.captcha(options.captcha))

    else:
        await query.message.edit_text("<b>Ви ще не створили капчу</b>\n\n Капча допоможе Вам взаємодіяти з користувачем, не забудьте поставити кнопки, при натисканні на які користувач відправить текст який ви встановите.", reply_markup=kb.admin.captcha(options.captcha))


@router.callback_query(CaData.filter())
async def captcha_method(query: CallbackQuery, state: FSMContext, repo: Repo, callback_data: CaData):
    options: Option = await repo.get_options()
    if callback_data.method == "disable":
        options.captcha = False
        logger.info(f"Капча | Вимкнуто")
    elif callback_data.method == "enable":
        options.captcha = True
        logger.info(f"Капча | Увімкнуто")
    if callback_data.method == "delete_yes":
        options.captcha = False
        options.captcha_text = None
        options.captcha_type = None
        options.captcha_file = None
        options.captcha_keyboard = None
        options.captcha_filter = None
        logger.info(f"Капча | Очищено")
    await repo.commit(options)
    if callback_data.method == "add":
        try:
            await query.message.edit_text('Відправте список кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1</code>\n'
                                       '<code>Кнопка 2</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 | Кнопка 2</code>\n'
                                       '<code>Кнопка 3 | Кнопка 4</code>', reply_markup=kb.admin.captcha(options.captcha, current=callback_data.method), disable_web_page_preview=True)
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Відправте список кнопок у наступному форматі:\n\n'
                                       '<code>Кнопка 1</code>\n'
                                       '<code>Кнопка 2</code>\n\n'
                                       'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                                       '<code>Кнопка 1 | Кнопка 2</code>\n'
                                       '<code>Кнопка 3 | Кнопка 4</code>', reply_markup=kb.admin.captcha(options.captcha, current=callback_data.method), disable_web_page_preview=True)
        await state.set_state(Admin.ca_kb_state)
    elif callback_data.method == "delete_confirm":
        text = "<b>Очистити капчу повністю?</b>"
        try:
            await query.message.edit_text(text=text, reply_markup=kb.admin.captcha_delete("delete_yes"))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer(text=text, reply_markup=kb.admin.captcha_delete("delete_yes"))
    elif callback_data.method == "edit":
        try:
            await query.message.edit_text("<b>Введіть текст капчі(можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата", reply_markup=kb.admin.captcha(options.captcha, current=callback_data.method))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer("<b>Введіть текст капчі(можна прикріпити фото/відео/анімацію)</b>\n\n"
                                          "Доступні змінні:\n"
                                          "<code>{user_id}</code> - айді користувача\n"
                                          "<code>{first_name}</code> - ім'я користувача\n"
                                          "<code>{fullname}</code> - ім'я та прізвище користувача\n"
                                          "<code>{yesterday}</code> - вчорашня дата\n"
                                          "<code>{today}</code> - сьогоднішня дата\n"
                                          "<code>{tomorrow}</code> – завтрашня дата", reply_markup=kb.admin.captcha(options.captcha, current=callback_data.method))
        await state.set_state(Admin.ca_state)
    elif callback_data.method == "clean_kb":
        text = "<b>Видалити кнопки капчі?</b>"
        try:
            await query.message.edit_text(text=text, reply_markup=kb.admin.captcha_delete("clean_kb_yes"))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer(text=text, reply_markup=kb.admin.captcha_delete("clean_kb_yes"))
    elif callback_data.method == "clean_kb_yes":
        options.captcha_keyboard = None
        await repo.commit(options)
        try:
            await query.message.edit_text('✅ Кнопки видалено',
                                          reply_markup=kb.admin.captcha(options.captcha))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('✅ Кнопки видалено',
                                       reply_markup=kb.admin.captcha(options.captcha))
        await state.clear()
        logger.info(f"Капча | Кнопки видалено")
    elif callback_data.method == "preview":
        keyboard = ""
        if options.captcha_keyboard:
            buttons = pickle.loads(options.captcha_keyboard)
            buttons.append([KeyboardButton(text='❌ Закрити')])
            keyboard = ", reply_markup=ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)"
        else:
            keyboard = ", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='❌ Закрити', callback_data='preview_close')]])"
        if options.captcha_file:
            file_type = options.captcha_type
            msg: Message = await eval(f"query.message.answer_{file_type}(options.captcha_file, caption=options.captcha_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))){keyboard})")
            await state.update_data(message_id=msg.message_id)
        elif options.captcha_text:
            msg: Message = await eval(f"query.message.answer(options.captcha_text.format(user_id=query.from_user.id, first_name=query.from_user.first_name, fullname=query.from_user.full_name, yesterday=((datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')), today=datetime.datetime.now().strftime('%Y-%m-%d'), tomorrow=((datetime.datetime.now() + datetime.timedelta(days=1)).strftime('%Y-%m-%d'))), disable_web_page_preview=True{keyboard})")
            await state.update_data(message_id=msg.message_id)
    elif options.captcha_text:
        try:
            await query.message.edit_text('Щоб переглянути капчу, натисніть "👀 Переглянути"',
                                          reply_markup=kb.admin.captcha(options.captcha))
        except TelegramBadRequest:
            await query.message.delete()
            await query.message.answer('Щоб переглянути капчу, натисніть "👀 Переглянути"',
                                       reply_markup=kb.admin.captcha(options.captcha))

    else:
        try:
            await query.message.edit_text("<b>Ви ще не створили капчу</b>", reply_markup=kb.admin.captcha(options.captcha))
        except TelegramBadRequest:
            pass


@router.message(Admin.ca_state)
async def first_greeting_text(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    text = message.html_text
    options.captcha_text = text
    if message.photo:
        file_id = message.photo[-1].file_id
        options.captcha_file, options.captcha_type = file_id, "photo"
        await message.answer_photo(file_id, caption=text+'\n\n✅ <b>Фото успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.captcha(options.captcha))
    elif message.animation:
        file_id = message.animation.file_id
        options.captcha_file, options.captcha_type = file_id, "animation"
        await message.answer_animation(file_id, caption=text+'\n\n✅ <b>Файл успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.captcha(options.captcha))
    elif message.video:
        file_id = message.video.file_id
        options.captcha_file, options.captcha_type = file_id, "video"
        await message.answer_video(file_id, caption=text+'\n\n✅ <b>Відео успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.captcha(options.captcha))
    else:
        await message.answer(text=text+'\n\n✅ <b>Текст успішно додано.\n\nЩоб переглянути, натисніть "👀 Переглянути"</b>', reply_markup=kb.admin.captcha(options.captcha), disable_web_page_preview=True)
    logger.info(f"Капча | Зміна тексту/файлу")
    await repo.commit(options)
    await state.clear()


@router.message(Admin.ca_kb_state)
async def first_greeting_kb(message: Message, repo: Repo, state: FSMContext):
    options: Option = await repo.get_options()
    try:
        buttons = []
        filter = []
        for i in message.text.split('\n'):
            pack = []
            for n in i.split(' | '):
                pack.append(KeyboardButton(text=n))
                filter.append(n)
            buttons.append(pack)
        options.captcha_keyboard = pickle.dumps(buttons)
        options.captcha_filter = filter
        await repo.commit(options)
        await message.answer('✅ Кнопки успішно додано. \n\n<b> Щоб переглянути, натисніть "👀 Переглянути"</b>"', reply_markup=kb.admin.captcha(options.captcha))
        await state.clear()
        logger.info(f"Капча | Зміна кнопок")
    except (ValueError, AttributeError):
        await message.answer('Неправильно введено. Спробуй ще раз у наступному форматі:\n\n'
                             '<code>Кнопка 1</code>\n'
                             '<code>Кнопка 2 </code>\n\n'
                             'Використовуй "|", щоб додати до 4-х кнопок в один рядок (максимум 10 рядків):\n\n'
                             '<code>Кнопка 1 | Кнопка 2</code>\n'
                             '<code>Кнопка 3 | Кнопка 4</code>', reply_markup=kb.admin.captcha(options.captcha, current="add")
                             )


@router.callback_query(F.data == "preview_close")
async def preview_cancel(query: CallbackQuery, state: FSMContext):
    await query.message.delete()
    await state.clear()


@router.message(F.text == '❌ Закрити')
async def preview_delete(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    try:
        await message.delete()
        await bot.delete_message(chat_id=message.from_user.id, message_id=data['message_id'])
    except Exception as e:
        print(e)
        pass
    finally:
        await state.clear()


