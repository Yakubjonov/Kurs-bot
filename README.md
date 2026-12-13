<p align="center">
  <img src="docs/avatar.png" alt="Kurs-bot logotipi" width="120">
</p>

<h1 align="center">💱 Kurs-bot</h1>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14"></a>
  <a href="https://docs.aiogram.dev/"><img src="https://img.shields.io/badge/aiogram-3.34-2CA5E0?logo=telegram&logoColor=white" alt="aiogram 3.34"></a>
  <img src="https://img.shields.io/badge/tests-713%20passed-brightgreen?logo=pytest&logoColor=white" alt="713 ta test">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-yellow" alt="MIT litsenziyasi"></a>
</p>

<p align="center">
  <b>O'zbekcha</b> · <a href="README.ru.md">Русский</a> · <a href="README.en.md">English</a>
</p>

O'zbekiston Markaziy banki (cbu.uz) kurslarini ko'rsatuvchi, banklar kurslarini solishtiruvchi
va summalarni hisoblovchi Telegram bot. Bot **4 tilda** ishlaydi: o'zbekcha (lotin va kirill), ruscha va inglizcha.

<table>
  <tr>
    <td align="center" valign="top" width="33%">
      <img src="docs/language.jpg" alt="Til tanlash" width="250"><br>
      <sub><b>Til tanlash</b>: birinchi <code>/start</code> da 4 tilda so'raladi</sub>
    </td>
    <td align="center" valign="top" width="33%">
      <img src="docs/rates.jpg" alt="Kurslar" width="250"><br>
      <sub><b>Kurslar</b>: Markaziy bankning bugungi kursi (English)</sub>
    </td>
    <td align="center" valign="top" width="33%">
      <img src="docs/convert.jpg" alt="Hisoblash" width="250"><br>
      <sub><b>Hisoblash</b>: <code>100k</code> → dollar, yevro, rubl</sub>
    </td>
  </tr>
</table>

Bot odam yozganidek yozilgan summani tushunadi: `100 ming necha dollar`, `100 минг неча доллар`,
`1,5 млн сколько евро`, `100 thousand in dollars`. Imlo xatolari ham tushuniladi.

## Imkoniyatlar

- **💵 Kurslar**: USD, EUR va RUB ning bugungi rasmiy kursi va kechagiga nisbatan o'zgarishi
- **🏦 Banklar**: banklarning kassadagi dollar, yevro va rubl kurslari: qayerda arzon olish va
  qimmat sotish mumkin ([pastga qarang](#-banklar))
- **🔄 Hisoblash**: so'm ↔ dollar, yevro, rubl, shuningdek valyutadan valyutaga; javobda
  banklardagi eng yaxshi narx va [🏦 Barcha banklar] tugmasi ([pastga qarang](#-hisoblash))
- **4 til**: birinchi `/start` da til so'raladi, keyin `/til`, `/language` yoki
  "🌐 Til" tugmasi bilan o'zgartiriladi. Tanlov bazada saqlanadi
- **Turli yozuvlarni tushunadi**: `100000`, `100 000`, `100.000`, `100,000`, `100 ming`,
  `100 минг`, `100 тыс`, `100k`, `100 thousand`, `1.5 mln`, `1,5 млн`, `2 billion`
- **Valyuta so'zlari va belgilar**: `$`, `dollar`, `доллар`, `долл`, `dollars`, `€`, `yevro`,
  `евро`, `euros`, `₽`, `rubl`, `рубль`, `руб`, `roubles`, `so'm`, `сўм`, `сум`, `soum`, `UZS`
- **So'ralgan valyuta**: `100 ming necha dollar`, `100 тыс сколько долларов`,
  `100 thousand in dollars` yozilsa, asosiy javob dollarda bo'ladi
- **Imlo xatolari**: `dolar`, `dollr`, `evro`, `mng`, `mlн`, `milion`, `thousnd`
- **Noaniq summa**: `100` yozilsa, bot so'raydi: "100 000 so'm", "100 $", "100 €" yoki "100 so'm"?
- **Shaffoflik**: har bir javob `📥 Siz kiritdingiz: ...` qatori bilan boshlanadi, ya'ni
  foydalanuvchi bot summani qanday tushunganini ko'radi
- **Tushunilmagan xabarlar** til bilan birga `logs/unrecognized.log` fayliga yoziladi.
  Shu fayldan lug'atga qaysi so'zlarni qo'shish kerakligini bilib olish mumkin

## Tillar

| Til | Menyu | So'm | Son | Sana |
|---|---|---|---|---|
| O'zbekcha (lotin) | 💵 Kurslar | so'm | 12 147,71 | 11.12.2026 |
| Ўзбекча (кирилл) | 💵 Курслар | сўм | 12 147,71 | 11.12.2026 |
| Русский | 💵 Курсы | сум | 12 147,71 | 11.12.2026 |
| English | 💵 Rates | UZS | 12,147.71 | Dec 11, 2026 |

Foydalanuvchi tilni o'zgartirgandan keyin eski menyudagi tugmani bossa ham, bot uni taniydi
va yangi tilda javob beradi. Til hali tanlanmagan bo'lsa, Telegram ilovasi tili olinadi.

## 🔄 Hisoblash

```
👤 100 $

🤖 📥 Siz kiritdingiz: 100 $ → so'm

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

- **🏛 Markaziy bank kursi bo'yicha**: asosiy natija qalin, qolgan valyutalar bitta qatorda.
- **🏦 Banklarda**: banklardagi eng yaxshi narx (faqat so'nggi 24 soatda yangilangan
  kurslardan). Fe'l aniq yoziladi: kim nima beradi va nima oladi.
  - summa valyutada (`100 $`): avval sotsangiz qancha so'm olasiz (eng qimmat sotib oluvchi
    bank), keyin shuncha valyuta olish uchun qancha to'laysiz (eng arzon sotuvchi bank);
  - summa so'mda va valyuta so'ralgan (`1 mln necha dollar`): avval shu so'mga qancha valyuta
    olasiz, keyin teskarisi;
  - faqat so'm (`1 mln`): uchala valyuta uchun olish narxi, bittadan qator;
  - valyutadan valyutaga (`100 dollar necha evro`): bank bloki yo'q (kassada bu ikki amal).

  Narx bir xil bo'lsa, banklar vergul bilan yoziladi, 2 tadan ko'p bo'lsa `+N`. Yangi kurs
  bo'lmasa — bitta ⚠️ qator (eski kurs bilan hisoblanmaydi); bank ma'lumoti umuman bo'lmasa,
  javob faqat Markaziy bank kursi bo'yicha. Qatorlar telefon ekraniga sig'adi (≤ 33 belgi,
  test bilan): raqam fe'lning keyingi qatorida, uzun qator so'zlar orasidan bo'linadi.
- **[🏦 Barcha banklar]**: shu valyuta bo'yicha [banklar ro'yxatini](#-banklar) **yangi
  xabarda** ochadi. Hisoblash natijasi joyida qoladi, tugmaning o'zi olib tashlanadi (ikki
  marta bosilsa ikkinchi ro'yxat kelmaydi).

```
👤 100 минг неча доллар

🤖 📥 Сиз киритдингиз: 100 000 сўм → $

   🏛 Марказий банк курси бўйича:
   🇺🇸 8,21 $
   ...
```

```
👤 100 olma

🤖 📥 Siz kiritdingiz: 100 olma

   ❌ «olma» so'zini tushunmadim.

   ✍️ Masalan:
   • 100 000, 250 ming, 1,5 mln — so'mni valyutaga
   • 100 $, 50 евро, 1000 руб — valyutani so'mga
   • 100 ming necha dollar, 100 dollar necha evro
```

## 🏦 Banklar

"🏦 Banklar" tugmasi bosilganda darhol dollar kursi chiqadi. Valyuta xabar ostidagi tugmalar
bilan almashtiriladi: yangi xabar kelmaydi, shu xabar yangilanadi.

```
👤 🏦 Banklar

🤖 🏦 Banklarda dollar kursi

   🛒 Dollar olish uchun eng arzon:
        NBU, Hamkorbank — 12 240 so'm
   💰 Dollar sotish uchun eng qimmat:
        NBU — 12 150 so'm

   NBU · 🕒 15:01
      Olish 12 240 · Sotish 12 150
   Hamkorbank · 🕒 15:16
      Olish 12 240 · Sotish 12 130
   Poytaxt bank · ⚠️ 12.12 09:00
      Olish 12 230 · Sotish 12 120

   ⚠️ — 24 soatdan oldin yangilangan
   🏛 Markaziy bank: 12 185,77 so'm
   Kassadagi naqd pul kurslari.
   Manba: bank.uz, banklar saytlari

   [ 🇺🇸 USD ✓ ] [ 🇪🇺 EUR ] [ 🇷🇺 RUB ]
```

- **Olish / Sotish** foydalanuvchi nuqtai nazaridan: "Olish" — siz valyuta sotib olasiz
  (bankning sotish kursi), "Sotish" — siz valyutani sotasiz (bankning sotib olish kursi).
- **Banklar va manbalar:**
  - NBU va Hamkorbank — [bank.uz](https://bank.uz/currency) (banklar o'zi e'lon qilgan kurs);
  - Poytaxt bank — bankning ochiq ma'lumotlari (saytidagi JSON).

  Yangi bank qo'shish uchun `bot/services/banks/sources.py` ga bitta qator yoziladi.
- **Yangilanish:** fon vazifasi kurslarni har 30 daqiqada bazaga yozadi, bot esa bazadan
  darhol javob beradi. Har bir kurs yonida bankning o'zi yangilagan vaqt turadi: 24 soatdan
  eskisi ⚠️ bilan chiqadi, 3 kundan eskisi ko'rsatilmaydi. Eng yaxshi kurslar faqat 24 soatdan
  yangi kurslar orasidan tanlanadi.
- **Tekshiruv:** aniq xato kurslar (yo'qolgan nol, almashgan ustunlar, Markaziy bank kursidan
  ±35% dan ko'p farq) saqlanmaydi.

> **Eslatma:** kurslar ma'lumot uchun berilgan. Bank kassasidagi haqiqiy kurs farq qilishi
> mumkin: valyuta almashtirishdan oldin bankning o'zidan aniqlang.

## Texnologiyalar

- **Python 3.14**
- **[aiogram 3](https://docs.aiogram.dev/)**: Telegram Bot API uchun asinxron kutubxona
- **aiohttp**: cbu.uz API'si, bank.uz va banklar saytlariga so'rovlar
- **[aiosqlite](https://github.com/omnilib/aiosqlite)**: SQLite bazasi (foydalanuvchi tili, bank kurslari)
- **[rapidfuzz](https://github.com/rapidfuzz/RapidFuzz)**: imlo xatolariga chidamli so'z qidirish
- **TOML** (`tomllib`): tarjima fayllari
- **pytest**: 713 ta test
- **python-dotenv**: tokenni `.env` faylidan o'qish

## Loyiha tuzilmasi

```
Kurs-bot/
├── main.py                  # ishga tushirish nuqtasi
├── locales/                 # 4 tildagi barcha matnlar
│   ├── uz_latn.toml         #   asosiy fayl: boshqalarida ham aynan shu kalitlar
│   ├── uz_cyrl.toml
│   ├── ru.toml
│   └── en.toml
├── bot/
│   ├── config.py            # .env dan sozlamalar
│   ├── i18n.py              # tarjima fayllarini yuklash va tekshirish, t(til, kalit)
│   ├── filters.py           # MenuButton: menyu tugmasini 4 tilda tanish
│   ├── keyboards.py         # menyu va inline tugmalar
│   ├── middlewares/
│   │   └── language.py      # har bir xabarda foydalanuvchi tilini aniqlash
│   ├── db/
│   │   ├── database.py      # SQLite ulanishi va migratsiyalar
│   │   ├── users.py         # foydalanuvchi tili
│   │   └── banks.py         # banklar va ularning oxirgi kurslari
│   ├── handlers/            # Telegram xabarlariga javoblar
│   │   ├── start.py         #   /start
│   │   ├── language.py      #   /til, /language, til tugmalari
│   │   ├── help.py          #   /help va "Yordam"
│   │   ├── rates.py         #   "Kurslar"
│   │   ├── banks.py         #   "Banklar" va valyuta tugmalari
│   │   ├── converter.py     #   hisoblash
│   │   ├── fallback.py      #   noma'lum buyruq, stiker, eski tugma
│   │   └── errors.py        #   kutilmagan xatolar
│   ├── services/
│   │   ├── cbu_api.py       # Markaziy bank API: kesh, qayta urinish
│   │   ├── scheduler.py     # fon vazifasi: ishni har N soniyada bajarish
│   │   └── banks/           # bank kurslari
│   │       ├── base.py      #   umumiy turlar, provayder interfeysi, tekshiruvlar
│   │       ├── sources.py   #   banklar ro'yxati (qaysi bank, qayerdan)
│   │       ├── bankuz.py    #   bank.uz sahifalari (Crawl-delay bilan)
│   │       ├── open_data.py #   banklarning ochiq ma'lumotlari (JSON)
│   │       ├── offers.py    #   eng yaxshi bank narxi bilan hisoblash
│   │       └── service.py   #   yangilash (fon vazifasi) va o'qish (bot)
│   └── utils/
│       ├── parser.py        # summani "o'qish" (asosiy mantiq)
│       ├── formatting.py    # son, sana va so'm belgisi tilga mos
│       └── unrecognized.py  # tushunilmagan xabarlar logi
├── data/                    # kursbot.db (avtomatik yaratiladi, Git'ga yuklanmaydi)
├── docs/                    # ish rejasi (PLAN.md), logotip va skrinshotlar
├── tests/                   # pytest testlari
│   └── fixtures/banks/      #   saytlar javoblarining saqlangan nusxalari
└── LICENSE                  # MIT
```

`handlers/` faqat Telegram bilan ishlaydi. Asosiy mantiq (`parser.py`, `cbu_api.py`,
`formatting.py`, `services/banks/`) Telegram'ga bog'liq emas, shuning uchun alohida test qilinadi.

## Ishga tushirish

1. Loyihani yuklab oling:
   ```bash
   git clone https://github.com/Yakubjonov/Kurs-bot.git
   cd Kurs-bot
   ```

2. Virtual muhit yarating va faollashtiring:
   ```bash
   python -m venv venv
   # Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # Linux / macOS:
   source venv/bin/activate
   ```

3. Kutubxonalarni o'rnating:
   ```bash
   pip install -r requirements.txt
   ```

4. [@BotFather](https://t.me/BotFather) dan bot tokenini oling. `.env.example` faylini
   `.env` nomi bilan nusxalang va tokenni yozing:
   ```
   BOT_TOKEN=123456789:AAH...
   ```
   Ixtiyoriy: `DB_PATH=` bilan baza fayli joyini o'zgartirish mumkin (odatda `data/kursbot.db`).
   `LOG_LEVEL=` terminaldagi log darajasi: `DEBUG`, `INFO` (odatda), `WARNING`, `ERROR`.
   Har bir Telegram update qatori faqat `DEBUG` da ko'rinadi.

5. Botni ishga tushiring:
   ```bash
   python main.py
   ```
   Baza birinchi ishga tushishda o'zi yaratiladi. To'xtatish: `Ctrl+C`.

**Buyruqlar:** `/start`, `/help`, `/til` (yoki `/language`).

## Testlar

```bash
pytest
```

Testlar internetga ham, Telegram'ga ham murojaat qilmaydi: kurslar va Telegram metodlari
soxta (mock) qiymatlar bilan almashtiriladi. Baza testlari vaqtinchalik papkada ishlaydi.

## Ko'p tillilik qanday ishlaydi

**Matnlar kodda emas.** Bot yuboradigan har bir matn `locales/*.toml` faylida turadi. Kodda
esa faqat kalit yoziladi: `t(lang, "menu.rates")`. Yangi til qo'shish uchun kodga tegish
shart emas, yangi fayl yozish kifoya.

**Ishga tushishda tekshiruv.** Biror tilda kalit yetishmasa, ortiqcha bo'lsa, `{name}`
kabi o'zgaruvchi boshqacha yozilgan bo'lsa yoki matn bo'sh bo'lsa, bot **ishga tushmaydi**
va qaysi faylning qaysi qatorida xato borligini aytadi. Xato foydalanuvchiga yetib bormaydi.
Testlar esa matnlardagi har bir `<code>` namunani parser tushunishini ham tekshiradi.

**Til qayerdan olinadi.** Middleware har bir xabar handler'ga yetishidan oldin
foydalanuvchi tilini bazadan oladi (xotirada keshlanadi) va handler'ga `lang` qilib beradi.

**Tugmalar.** `MenuButton("rates")` filtri tugmani matni bo'yicha emas, kaliti bo'yicha
taniydi, shuning uchun "💵 Kurslar", "💵 Курсы" va "💵 Rates" bir xil ishlaydi.

**Baza.** SQLite, migratsiyalar `PRAGMA user_version` bo'yicha. Har bir migratsiya bitta
tranzaksiyada bajariladi: yarim bajarilib qolmaydi. 1-migratsiya — foydalanuvchilar,
2-migratsiya — banklar va bank kurslari. Kelajakdagi jadvallar (kurs ogohlantirishlari) ham
yangi migratsiya sifatida qo'shiladi.

## Summa qanday o'qiladi

`bot/utils/parser.py` matnni son, so'z va belgi (`$ € ₽`) bo'laklariga ajratadi.

**Ajratgich qoidasi.** Nuqta yoki verguldan keyin roppa-rosa 3 ta raqam kelsa, bu ming ajratgich
(`100.000` = 100 000), aks holda kasr (`1.5` = 1,5).

**So'zlarni tanish.** Har bir so'z avval lotin yozuviga o'giriladi (`қанча` → `qancha`,
`млн` → `mln`, `mlн` → `mln`). Shuning uchun kirillcha o'zbek va ruscha so'zlar uchun alohida
lug'at kerak emas. Keyin so'z uch bosqichda qidiriladi:
1. aniq moslik: `mln`, `necha`, `thousand`;
2. boshlanishi bo'yicha: `dollarga`, `долларов`, `euros`;
3. imlo xatosi: `rapidfuzz` (`fuzz.ratio`), chegara **80**, faqat birinchi harfi bir xil
   so'zlar orasida.

**Nima uchun aynan 80.** Chegara haqiqiy so'zlardagi o'lchovlar asosida tanlangan:
- tanilishi kerak bo'lgan so'zlarning eng past bali: `dolr` → dollar **80**, `buladi` → bo'ladi 83;
- tanilmasligi kerak bo'lganlarning eng yuqori bali: `milliy` → million **76,9**,
  `bolalar` → dollar 76,9.

Chegara 75 bo'lsa, `100 milliy` "100 million" bo'lib qolardi. Noto'g'ri tanish tanimay
qolishdan xavfliroq: tanilmagan so'z logga tushadi va keyin lug'atga qo'shiladi.

**Nima uchun birinchi harf.** `trillion` → `million` 80 ball, `zillion` → `million` 85,7 ball
oladi: birinchi harf qoidasi bo'lmasa, `1 trillion` "1 million" bo'lib qolardi. Odamlar odatda so'z o'rtasida xato qiladi
(`dolar`, `thousnd`), boshida emas.

**So'ralgan valyuta.** Savol so'zidan (`necha`, `qancha`, `сколько`, `в`, `in`, `to`) keyingi
valyuta so'ralgan valyuta hisoblanadi: `100 dollar necha so'm` → dollardan so'mga.
`how many dollars is 100 thousand` da esa valyuta sondan oldin keladi: bu ham so'ralgan.

## Xatolarga chidamlilik

- cbu.uz javob bermasa, 1 marta qayta urinadi. Sayt ishlamay qolsa, oxirgi ma'lum kurslar
  (24 soatgacha) ishlatiladi. Kurs sanasi javobda ko'rinadi
- Kurslar 10 daqiqa xotirada saqlanadi: har bir xabar uchun saytga murojaat qilinmaydi
- Kutilmagan xato bo'lsa, bot to'xtamaydi: xato logga yoziladi, foydalanuvchi o'z tilida
  xabar oladi
- Inline tugma ma'lumoti (summa, valyuta, til) ishlatishdan oldin tekshiriladi
- Pul hisob-kitobi `float` emas, `Decimal` bilan qilinadi (`0.1 + 0.2` xatosi bo'lmaydi)
- Bitta bank sayti ishlamasa, qolgan banklar ko'rinaveradi; o'sha bankning oxirgi saqlangan
  kursi vaqti bilan birga ko'rsatiladi, sayt 5 daqiqadan keyin qayta so'raladi
- Bot to'xtaganda fon vazifasi baza yopilishidan oldin tartib bilan to'xtaydi

## Ma'lumot manbai

- Markaziy bank kurslari: [O'zbekiston Respublikasi Markaziy banki](https://cbu.uz/uz/arkhiv-kursov-valyut/),
  ochiq JSON API.
- Banklar kurslari: [bank.uz](https://bank.uz/currency) (NBU, Hamkorbank) va banklarning ochiq
  ma'lumotlari (Poytaxt bank). Faqat kassadagi naqd pul kurslari.

## Litsenziya

[MIT](LICENSE) © 2026 Yakubjonov. Kodni erkin ishlatish, o'zgartirish va tarqatish mumkin,
faqat litsenziya matni saqlanib qolishi kerak.
