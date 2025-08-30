from aiogram.filters.callback_data import CallbackData


class FgData(CallbackData, prefix="first_greeting"):
    method: str


class SgData(CallbackData, prefix="second_greeting"):
    method: str


class FwData(CallbackData, prefix="farewell"):
    method: str


class MaData(CallbackData, prefix="mailing"):
    method: str


class AnswData(CallbackData, prefix="answer"):
    method: str


class CaData(CallbackData, prefix="captcha"):
    method: str

