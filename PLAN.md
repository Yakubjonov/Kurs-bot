# Kurs-bot: ish rejasi

O'zbekistondagi valyuta kurslarini ko'rsatuvchi Telegram bot (Python, aiogram 3).
Kurslar Markaziy bank API'sidan olinadi: `https://cbu.uz/uz/arkhiv-kursov-valyut/json/`

> **Holat belgilari:** `[ ]` bajarilmagan · `[x]` bajarilgan
> **Hozirgi bosqich:** 6-bosqich

---

## Ish qoidalari

1. Har bir bosqich tugaganda shu faylda `[x]` bilan belgilanadi.
2. Har bir bosqich oxirida ingliz tilidagi mazmunli xabar bilan git commit qilinadi
   (masalan: `Add /start command handler`).
3. Har bir buyruq ishga tushirilishidan va har bir fayl yaratilishidan oldin
   u nima qilishi oddiy tilda tushuntiriladi.
4. Bitta bosqich tugagach, ish to'xtatiladi va "davom etamizmi?" deb so'raladi.

---

## Loyiha tuzilmasi

```
Kurs-bot/
├── venv/                  ← virtual muhit (Git'ga yuklanmaydi)
├── bot/
│   ├── __init__.py
│   ├── config.py          ← sozlamalarni .env dan o'qish
│   ├── keyboards.py       ← tugmalar (menyu)
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── start.py       ← /start buyrug'i
│   │   ├── help.py        ← "Yordam" tugmasi va /help
│   │   ├── rates.py       ← "Kurslar" tugmasi
│   │   └── converter.py   ← hisoblash
│   ├── services/
│   │   ├── __init__.py
│   │   └── cbu_api.py     ← cbu.uz dan kurslarni olish
│   └── utils/
│       ├── __init__.py
│       ├── formatting.py  ← sonlarni chiroyli ko'rsatish (12 147,71)
│       └── parser.py      ← foydalanuvchi yozgan summani "o'qish"
├── tests/
│   ├── __init__.py
│   ├── test_parser.py     ← parser.py uchun pytest testlari
│   └── test_formatting.py ← formatting.py uchun testlar
├── main.py                ← botni ishga tushiruvchi fayl
├── .env                   ← maxfiy token (Git'ga yuklanmaydi)
├── .env.example           ← .env namunasi
├── .gitignore
├── requirements.txt
├── PLAN.md                ← shu fayl
└── README.md
```

---

## 1-bosqich: tayyorgarlik

- [x] Telegram'da @BotFather orqali bot yaratish va token olish (foydalanuvchi o'zi qiladi)
- [x] Python o'rnatilganini tekshirish: **3.14.4**
- [x] Git o'rnatilganini tekshirish: **2.56.1**
- [x] Virtual muhit (`venv`) yaratish
      (faollashtirish: `.\venv\Scripts\Activate.ps1`, chiqish: `deactivate`)
- [x] Git repozitoriyasini boshlash (`git init`)
- [x] Commit: `Add project plan`

## 2-bosqich: asosiy fayllar

- [x] `.gitignore` yaratish (`.env` dan OLDIN, token tasodifan Git'ga tushmasligi uchun)
- [x] `.gitattributes` yaratish (qator oxirlari bir xil LF bo'lsin, CRLF ogohlantirishi yo'qoladi)
- [x] `.env` (`BOT_TOKEN=` bo'sh, tokenni foydalanuvchi o'zi yozadi) va `.env.example` yaratish
- [x] `requirements.txt` yozish va kutubxonalarni o'rnatish:
      aiogram 3.34.0, python-dotenv 1.2.4, pytest 9.2.0
- [x] **Python 3.14 bilan moslik:** muammo yo'q, barcha kutubxonalar uchun tayyor
      `cp314` paketlari bor, import sinovi o'tdi
- [x] Commit: `Add project configuration files`

## 3-bosqich: eng oddiy ishlaydigan bot

- [x] `bot/config.py`: tokenni `.env` dan o'qish (token bo'sh bo'lsa, tushunarli xato)
- [x] `main.py` va `bot/handlers/start.py`: bot `/start` ga javob beradi
- [x] Tekshiruv: noto'g'ri token bilan tushunarli xato chiqadi
- [x] Tekshiruv: haqiqiy token bilan Telegram'ga ulanadi (@uzkurs_test_bot)
- [x] Tekshiruv: Telegram'da `/start` yozib ko'rish (foydalanuvchi tasdiqladi: ism bilan salom beradi)
- [x] Commit: `Add /start command handler`

## 4-bosqich: menyu

- [x] `bot/keyboards.py`: "💵 Kurslar", "🔄 Hisoblash", "ℹ️ Yordam" tugmalari
      (tugma matnlari o'zgarmaslarda: `BTN_RATES`, `BTN_CONVERT`, `BTN_HELP`)
- [x] `/start` javobiga menyu qo'shildi
- [x] `bot/handlers/help.py`: "ℹ️ Yordam" tugmasi va `/help` buyrug'i
- [x] `main.py`: Telegram "Menu" ro'yxati (`/start`, `/help`)
- [x] Tekshiruv: bot yangi kod bilan xatosiz ishga tushadi
- [x] Tekshiruv: `/start` dan keyin tugmalar chiqadi, "Yordam" ishlaydi (foydalanuvchi tasdiqladi)
- [x] Commit: `Add main menu keyboard`

## 5-bosqich: kurslarni olish

- [x] API javobini o'rganish: `Rate`, `Nominal`, `Diff` matn ko'rinishida keladi,
      `Date` = `kun.oy.yil`
- [x] **Topilma:** cbu.uz `curl` va PowerShell so'rovlariga javob bermaydi (User-Agent
      sababli). aiohttp ishlaydi, bot o'zini `User-Agent: KursBot/1.0` deb tanishtiradi
- [x] `bot/services/cbu_api.py`: cbu.uz dan USD, EUR va RUB kurslarini olish
      (`Nominal` hisobga olinadi, `Decimal` ishlatiladi, 10 daqiqalik kesh,
      xatoda `CbuApiError`)
- [x] `bot/utils/formatting.py`: `format_number()`, ya'ni `12 147,71` ko'rinishi
- [x] Avval botsiz, alohida sinab ko'rish (`python -m bot.services.cbu_api`)
- [x] `bot/handlers/rates.py`: "Kurslar" tugmasiga ulash (sayt ishlamasa, tushunarli xabar)
- [x] Tekshiruv: bot yangi kod bilan xatosiz ishga tushadi
- [x] Tekshiruv: Telegram'da tugma bosilganda kurslar chiqadi (foydalanuvchi tasdiqladi)
- [x] Commit: `Add CBU exchange rates service`

## 6-bosqich: "aqlli" hisoblash

### 6.1 Summani o'qish: `bot/utils/parser.py`

- [x] Turli son formatlarini tushunish:
      `100000`, `100 000`, `100.000`, `100,000`, `100 ming`, `100 минг`, `100 тыс`,
      `100k`, `1 mln`, `1.5 mln`, `1,5 млн` (qo'shimcha: `mlrd`/`млрд`, `тысяч`, `миллион`)
- [x] Ajratgich qoidasi: nuqta (yoki vergul) dan keyin **roppa-rosa 3 ta raqam** kelsa,
      bu ming ajratgich (`100.000` = 100 000), aks holda kasr (`1.5` = 1,5).
      Qo'shimcha shartlar: birinchi guruh 1–3 raqam, bitta sonda bir xil ming ajratgich
- [x] Valyutani tanish (so'z boshlanishi bo'yicha: `dollarga`, `рублей` ham tushuniladi):
  - USD: `$`, `dollar`, `usd`, `долл`
  - EUR: `€`, `eur`, `yevro`, `евро` (+ `euro`, `evro`)
  - RUB: `₽`, `rubl`, `руб`
  - UZS (aniq yozilsa so'ralmaydi): `so'm`, `som`, `сум`, `сўм`, `uzs`
- [x] Natija: `ParsedAmount(amount, currency)` yoki `ParseError(kind)`.
      Chegaralar: 0,01 dan 1 000 000 000 000 gacha
- ⚠️ **Eslatma:** qoida bo'yicha `1.500 mln` = 1 500 mln (1,5 mlrd).
  Foydalanuvchi buni `📥 Siz kiritdingiz` qatorida ko'radi

### 6.2 Testlar: `tests/test_parser.py`

- [x] Yuqoridagi barcha formatlar uchun pytest testlari
- [x] Noto'g'ri kiritishlar uchun testlar: `abc`, `-5`, `0`, juda katta son va boshqalar
- [x] Natija: **85 passed**
- [x] Commit: `Add smart amount parser with tests`

### 6.3 Bot qismi: `bot/handlers/converter.py`

- [x] **To'g'ri hisoblash:** valyuta yozilmasa, so'm deb olinadi va USD, EUR, RUB ga hisoblanadi
- [x] **Teskari hisoblash:** valyuta yozilsa (`100 $`, `50 евро`), so'mga hisoblanadi
- [x] **Noaniq holat:** valyuta yozilmagan va son 1000 dan kichik bo'lsa, inline tugmalar
      bilan so'raladi: "100 000 so'm" · "100 $" · "100 €" · "100 so'm"
      (tanlangach, savol xabari natija bilan almashtiriladi)
- [x] Javobda doim `📥 Siz kiritdingiz: ...` qatori bo'ladi (bot summani qanday tushunganini
      foydalanuvchi ko'radi)
- [x] Noto'g'ri kiritishda (`abc`, `-5`, `0`, juda katta son) xato sababi va to'g'ri yozish
      namunalari ko'rsatiladi
- [x] Natija chiroyli formatlanadi (`1 250 000 so'm`; 1 dan kichik natija 4 xona: `0,0008 $`)
- [x] `bot/utils/formatting.py`: `format_amount()`, `CURRENCY_SIGNS`, `CURRENCY_FLAGS`;
      `tests/test_formatting.py`
- [x] Tekshiruv: `pytest` o'tadi (**96 passed**), javoblar Telegram'siz sinab ko'rildi,
      bot xatosiz ishga tushadi
- [ ] Tekshiruv: Telegram'da turli qiymatlar va inline tugmalar (foydalanuvchi tasdiqlaydi)
- [x] Commit: `Add smart amount parser with tests` va `Add currency converter handler`

## 7-bosqich: yakunlash

- [ ] Xatolarni boshqarish: cbu.uz ishlamasa, bot qulab tushmaydi va tushunarli xabar beradi
- [ ] `README.md`: tavsif, ishga tushirish yo'riqnomasi, skrinshotlar
- [ ] Yakuniy commit va GitHub'ga yuklash
