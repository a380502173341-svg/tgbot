import uuid

from sqlalchemy import Column, BigInteger, Boolean, func, DateTime, VARCHAR, String, Integer, ForeignKey
from sqlalchemy.ext.mutable import MutableList

from config import Config
from db.base.base import Base
from sqlalchemy.dialects.postgresql import UUID, BYTEA, ARRAY


class User(Base):
    config = Config()
    __tablename__ = f"users_{str(config.main_channel_id)[1:]}"

    id = Column(BigInteger, primary_key=True)
    first_name = Column(VARCHAR(128), nullable=False)
    fullname = Column(VARCHAR(128), nullable=False)
    username = Column(VARCHAR(32), nullable=True)
    is_admin = Column(Boolean, default=False, nullable=False)
    active = Column(Boolean, default=False, nullable=False)
    creation_date = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    blocked = Column(Boolean, default=False, nullable=False)
    blocked_date = Column(DateTime(timezone=True), default=None, nullable=True)


class Request(Base):
    config = Config()
    __tablename__ = f"requests_{str(config.main_channel_id)[1:]}"

    user_id = Column(BigInteger, ForeignKey(f"users_{str(config.main_channel_id)[1:]}.id"), unique=True, nullable=False, primary_key=True)
    creation_date = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    received = Column(Boolean, default=False, nullable=False)


class Option(Base):
    config = Config()
    __tablename__ = f"options"

    channel_id = Column(BigInteger, primary_key=True, default=config.main_channel_id*-1, nullable=False)
    first_greeting = Column(Boolean, default=False, nullable=False)
    first_greeting_before = Column(Boolean, default=True, nullable=False)
    first_greeting_text = Column(String, default=None, nullable=True)
    first_greeting_delay = Column(Integer, default=None, nullable=True)
    first_greeting_type = Column(String, default=None, nullable=True)
    first_greeting_file = Column(String, default=None, nullable=True)
    first_greeting_keyboard = Column(BYTEA, default=None, nullable=True)
    second_greeting = Column(Boolean, default=False, nullable=False)
    second_greeting_text = Column(String, default=None, nullable=True)
    second_greeting_delay = Column(Integer, default=None, nullable=True)
    second_greeting_type = Column(String, default=None, nullable=True)
    second_greeting_file = Column(String, default=None, nullable=True)
    second_greeting_keyboard = Column(BYTEA, default=None, nullable=True)
    farewell = Column(Boolean, default=False, nullable=False)
    farewell_text = Column(String, default=None, nullable=True)
    farewell_type = Column(String, default=None, nullable=True)
    farewell_file = Column(String, default=None, nullable=True)
    farewell_keyboard = Column(BYTEA, default=None, nullable=True)
    mailing_text = Column(String, default=None, nullable=True)
    mailing_type = Column(String, default=None, nullable=True)
    mailing_file = Column(String, default=None, nullable=True)
    mailing_keyboard = Column(BYTEA, default=None, nullable=True)
    answer = Column(Boolean, default=False, nullable=False)
    answer_text = Column(String, default=None, nullable=True)
    answer_delay = Column(Integer, default=None, nullable=True)
    answer_type = Column(String, default=None, nullable=True)
    answer_file = Column(String, default=None, nullable=True)
    answer_keyboard = Column(BYTEA, default=None, nullable=True)
    captcha = Column(Boolean, default=False, nullable=False)
    captcha_text = Column(String, default=None, nullable=True)
    captcha_type = Column(String, default=None, nullable=True)
    captcha_file = Column(String, default=None, nullable=True)
    captcha_keyboard = Column(BYTEA, default=None, nullable=True)
    captcha_filter = Column(MutableList.as_mutable(ARRAY(VARCHAR)), default=None, nullable=True)


class Message(Base):
    config = Config()
    __tablename__ = f"messages_{str(config.main_channel_id)[1:]}"

    message_id = Column(BigInteger, primary_key=True, nullable=False)
    user_id = Column(BigInteger, nullable=False)
    creation_date = Column(DateTime(timezone=True), default=func.now(), nullable=False)
