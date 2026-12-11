"""O'zimizning filtrlar."""

from aiogram.filters import Filter
from aiogram.types import Message

from bot.i18n import translations


class MenuButton(Filter):
    """Menyu tugmasini istalgan tilda taniydi.

        @router.message(MenuButton("rates"))   # "💵 Kurslar", "💵 Курсы", "💵 Rates" ...

    Kod tugma matniga emas, kalitga bog'langan: foydalanuvchi tilni almashtirgandan
    keyin eski menyudagi tugmani bossa ham, u to'g'ri ishlaydi.
    """

    def __init__(self, key: str) -> None:
        self.key = key
        self.texts = frozenset(translations(f"menu.{key}").values())

    async def __call__(self, message: Message) -> bool:
        return message.text in self.texts

    def __str__(self) -> str:
        return f"MenuButton({self.key!r})"
