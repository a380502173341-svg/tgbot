from aiogram.filters import BaseFilter
from aiogram.types import Message

from db.models import User


class IsAdminFilter(BaseFilter):
    async def __call__(self, message: Message, user: User) -> bool:
        return user.is_admin
