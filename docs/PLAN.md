# Kurs-bot: ish rejasi

O'zbekistondagi valyuta kurslarini ko'rsatuvchi Telegram bot (Python, aiogram 3).
Kurslar Markaziy bank API'sidan olinadi: `https://cbu.uz/uz/arkhiv-kursov-valyut/json/`

> **Holat belgilari:** `[ ]` bajarilmagan · `[x]` bajarilgan
> **Hozirgi bosqich:** 12-bosqich ("aqlli" hisoblash): 12.1 (hisob) va 12.2 (javob) tugadi; keyingisi 12.3 ([🏦 Barcha banklar] tugmasi)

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
│   ├── config.py          ← sozlamalarni .env dan o'qish (token, DB_PATH, LOG_LEVEL)
│   ├── i18n.py            ← til fayllarini yuklash va tekshirish, t(lang, key)
│   ├── filters.py         ← MenuButton: menyu tugmasini 4 tilda tanish
│   ├── keyboards.py       ← tugmalar (menyu)
│   ├── middlewares/
│   │   ├── __init__.py
│   │   └── language.py    ← har xabarda foydalanuvchi tilini aniqlaydi
│   ├── db/
│   │   ├── __init__.py
│   │   ├── database.py    ← SQLite ulanishi va migratsiyalar
│   │   └── users.py       ← foydalanuvchi tilini o'qish/saqlash (kesh bilan)
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── start.py       ← /start buyrug'i
│   │   ├── language.py    ← /til, /language, til tugmalari
│   │   ├── help.py        ← "Yordam" tugmasi va /help
│   │   ├── rates.py       ← "Kurslar" tugmasi
│   │   ├── converter.py   ← hisoblash
│   │   ├── fallback.py    ← noma'lum buyruq, stiker, eski tugma
│   │   └── errors.py      ← kutilmagan xatolar
│   ├── services/
│   │   ├── __init__.py
│   │   └── cbu_api.py     ← cbu.uz dan kurslarni olish
│   └── utils/
│       ├── __init__.py
│       ├── formatting.py  ← sonlarni chiroyli ko'rsatish (12 147,71)
│       ├── parser.py      ← foydalanuvchi yozgan summani "o'qish"
│       └── unrecognized.py← tushunilmagan xabarlarni logs/ ga yozish
├── tests/
│   ├── __init__.py
│   ├── test_parser.py     ← parser.py uchun pytest testlari
│   ├── test_formatting.py ← formatting.py uchun testlar
│   ├── test_converter.py  ← hisoblash va javob ko'rinishi
│   ├── test_unrecognized.py ← log fayli
│   ├── test_cbu_api.py    ← kesh, qayta urinish, eski kurslar
│   ├── test_handlers.py   ← handler'lar Telegram'siz
│   ├── test_locales.py    ← til fayllari bir xilligi, buzilgan fayllar
│   ├── test_i18n_formatting.py ← son/sana/so'm har tilda
│   ├── test_database.py   ← migratsiya, til saqlanishi
│   ├── test_language.py   ← til tanlash: middleware, to'liq oqim
│   ├── test_translated_replies.py ← javoblar tanlangan tilda
│   └── test_config.py     ← DB_PATH, LOG_LEVEL
├── locales/               ← 4 tildagi matnlar (uz_latn, uz_cyrl, ru, en).toml
├── data/                  ← kursbot.db (Git'ga yuklanmaydi)
├── logs/                  ← unrecognized.log (Git'ga yuklanmaydi)
├── main.py                ← botni ishga tushiruvchi fayl
├── .env                   ← maxfiy token (Git'ga yuklanmaydi)
├── .env.example           ← .env namunasi
├── .gitignore
├── requirements.txt
├── CLAUDE.md              ← Claude uchun ish qoidalari va loyiha haqida qisqacha
├── LICENSE                ← MIT litsenziyasi
├── docs/
│   ├── PLAN.md            ← shu fayl
│   ├── avatar.png         ← logotip (README tepasida)
│   └── language.jpg, rates.jpg, convert.jpg ← README skrinshotlari
├── README.md              ← o'zbekcha
├── README.ru.md           ← ruscha
└── README.en.md           ← inglizcha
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
- [x] Tekshiruv: Telegram'da turli qiymatlar va inline tugmalar (foydalanuvchi tasdiqladi)
- [x] Commit: `Add smart amount parser with tests` va `Add currency converter handler`

### 6.4 Parser yaxshilash (foydalanuvchi so'rovi bilan)

- [x] **Ortiqcha so'zlar:** `necha`, `qancha`, `сколько` (+ `в`, `to`) savol so'zlari;
      `bo'ladi`, `boladi`, `qilsa`, `будет` e'tiborsiz; `?` e'tiborsiz.
      `so'm`/`sum`/`сум` e'tiborsiz qoldirilmaydi, so'm deb taniladi
      (aks holda `100 dollar necha so'm` ishlamaydi, `100 so'm` esa ortiqcha savol beradi)
- [x] **So'ralgan valyuta:** savol so'zidan keyingi valyuta (`100 ming necha dollar`);
      sondan oldingi savol so'zi hisobga olinmaydi (`сколько будет 100 долларов в рублях`);
      `-ga` faqat ikkinchi valyuta bo'lsa (`100 dollarni so'mga`; yolg'iz `100 dollarga` = manba);
      savolsiz ikki valyuta: birinchisi manba (`100 dollar евро`).
      Javobda asosiy natija tepada qalin, qolganlari pastda qiya
      (Telegram'da shrift o'lchami yo'q)
- [x] **Valyutadan valyutaga** (so'm orqali): `100 dollar necha evro`
- [x] **Imlo xatolari:** so'z avval lotinga o'giriladi (`mlн` → `mln`, `долар` → `dolar`),
      keyin aniq → boshlanishi → rapidfuzz (`fuzz.ratio`). Qo'shimchasiz variant ham
      solishtiriladi (`dolarga` → `dolar`). RUB prefiksi `rubl` (`rubob` rubl bo'lmasin)
- [x] **Chegara = 80.** O'lchovlar:
  - tanilishi kerak, eng pasti: `dolr` 80,0 · `buladi` 83,3 · `mng` 85,7
  - tanilmasligi kerak, eng yuqorisi: `milliy`→million 76,9 · `bolalar`→dollar 76,9
  - 85 bo'lsa `dolr`, `buladi` yo'qoladi; 75 bo'lsa `100 milliy` = 100 million bo'ladi.
    Noto'g'ri tanish (summa million marta o'zgaradi) tanimay qolishdan xavfliroq:
    tanilmagan so'z logga tushadi va lug'atga qo'shiladi.
    `ewro` (75) ataylab tanilmaydi
  - Faqat 3+ harfli so'zlar, faqat 4+ harfli lug'at so'zlari bilan solishtiriladi
- [x] **`logs/unrecognized.log`:** vaqt | xato turi | matn; 1 MB × 3 fayl;
      `.gitignore` da (foydalanuvchi xabarlari bor)
- [x] `requirements.txt`: `rapidfuzz==3.14.7` (Python 3.14 uchun tayyor paket bor)
- [x] Testlar: `test_parser.py` (yangi guruhlar), `test_converter.py`, `test_unrecognized.py`:
      **170 passed**
- [x] Commit: `Make amount parser understand questions and typos`
- [x] Tekshiruv: Telegram'da ishlaydi (foydalanuvchi tasdiqladi)

## 7-bosqich: yakunlash

- [x] Xatolarni boshqarish:
  - cbu.uz: 1 marta qayta urinish (kutish 8 s), sayt ishlamasa 24 soatgacha oxirgi kurslar
  - `bot/handlers/errors.py`: umumiy xato ushlagich (logga yozadi, foydalanuvchiga xabar)
  - `bot/handlers/fallback.py`: noma'lum buyruq, stiker/rasm, eski inline tugma
  - Tugma ikki marta bosilganda `message is not modified` e'tiborsiz qoldiriladi
- [x] Testlar: `test_cbu_api.py`, `test_handlers.py`: **190 passed**
- [x] `README.md` (o'zbekcha), `README.ru.md`, `README.en.md`: tavsif, namunalar,
      ishga tushirish, testlar, parser va chegara tanlovi, xatolarga chidamlilik
- [x] Skrinshotlar: Telegram'dan foydalanuvchi o'zi oladi (`docs/` papkasiga; 9-bosqichda qo'shildi)
- [x] Commit: `Harden error handling and add README`
- [x] Branch `master` → `main`
- [x] GitHub'ga yuklash: https://github.com/Yakubjonov/Kurs-bot (public)

---

# Versiya 1.1

## 8-bosqich: 4 tilli bot

Tillar: o'zbekcha lotin (`uz_latn`), o'zbekcha kirill (`uz_cyrl`), ruscha (`ru`),
inglizcha (`en`).

**Foydalanuvchi qarorlari:**
- til faqat birinchi `/start` da so'raladi, keyin `/til` (`/language`) orqali o'zgartiriladi;
- ingliz tilida so'm `UZS` deb yoziladi;
- **har bir qismdan keyin to'xtash** (6 marta) va o'sha qismdagi yangi tushunchalarni
  (middleware, migratsiya va h.k.) qisqa tushuntirish;
- til fayllari TOML formatida;
- 8.1 dan keyin foydalanuvchi `uz_cyrl.toml` imlosini tekshiradi.

### Yangi fayllar

```
Kurs-bot/
├── locales/                  ← barcha matnlar (kod ichida matn qolmaydi)
│   ├── uz_latn.toml
│   ├── uz_cyrl.toml
│   ├── ru.toml
│   └── en.toml
├── data/                     ← kursbot.db (Git'ga yuklanmaydi)
├── bot/
│   ├── i18n.py               ← tarjimalarni yuklash: t(lang, "menu.rates")
│   ├── filters.py            ← menyu tugmasini 4 tilning istalganida tanish
│   ├── db/
│   │   ├── database.py       ← ulanish va migratsiyalar
│   │   └── users.py          ← foydalanuvchi tilini o'qish/yozish
│   ├── middlewares/
│   │   └── language.py       ← har bir xabarga foydalanuvchi tilini qo'shadi
│   └── handlers/
│       └── language.py       ← til tanlash: /start, /til, /language
└── tests/
    ├── test_locales.py
    ├── test_i18n_formatting.py
    ├── test_database.py
    └── test_language.py
```

### Asosiy qarorlar

**Til fayllari: TOML formati.** Python'ning o'zida bor (`tomllib`), qo'shimcha kutubxona
kerak emas. JSON'dan farqli ravishda izoh yozish va ko'p qatorli matn qulay. Namuna:

```toml
[menu]
rates = "💵 Kurslar"
convert = "🔄 Hisoblash"
help = "ℹ️ Yordam"

[convert]
entered = "📥 Siz kiritdingiz: {text}"
```

Kodda: `t(lang, "convert.entered", text=...)`. Kalit topilmasa, bot ishga tushmaydi.
Xato ishga tushirishda chiqadi, foydalanuvchi oldida emas.

**Menyu tugmalari:**

| Kalit | uz_latn | uz_cyrl | ru | en |
|---|---|---|---|---|
| `menu.rates` | 💵 Kurslar | 💵 Курслар | 💵 Курсы | 💵 Rates |
| `menu.convert` | 🔄 Hisoblash | 🔄 Ҳисоблаш | 🔄 Расчёт | 🔄 Convert |
| `menu.help` | ℹ️ Yordam | ℹ️ Ёрдам | ℹ️ Помощь | ℹ️ Help |
| `menu.language` (yangi) | 🌐 Til | 🌐 Тил | 🌐 Язык | 🌐 Language |

Handler matnga emas, **kalitga** bog'lanadi: `MenuButton("rates")` filtri til fayllaridan
4 ta matnni yig'ib, xabar ularning istalganiga tengmi, tekshiradi. Shuning uchun tugma
matnini o'zgartirish uchun faqat til faylini tahrirlash kifoya.

**Til tanlash oqimi:**
1. `/start` → til tanlanmagan bo'lsa: 4 ta inline tugma
   (🇺🇿 O'zbekcha · 🇺🇿 Ўзбекча · 🇷🇺 Русский · 🇬🇧 English)
2. Tugma bosiladi → til bazaga yoziladi → savol xabari "Til tanlandi" ga almashadi →
   salomlashish va menyu tanlangan tilda chiqadi
3. `/til`, `/language` yoki "🌐 Til" tugmasi → yana 4 ta tugma
4. Til hali tanlanmagan bo'lsa (masalan, `/start` bosmasdan summa yozilsa): Telegram
   ilovasining tili ishlatiladi (`ru` → ruscha, `en` → inglizcha, qolganlari → o'zbekcha lotin)

**Middleware.** Har bir xabar handler'ga yetib borishidan oldin bitta joyda
foydalanuvchi tili bazadan o'qiladi va handler'ga `lang` sifatida beriladi. Tilni qayta-qayta
bazadan o'qimaslik uchun xotirada keshlanadi. Har bir handler bazaga o'zi murojaat qilmaydi.

**Baza: SQLite + `aiosqlite`.** aiosqlite asinxron kutubxona, shuning uchun baza bilan
ishlaganda bot boshqa foydalanuvchilarga javob berishdan to'xtamaydi. ORM (SQLAlchemy)
ishlatilmaydi: oddiy SQL o'rganish uchun tushunarliroq, kerak bo'lsa keyin o'tish mumkin.

Kelajakni hisobga olgan loyiha:
- **Migratsiyalar.** Baza tuzilmasi raqamlangan qadamlar bilan o'zgaradi
  (`PRAGMA user_version`). Bot ishga tushganda bajarilmagan qadamlarni o'zi bajaradi.
  Keyin ogohlantirishlar jadvali yangi migratsiya bo'lib qo'shiladi va eski ma'lumot
  saqlanib qoladi.
- **Repozitoriya qatlami.** SQL so'rovlari faqat `bot/db/` ichida turadi. Handler'lar
  `users.get_language()` kabi funksiyalarni chaqiradi.
- **Pul summalari bazada `TEXT` ko'rinishida** (`Decimal` matni) saqlanadi, chunki `REAL`
  float bo'lib, aniqlikni yo'qotadi.

```sql
-- 1-migratsiya (hozir)
CREATE TABLE users (
    id          INTEGER PRIMARY KEY,   -- Telegram foydalanuvchi ID
    language    TEXT NOT NULL,         -- uz_latn | uz_cyrl | ru | en
    created_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Kelajakda (hozir YARATILMAYDI, faqat yo'nalish):
-- alerts(id, user_id → users.id, currency, direction, threshold TEXT, is_active, ...)
-- banks(id, code, name)
-- bank_rates(bank_id → banks.id, currency, buy TEXT, sell TEXT, fetched_at)
```

Baza fayli: `data/kursbot.db` (o'zgartirish uchun `.env` da ixtiyoriy `DB_PATH`).
`data/` `.gitignore` ga qo'shiladi.

**Raqamlar va sanalar tilga mos:**

| | uz_latn | uz_cyrl | ru | en |
|---|---|---|---|---|
| Son | 12 147,71 | 12 147,71 | 12 147,71 | 12,147.71 |
| So'm | so'm | сўм | сум | UZS |
| Sana | 11.12.2026 | 11.12.2026 | 11.12.2026 | Dec 11, 2026 |

Ajratgichlar va sana formati til fayllaridagi `[format]` bo'limida turadi.
**Kiritish qoidasi o'zgarmaydi:** `1,500` hamma tilda 1 500, `1.5` hamma tilda 1,5.
Mavjud qoida inglizcha yozuvga ham mos keladi.

**Parser: yangi so'zlar.**
- O'zbekcha kirill: `минг`, `млн`, `неча`, `қанча`, `доллар`, `сўм`, `евро`, `рубл`.
  Ko'pchiligi mavjud lotinlashtirish orqali allaqachon ishlaydi (`қанча` → `qancha`).
  Testlar bilan tasdiqlanadi
- Inglizcha: `how`, `much`, `many`, `what`, `is` (e'tiborsiz yoki savol so'zi),
  `in` (so'ralgan valyuta belgisi, `в` kabi), `thousand`, `million`, `billion`,
  `dollars`, `euros`, `roubles`, `soum`
- Yangi qisqa inglizcha so'zlar sabab imlo chegarasi (80) **qayta o'lchanadi**:
  eski "tanilmasligi kerak" ro'yxati buzilmasligi shart

**Boshqa o'zgarishlar:**
- Telegram "Menu" buyruqlari tilga qarab (`/til` va `/language` qo'shiladi)
- `logs/unrecognized.log` ga til ustuni qo'shiladi
- Kirill matnlari qo'lda, to'g'ri o'zbek kirill imlosida yoziladi
  (ў, қ, ғ, ҳ), avtomatik transliteratsiya qilinmaydi

### Qadamlar

- [x] **8.1 Tarjima tizimi:** `bot/i18n.py`, 4 ta til fayli, raqam/sana formatlash
  - testlar: 4 faylda bir xil kalitlar, har kalitda bir xil `{o'zgaruvchilar}`,
    bo'sh matn yo'q, menyu tugmalari takrorlanmaydi; har tilda formatlash
  - qo'shimcha: buzilgan fayllar (kalit/o'zgaruvchi/TOML/fayl yo'q) aniqlanishi testi;
    `uz_cyrl` da ruscha `ы`/`щ` yo'qligi testi
  - `[format]` bo'limi: o'zgaruvchilar tillarda har xil, `" "` qiymati ruxsat etilgan
  - handler'lar hali eski matnlarda (8.4 da o'tadi); **242 passed**
  - commit: `Add locale files and translation helper`
  - [x] foydalanuvchi `uz_cyrl.toml` imlosini tekshirdi: oy nomlari `ь` bilan
        (январь...), misolda `1000 рубль`; parser `рубл`/`рубль` ikkalasini taniydi (test)
- [x] **8.2 Baza:** `bot/db/`, migratsiyalar, `users` jadvali, `aiosqlite`
  (Python 3.14 bilan moslik tekshiriladi), `data/` → `.gitignore`
  - `aiosqlite==0.22.1` (sof Python, muammo yo'q), SQLite 3.50.4
  - `bot/db/database.py`: `Database.connect()`, `PRAGMA user_version` bo'yicha
    migratsiyalar, har biri bitta tranzaksiyada; `foreign_keys = ON`;
    yangiroq versiyali baza rad etiladi
  - `bot/db/users.py`: `UserRepository.get_language()` / `set_language()` (upsert)
  - `bot/config.py`: `db_path` (odatda `data/kursbot.db`, `.env` da `DB_PATH`)
  - baza hali botga ulanmagan: 8.3 da middleware orqali ulanadi
  - testlar: til saqlanadi, bazani yopib qayta ochganda ham saqlanib qoladi
    (botning qayta ishga tushishi), migratsiya ikki marta ishlasa xato bermaydi,
    xato bergan migratsiya iz qoldirmaydi; **256 passed**
  - commit: `Add SQLite storage for user language`
- [x] **8.3 Til tanlash:** middleware, `/start` dagi til so'rovi, `/til`, `/language`,
  "🌐 Til" tugmasi, Telegram tilidan taxmin qilish
  - [x] `bot/i18n.py`: `guess_language(telegram_code)` (ru→ru, en→en, boshqasi→uz_latn)
  - [x] `bot/db/users.py`: tilni xotirada keshlash, bazaga yozilgandan keyin yangilanadi
  - [x] `bot/middlewares/language.py`: har xabar/tugmada handler'ga `lang`,
        `lang_chosen`, `users` beradi (outer middleware: filtrlardan oldin)
  - [x] `bot/handlers/language.py`: `/til`, `/language`, "🌐" tugmasi (4 tildagi
        matni ham taniladi) → til tugmalari; tanlov saqlanadi, so'rov o'chiriladi;
        birinchi marta salom, keyin `language.changed`; soxta kod rad etiladi
  - [x] `start.py`: til tanlanmagan bo'lsa 4 tilda so'raydi, aks holda shu tilda salom
  - [x] `main.py`: `create_dispatcher()`, baza ochiladi/yopiladi, Telegram buyruqlar
        menyusi har tilda (uz → `/til`, ru/en → `/language`)
  - [x] `keyboards.py`: menyuga "🌐 Til", `language_menu()`, `LanguageChoice`
  - qaror: asosiy menyu tugmalari hozircha o'zbekcha (handler'lar ularni 8.4 gacha
    faqat o'zbekcha taniydi); tanlangan tilda: til so'rovi, tasdiq, salom
  - testlar (Dispatcher orqali to'liq oqim): tanlangan til bazaga yoziladi va keyingi
    xabarda ishlatiladi, bot qayta ishga tushganda ham; **281 passed**
  - commit: `Add language selection`
  - [x] foydalanuvchi Telegram'da tekshirdi: ishlaydi
- [x] **8.4 Barcha handler'lar tarjimada:** start, help, rates, converter, fallback,
  errors; `MenuButton` filtri
  - `bot/filters.py`: `MenuButton("rates")` tugmani 4 tilning istalganida taniydi
  - `main_menu(lang)`, `amount_choice_menu(..., lang)`; `BTN_*` va `CURRENCY_SIGNS`
    olib tashlandi (matnlar faqat `locales/` da)
  - son, sana, so'm belgisi tilga mos (`12,000.00 UZS`, `Dec 11, 2026`)
  - middleware update darajasiga ko'chirildi: xato ushlagich ham tilni biladi
  - `logs/unrecognized.log`: `vaqt | sabab | til | matn`
  - testlar: menyu tugmasi 4 tilda taniladi, javoblar tanlangan tilda, eski menyu
    tugmasi yangi tilda javob beradi, har bir parser xatosining matni bor; **360 passed**
  - commit: `Translate all bot replies`
  - [x] foydalanuvchi Telegram'da tekshirdi: ishlaydi
- [x] **8.5 Parser:** kirillcha o'zbek va inglizcha so'zlar, chegarani qayta o'lchash
  - o'lchov: kirillcha o'zbek 12/12 allaqachon ishlardi (so'z avval lotinga o'giriladi),
    inglizcha 5/19 → lug'at to'ldirilgach 31/31
  - yangi so'zlar: savol `how much many what in`, to'ldiruvchi `is are convert`,
    `thousand(s) millions billion(s)`, `ruble rouble soum` (+ `roubl`, `soum` prefikslari),
    qo'shimcha `-s`
  - yangi qoida: savol so'zidan keyin, sondan OLDIN kelgan valyuta so'ralgan
    (`how many dollars is 100 thousand`)
  - topilgan xato: `billion` → `million`, `trillion`/`zillion` → `million` (imlo xatosi
    deb). Yechim: imlo xatosi faqat **birinchi harfi bir xil** so'zlar orasida qidiriladi
  - chegara qayta o'lchandi, **80 qoladi**: kerakli eng pasti `dolr` 80, zararli
    begonalarning eng yuqorisi `milliy` 76,9 (80 dan yuqorilar zararsiz: savol/to'ldiruvchi
    so'zga yoki shu ma'nodagi so'zga tushadi; `billing` → billion 85,7 qabul qilindi)
  - test: til fayllaridagi har bir `<code>` namunani parser tushunadi
  - testlar: `100 минг неча доллар`, `1,5 млн қанча евро`, `100 доллар неча сўм`,
    `how much is 100 dollars in som`, `100 thousand in euros`, `2 million soum`; **410 passed**
  - commit: `Teach parser Uzbek Cyrillic and English words`
  - [x] foydalanuvchi Telegram'da tekshirdi: ishlaydi
- [x] **8.6 Yakunlash:** README (3 tilda) "4 tilda ishlaydi" bo'limi, Telegram'da
  to'liq tekshiruv, GitHub'ga yuklash
  - README'lar qayta yozildi: tillar jadvali, har README'da o'z tilidagi namuna
    (botning haqiqiy kodi bilan yasalgan), ko'p tillilik qanday ishlashi, yangi tuzilma,
    410 test; "bot faqat o'zbekcha gapiradi" degan eski izohlar olib tashlandi
  - README'dagi har bir misol summa parser'dan o'tkazib tekshirildi; `trillion` balli
    87,5 emas, 80 ekani aniqlanib tuzatildi
  - GitHub'ga yuklashdan oldin: `.env`, `data/`, `logs/` Git'da va tarixda yo'q
  - commit: `Document multilingual support`

---

## 9-bosqich: repozitoriyani yakunlash

- [x] `docs/` ga skrinshotlar: `language.jpg`, `rates.jpg`, `convert.jpg` (foydalanuvchi
      bergan `123456/12345/1234.jpg` mazmuniga qarab qayta nomlandi), `avatar.png`
- [x] uchala README: tepada logotip, badge'lar (Python 3.14, aiogram 3.34, 410 test, MIT),
      birinchi abzatsdan keyin 3 ta skrinshot yonma-yon (HTML jadval) izoh bilan
- [x] `LICENSE` (MIT, Yakubjonov, 2026), README'larda "Litsenziya" bo'limi
- [x] `PLAN.md` → `docs/PLAN.md` (`git mv`, tarix saqlanadi); `CLAUDE.md`, `parser.py`
      dagi havolalar yangilandi
- [x] rasmlarda EXIF (telefon modeli, sana, GPS) yo'q
- [x] foydalanuvchi skrinshotlarni tekshirdi: hammasi joyida (salomdagi ism qoldirildi)
- [x] commit: `Add screenshots, logo, badges and MIT license`, GitHub'ga yuklash

Eslatma: testlar soni badge'i qo'lda yozilgan (CI yo'q); testlar soni o'zgarsa,
uchala README'da yangilash kerak.

---

## 10-bosqich: loglar

Muammo: terminalda har bir xabar uchun `aiogram.event | Update id=... is handled`
qatori chiqadi. Bot 24/7 serverda ishlaganda WARNING va ERROR qatorlari ular orasida
yo'qolib ketadi.

- [x] `bot/config.py`: ixtiyoriy `LOG_LEVEL` (`DEBUG`, `INFO`, `WARNING`, `ERROR`,
      `CRITICAL`; odatda `INFO`). Kichik harf va bo'sh joy qabul qilinadi
      (` debug ` → `DEBUG`), noto'g'ri qiymatda `ConfigError`
- [x] `main.py`: `configure_logging(level)`: root = `LOG_LEVEL`, `aiogram.event` =
      WARNING (handler xatolari ERROR da yoziladi, ular ko'rinadi). `DEBUG` da hammasi
      ko'rinadi, `ERROR` da `aiogram.event` ham `ERROR` bo'ladi
- [x] Logging `run()` da avval INFO bilan yoqiladi (sozlamalar xatosi ham ko'rinishi uchun),
      `LOG_LEVEL` esa sozlamalar o'qilgach qo'llanadi
- [x] `logs/unrecognized.log` ga ta'sir qilmaydi: uning logger'i alohida
      (`propagate = False`, o'z darajasi INFO)
- [x] `.env.example`: darajalar izohi bilan `# LOG_LEVEL=INFO`
- [x] `tests/test_config.py`: odatiy, to'g'ri, noto'g'ri qiymat, `configure_logging`;
      **420 passed**
- [x] README'lar (3 tilda): ishga tushirish bo'limida `LOG_LEVEL`, badge 420
- [x] Commit: `Make log level configurable`
- [x] Foydalanuvchi botni ishga tushirib, terminalda update qatorlari yo'qligini tekshirdi
      (2026-12-13: bot ishlaydi, `is handled` qatorlari chiqmaydi)
- [x] GitHub'ga yuklash (2026-12-13)

---

## 11-bosqich: bank kurslari

Maqsad: Markaziy bank kursidan tashqari, tijorat banklarining **sotib olish** va
**sotish** kurslarini ko'rsatish (masalan, "dollarni qaysi bank qimmatroq oladi").

### 11.0 Manbalarni o'rganish va solishtirish (2026-12-13)

- [x] Manbalar topildi va tekshirildi (natijalar pastda)
- [x] Tavsiya yozildi; tanlovni foydalanuvchi qiladi

**Muhim:** cbu.uz faqat rasmiy kursni beradi, banklarning sotib olish va sotish kurslarini bermaydi.
Hamma banklar uchun bitta rasmiy API **topilmadi**.

**Topilgan manbalar:**

| # | Manba | Format | Banklar | Kuzatuv |
|---|---|---|---|---|
| A | Banklarning "ochiq ma'lumot" JSON'i: `<bank>/uz/services/open_data/rates/json/` | JSON, maydonlar `G1..G5` | Poytaxt, Mikrokreditbank, Turon, Aloqabank (4 ta) | Bankning o'z ma'lumoti; 4 bankda format bir xil, shuning uchun **bitta parser** yetadi |
| B | Banklarning o'z API'lari (har biri boshqacha) | JSON | SQB, BRB, Agrobank, Xalq banki, Universalbank | Har bir bank uchun alohida parser; ba'zilarida qiymat 100 ga ko'paytirilgan, valyuta raqamli kod bilan |
| C | Banklarning HTML sahifalari | HTML | Davr, Trastbank, Ipoteka, Ipak Yo'li | Sayt dizayni o'zgarsa, parser buziladi |
| D | bank.uz (agregator) | HTML | 20–30 bank, USD/EUR/RUB/GBP/KZT | Eng keng qamrov, lekin pastdagi shartlarga qarang |
| — | Ishlamadi | — | nbu.uz (404), kapitalbank.uz (Cloudflare 403), asakabank (403), hamkorbank (500) | Bular faqat bank.uz orqali olinadi |

**A formati (namuna):**
`{"G1":"12.12.2026 09:00:00","G2":"BANK","G3":"USD","G4":"12120","G5":"12230"}`
— `G1` sana, `G2` kanal (`BANK` = kassa, `APP` = ilova, `ATM` = bankomat; ba'zan `IMT`),
`G3` valyuta, `G4` sotib olish, `G5` sotish (so'mda, matn ko'rinishida). Bo'sh qiymat
`""` yoki `"-"` bo'lishi mumkin, shuning uchun parser ularni o'tkazib yuborishi kerak.

**bank.uz shartlari** (`/terms/`, rus tilida):
- `robots.txt`: hamma narsa ruxsat, `Crawl-delay: 3` (so'rovlar orasida kamida 3 soniya);
- §4.3: faqat shaxsiy, notijorat maqsadda foydalanish mumkin;
- §7.2: egasining ruxsatisiz nusxa ko'chirish taqiqlangan;
- §7.4–7.5: qayta e'lon qilinsa, `https://www.bank.uz` ga **to'g'ridan-to'g'ri havola** shart;
- avtomatik yig'ish (scraping) haqida alohida band yo'q. Bu yuridik xulosa emas.

**Solishtirish:**

| Mezon | A (ochiq JSON) | B (bank API) | C (HTML) | D (bank.uz) |
|---|---|---|---|---|
| Ishonchlilik (manba) | bankning o'zi | bankning o'zi | bankning o'zi | uchinchi tomon |
| Buzilish xavfi | past | o'rta (hujjatsiz API) | yuqori | yuqori (HTML) |
| Qancha kod | 1 parser | har bankka 1 parser | har bankka 1 parser | 1 parser |
| Qamrov | 4 bank | 5 bank | 4 bank | 20–30 bank |
| Huquqiy savol | yo'q | yo'q | yo'q | havola shart, notijorat |

**Tavsiya:** **A** dan boshlash. Bitta parser, rasmiy ma'lumot, oson test qilinadi
(namunaviy JSON fayllar bilan). Keyin **B** dagi API'larni birma-bir qo'shish: har biri
alohida kichik "adapter" bo'ladi (masalan, `bot/services/banks/sqb.py`). **D**
(bank.uz) faqat zaxira manba sifatida va havola bilan ishlatiladi. **C** ishlatilmaydi.

**Foydalanuvchi qarorlari:** pastdagi "11.1 Reja" bo'limining boshida.

#### AllRatesToday (2026-12-13)

- Ikki xil mahsuloti bor:
  - **CBU API** (`/api/v1/central-bank/cbu/latest`): faqat Markaziy bank kursi, sotib olish/sotish yo'q.
    Kuniga 1 marta yangilanadi (odatda 20:15 UTC).
  - **Bank Exchange Rate API** (`/api/v1/bank-rates/uz`, bitta bank uchun `/uz/<kod>`):
    tijorat banklarining sotib olish/sotish kurslari, bankning o'z vaqti va CBU kursi bilan.
    O'zbekistondan 21 bank, jumladan NBU, Hamkorbank va Ipoteka.
- Kalit `Authorization: Bearer <kalit>` sarlavhasida yoki `?api_key=` parametrida yuboriladi.
  Kalit `.env` da `ALLRATESTODAY_API_KEY` nomida saqlanadi.
- **Bepul tarif:** manbalar bir-biriga zid. Narxlar sahifasida oyiga 300 so'rov, FAQ'da
  oyiga 100 so'rov yozilgan, hujjatlarda esa 300 ta "umrbod" deyilgan. Tezlik: **daqiqasiga
  10 so'rov**. Barcha endpoint'lar bitta kvotani ishlatadi. Kvota tugasa, `429` qaytadi.
- **Shartlar:** bepul tarif shaxsiy va notijorat foydalanish uchun (tijorat uchun Small
  tarifi, oyiga €4.99). Bank kurslari ishlatilsa, allratestoday.com ga **havola shart**.
- Sayt avtomatik o'qishni 403 bilan bloklaydi. Shuning uchun hujjatlar GitHub SDK
  ([cbu-exchange-rate](https://github.com/AllRates-Today/cbu-exchange-rate)) va qidiruv
  natijalari orqali o'qildi.
- **Xulosa:** bot uchun kvota juda kichik. Har 30 daqiqada 1 ta so'rov kuniga 48 ta, oyiga
  ~1440 ta so'rov degani. Bu bepul tarifdan 5–14 baravar ko'p. Shuning uchun bepul tarifda
  faqat kamdan-kam (masalan, kuniga 3–4 marta) yangilash mumkin.
- Sinov so'rovi `401` qaytardi (`.env` dagi kalit qatori noto'g'ri yozilgan edi).
- **Voz kechildi: bepul kvota bot uchun yetmaydi.** Foydalanuvchi `.env` dagi
  `ALLRATESTODAY_API_KEY` qatorini o'chirdi; sinov qayta qilinmaydi.

#### Ishonchlilik sinovi (2026-12-13, 10 tadan so'rov)

Muvaffaqiyat: HTTP 200 va kurs ajratib olindi. Oraliqlar: bank.uz uchun 3,5 s (uning
`Crawl-delay: 3` qoidasi), Poytaxt uchun 3 s, AllRatesToday uchun 7 s (daqiqasiga 10 so'rov
cheklovi).

| Manba | Muvaffaqiyatli | O'rtacha vaqt | Min–max | Xatolar |
|---|---|---|---|---|
| bank.uz (`/currency/bank/hamkorbank`, HTML ~400 KB) | 10/10 | 1,25 s | 1,00–1,61 s | yo'q |
| Poytaxt open data (A guruhi, JSON) | 10/10 | 0,34 s | 0,26–0,61 s | yo'q |
| AllRatesToday (`bank-rates/uz`) | — | — | — | voz kechildi: bepul kvota bot uchun yetmaydi |

#### Kurslar yonma-yon (2026-12-13, so'm; sotib olish / sotish)

| Bank | Valyuta | bank.uz | bank.uz yangilangan | AllRatesToday |
|---|---|---|---|---|
| Hamkorbank | USD | 12 130 / 12 240 | 13.12.2026 13:56 | voz kechildi: bepul kvota bot uchun yetmaydi |
| Hamkorbank | EUR | 12 500 / 13 260 | 13.12.2026 13:56 | voz kechildi: bepul kvota bot uchun yetmaydi |
| Hamkorbank | RUB | 122 / 148 | 13.12.2026 13:56 | voz kechildi: bepul kvota bot uchun yetmaydi |
| Ipoteka bank | USD | 12 090 / 12 225 | ⚠️ 07.12.2026 20:31 | voz kechildi: bepul kvota bot uchun yetmaydi |
| Ipoteka bank | EUR | 12 450 / 13 500 | ⚠️ 07.12.2026 20:31 | voz kechildi: bepul kvota bot uchun yetmaydi |
| Ipoteka bank | RUB | ⚠️ 50 / 150 | ⚠️ 13.11.2026 15:01 | voz kechildi: bepul kvota bot uchun yetmaydi |
| NBU | USD | 12 150 / 12 240 | 13.12.2026 14:02 | voz kechildi: bepul kvota bot uchun yetmaydi |
| NBU | EUR | 13 040 / 13 250 | 13.12.2026 14:02 | voz kechildi: bepul kvota bot uchun yetmaydi |
| NBU | RUB | 120 / 155 | 13.12.2026 14:02 | voz kechildi: bepul kvota bot uchun yetmaydi |

**Kuzatuvlar:**
- bank.uz'da Ipoteka kurslari eskirgan: USD/EUR 6 kunlik, RUB bir oydan ortiq, sotib olish
  narxi 50 so'm esa xatoga o'xshaydi. **Xulosa:** har bir kurs bilan birga uning yangilangan
  vaqtini saqlash va ko'rsatish kerak (`bank_rates.fetched_at` dan tashqari, bankning o'z
  vaqti ham), eski kurslarni esa yashirish yoki belgilash kerak.
- bank.uz sahifasi HTML, ~400 KB va JSON'dan 3–4 baravar sekin, lekin barqaror ishladi.

Manbalar: [bank.uz/currency](https://bank.uz/currency), [bank.uz/terms](https://bank.uz/terms/),
[Poytaxt open data](https://poytaxtbank.uz/en/services/open_data/138503/),
[ish-vaqti-currency-rates (14 bank manzillari)](https://github.com/royaltaxi963-gif/ish-vaqti-currency-rates),
[AllRatesToday Bank API](https://allratestoday.com/bank-exchange-rate-api/),
[AllRatesToday narxlar](https://allratestoday.com/pricing), [AllRatesToday FAQ](https://allratestoday.com/faq/)

### 11.1 Reja (2026-12-13)

- [x] Foydalanuvchi qarorlari yozildi
- [x] Batafsil reja yozildi (kod yozilmagan)

#### Foydalanuvchi qarorlari

- AllRatesToday ishlatilmaydi (bepul kvota kichik).
- **2 ta provayder:**
  - **bank.uz** (HTML): Hamkorbank, NBU. Har bir javobda "Manba: bank.uz" havolasi bo'ladi
    (bank.uz shartlari, §7.4–7.5). `Crawl-delay: 3` ga rioya qilinadi.
  - **Banklarning ochiq ma'lumot JSON'i** (`G1..G5`): Poytaxt bank. Keyinroq Mikrokreditbank,
    Turon va Aloqabank ham shu provayderga qo'shiladi.
- Ipoteka bank hozircha qo'shilmaydi (bank.uz'da kurslari eskirgan).
- Faqat kassa kursi (`BANK`). Valyutalar: USD, EUR, RUB.
- **Yangilanish:** har 30 daqiqada. Har bir kurs bilan birga bankning o'z yangilangan vaqti
  saqlanadi va ko'rsatiladi:
  - 24 soatgacha: oddiy ko'rinishda;
  - 24 soatdan 3 kungacha: ⚠️ belgisi va to'liq sana bilan;
  - 3 kundan eski: ko'rsatilmaydi.
- Bitta bank ishlamasa, qolganlari ko'rinaveradi.
- **Mantiqiy tekshiruv** (11.3 dan keyin yumshatildi, barcha valyutalar uchun bir xil):
  `sell ≤ buy × 2`; `sell < buy` bo'lsa, rad etiladi; `buy` va `sell` har biri Markaziy bank
  kursidan ±35% dan ko'p farq qilsa, rad etiladi.
  - **Sabab:** tekshiruvning maqsadi faqat **aniq xatolarni** ushlash: yo'qolgan nol, almashgan
    ustunlar, absurd raqam. Bank kursi foydali yoki yo'qligini baholash uning ishi emas.
    Avvalgi qoidalar (1,5 baravar, ±20%) Poytaxt'ning to'g'ri RUB kursini (`110 / 170`) rad
    etardi.
  - Dastlabki qaror (11.1): 1,5 baravar va ±20%.
- Sayt xato bersa, unga 5 daqiqa qayta so'rov yuborilmaydi.
- **Yangilash fon vazifasida:** bot ishga tushganda `asyncio` vazifasi ishga tushadi va
  kurslarni bazaga yozib turadi. Foydalanuvchi har doim bazadan **darhol** oladi. Bot
  to'xtaganda vazifa ham tartib bilan to'xtaydi. 12-bosqichdagi ogohlantirishlar ham shu
  yondashuvdan foydalanadi.

#### Yangi tushunchalar (oddiy misollar bilan)

- **Interfeys:** "qanday ishlash kerak" degan kelishuv. Ichki ishlash tartibi unda yozilmaydi.
  Misol: devordagi rozetka. Choynak ham, telefon zaryadlagichi ham bir xil vilka bilan
  ulanadi, rozetka esa ichida nima borligini bilmaydi. Bizda ham shunday: har bir manba
  `fetch(banklar)` degan bir xil "vilka"ga ega bo'ladi. Bot esa ma'lumot bank.uz'danmi yoki
  JSON'danmi kelayotganini bilmaydi. Python'da bu `typing.Protocol` bilan yoziladi.
- **Provayder:** interfeysni bajaradigan aniq klass, ya'ni "ma'lumot yetkazib beruvchi".
  `BankUzProvider` HTML sahifani o'qiydi, `OpenDataProvider` JSON'ni o'qiydi. Natijasi
  ikkalasida ham bir xil: `BankRate` lar ro'yxati.
- **Fixture:** testlar uchun oldindan saqlab qo'yilgan namuna. Masalan, bank.uz sahifasining
  bugungi nusxasi `tests/fixtures/banks/bankuz_hamkorbank.html` ga saqlanadi va test shu
  fayl bilan ishlaydi. Natijada test internetsiz ishlaydi, har safar bir xil natija beradi,
  bank.uz'ga ham ortiqcha so'rov yuborilmaydi.
- **Migratsiya** (8.2 dan eslatma): bazaga qo'shiladigan raqamlangan o'zgarish qadami.
  Bazada hozir 1-qadam (`users`) bor. 2-qadam `banks` va `bank_rates` jadvallarini qo'shadi.
  Eski bazada foydalanuvchilarning tillari saqlanib qoladi, faqat yangi jadvallar qo'shiladi.
- **Upsert** ("update" + "insert"): yozuv bo'lmasa, qo'shiladi; bo'lsa, yangilanadi.
  SQLite'da bu `INSERT ... ON CONFLICT ... DO UPDATE` bilan yoziladi. Bizda har bir bank va
  valyuta uchun faqat oxirgi kurs saqlanadi.
- **Fon vazifasi** (background task): asosiy ish bilan bir vaqtda, alohida ishlaydigan
  ish. Misol: restoranda ofitsiant (bot) mijozlarga xizmat qiladi, oshpaz (fon vazifasi)
  esa har 30 daqiqada yangi non yopib, javonga (bazaga) qo'yadi. Mijoz non so'rasa,
  ofitsiant uni javondan darhol oladi va oshpazni kutmaydi. Restoran yopilganda oshpazga
  "tugat" deyiladi va u pechni o'chirib chiqadi. Python'da: `task = asyncio.create_task(...)`
  bilan ishga tushadi; `await asyncio.sleep(...)` paytida bot boshqa xabarlarga javob
  beraveradi; to'xtatish uchun `task.cancel()` chaqiriladi va `await task` bilan vazifa
  tugashi kutiladi.

#### 1. Provayder tuzilmasi

Yangi papka `bot/services/banks/`:

```
bot/services/banks/
├── __init__.py
├── base.py        ← BankSource, BankRate, BankResult, BankProvider (interfeys),
│                    tekshiruvlar (is_sane) va eskirganlik (freshness)
├── sources.py     ← BANKS: banklar ro'yxati (sozlama)
├── open_data.py   ← OpenDataProvider: G1..G5 JSON
├── bankuz.py      ← BankUzProvider: bank.uz HTML, Crawl-delay
└── service.py     ← BankRatesService: refresh_due() (yangilash, bazaga yozish)
                     va get() (bazadan o'qish, eskilarni saralash)

bot/services/scheduler.py ← run_periodically(): umumiy fon vazifasi
                            (12-bosqichdagi ogohlantirishlar ham ishlatadi)
```

**Ma'lumot turlari** (`base.py`):

```python
@dataclass(frozen=True)
class BankSource:          # sozlamadagi bitta qator
    code: str              # "hamkorbank" (bazadagi kalit)
    name: str              # "Hamkorbank" (ekranda; brend nomi, tarjima qilinmaydi)
    provider: str          # "bankuz" | "open_data"
    url: str               # qayerdan olinadi

@dataclass(frozen=True)
class BankRate:            # bitta valyuta kursi
    currency: str          # "USD"
    buy: Decimal           # bank sotib oladi (siz sotasiz)
    sell: Decimal          # bank sotadi (siz sotib olasiz)
    updated_at: datetime   # BANKNING o'z vaqti, Toshkent vaqti (UTC+5)

@dataclass(frozen=True)
class BankResult:          # bitta bankning natijasi
    bank: BankSource
    rates: tuple[BankRate, ...] = ()  # xato bo'lsa, bo'sh (tuple: o'zgarmas)
    error: str | None = None

class BankProvider(Protocol):          # interfeys
    async def fetch(self, banks: list[BankSource]) -> list[BankResult]: ...
```

- Provayder **bitta bank uchun xato chiqarmaydi**: u `BankResult(error="...")` qaytaradi.
  Shuning uchun bitta bank ishlamasa, qolganlari ko'rinaveradi.
- Har bir provayderda **toza parser funksiya** bor: matn kiradi, kurslar chiqadi, internet
  ishlatilmaydi (`parse_open_data(bytes)`, `parse_bankuz(html)`). Yuklab olish
  (`_download(url)`) alohida funksiya bo'ladi, testlarda u fixture bilan almashtiriladi
  (`test_cbu_api.py` dagi usul).
- **Yangi bank qo'shish = `sources.py` ga bitta qator:**

```python
BANKS: list[BankSource] = [
    BankSource("nbu",        "NBU",          "bankuz",    "https://bank.uz/currency/bank/nbu"),
    BankSource("hamkorbank", "Hamkorbank",   "bankuz",    "https://bank.uz/currency/bank/hamkorbank"),
    BankSource("poytaxt",    "Poytaxt bank", "open_data", "https://poytaxtbank.uz/en/services/open_data/rates/json/"),
    # keyin: BankSource("mkbank", "Mikrokreditbank", "open_data", "https://mkbank.uz/uz/services/open_data/rates/json/"),
]
```

**Provayderlar:**

| | `OpenDataProvider` | `BankUzProvider` |
|---|---|---|
| Format | JSON ro'yxat, `G1..G5` | HTML, `class="table-kurs"` jadvali |
| Kassa kursi | `G2 == "BANK"` qatorlari | sahifadagi birinchi jadval (bank o'zi e'lon qilgan) |
| Vaqt | `G1`: `"12.12.2026 09:00:00"` | `green-date`: `"13.12.2026 13:56"` |
| Bo'sh qiymat | `""`, `"-"` → o'sha valyuta o'tkazib yuboriladi | son o'qilmasa → o'tkazib yuboriladi |
| Tezlik | banklar parallel (har biri boshqa sayt) | **ketma-ket**, so'rovlar orasida ≥ 3 s |
| Xato | HTTP xato, JSON emas → `BankResult(error=...)` | HTTP xato, jadval yo'q → `BankResult(error=...)` |

- Umumiy qoidalar (`base.py`):
  - faqat `USD`, `EUR`, `RUB`;
  - summalar `Decimal` (`"12 130"` → `Decimal("12130")`);
  - `User-Agent: KursBot/1.0`, timeout 8 s, qayta urinish yo'q (keyingi urinish 5 daqiqadan
    keyin, pastga qarang);
  - **Mantiqiy tekshiruv `is_sane(rate, cbu_rate)`.** Kurs quyidagi hamma shartni bajarsa,
    qabul qilinadi:
    1. `buy > 0` va `sell > 0`;
    2. `sell ≥ buy` (sotish kursi sotib olish kursidan kichik bo'lsa, rad etiladi);
    3. `sell ≤ buy × 2` (`MAX_SELL_TO_BUY`);
    4. `buy` ham, `sell` ham Markaziy bank kursidan ±35% oralig'ida bo'lishi kerak
       (`MAX_CBU_DEVIATION`): `cbu × 0,65 ≤ qiymat ≤ cbu × 1,35`. CBU kursi
       `cbu_api.fetch_rates()` dan olinadi (`Rate.per_unit`). Agar CBU kursi olinmasa
       (`cbu_rate=None`), 4-shart o'tkazib yuboriladi, 1–3-shartlar tekshiriladi va logga
       `WARNING` yoziladi.

    Maqsad: faqat aniq xatolarni ushlash (yuqoridagi "Foydalanuvchi qarorlari"ga qarang).
    Misollar (CBU: USD 12 185,77, RUB 147,22):
    - Poytaxt `RUB 110 / 170` → qabul qilinadi (1,55 baravar; `110 ≥ 95,69`);
    - Ipoteka `RUB 50 / 150` → rad etiladi (3 baravar; `50 < 95,69`);
    - yo'qolgan nol `USD 1 213 / 12 240` → rad etiladi (10 baravar; CBU'dan −90%);
    - almashgan ustunlar `USD 12 240 / 12 130` → rad etiladi (`sell < buy`);
    - cheklov: ikkala kursda ham nol yo'qolsa (`1 213 / 1 224`), uni faqat 4-shart ushlaydi.
      Shuning uchun CBU kursi bo'lmasa, bunday kurs o'tib ketadi.
- **Crawl-delay:** `BankUzProvider` oxirgi so'rov vaqtini eslab qoladi va keyingi so'rovdan
  oldin kamida 3 soniya o'tishini kutadi. Saytlarga faqat fon vazifasi murojaat qiladi;
  shunga qaramay ehtiyot uchun `asyncio.Lock` bor (11.4): ikki `fetch` bir vaqtda chaqirilsa
  ham, so'rovlar navbat bilan ketadi. `sleep` va soat tashqaridan beriladi, shuning uchun
  testda haqiqiy kutish bo'lmaydi.
- Vaqt mintaqasi: `timezone(timedelta(hours=5))`. O'zbekistonda yozgi vaqt yo'q, shuning
  uchun Windows'da `tzdata` paketi kerak bo'lmaydi.

#### 2. Baza: 2-migratsiya

`MIGRATIONS` ga 2-element qo'shiladi. `database.py` izohidagi "kelajakda" ro'yxati ham
yangilanadi: `alerts` 3-raqamga o'tadi.

```sql
CREATE TABLE banks (
    id    INTEGER PRIMARY KEY,
    code      TEXT NOT NULL UNIQUE,     -- "hamkorbank" (sources.py dagi code)
    name      TEXT NOT NULL,            -- "Hamkorbank"
    position  INTEGER                   -- sources.py dagi tartib; NULL: sozlamadan olib tashlangan (11.5)
);

CREATE TABLE bank_rates (
    bank_id          INTEGER NOT NULL REFERENCES banks(id) ON DELETE CASCADE,
    currency         TEXT    NOT NULL,  -- USD | EUR | RUB
    buy              TEXT    NOT NULL,  -- Decimal matn ko'rinishida: "12130"
    sell             TEXT    NOT NULL,
    bank_updated_at  TEXT    NOT NULL,  -- bankning o'z vaqti, ISO: "2026-12-13T13:56:00+05:00"
    fetched_at       TEXT    NOT NULL,  -- biz olgan vaqt, ISO, UTC
    PRIMARY KEY (bank_id, currency)     -- bank+valyuta uchun faqat oxirgi kurs
);
```

- Summalar `TEXT`, chunki `REAL` (kasr son) yaxlitlash xatosi beradi (`0.1 + 0.2 ≠ 0.3`).
  `Decimal` ↔ matn aniq ishlaydi.
- `bot/db/banks.py` → `BankRepository`:
  - `sync_banks(BANKS)`: bot ishga tushganda `banks` jadvalini sozlamaga moslaydi (upsert);
  - `save_rates(bank_code, rates, fetched_at)`: bitta bankning kurslarini bitta tranzaksiyada
    yozadi (upsert);
  - `latest(currency)`: `[StoredRate(bank_code, bank_name, rate, fetched_at), ...]`
    qaytaradi, `sources.py` dagi tartibda (`position` bo'yicha);
  - `last_fetched()`: `{bank_code: oxirgi fetched_at}` (xizmat "30 daqiqa o'tdimi" deb so'raydi).
- **Sayt ishlamasa, oxirgi saqlangan kurs ishlatiladi:** bazadagi yozuv o'chirilmaydi,
  faqat yangisi kelganda yangilanadi. Bu bot qayta ishga tushganda ham saqlanib qoladi.
  Eskirganlik qoidasi (24 soat / 3 kun) bankning o'z vaqtiga qarab hisoblanadi.

**Xizmat** (`service.py`, `BankRatesService`) ikki qismdan iborat: **yozuvchi**
(`refresh_due`, faqat fon vazifasi chaqiradi) va **o'quvchi** (`get`, handler chaqiradi).

`refresh_due()` — yangilash:
1. Qaysi banklar yangilanishi kerakligi aniqlanadi: bazadagi `fetched_at` 30 daqiqadan eski
   (yoki umuman yo'q) **va** oxirgi xatodan beri 5 daqiqa o'tgan banklar. Xato vaqti
   xotirada (`dict`) saqlanadi. Muvaffaqiyatli kurs vaqti esa bazada turadi, shuning uchun
   bot qayta ishga tushganda 30 daqiqa qaytadan boshlanmaydi.
2. Banklar provayderlar bo'yicha guruhlanadi va har bir provayderning `fetch` funksiyasi
   chaqiriladi.
3. CBU kursi `fetch_rates()` dan olinadi (`is_sane` uchun). Olinmasa, `None` bo'ladi.
4. `is_sane` dan o'tgan kurslar bazaga yoziladi. Rad etilgan kurslar va bank xatolari
   logga `WARNING` bo'lib tushadi. Xato bergan bankning xato vaqti eslab qolinadi.
5. Har bir bank alohida ishlanadi: bitta bankdagi xato boshqalarini to'xtatmaydi.

`get(currency)` — o'qish (**internetga murojaat qilmaydi**, darhol javob beradi):
1. Bazadan oxirgi kurslar o'qiladi.
2. Eskirganlik bo'yicha saralanadi: `FRESH` (≤ 24 soat), `STALE` (24 soat – 3 kun, ⚠️),
   `EXPIRED` (> 3 kun, ko'rsatilmaydi).
3. **Eng yaxshi kurs faqat `FRESH` kurslar orasidan tanlanadi:** eng katta `buy` va eng
   kichik `sell`. Teng bo'lsa, hamma teng banklar ko'rsatiladi.

**Fon vazifasi** (`bot/services/scheduler.py`):

```python
async def run_periodically(name: str, job: Callable[[], Awaitable[None]], interval: float,
                           sleep=asyncio.sleep) -> None:
    """job() ni darhol, keyin har `interval` soniyada chaqiradi. Xato bo'lsa, log yozib
    davom etadi; faqat cancel() to'xtatadi."""
```

- Bot ishga tushganda (`main.py`): `task = asyncio.create_task(run_periodically(
  "bank_rates", service.refresh_due, interval=5 * 60))`.
- Vazifa **har 5 daqiqada** uyg'onadi, lekin `refresh_due` faqat vaqti kelgan banklarni
  yangilaydi. Natijada kurslar har 30 daqiqada yangilanadi, xato bergan bank esa 5 daqiqadan
  keyin qayta sinab ko'riladi.
- `job` ichidagi xato (`Exception`) vazifani **o'ldirmaydi**: u `logger.exception` bilan
  yoziladi va keyingi aylanish odatdagidek davom etadi.
- **To'g'ri to'xtash:** `main.py` dagi `finally` bloki (baza yopilishidan **oldin**)
  `task.cancel()` ni chaqiradi, keyin `await task` qiladi (`CancelledError` kutiladi).
  Shunda vazifa yopilgan bazaga yozmoqchi bo'lib qolmaydi.
- Bot ishga tushgan zahoti baza bo'sh bo'lishi mumkin: birinchi yangilash ~5–6 soniya oladi
  (bank.uz: 1,25 s + 3 s pauza + 1,25 s). Shu vaqt ichida "Banklar" bosilsa,
  `banks.loading` xabari chiqadi (11.7).
- 12-bosqichdagi ogohlantirishlar ham shu `run_periodically` dan foydalanadi.

#### 3. Bot ko'rinishi

11.1 dagi dastlabki dizayn (avval valyuta so'raladi; "Bank sotib oladi / sotadi" ustunlari)
11.7 dan oldin qayta ko'rib chiqildi va almashtirildi. **Amaldagi dizayn: pastdagi
"11.7 Bot ko'rinishi: tasdiqlangan dizayn" bo'limi.**

- Xizmat handler'ga aiogram orqali beriladi: `main.py` da `dp["bank_rates"] = service`,
  handler esa `async def show_banks(..., bank_rates: BankRatesService)` ko'rinishida bo'ladi.

#### 4. Testlar: internetsiz, fixture'lar bilan

`tests/fixtures/banks/`:
- `poytaxt_rates.json`: haqiqiy javob (11.0 da saqlangan);
- `open_data_blanks.json`: `""` va `"-"` qiymatlar, `APP`/`ATM` qatorlari;
- `bankuz_hamkorbank.html`, `bankuz_nbu.html`: haqiqiy sahifalardan faqat kurs jadvali qismi
  qoldiriladi (fayl kichik bo'lishi uchun);
- `bankuz_no_table.html`: jadvalsiz sahifa (dizayn o'zgargan holat).

| Fayl | Nimani tekshiradi |
|---|---|
| `test_banks_base.py` | `is_sane`: har bir shart alohida (0 yoki manfiy, `sell < buy`, `sell > buy × 2`, CBU'dan ±35% tashqarida, aniq chegarada qabul qilinadi, `cbu_rate=None` bo'lsa 4-shart o'tkazib yuboriladi), haqiqiy misollar (Ipoteka `50/150` rad etiladi, NBU qabul qilinadi); eskirganlik chegaralari (24 soat va 3 kun aniq chegarada); `sources.py` da kodlar takrorlanmaydi va provayder nomlari to'g'ri |
| `test_open_data.py` | fixture → `BankRate` lar; faqat `BANK`; bo'sh qiymat o'tkazib yuboriladi; JSON emas yoki HTTP xato → `BankResult.error` |
| `test_bankuz.py` | fixture → USD/EUR/RUB, `Decimal`, vaqt `+05:00`; jadval yo'q → `error`; so'rovlar orasida ≥ 3 s (soxta `sleep` va soat bilan) |
| `test_database.py` | 2-migratsiya: versiya 2; 1-versiyadagi bazada `users` saqlanadi; qayta ishga tushirish xato bermaydi |
| `test_bank_repository.py` | upsert (ikkinchi yozuv birinchisini almashtiradi), `Decimal` ↔ matn aniq, `sources.py` tartibi |
| `test_bank_service.py` | `refresh_due`: 30 daqiqadan yosh bank yangilanmaydi; 5 daqiqalik xato pauzasi; bitta bank xato → qolganlari yoziladi; `is_sane` dan o'tmagan kurs yozilmaydi; CBU yo'q → 1–3-shartlar bilan yoziladi. `get`: provayder chaqirilmaydi (internetsiz); sayt ishlamasa → bazadagi oxirgi kurs; eskirganlik; eng yaxshi kurs (`STALE` hisobga kirmaydi, tenglik) |
| `test_scheduler.py` | `job` darhol va keyin har `interval` da chaqiriladi (soxta `sleep`); `job` xatosi vazifani to'xtatmaydi; `cancel()` → vazifa tugaydi (`CancelledError`) |
| `test_handlers.py` va `test_translated_replies.py` | menyu tugmasi 4 tilda; valyuta tugmasi → xabar tahrirlanadi; javob namunasi 4 tilda; ma'lumot yo'q holati; `bank.uz` havolasi har doim bor |

Vaqt ham tashqaridan beriladi (`now=lambda: datetime(2026, 12, 13, 14, 30, tzinfo=TASHKENT)`),
shuning uchun testlar qachon ishga tushirilishidan qat'i nazar bir xil natija beradi.

#### 5. Qismlar

Har bir qism oxirida: testlar (`pytest -q`) o'tadi, `PLAN.md` da `[x]` qo'yiladi, commit
qilinadi, to'xtab "davom etamizmi?" deb so'raladi.

- [x] **11.2 Asos:** `base.py` (ma'lumot turlari, interfeys, `is_sane` CBU bilan,
      `freshness`) va `sources.py`; `test_banks_base.py`. Commit: `Add bank rates provider interface`
  - `BankProvider` — `typing.Protocol` (`@runtime_checkable`: `isinstance` bilan tekshirsa bo'ladi);
  - `sanity_problem(rate, cbu_rate)` sabab matnini qaytaradi (log uchun), `is_sane` — ha/yo'q;
  - chegaralar o'zgarmaslarda: `MAX_SELL_TO_BUY`, `MAX_CBU_DEVIATION`, `STALE_AFTER`,
    `EXPIRE_AFTER`; hamma chegaralar "ichida" hisoblanadi (aniq 24 soat — hali yangi);
  - `CURRENCIES` `cbu_api` dan olinadi (takrorlanmaydi);
  - 35 ta yangi test (11.0 dagi haqiqiy kurslar bilan); **455 passed**
- [x] **11.3 Ochiq ma'lumot provayderi:** `open_data.py` va JSON fixture'lar;
      `test_open_data.py`. Commit: `Add open data bank rates provider`
  - `parse_open_data` (toza funksiya): faqat `BANK` va USD/EUR/RUB; bo'sh, `"-"` yoki son
    bo'lmagan qiymat o'tkazib yuboriladi; bir valyuta bir necha marta kelsa, eng yangisi olinadi;
    format o'zgarsa yoki kassa kursi bo'lmasa — tushunarli `OpenDataError`;
  - `_download`: HTTP xato, vaqt tugashi (8 s), ulanish xatosi, JSON emasligi → `OpenDataError`;
  - `OpenDataProvider.fetch`: banklar parallel; xato → `BankResult(error=...)` va logda
    `WARNING`, kutilmagan xato ham botni yiqitmaydi;
  - botsiz sinash: `python -m bot.services.banks.open_data` (CBU bilan tekshiruv natijasi ham chiqadi);
  - fixture'lar: `poytaxt_rates.json` (haqiqiy javob, 2026-12-13 14:33, shaxsiy ma'lumot yo'q),
    `open_data_blanks.json` (qo'lda); kelib chiqishi `tests/fixtures/banks/README.md` da;
  - "sayt ishlamasa" testlari `127.0.0.1` dagi soxta `aiohttp.web` server bilan (500, HTML,
    sekin javob, yopiq port); 30 ta yangi test; **485 passed**
  - ✅ **Hal qilindi:** Poytaxt RUB `110 / 170` (12.12.2026) eski qoidalardan o'tmas edi
    (`170 / 110 = 1,55 > 1,5`; `110` CBU'dan −25%). Foydalanuvchi qarori bilan qoidalar
    yumshatildi: 2 baravar va ±35% (sababi "Foydalanuvchi qarorlari"da). Testlar yangilandi:
    Poytaxt RUB qabul qilinadi; Ipoteka `50 / 150`, yo'qolgan nol (`USD 1 213`), ortiqcha nol
    va almashgan ustunlar rad etiladi; **491 passed**
- [x] **11.4 bank.uz provayderi:** `bankuz.py`, Crawl-delay va HTML fixture'lar;
      `test_bankuz.py`. Commit: `Add bank.uz rates provider`
  - `parse_bankuz` (toza funksiya): faqat sahifadagi **birinchi** `<div class="table-kurs">`
    jadvali (u `bank-contacts` yoki `tab-content` blokida tugaydi), shuning uchun "eng yaxshi
    kurslar"dagi boshqa banklar olinmaydi; ustunlar `Покупка`/`Продажа`/`Единиц` yorliqlari
    bo'yicha o'qiladi; `Единиц > 1` bo'lsa, 1 birlikka bo'linadi; to'liq bo'lmagan qator
    o'tkazib yuboriladi; jadval yoki kerakli valyuta yo'q → `BankUzError`;
  - topilgan xato: izoh ichidagi `class="table-kurs"` matni jadval deb olinardi, endi to'liq
    teg qidiriladi (test bilan);
  - `BankUzProvider`: banklar ketma-ket; har so'rovdan oldin oldingisi **tugaganidan** beri
    ≥ 3 s (xato bergan so'rov ham hisobga olinadi; `fetch` chaqiruvlari orasida ham);
    `asyncio.Lock`; soat va `sleep` konstruktorda;
  - botsiz sinash: `python -m bot.services.banks.bankuz` (2 sahifa 4,3 s da olindi, natija
    fixture'lar bilan bir xil, CBU bilan tekshiruv: hammasi OK);
  - fixture'lar: `bankuz_nbu.html`, `bankuz_hamkorbank.html` (2026-12-13 14:43) — sahifaning
    **bir qismi**, chunki to'liq sahifada sessiya kaliti (`bitrix_sessid`), skriptlar va
    reklama bor; tekshirildi: sessiya kaliti, token, email va odamlarning ismlari yo'q
    (faqat bankning rasmiy manzili, telefonlari, litsenziyasi); `bankuz_no_table.html` (qo'lda);
  - soxta server `tests/http_server.py` ga ko'chirildi (ikkala test fayli ishlatadi);
    32 ta yangi test; **523 passed**
- [x] **11.5 Baza:** 2-migratsiya, `bot/db/banks.py`, `database.py` izohi;
      `test_database.py` va `test_bank_repository.py`. Commit: `Add banks and bank_rates tables`
  - `banks` jadvaliga rejada bo'lmagan `position` ustuni qo'shildi: tartib sozlamadan
    keladi; olib tashlangan bank yashiriladi, lekin kurslari o'chirilmaydi;
  - `BankRepository`: `sync_banks`, `save_rates` (upsert, bitta tranzaksiya, javobda
    bo'lmagan valyutaning eski kursi qoladi), `latest`, `last_fetched`;
  - vaqtlar soniyagacha ISO matn (bankniki `+05:00`, bizniki UTC): `MAX(fetched_at)` matn
    sifatida to'g'ri solishtiriladi; vaqt mintaqasisiz vaqt rad etiladi;
  - `test_database.py`: versiya 2; 1-versiyali bazadan yangilanish (tillar saqlanadi);
    `test_bank_repository.py`: 15 ta test; **539 passed**
- [x] **11.6 Xizmat va fon vazifasi:** `service.py` (`refresh_due`: 30 daqiqa, xato pauzasi,
      CBU tekshiruvi; `get`: eskirganlik, eng yaxshi kurs), `scheduler.py`
      (`run_periodically`), `main.py` da ishga tushirish va to'g'ri to'xtatish,
      `python -m bot.services.banks` bilan botsiz sinash; `test_bank_service.py` va
      `test_scheduler.py`. Commit: `Add bank rates service and background updater`
  - `scheduler.py`: `run_periodically` (ish darhol, keyin har `interval`; ish xatosi
    vazifani to'xtatmaydi), `start_periodic`, `stop_task` (`cancel()` + `await`);
  - `BankRatesService`: `prepare()` (`sync_banks`); `refresh_due()` — ishga tushgandagi
    birinchi chaqiruvda **hamma** banklar (bazada yangi kurs bo'lsa ham), keyin faqat
    30 daqiqadan eskilari, xato bergan bank 5 daqiqa kutadi; banklar provayderlar bo'yicha
    guruhlanadi; `is_sane` dan o'tmagan kurs saqlanmaydi (yaroqli kursi yo'q bank = xato);
    log: `Bank kurslari yangilandi: 3/3` (xato bo'lsa `WARNING` va bank nomlari);
    `get()` faqat bazadan: `BankBoard(quotes, best_buy, best_sell)`, `EXPIRED` yashiriladi,
    eng yaxshi kurs faqat `FRESH` orasidan, tenglar hammasi;
  - `main.py`: `prepare()`, `dp["bank_rates"]`, fon vazifasi (har 5 daqiqada uyg'onadi);
    `finally` da avval vazifa to'xtaydi, keyin baza yopiladi;
  - `python -m bot.services.banks`: xotiradagi baza bilan to'liq sinov (haqiqiy saytlar):
    3/3, natija 11.1 dagi namunaga mos (Poytaxt ⚠️, USD eng arzon sotish NBU va Hamkorbank);
  - **haqiqiy bot sinovi** (2026-12-13 14:56): `data/kursbot.db` 2-migratsiyagacha
    yangilandi; fon vazifasi boshlandi, polling uni kutmadi; 6 s dan keyin
    `Bank kurslari yangilandi: 3/3`; SIGINT (Ctrl+C) → `fon vazifasi to'xtadi` →
    `Bot to'xtatildi.`, chiqish kodi 0. To'xtashda aiogram'ning
    `Failed to fetch updates - ServerDisconnectedError` qatori chiqdi (polling uzilishi;
    to'xtashga ta'sir qilmadi; 11.6 dan oldin ham bor edi — 11.7 da tekshirildi, pastga qarang);
  - 25 ta yangi test (`test_scheduler.py` 5, `test_bank_service.py` 20); **564 passed**
- [x] **11.7 Bot:** 4 tildagi matnlar, menyu tugmasi, inline valyuta tugmalari,
      `handlers/banks.py`, `main.py` ga ulash, `help` va `start` matnlari; handler testlari.
      Dizayn: pastdagi "11.7 Bot ko'rinishi: tasdiqlangan dizayn". Commit: `Add banks menu`
  - [x] dizayn yozildi (commit: `Document banks menu design`)
  - `service.py`: `customer_prices` / `CustomerPrices(to_buy, to_sell)` — olish/sotish
    almashtirish faqat shu yerda; `BankBoard` yangi tartibda (`quotes`), `cheapest_to_buy`,
    `best_to_sell`, `ready`, `checked_at`; `refresh_due` birinchi marta tugaganda
    (`try/finally`, xato bilan bo'lsa ham) `ready` bo'ladi;
  - `cbu_api.cached_rates()`: keshdagi kurs (internetsiz), 24 soatdan eskisi — `None`;
  - `handlers/banks.py`: `format_board` (toza funksiya), `show_banks`, `on_bank_currency`;
    router `converter` va `fallback` dan oldin; `main.py` o'zgarmadi (`dp["bank_rates"]`
    11.6 da qo'shilgan);
  - `keyboards.py`: menyu 3 qator, `BankCurrency` (`bank:USD`), `bank_currency_menu`;
  - `formatting.py`: `format_time`, `format_day_time`; tillarda `format.time`,
    `format.datetime` (11.8 da `format.months_long` olib tashlandi, pastga qarang);
  - `python -m bot.services.banks` ham "olish / sotish" ko'rinishiga o'tdi;
  - qator uzunligi: hamma tillarda ≤ 33 belgi (eng uzuni ruscha
    `   Купить 12 240 · Продать 12 150`) — test bilan;
  - haqiqiy bazadagi kurslar bilan ko'rinish tekshirildi (13.12 15:17): namuna bilan bir xil;
  - **`ServerDisconnectedError` tekshiruvi:** bot SIGINT (Ctrl+C bilan bir xil,
    `_thread.interrupt_main`) bilan to'xtatildi. Hozirgi kodda va 11.6 dan oldingi
    `37a271f` da (fon vazifasi yo'q, 2 marta) natija bir xil: `Polling stopped` →
    `Failed to fetch updates - TelegramNetworkError: ... ServerDisconnectedError` →
    `Sleep for 1 seconds` → `Bot to'xtatildi.`, chiqish kodi 0. **Xulosa:** 11.6 dan oldin
    ham bor edi. Fon vazifasi sabab emas: bu aiogram polling'ining to'xtashdagi
    xatti-harakati (ochiq uzun so'rov uziladi). Zarari yo'q, tuzatish shart emas;
  - 58 ta yangi test (`test_banks_handler.py` 48, `test_bank_service.py` 4, menyu
    tugmasi testlari 5, `test_cbu_api.py` 1); **622 passed**
- [x] **11.8 Yakun:** foydalanuvchi botni ishga tushirib tekshiradi; README (3 tilda):
      yangi imkoniyat va manbalar (bank.uz havolasi bilan); badge'dagi test soni;
      GitHub'ga yuklash (foydalanuvchi bilan). Commit: `Document bank rates`
  - foydalanuvchi Telegram'da tekshirdi: hammasi ishlaydi;
  - foydalanuvchi so'rovi bilan tuzatish: inglizcha sanada oy **qisqa**, botning qolgan
    qismidagi kabi (`⚠️ Dec 12, 09:00`, `December 12` emas). `format_day_time` endi
    `format.months` ni ishlatadi; `format.months_long` 4 tildan olib tashlandi; testlar
    yangilandi (qator chegarasi hamma tillarda 33);
  - README (uz, ru, en): "🏦 Banklar" bo'limi (misol, banklar va manbalar, qoidalar,
    "kurslar ma'lumot uchun, kassada farq qilishi mumkin" eslatmasi), imkoniyatlar,
    yangi fayllar tuzilmada, 2-migratsiya, xatolarga chidamlilik, manbalar;
    badge va texnologiyalarda **622** ta test;
  - 11-bosqich commit'lari GitHub'ga yuklandi (push).

**11-bosqich tugadi (2026-12-13).**

**Ma'lum cheklovlar:**
- Poytaxt kursi har kuni ~09:00 da e'lon qilinadi. Dam olish kunlari u 24 soatdan oshib,
  ⚠️ bilan chiqishi mumkin. Bu to'g'ri xatti-harakat: foydalanuvchi kurs qachongi ekanini ko'radi.
- bank.uz dizayni o'zgarsa, `BankUzProvider` `error` qaytaradi (bot buzilmaydi, logda
  `WARNING` bo'ladi). Bunda fixture yangilanadi va parser tuzatiladi.

### 11.7 Bot ko'rinishi: tasdiqlangan dizayn (2026-12-13)

Foydalanuvchi bilan oldingi sessiyada kelishilgan. 11.1 dagi "3. Bot ko'rinishi" o'rniga
shu ishlatiladi.

#### Asosiy menyu

Reply keyboard (`resize_keyboard=True`), 3 qator, "Hisoblash" keng:

```
[ 💵 Kurslar ] [ 🏦 Banklar ]
[      🔄 Hisoblash       ]
[ ℹ️ Yordam ]  [ 🌐 Til ]
```

Yangi tugma: `menu.banks` = `🏦 Banklar` / `🏦 Банклар` / `🏦 Банки` / `🏦 Banks`.
Mavjud tugmalar nomi o'zgarmaydi (ruscha: 💵 Курсы, 🔄 Расчёт, ℹ️ Помощь, 🌐 Язык).

#### "🏦 Banklar" bosilganda

Valyuta **so'ralmaydi**: darhol USD xabari chiqadi. Ostida inline tugmalar, tanlangani `✓`
bilan: `[ 🇺🇸 USD ✓ ] [ 🇪🇺 EUR ] [ 🇷🇺 RUB ]`.

Namuna (uz_latn; hozir 13.12 15:00; Poytaxt kursi 30 soatlik):

```
🏦 Banklarda dollar kursi

🛒 Dollar olish uchun eng arzon:
     NBU, Hamkorbank — 12 240 so'm
💰 Dollar sotish uchun eng qimmat:
     NBU — 12 150 so'm

NBU · 🕒 14:31
   Olish 12 240 · Sotish 12 150
Hamkorbank · 🕒 14:36
   Olish 12 240 · Sotish 12 130
Poytaxt bank · ⚠️ 12.12 09:00
   Olish 12 230 · Sotish 12 120

⚠️ — 24 soatdan oldin yangilangan
🏛 Markaziy bank: 12 185,77 so'm
Kassadagi naqd pul kurslari.
Manba: bank.uz, banklar saytlari

[ 🇺🇸 USD ✓ ] [ 🇪🇺 EUR ] [ 🇷🇺 RUB ]
```

#### Qoidalar

- **"Olish / Sotish" foydalanuvchi nuqtai nazaridan:**
  - Olish (foydalanuvchi valyuta sotib oladi) = **bankning sotish** kursi (`BankRate.sell`);
  - Sotish (foydalanuvchi valyutani sotadi) = **bankning sotib olish** kursi (`BankRate.buy`).
  - Almashtirish kodda **bitta joyda**: `service.py` dagi `customer_prices(rate)`
    (`CustomerPrices(to_buy, to_sell)`), test bilan. Qolgan hamma joy (tartib, eng yaxshi
    kurs, matn) faqat shu natijadan foydalanadi.
- **Eng yaxshi kurslar** `<b>` bilan, faqat 24 soatdan yosh (`FRESH`) kurslardan:
  - 🛒 olish uchun eng arzon = eng kichik `to_buy`;
  - 💰 sotish uchun eng qimmat = eng katta `to_sell`;
  - teng narxda barcha banklar nomi (vergul bilan, ro'yxat tartibida);
  - hamma kurs eskirgan bo'lsa, ikki qator o'rniga bitta qator:
    "⚠️ So'nggi 24 soatda yangilangan kurs yo'q".
- **Tartib:** yangi kurslar tepada, "Olish" narxi bo'yicha arzonidan qimmatiga; teng bo'lsa,
  `sources.py` tartibida. Eskirganlar (`STALE`) doim pastda (ular ham "Olish" bo'yicha).
  3 kundan eskilari (`EXPIRED`) ko'rsatilmaydi (11.6 dagidek).
- **Vaqt** (Toshkent vaqtida):
  - bugungi: faqat soat — `🕒 14:31`;
  - oldingi kun (lekin 24 soatdan yosh): sana bilan — `🕒 12.12 20:15`;
  - eskirgan: `⚠️ 12.12 09:00`;
  - ingliz tilida sana: `🕒 Dec 12, 20:15` (11.8 da qisqa oy nomiga o'tildi; dastlab
    `December 12` edi).
- "⚠️ — 24 soatdan oldin yangilangan" izohi **faqat** ro'yxatda eskirgan kurs bo'lsa chiqadi.
- "so'm" faqat eng yaxshi kurslarning 2 qatorida (va Markaziy bank qatorida). Har bank 2
  qator; qator ~32 belgidan oshmasin (telefon ekraniga sig'sin).
- **Markaziy bank kursi** mavjud cbu keshidan olinadi (`cbu_api.cached_rates()`, internetga
  murojaat qilmaydi; keshni fon vazifasi har 30 daqiqada `is_sane` uchun to'ldiradi).
  Olinmasa, bu qator ko'rsatilmaydi.
- `bank.uz` havola: `<a href="https://bank.uz/currency">bank.uz</a>`; havola preview'i
  o'chiriladi (`LinkPreviewOptions(is_disabled=True)`).
- **EUR / RUB:** sarlavhalarda valyuta nomi o'zgaradi: "yevro" / "rubl"
  (ruscha: "Курс евро / рубля в банках", "Купить евро / рубли ...").
- **Tugmalar:** bosilganda **shu xabar tahrirlanadi** (`edit_text`, yangi xabar emas);
  har doim `callback.answer()` chaqiriladi; tanlangan valyutani qayta bosish xabarni
  yangilaydi; matn o'zgarmagan bo'lsa, Telegram'ning "message is not modified" xatosi jim
  o'tkaziladi. Soxta yoki eski tugma ma'lumoti (`bank:XYZ`) → `common.old_button`.

#### Bo'sh holat (tugmalar qoladi), ikki xil

- birinchi yangilash hali tugamagan (bot endi ishga tushgan, bazada kurs yo'q):
  "⏳ Bank kurslari yuklanmoqda. Bir daqiqadan keyin qayta urinib ko'ring."
- yangilash bo'lgan, lekin ko'rsatadigan kurs yo'q (saytlar ishlamadi yoki hammasi
  3 kundan eski): "😔 Hozir bank kurslarini olib bo'lmadi. Keyinroq urinib ko'ring."

Buning uchun `BankBoard` ga `ready` (birinchi yangilash tugadimi) qo'shiladi:
`BankRatesService` `refresh_due()` birinchi marta tugaganda (xato bilan bo'lsa ham) belgi
qo'yadi.

#### /help va /start

- `help.text` ga (Kurslar'dan keyin): "<b>🏦 Banklar</b> — banklarning dollar, yevro va rubl
  kurslari: qayerda arzon olish va qimmat sotish mumkinligi."
- `start.greeting` dagi ro'yxatga: "🏦 Banklar kurslarini solishtiraman".

#### 4 tildagi iboralar

| | uz_latn | uz_cyrl | ru | en |
|---|---|---|---|---|
| sarlavha (USD) | 🏦 Banklarda dollar kursi | 🏦 Банкларда доллар курси | 🏦 Курс доллара в банках | 🏦 Dollar rates at banks |
| 🛒 | Dollar olish uchun eng arzon: | Долларни олиш учун энг арзон: | Купить доллар дешевле всего: | Cheapest to buy dollars: |
| 💰 | Dollar sotish uchun eng qimmat: | Долларни сотиш учун энг қиммат: | Продать доллар дороже всего: | Best price to sell dollars: |
| EUR | yevro / Yevro | евро / Еврони | евро / Купить евро | euro / euros |
| RUB | rubl / Rubl | рубль / Рублни | рубля / Купить рубли | rouble / roubles |
| bank qatori | Olish … · Sotish … | Олиш … · Сотиш … | Купить … · Продать … | Buy … · Sell … |
| hammasi eski | ⚠️ So'nggi 24 soatda yangilangan kurs yo'q | ⚠️ Сўнгги 24 соатда янгиланган курс йўқ | ⚠️ Нет курсов, обновлённых за последние 24 часа | ⚠️ No rates updated in the last 24 hours |
| izoh | ⚠️ — 24 soatdan oldin yangilangan | ⚠️ — 24 соатдан олдин янгиланган | ⚠️ — обновлено более 24 часов назад | ⚠️ — updated more than 24 hours ago |
| CBU | 🏛 Markaziy bank: | 🏛 Марказий банк: | 🏛 Курс ЦБ: | 🏛 Central Bank: |
| kassa | Kassadagi naqd pul kurslari. | Кассадаги нақд пул курслари. | Курсы обмена наличных в кассах. | Cash exchange rates at bank branches. |
| manba | Manba: bank.uz, banklar saytlari | Манба: bank.uz, банклар сайтлари | Источник: bank.uz, сайты банков | Source: bank.uz, bank websites |
| so'm | so'm | сўм | сум | UZS |

Kirill matnlar qo'lda yoziladi (ў, қ, ғ, ҳ; `рубль`, qo'shimcha bilan `рублни`, `рублга`
— loyihadagi mavjud yozuv kabi).

#### Kod tuzilmasi

- `locales/*.toml`: `menu.banks`; `[banks]` (umumiy matnlar) va `[banks.USD]`,
  `[banks.EUR]`, `[banks.RUB]` (`title`, `best_buy`, `best_sell`: ruschada kelishiklar
  har xil, shuning uchun har valyutaga to'liq jumla); `format.datetime`,
  `format.time` (11.8 gacha `format.months_long` ham bor edi, keyin olib tashlandi).
- `bot/services/banks/service.py`: `customer_prices`, `BankBoard` (`quotes` yangi tartibda,
  `cheapest_to_buy`, `best_to_sell`, `ready`, `checked_at`).
- `bot/services/cbu_api.py`: `cached_rates()` — keshdagi kurslar yoki `None`.
- `bot/keyboards.py`: `main_menu` (yangi tartib), `BankCurrency(CallbackData, prefix="bank")`,
  `bank_currency_menu(selected)`.
- `bot/handlers/banks.py`: `format_board(board, cbu_rate, lang)` (toza funksiya),
  `show_banks` (menyu tugmasi), `on_bank_currency` (inline tugma).
- `bot/handlers/__init__.py`: `banks.router` `converter` va `fallback` dan oldin.

#### Testlar

- olish/sotish almashtirish (`customer_prices`);
- tartib: yangilar arzonidan qimmatiga, eskirganlar pastda, tenglikda `sources.py` tartibi;
- eng yaxshi kurs faqat yangilardan; tenglikda hamma banklar; hammasi eski → bitta qator;
- ikki xil bo'sh holat (`ready` bilan va usiz);
- "⚠️ — ..." izohi faqat eskirgan kurs bo'lsa;
- vaqt: bugun / kecha / eskirgan; inglizcha qisqa oy nomi (`Dec 12`, 11.8 dan);
- Markaziy bank qatori: bor / yo'q;
- tugma → xabar tahrirlanadi (yangi xabar emas), `callback.answer()` chaqiriladi,
  "message is not modified" jim, soxta valyuta → `old_button`;
- menyu: yangi tugma 4 tilda, yangi tartib; `help` va `start` da yangi qator.

---

## 12-bosqich: "aqlli" hisoblash (bank kurslari bilan)

> **Holat (2026-12-13):** reja tasdiqlandi (savollarga javoblar va takliflar — pastda,
> "Qarorlar (12-bosqich rejasi)"). Bank qatorlarida fe'l aniq yoziladi (foydalanuvchi tuzatishi).

**Maqsad:** foydalanuvchi summa yozganda bitta javobda ham Markaziy bank kursi bo'yicha
natija, ham **banklardagi eng yaxshi narx** ko'rinadi. Asosiy qoida: foydalanuvchi uchun
iloji boricha oddiy va tushunarli.

**Qarorlar (foydalanuvchi, 11.8):**
- bank logotiplari qo'yilmaydi;
- alohida bank ichidagi hisoblash ("NBU da 100 $ qancha") qilinmaydi: faqat eng yaxshi
  narx va [🏦 Barcha banklar] tugmasi.

### Qoidalar

- **Yo'nalish summaning valyutasidan aniqlanadi:**
  - summa **valyutada** (`100 $`): foydalanuvchida dollar bor → avval **💰** (sotsa
    qancha so'm oladi, eng qimmat sotib oluvchi bank), keyin teskarisi **🛒** (shuncha
    dollar olish uchun qancha so'm to'laydi, eng arzon sotuvchi bank);
  - summa **so'mda va valyuta so'ralgan** (`1 mln necha dollar`): avval **🛒** (shu
    so'mga qancha dollar oladi), keyin teskarisi **💰** (shuncha so'm olish uchun
    qancha dollar sotadi);
  - summa **so'mda, valyuta so'ralmagan** (`1 mln`): faqat **🛒**, uchala valyuta
    uchun bittadan qator (3-taklif).
- **Fe'l aniq yoziladi** — kim nima beradi va nima oladi (foydalanuvchi tuzatishi;
  "Olish: 1 224 000 so'm" ni "1 224 000 so'm olaman" deb tushunish mumkin edi):

  | | uz_latn | uz_cyrl | ru | en |
  |---|---|---|---|---|
  | 💰 valyutada | 100 $ sotsangiz, olasiz: | 100 $ сотсангиз, оласиз: | Продадите 100 $ — получите: | Sell 100 $ — you get: |
  | 🛒 valyutada | 100 $ olish uchun to'laysiz: | 100 $ олиш учун тўлайсиз: | Купить 100 $ — заплатите: | Buy 100 $ — you pay: |
  | 🛒 so'mda | 1 000 000 so'mga olasiz: | 1 000 000 сўмга оласиз: | На 1 000 000 сум купите: | For 1,000,000 UZS you get: |
  | 💰 so'mda | 1 000 000 so'm olish uchun sotasiz: | 1 000 000 сўм олиш учун сотасиз: | Чтобы получить 1 000 000 сум, продайте: | To get 1,000,000 UZS, sell: |

  **Tuzatish (12.2 dan keyin, foydalanuvchi):** fe'lli qator raqam bilan ~50 belgi bo'lib,
  telefonda bo'linib ketardi. Matn qisqartirilmaydi — raqam keyingi qatorga tushadi va
  bank nomi uning yonida (`convert.bank_offer`):
  ```
  💰 100 $ sotsangiz, olasiz:
       1 215 000 so'm — NBU
  ```
  Raqamsiz ham 33 dan uzun fe'lli qator (`💰 1 000 000 so'm olish uchun sotasiz:` — 37,
  ruscha `Чтобы получить 1 000 000 сум, продайте:` — 41) avtomatik bo'linadi
  (`wrap_line`: sig'adigan oxirgi bo'sh joydan, raqam ichidan emas; davomi 5 bo'sh joy
  bilan). Bank blokidagi **barcha** qatorlar ≤ 33 (52 lik istisno olib tashlandi); boshidagi
  chekinish sanalmaydi (`visible_length`): bo'sh joy Telegram shriftida harfdan ancha tor
  (`     1 224 000 so'm — NBU, Hamkorbank` — 32).
- "Olish / Sotish" ma'nosi 11.7 dagidek (foydalanuvchi nuqtai nazaridan) va hisob faqat
  `customer_prices` orqali: olish = `to_buy`, sotish = `to_sell`.
- Eng yaxshi narx faqat 24 soatdan yosh (`FRESH`) kurslardan (`BankRatesService.get`);
  tenglikda banklar nomi vergul bilan; **2 tadan ko'p bo'lsa**: `NBU, Hamkorbank +1`.
- Yaxlitlash: so'm — butun son, valyuta — 2 xona (mavjud `money()` qoidasi).
- Markaziy bank natijasi o'z joyida qoladi va qalin yoziladi (mavjud xatti-harakat).
- Bank bloki ostida **[🏦 Barcha banklar]** tugmasi. U **yangi xabar** yuboradi (2-taklif):
  11.7 dagi banklar ro'yxati, valyutasi: juftlikdagi valyuta (`1 mln` da — USD,
  valyutadan valyutaga — berilgan valyuta).
- Noaniq summa (`100` → tugmalar) tanlangandan keyin ham xuddi shu javob (bank bloki va
  tugma bilan) chiqadi.
- Bank ma'lumoti bo'lmasa, javob bugungidek (bank blokisiz va tugmasiz): hisoblash hech
  qachon bank kurslari tufayli buzilmasligi kerak.

### Javob namunalari

Hozir 13.12.2026 15:00. Markaziy bank: USD 12 185,77, EUR 13 141,13, RUB 147,22.
Banklar (yangi): USD — NBU 12 150 / 12 240, Hamkorbank 12 130 / 12 240; EUR — NBU
13 040 / 13 250; RUB — Hamkorbank 122 / 148 (sotib oladi / sotadi; EUR va RUB soxta).
Telegram'da `<b>` qalin, `<i>` qiya.

**`100 $`**, uz_latn:
```
📥 Siz kiritdingiz: 100 $ → so'm

🏛 Markaziy bank kursi bo'yicha:
🇺🇿 1 218 577 so'm
🇪🇺 92,73 € · 🇷🇺 8 277,25 ₽

🏦 Banklarda:
💰 100 $ sotsangiz, olasiz:
     1 215 000 so'm — NBU
🛒 100 $ olish uchun to'laysiz:
     1 224 000 so'm — NBU, Hamkorbank

1 USD = 12 185,77 so'm
Markaziy bank kursi, 13.12.2026
[ 🏦 Barcha banklar ]
```

ru:
```
📥 Вы ввели: 100 $ → сум

🏛 По курсу ЦБ:
🇺🇿 1 218 577 сум
🇪🇺 92,73 € · 🇷🇺 8 277,25 ₽

🏦 В банках:
💰 Продадите 100 $ — получите:
     1 215 000 сум — NBU
🛒 Купить 100 $ — заплатите:
     1 224 000 сум — NBU, Hamkorbank

1 USD = 12 185,77 сум
Курс Центрального банка, 13.12.2026
[ 🏦 Все банки ]
```

**`1 mln`**, uz_latn:
```
📥 Siz kiritdingiz: 1 000 000 so'm

🏛 Markaziy bank kursi bo'yicha:
🇺🇸 82,06 $
🇪🇺 76,10 €
🇷🇺 6 792,56 ₽

🏦 Banklarda olsangiz:
🇺🇸 81,70 $ — NBU, Hamkorbank
🇪🇺 75,47 € — NBU
🇷🇺 6 756,76 ₽ — Hamkorbank

Markaziy bank kursi, 13.12.2026
[ 🏦 Barcha banklar ]
```

ru:
```
📥 Вы ввели: 1 000 000 сум

🏛 По курсу ЦБ:
🇺🇸 82,06 $
🇪🇺 76,10 €
🇷🇺 6 792,56 ₽

🏦 Купить в банках:
🇺🇸 81,70 $ — NBU, Hamkorbank
🇪🇺 75,47 € — NBU
🇷🇺 6 756,76 ₽ — Hamkorbank

Курс Центрального банка, 13.12.2026
[ 🏦 Все банки ]
```

**`1 mln necha dollar`** (qo'shimcha, uz_latn; bank bloki):
```
🏦 Banklarda:
🛒 1 000 000 so'mga olasiz:
     81,70 $ — NBU, Hamkorbank
💰 1 000 000 so'm olish uchun
     sotasiz:
     82,30 $ — NBU
```
(1 000 000 so'mga 81,70 $ olinadi; 1 000 000 so'm olish uchun 82,30 $ sotish kerak.)

**`100 dollar necha evro`**, uz_latn (1-savoldagi tavsiya bo'yicha: bank bloki yo'q):
```
📥 Siz kiritdingiz: 100 $ → €

🏛 Markaziy bank kursi bo'yicha:
🇪🇺 92,73 €
🇺🇿 1 218 577 so'm · 🇷🇺 8 277,25 ₽

1 USD = 12 185,77 so'm
1 EUR = 13 141,13 so'm
Markaziy bank kursi, 13.12.2026
[ 🏦 Barcha banklar ]
```

ru:
```
📥 Вы ввели: 100 $ → €

🏛 По курсу ЦБ:
🇪🇺 92,73 €
🇺🇿 1 218 577 сум · 🇷🇺 8 277,25 ₽

1 USD = 12 185,77 сум
1 EUR = 13 141,13 сум
Курс Центрального банка, 13.12.2026
[ 🏦 Все банки ]
```

### Qarorlar (12-bosqich rejasi, 2026-12-13)

- **1-savol: A** — valyutadan valyutaga bank bloki yo'q, faqat Markaziy bank natijasi va
  [🏦 Barcha banklar] tugmasi.
- **2-savol: tavsiya qabul qilindi** — eski kurs bilan hisoblanmaydi; bitta ⚠️ qator va
  tugma; ma'lumot umuman yo'q bo'lsa — bugungi javob.
- **3-savol: tavsiya qabul qilindi** — javob 16 qatordan oshmaydi (test bilan).
- **3 ta taklif ham qabul qilindi.**
- **Tuzatish:** bank qatorlarida fe'l aniq (yuqoridagi "Qoidalar" jadvali).
- **Tuzatish (12.2 dan keyin):** raqam fe'lning keyingi qatorida, bank nomi yonida; uzun
  fe'lli qator avtomatik bo'linadi; bank blokida hamma qator ≤ 33 (chekinish sanalmaydi).

### Ochiq savollar (tarix uchun; javoblar yuqorida)

1. **Valyutadan valyutaga (`100 dollar necha evro`) bank narxi ko'rsatiladimi?**
   Kassada bu odatda ikki amal: dollarni so'mga sotish, so'ng so'mga yevro olish. Ikkalasi
   turli banklarda eng yaxshi bo'lishi mumkin.
   - **A (tavsiya):** bank bloki yo'q, faqat Markaziy bank natijasi va [🏦 Barcha banklar]
     tugmasi (yuqoridagi namuna). Sabab: eng oddiy; ikki bank va ikki amalli qator
     chalkashtiradi.
   - B: bitta qator: `🏦 Banklarda: 100 $ → 1 215 000 so'm (NBU) → 91,70 € (NBU)`.
2. **24 soatdan yosh bank kursi bo'lmasa nima chiqadi?** (masalan, dam olish kuni hamma
   kurs eski)
   - **Tavsiya:** Markaziy bank natijasi odatdagidek; bank bloki o'rniga bitta qator
     `🏦 ⚠️ So'nggi 24 soatda yangilangan bank kursi yo'q` va [🏦 Barcha banklar] tugmasi
     (u eski kurslarni ⚠️ bilan ko'rsatadi). Eski kurs bilan hisoblanmaydi: noto'g'ri
     raqam berishdan ko'ra "yo'q" degan yaxshi. Umuman ma'lumot bo'lmasa (bot endi ishga
     tushgan yoki hammasi 3 kundan eski) — bank haqida hech narsa yo'q, javob bugungidek.
   - `1 mln` da bitta valyutada yangi kurs yo'q bo'lsa, faqat o'sha qator tushib qoladi.
3. **Javob telefon ekraniga sig'adimi?**
   - **Tavsiya:** javob ~16 qatordan oshmasin: "Boshqa valyutalarda" bloki bitta qatorga
     qisqaradi (`🇪🇺 92,73 € · 🇷🇺 8 277,25 ₽`, 1-taklif); bank bloki ko'pi bilan 4 qator;
     banklar nomi 2 tadan ko'p bo'lsa `+N`; har qator ~32 belgi (11.7 qoidasi, test bilan).

### Mening takliflarim (hammasi tasdiqlandi)

1. "Boshqa valyutalarda:" sarlavhasi va alohida qatorlar o'rniga Markaziy bank natijasi
   ostida bitta qator (3-savolga qarang). Yangi `🏛 Markaziy bank kursi bo'yicha:` sarlavhasi
   bank natijasidan farqini ko'rsatadi.
2. [🏦 Barcha banklar] **yangi xabar** yuboradi: hisoblash natijasi o'chib ketmaydi
   (11.7 dagi valyuta tugmalari esa o'z xabarini tahrirlaydi — u boshqa holat).
3. `1 mln` (valyuta so'ralmagan) da faqat "olish": so'mi bor odam odatda valyuta oladi;
   uchala valyuta uchun ikki yo'nalish 6 qator bo'lib, javobni uzaytiradi.

### Kod rejasi

- `bot/services/banks/offers.py` (yangi, toza funksiyalar, Telegram'siz):
  - `BankOffer(value: Decimal, banks: tuple[str, ...])`;
  - `sell_currency(amount, board)` = `amount × to_sell` (eng qimmat, `best_to_sell`);
  - `buy_currency_cost(amount, board)` = `amount × to_buy` (eng arzon, `cheapest_to_buy`);
  - `buy_with_som(som, board)` = `som / to_buy`; `sell_for_som(som, board)` = `som / to_sell`;
  - yangi kurs yo'q → `None`.
- `bot/handlers/converter.py`:
  - `render_conversion(..., boards=None)`: yangi tartib (CBU sarlavhasi, boshqa valyutalar
    bitta qatorda, bank bloki); `boards=None` bo'lsa, bank bloki yo'q;
  - `convert_text` va `on_amount_choice` `bank_rates: BankRatesService | None = None` oladi
    (aiogram 11.6 dagidek beradi; testlarda berilmasa — bank blokisiz);
  - bank xizmatidagi xato hisoblashni buzmaydi: logga yoziladi, javob bank blokisiz.
- `bot/keyboards.py`: `OpenBanks(CallbackData, prefix="banks")` (`banks:USD`),
  `all_banks_button(code, lang)`.
- `bot/handlers/banks.py`: `on_open_banks` — yangi xabar: `format_board` +
  `bank_currency_menu(code)`; har doim `callback.answer()`; soxta valyuta → `old_button`.
- `locales/*.toml` (4 tilda, kirill qo'lda): `convert.cbu_header`, `convert.banks_header`,
  `convert.banks_buy_header`, `convert.bank_sell_fx`, `convert.bank_buy_fx`,
  `convert.bank_buy_som`, `convert.bank_sell_som`, `convert.bank_offer`,
  `convert.more_banks`, `convert.no_fresh_banks`, `convert.all_banks`; ishlatilmay qolgan
  `convert.others` olib tashlanadi.
- `help.text`: "🔄 Hisoblash" qatoriga "banklardagi eng yaxshi narx ham ko'rsatiladi".

### Testlar

- `offers.py`: 4 ta hisob (namunadagi raqamlar bilan), yaxlitlash, tenglik, faqat `FRESH`,
  yangi kurs yo'q → `None`;
- yo'nalish: `100 $` → avval sotish; `1 mln necha dollar` → avval olish; `1 mln` → faqat
  olish, 3 valyuta; valyutadan valyutaga → bank bloki yo'q;
- `+N` (3 ta teng bank); qator uzunligi ≤ 33 (fe'lli bank qatorlaridan tashqari, ular
  uchun alohida chegara); javob ≤ 16 qator;
- fe'lli matnlar 4 tilda: kim nima beradi/oladi (`100 $ sotsangiz, olasiz: ...`);
- yangi kurs yo'q → bitta ⚠️ qator va tugma; ma'lumot umuman yo'q → bugungi javob, tugmasiz;
- bank xizmati xato bersa → javob bank blokisiz, xato logda;
- [🏦 Barcha banklar] → **yangi** xabar (`answer`, `edit_text` emas), to'g'ri valyuta,
  `callback.answer()`; soxta ma'lumot → `old_button`;
- noaniq summa tugmasi → bank bloki bilan; namunalar 4 tilda (`test_translated_replies.py`);
- mavjud hisoblash testlari yangi tartibga moslanadi.

### Qismlar

Har qism oxirida: testlar o'tadi, `[x]`, commit, to'xtab "davom etamizmi?".

- [x] **12.1 Hisob:** `offers.py` va testlari. Commit: `Add best bank offer calculations`
  - `BankOffer(value, banks)`; `sell_currency`, `buy_currency_cost`, `buy_with_som`,
    `sell_for_som` — `BankBoard` dagi eng yaxshi narxdan (faqat `FRESH`); yangi kurs yo'q →
    `None`; yaxlitlash yo'q (ko'rsatishda);
  - `test_bank_offers.py`: 10 ta test (namuna raqamlari, tenglik, eskirgan kurs, `Decimal`
    aniqligi, yo'nalish almashmaganini tekshiruvchi "olish ≥ sotish"); **632 passed**
- [x] **12.2 Javob:** `render_conversion` yangi ko'rinishi, matnlar (4 tilda), handler'larga
      `bank_rates`; testlar. Commit: `Show best bank rates in conversions`
  - `converter.py`: `🏛` sarlavha; boshqa valyutalar bitta qiya qatorda; `_bank_block`
    (yo'nalish summaning valyutasidan; fe'lli qatorlar; `+N`, `MAX_BANK_NAMES = 2`;
    yangi kurs yo'q → bitta ⚠️ qator; valyutadan valyutaga va ma'lumot yo'q → blok yo'q);
    `load_boards` — bank xizmatidagi xato logga yoziladi, hisoblash blokisiz chiqadi;
    `convert_text` va `on_amount_choice` `bank_rates` oladi (`main.py` o'zgarmadi);
  - matnlar 4 tilda: `convert.cbu_header`, `banks_header`, `banks_buy_header`,
    `bank_sell_fx`, `bank_buy_fx`, `bank_buy_som`, `bank_sell_som`, `bank_buy_line`
    (rejada yo'q edi: "1 mln" qatori), `bank_names`, `more_banks`, `no_fresh_banks`;
    `convert.others` olib tashlandi. `convert.all_banks` 12.3 da qo'shiladi;
  - qator uzunligi testi: ≤ 33; istisnolar — fe'lli 💰/🛒 qatorlar (≤ 52) va 12-bosqichdan
    oldingi birinchi/oxirgi qator (ruscha "Курс Центрального банка, 13.12.2026" — 35);
  - haqiqiy bazadagi kurslar bilan ko'rinish tekshirildi: namunalar bilan bir xil;
  - mavjud hisoblash testlari yangi tartibga moslandi; `test_smart_conversion.py`: 42 ta
    test (namunalar harfma-harf, yo'nalish, 4 til, eski kurs, `+N`, 16 qator, xato
    holati, handler'lar); **674 passed**
  - [x] **Tuzatish:** fe'lli qatorlar telefonda bo'linmasin. Commit:
    `Move bank offer numbers under verb lines`
    - raqam va banklar fe'lning keyingi qatorida: `convert.bank_names` → `convert.bank_offer`
      (`     <b>{value}</b> — {banks}`), fe'lli matnlardan `{value}` olindi (4 tilda);
    - `converter.py`: `LINE_WIDTH = 33`, `INDENT`, `visible_length`, `wrap_line`
      (uzun fe'lli qator bo'sh joydan bo'linadi, raqam ichidan emas);
    - qator uzunligi testi: bank blokida istisno yo'q (≤ 33, chekinish sanalmaydi);
      `wrap_line` testlari, ruscha `Чтобы получить ..., продайте:` testi; **679 passed**
- [x] **12.3 Tugma:** [🏦 Barcha banklar] (yangi xabar), noaniq summa tugmasi; testlar.
      Commit: `Add all banks button to conversions`
  - `keyboards.py`: `OpenBanks` (`banks:USD`; 11.7 dagi `bank:USD` bilan adashmaydi),
    `all_banks_button(code, lang)`; matn `convert.all_banks` (4 tilda);
  - `converter.py`: `build_result` endi `(matn, tugma)` qaytaradi; `banks_currency` — juftlikdagi
    valyuta (`100 $` → USD, `1 mln necha evro` → EUR, `100 € necha dollar` → EUR, `1 mln` → USD);
    `banks_markup` — tugma bank ma'lumoti bo'lsa (eskirgan bo'lsa ham), valyutadan valyutaga ham;
    ma'lumot yo'q / bank xizmati xatosi / Markaziy bank kursi olinmadi → tugmasiz;
    noaniq summa tanlanganda tanlov tugmalari o'rniga [🏦 Barcha banklar] (yoki tugmasiz);
  - `banks.py`: `on_open_banks` — **yangi xabar** (`answer`): 11.7 ro'yxati va valyuta
    tugmalari; `callback.answer()`; soxta valyuta yoki xabarsiz tugma → `old_button`;
  - `test_all_banks_button.py`: 31 ta test (valyuta tanlovi, qachon chiqadi/chiqmaydi,
    4 til, yangi xabar, soxta ma'lumot, prefikslar, Dispatcher orqali to'liq oqim); **710 passed**
  - qoldi (12.4 ga): `help.text` ga "banklardagi eng yaxshi narx ham" qatori.
- [ ] **12.4 Yakun:** foydalanuvchi Telegram'da tekshiradi; README (3 tilda), badge;
      GitHub'ga yuklash (foydalanuvchi bilan). Commit: `Document smart conversion`

---

## Keyingi sessiya uchun (2026-12-13 holati)

**Tugadi:** v1.0 (1–7-bosqichlar), v1.1 (8-bosqich: 4 tilli bot), 10-bosqich (loglar),
**11-bosqich (bank kurslari)** — hammasi GitHub'da. Testlar: **622 passed**.
11-bosqich: 11.0 tadqiqot, 11.1 reja, 11.2 asos (`base.py`, `sources.py`), 11.3
`open_data.py`, 11.4 `bankuz.py`, 11.5 baza (2-migratsiya, `bot/db/banks.py`), 11.6 xizmat
va fon vazifasi (`service.py`, `scheduler.py`, `main.py`), 11.7 bot ko'rinishi ("🏦 Banklar"
tugmasi, `handlers/banks.py`), 11.8 README (3 tilda) va inglizcha qisqa oy nomi. Mantiqiy
tekshiruv yumshatilgan (2 baravar, ±35%). AllRatesToday'dan voz kechilgan, `.env` da uning
kaliti yo'q.

**Keyingi qadam: 12-bosqich — bitta "aqlli" hisoblash (bank kurslari bilan).** Batafsil
reja yozildi va tasdiqlandi: yuqoridagi "12-bosqich" bo'limi (qarorlar, fe'lli matnlar,
qismlar 12.1–12.4). Pastdagi dastlabki g'oya tarix uchun qoldirildi.

- Foydalanuvchi summa yozganda (`100 $`, `1 mln necha dollar`) javobda Markaziy bank kursi
  bo'yicha natija bilan **birga eng yaxshi bank kurslari** chiqadi:
  - valyuta **olish** kerak bo'lsa (so'm → valyuta): eng arzon olish mumkin bo'lgan bank(lar)
    va shu kursda qancha valyuta olinishi;
  - valyutani **sotish** kerak bo'lsa (valyuta → so'm): eng qimmat sotish mumkin bo'lgan
    bank(lar) va qancha so'm olinishi;
  - **teskari hisoblash** ham: "100 $ olish uchun qancha so'm kerak" va "1 mln so'mga
    qancha dollar".
- Natija ostida **[🏦 Barcha banklar]** tugmasi: shu valyuta bo'yicha 11.7 dagi banklar
  ro'yxatini ochadi.
- Mavjud qismlardan foydalaniladi: `customer_prices` (olish/sotish bitta joyda),
  `BankRatesService.get` (faqat 24 soatdan yosh kurslardan eng yaxshisi), `converter.py`
  va `parser.py` (summani o'qish).
- **Qarorlar (foydalanuvchi):**
  - bank logotiplari qo'yilmaydi;
  - alohida bank ichidagi hisoblash (masalan, "NBU da 100 $ qancha") qilinmaydi:
    foydalanuvchi uchun oddiyroq bo'lsin — faqat eng yaxshi kurslar va "Barcha banklar".
- Rejada hal qilinadigan savollar: yangi kurs (24 soatdan yosh) bo'lmasa nima chiqadi
  (faqat Markaziy bank natijasi?); valyutadan valyutaga (`100 $ necha yevro`) hisoblashda
  bank kurslari ko'rsatiladimi; javob uzunligi telefon ekraniga sig'ishi. → Tavsiyalar bilan
  "12-bosqich" bo'limida, "Ochiq savollar".
- Kurs ogohlantirishlari (`alerts`, 3-migratsiya, `run_periodically` dan foydalanadi)
  12-bosqichdan keyinga qoldi; raqami keyin belgilanadi.

**Tekshirilgan masala:** `uz_cyrl.toml` tuzatishlari bajarilgan va tasdiqlangan:
- `[format] months` = `январь февраль ... декабрь` (`ь` bilan) — 101-qator;
- `convert.examples` da `1000 рубль` — 58-qator;
- parser: `1000 рубль` va `1000 рубл` → RUB; `100 рубль неча сўм` → RUB→UZS;
  `50 минг неча рубль` → 50 000 so'm → RUB; `test_parser.py` da ikkala test bor (o'tadi).

**Ochiq masalalar:**
- `1.500 mln` qoida bo'yicha 1,5 milliard deb o'qiladi (nuqta + 3 raqam = ming ajratgich).
  Foydalanuvchiga aytilgan, javob yo'q — hozircha shunday qoldirilgan.
