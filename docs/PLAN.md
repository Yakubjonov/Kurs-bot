# Kurs-bot: ish rejasi

O'zbekistondagi valyuta kurslarini ko'rsatuvchi Telegram bot (Python, aiogram 3).
Kurslar Markaziy bank API'sidan olinadi: `https://cbu.uz/uz/arkhiv-kursov-valyut/json/`

> **Holat belgilari:** `[ ]` bajarilmagan · `[x]` bajarilgan
> **Hozirgi bosqich:** 11-bosqich (bank kurslari): 11.0 manbalarni o'rganish tugadi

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

**Foydalanuvchi hal qiladi (11.1 dan oldin):**
1. Qaysi manbalardan boshlaymiz: faqat A, A+B yoki bank.uz ham?
2. Qaysi kanal ko'rsatiladi: faqat kassa (`BANK`) yoki ilova (`APP`) kursi ham?
3. Qaysi valyutalar: USD, EUR, RUB (va GBP, KZT)?
4. Qanchalik tez-tez yangilanadi: masalan, har 30 daqiqada (kesh), so'ng `bank_rates` ga yoziladi?

Manbalar: [bank.uz/currency](https://bank.uz/currency), [bank.uz/terms](https://bank.uz/terms/),
[Poytaxt open data](https://poytaxtbank.uz/en/services/open_data/138503/),
[ish-vaqti-currency-rates (14 bank manzillari)](https://github.com/royaltaxi963-gif/ish-vaqti-currency-rates)

---

## Keyingi sessiya uchun (2026-12-13 holati)

**Tugadi:** v1.0 (1–7-bosqichlar), v1.1 (8-bosqich: 4 tilli bot),
10-bosqich (loglar) — hammasi GitHub'da. Testlar: **420 passed**.
11-bosqich (bank kurslari): 11.0 manbalarni o'rganish tugadi (kod yozilmagan).

**Keyingi qadam:** foydalanuvchi 11.0 oxiridagi 4 ta savolga javob beradi, so'ng
11.1 rejasi tuziladi. Bazada joy tayyor: `banks`, `bank_rates` keyingi
migratsiya bo'ladi (`database.py` izohida ular 3-raqamda, `alerts` hali yo'q, shuning
uchun raqam 11.1 da aniqlanadi).

**Tekshirilgan masala:** `uz_cyrl.toml` tuzatishlari bajarilgan va tasdiqlangan:
- `[format] months` = `январь февраль ... декабрь` (`ь` bilan) — 101-qator;
- `convert.examples` da `1000 рубль` — 58-qator;
- parser: `1000 рубль` va `1000 рубл` → RUB; `100 рубль неча сўм` → RUB→UZS;
  `50 минг неча рубль` → 50 000 so'm → RUB; `test_parser.py` da ikkala test bor (o'tadi).

**Ochiq masalalar:**
- `1.500 mln` qoida bo'yicha 1,5 milliard deb o'qiladi (nuqta + 3 raqam = ming ajratgich).
  Foydalanuvchiga aytilgan, javob yo'q — hozircha shunday qoldirilgan.
