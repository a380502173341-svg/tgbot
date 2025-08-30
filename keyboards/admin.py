from aiogram.utils.keyboard import InlineKeyboardBuilder
from callback_data.data import FgData, SgData, FwData, MaData, AnswData, CaData


def admin() -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    kb.button(text="🖐 Привітання", callback_data="first_greeting")
    kb.button(text="👋 Привітання №2", callback_data="second_greeting")
    kb.button(text="🚪 Прощання", callback_data="farewell")
    kb.button(text="📢 Розсилка", callback_data="mailing")
    kb.button(text="☑️ Прийом заявок", callback_data="accept_requests")
    kb.button(text="🗑 Чистка", callback_data="clean")
    kb.button(text="🚷 Капча", callback_data="captcha")
    kb.button(text="💬 Автовідповідач", callback_data="answer")
    kb.button(text="🔄 Оновити статистику", callback_data="restart")
    kb.adjust(2, 2, 2, 2, 1)

    return kb.as_markup()


def first_greeting(active: bool, before: bool, delay: float = None, current: str = None) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    if current != "edit":
        kb.button(text="✏️ Додати / Редагувати", callback_data=FgData(method="edit"))
    if active:
        kb.button(text="🟢 Активно", callback_data=FgData(method="disable"))
    else:
        kb.button(text="🔴 Не активно", callback_data=FgData(method="enable"))
    if delay != None:
        kb.button(text=f"⏳ Затримка ({delay})", callback_data=FgData(method="delay"))
    else:
        kb.button(text="⏳ Затримка", callback_data=FgData(method="delay"))
    if current != "add":
        kb.button(text="🔗 Додати кнопки", callback_data=FgData(method="add"))
    if current == "add":
        kb.button(text="✂️ Видалити кнопки", callback_data=FgData(method="clean_kb"))
    if before:
        kb.button(text="⬇️ Подача", callback_data=FgData(method="after"))
    else:
        kb.button(text="⬆️ Прийом", callback_data=FgData(method="before"))
    kb.button(text="🗑 Видалити", callback_data=FgData(method="delete_confirm"))
    kb.button(text="👀 Переглянути", callback_data=FgData(method="preview"))
    kb.button(text="🔙 Назад", callback_data="back")
    if current == "edit":
        kb.adjust(2, 2, 1)
    elif current == "add":
        kb.adjust(1, 1, 2, 1)
    else:
        kb.adjust(1, 2, 2, 1)

    return kb.as_markup()


def first_greeting_delay(delay: int = None):
    kb = InlineKeyboardBuilder()
    delay_list = ["0", "5", "10", "20", "30", "60", "120", "150", "180", "210", "240", "300", "600", "900"]
    for i in delay_list:
        if str(delay) == i:
            kb.button(text="✔️" + i, callback_data=i)
        else:
            kb.button(text=i, callback_data=i)

    kb.button(text="🔙 Назад", callback_data="second_greeting")
    kb.adjust(3, 3, 3, 3, 2, 1)

    return kb.as_markup()


def first_greeting_delete(method: str) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    kb.button(text="✔️ Так", callback_data=FgData(method=method))
    kb.button(text="🔙 Назад", callback_data="back")
    kb.adjust(1)

    return kb.as_markup()


def second_greeting(active: bool, delay: float = None, current: str = None) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    if current != "edit":
        kb.button(text="✏️ Додати / Редагувати", callback_data=SgData(method="edit"))
    if active:
        kb.button(text="🟢 Активно", callback_data=SgData(method="disable"))
    else:
        kb.button(text="🔴 Не активно", callback_data=SgData(method="enable"))
    if delay != None:
        kb.button(text=f"⏳ Затримка ({delay})", callback_data=SgData(method="delay"))
    else:
        kb.button(text="⏳ Затримка", callback_data=SgData(method="delay"))
    if current != "add":
        kb.button(text="🔗 Додати кнопки", callback_data=SgData(method="add"))
    if current == "add":
        kb.button(text="✂️ Видалити кнопки", callback_data=SgData(method="clean_kb"))

    kb.button(text="🗑 Видалити", callback_data=SgData(method="delete_confirm"))
    kb.button(text="👀 Переглянути", callback_data=SgData(method="preview"))
    kb.button(text="🔙 Назад", callback_data="back")
    if current == "edit":
        kb.adjust(2, 2, 1)
    elif current == "add":
        kb.adjust(1, 1, 2, 1)
    else:
        kb.adjust(1, 2, 2, 1)

    return kb.as_markup()


def second_greeting_delete(method: str) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    kb.button(text="✔️ Так", callback_data=SgData(method=method))
    kb.button(text="🔙 Назад", callback_data="back")
    kb.adjust(1)

    return kb.as_markup()


def second_greeting_delay(delay: int = None):
    kb = InlineKeyboardBuilder()
    delay_list = ["0", "5", "10", "20", "30", "60", "120", "150", "180", "210", "240", "300", "600", "900"]
    for i in delay_list:
        if str(delay) == i:
            kb.button(text="✔️" + i, callback_data=i)
        else:
            kb.button(text=i, callback_data=i)

    kb.button(text="🔙 Назад", callback_data="second_greeting")
    kb.adjust(3, 3, 3, 3, 2, 1)

    return kb.as_markup()


def farewell(active: bool, current: str = None) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    if current != "edit":
        kb.button(text="✏️ Додати / Редагувати", callback_data=FwData(method="edit"))
    if active:
        kb.button(text="🟢 Активно", callback_data=FwData(method="disable"))
    else:
        kb.button(text="🔴 Не активно", callback_data=FwData(method="enable"))
    if current != "add":
        kb.button(text="🔗 Додати кнопки", callback_data=FwData(method="add"))
    if current == "add":
        kb.button(text="✂️ Видалити кнопки", callback_data=FwData(method="clean_kb"))

    kb.button(text="🗑 Видалити", callback_data=FwData(method="delete_confirm"))
    kb.button(text="👀 Переглянути", callback_data=FwData(method="preview"))
    kb.button(text="🔙 Назад", callback_data="back")
    if current == "edit":
        kb.adjust(2, 2, 1)
    elif current == "add":
        kb.adjust(1, 1, 2, 1)
    else:
        kb.adjust(1, 2, 1)

    return kb.as_markup()


def farewell_delete(method: str) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    kb.button(text="✔️ Так", callback_data=FwData(method=method))
    kb.button(text="🔙 Назад", callback_data="back")
    kb.adjust(1)

    return kb.as_markup()


def mailing(current: str = None) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    if current != "edit":
        kb.button(text="✏️ Додати / Редагувати", callback_data=MaData(method="edit"))
    if current != "add":
        kb.button(text="🔗 Додати кнопки", callback_data=MaData(method="add"))
    if current == "add":
        kb.button(text="✂️ Видалити кнопки", callback_data=MaData(method="clean_kb"))
    kb.button(text="👀 Переглянути", callback_data=MaData(method="preview"))
    if current != "start_mailing":
        kb.button(text="▶️ Запустити", callback_data=MaData(method="start_mailing"))
    kb.button(text="🔙 Назад", callback_data="back")
    if current != None:
        kb.adjust(1, 1, 1)
    else:
        kb.adjust(2, 1, 1)

    return kb.as_markup()


def back() -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    kb.button(text="🔙 Назад", callback_data="back")

    return kb.as_markup()


def cleaning_type() -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    kb.button(text="📛 Чистка бази", callback_data="cl_blocked")
    kb.button(text="💭 Чистка повідомлень", callback_data="cl_messages")
    kb.button(text="🔙 Назад", callback_data="back")
    kb.adjust(2)

    return kb.as_markup()


def action_confirm() -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    kb.button(text="✔️ Так", callback_data="action_yes")
    kb.button(text="🔙 Назад", callback_data="back")
    kb.adjust(1)

    return kb.as_markup()


def answer(active: bool, delay: float = None, current: str = None) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    if current != "edit":
        kb.button(text="✏️ Додати / Редагувати", callback_data=AnswData(method="edit"))
    if active:
        kb.button(text="🟢 Активно", callback_data=AnswData(method="disable"))
    else:
        kb.button(text="🔴 Не активно", callback_data=AnswData(method="enable"))
    if delay != None:
        kb.button(text=f"⏳ Затримка ({delay})", callback_data=AnswData(method="delay"))
    else:
        kb.button(text="⏳ Затримка", callback_data=AnswData(method="delay"))
    if current != "add":
        kb.button(text="🔗 Додати кнопки", callback_data=AnswData(method="add"))
    if current == "add":
        kb.button(text="✂️ Видалити кнопки", callback_data=AnswData(method="clean_kb"))

    kb.button(text="🗑 Видалити", callback_data=AnswData(method="delete_confirm"))
    kb.button(text="👀 Переглянути", callback_data=AnswData(method="preview"))
    kb.button(text="🔙 Назад", callback_data="back")
    if current == "edit":
        kb.adjust(2, 2, 1)
    elif current == "add":
        kb.adjust(1, 1, 2, 1)
    else:
        kb.adjust(1, 2, 2, 1)

    return kb.as_markup()


def answer_delete(method: str) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    kb.button(text="✔️ Так", callback_data=AnswData(method=method))
    kb.button(text="🔙 Назад", callback_data="back")
    kb.adjust(1)

    return kb.as_markup()


def answer_delay(delay: int = None):
    kb = InlineKeyboardBuilder()
    delay_list = ["0", "5", "10", "20", "30", "60", "120", "150", "180", "210", "240", "300", "600", "900"]
    for i in delay_list:
        if str(delay) == i:
            kb.button(text="✔️" + i, callback_data=i)
        else:
            kb.button(text=i, callback_data=i)

    kb.button(text="🔙 Назад", callback_data="answer")
    kb.adjust(3, 3, 3, 3, 2, 1)

    return kb.as_markup()


def captcha(active: bool, current: str = None) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    if current != "edit":
        kb.button(text="✏️ Додати / Редагувати", callback_data=CaData(method="edit"))
    if active:
        kb.button(text="🟢 Активно", callback_data=CaData(method="disable"))
    else:
        kb.button(text="🔴 Не активно", callback_data=CaData(method="enable"))
    if current != "add":
        kb.button(text="🔗 Додати кнопки", callback_data=CaData(method="add"))
    if current == "add":
        kb.button(text="✂️ Видалити кнопки", callback_data=CaData(method="clean_kb"))
    kb.button(text="🗑 Видалити", callback_data=CaData(method="delete_confirm"))
    kb.button(text="👀 Переглянути", callback_data=CaData(method="preview"))
    kb.button(text="🔙 Назад", callback_data="back")
    if current == "edit":
        kb.adjust(2, 2, 1)
    elif current == "add":
        kb.adjust(1, 1, 2, 1)
    else:
        kb.adjust(1, 2, 2, 1)

    return kb.as_markup()


def captcha_delete(method: str) -> InlineKeyboardBuilder.as_markup:
    kb = InlineKeyboardBuilder()

    kb.button(text="✔️ Так", callback_data=CaData(method=method))
    kb.button(text="🔙 Назад", callback_data="back")
    kb.adjust(1)

    return kb.as_markup()