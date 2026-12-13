"""Bot kursini ko'rsatadigan banklar.

Yangi bank qo'shish = shu ro'yxatga bitta qator (provayder allaqachon bor bo'lsa).
Ro'yxat tartibi = botdagi tartib.

Ochiq ma'lumot formatidagi boshqa banklar (11.0 da tekshirilgan, keyinroq qo'shiladi):
    BankSource("mkbank",  "Mikrokreditbank", OPEN_DATA, "https://mkbank.uz/uz/services/open_data/rates/json/"),
    BankSource("turon",   "Turonbank",       OPEN_DATA, "https://turonbank.uz/uz/services/open_data/rates/json/"),
    BankSource("aloqa",   "Aloqabank",       OPEN_DATA, "https://aloqabank.uz/uz/services/open_data/rates/json/"),
Ipoteka bank qo'shilmagan: bank.uz'da kurslari eskirgan (11.0).
"""

from bot.services.banks.base import BANKUZ, OPEN_DATA, BankSource

BANKS: list[BankSource] = [
    BankSource("nbu",        "NBU",          BANKUZ,    "https://bank.uz/currency/bank/nbu"),
    BankSource("hamkorbank", "Hamkorbank",   BANKUZ,    "https://bank.uz/currency/bank/hamkorbank"),
    BankSource("poytaxt",    "Poytaxt bank", OPEN_DATA, "https://poytaxtbank.uz/en/services/open_data/rates/json/"),
]
