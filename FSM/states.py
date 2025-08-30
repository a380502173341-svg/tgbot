from aiogram.fsm.state import State, StatesGroup


class Admin(StatesGroup):
    fg_state = State()
    fg_kb_state = State()
    fg_delay_state = State()
    sg_state = State()
    sg_kb_state = State()
    sg_delay_state = State()
    fw_state = State()
    fw_kb_state = State()
    mailing_state = State()
    mailing_kb = State()
    cl_blocked_confirm = State()
    cl_messages_confirm = State()
    amount = State()
    mailing_confirm = State()
    answ_state = State()
    answ_kb_state = State()
    answ_delay_state = State()
    ca_state = State()
    ca_kb_state = State()


class UserStates(StatesGroup):
    captcha = State()
