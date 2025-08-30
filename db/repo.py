from math import ceil
from typing import List

from sqlalchemy.ext.asyncio import AsyncEngine

from config import Config
from db.base.base import Base
from db.base.repo import BaseRepo

import uuid
from datetime import datetime, timedelta

from sqlalchemy.exc import ProgrammingError
from sqlalchemy import delete, func, select, update, text
from sqlalchemy.ext.asyncio import AsyncSession

from .models import User, Request, Option, Message


async def proceed_schemas(async_engine: AsyncEngine) -> None:
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


class Repo(BaseRepo):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def add_user(self, id: int, first_name: str, fullname: str, username, blocked=False, blocked_date: datetime=None) -> None:
        user = User(id=id, first_name=first_name, fullname=fullname, username=username, blocked=blocked, blocked_date=blocked_date)
        await self.commit(user)

    async def get_user(self, id: int):
        stmt = select(User).where(User.id == id)
        return await self._scalar(stmt)

    async def get_count_users_by_period(self, period: int):
        from_date = datetime.now() - timedelta(days=period)
        stmt = (
            select(func.count(User.id))
            .where(User.creation_date >= from_date)
        )
        return await self._scalar(stmt)

    async def get_count_users(self):
        stmt = (
            select(func.count(User.id))
        )
        return await self._scalar(stmt)

    async def get_count_blocked(self):
        stmt = (
            select(func.count(User.id)).where(User.blocked)
        )
        return await self._scalar(stmt)

    async def get_count_requests(self, period: int):
        from_date = datetime.now() - timedelta(days=period)
        stmt = (
            select(func.count(Request.id))
            .where(Request.creation_date >= from_date)
        )
        return await self._scalar(stmt)

    async def get_count_blocked_p(self, period: int):
        from_date = datetime.now() - timedelta(days=period)
        stmt = (
            select(func.count(User.id))
            .where(User.blocked)
            .where(User.blocked_date >= from_date)
        )
        return await self._scalar(stmt)

    async def get_not_received_requests(self):
        stmt = (
            select(func.count(Request.user_id))
            .where(Request.received == False)
        )
        return await self._scalar(stmt)

    async def get_not_received_requests_by_period(self, period: int):
        from_date = datetime.now() - timedelta(days=period)
        stmt = (
            select(func.count(Request.user_id))
            .where(Request.received == False)
            .where(Request.creation_date >= from_date)
        )
        return await self._scalar(stmt)

    async def add_options(self) -> None:
        config = Config()
        if (await self._scalar(select(Option).where(Option.channel_id == config.main_channel_id*-1))) == None:
            channel = Option(channel_id=config.main_channel_id*-1)
            await self.commit(channel)

    async def get_options(self):
        config = Config()
        stmt = select(Option).where(Option.channel_id == config.main_channel_id*-1)
        return await self._scalar(stmt)

    async def add_request(self, user_id: int) -> None:
        request = Request(user_id=user_id)
        await self.commit(request)

    async def get_request(self, user_id: int) -> Request:
        stmt = select(Request).where(Request.user_id == user_id)
        return await self._scalar(stmt)

    async def get_users_not_block(self):
        len_of_users = await self._scalar(select(func.count(User.id)).where(User.blocked == False))
        limit = ceil(len_of_users / 4)
        offset = limit
        result = []
        result.append((await self._scalars_all(select(User).where(User.blocked == False).limit(limit))))
        for i in range(4):
            result.append((await self._scalars_all(select(User).where(User.blocked == False).offset(offset).limit(limit))))
            offset += limit
        return result

    async def add_message(self, message_id: int, user_id: int) -> None:
        message = Message(message_id=message_id, user_id=user_id)
        await self.commit(message)

    async def get_messages(self, message_len: int):
        time = datetime.now() - timedelta(hours=48)
        limit = ceil(message_len / 3)
        offset = limit
        result = []
        result.append((await self._scalars_all(select(Message).where(Message.creation_date >= time).limit(limit))))
        for i in range(3):
            result.append((await self._scalars_all(select(Message).where(Message.creation_date >= time).offset(offset).limit(limit))))
            offset += limit
        return result

    async def delete_message(self, message_id: int) -> None:
        stmt = delete(Message).where(Message.message_id == message_id)
        await self._execute(stmt)
        await self.commit()

    async def get_requests_list(self, limit: int) -> List[Request]:
        stmt = select(Request).where(Request.received == False).limit(limit)
        return await self._scalars_all(stmt)

    async def get_messages_len(self):
        time = datetime.now() - timedelta(hours=48)
        stmt = select(func.count(Message.message_id)).where(Message.creation_date >= time)
        return await self._scalar(stmt)

    async def get_blocked_users(self):
        stmt = select(User).where(User.blocked)
        return await self._scalars_all(stmt)

    async def delete_user(self, user_id: int) -> None:
        stmt = delete(Request).where(Request.user_id == user_id)
        await self._execute(stmt)
        stmt = delete(User).where(User.id == user_id)
        await self._execute(stmt)
        await self.commit()

    async def get_last_message(self, user_id: int):
        message_id = await self._scalar(select(Message.message_id).where(Message.user_id == user_id).order_by(Message.creation_date.desc()).limit(1))
        stmt = delete(Message).where(Message.message_id == message_id)
        await self._execute(stmt)
        await self.commit()
        return message_id

    async def get_active_users(self) -> int:
        stmt = select(func.count(User.id)).where((User.active == True) & (User.blocked == False))
        return await self._scalar(stmt)
