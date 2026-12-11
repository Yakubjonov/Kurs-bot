# 💱 Kurs-bot

**O'zbekcha** · [Русский](README.ru.md) · [English](README.en.md)

O'zbekiston Markaziy banki (cbu.uz) kurslarini ko'rsatuvchi va summalarni hisoblovchi Telegram bot.

Bot odam yozganidek yozilgan summani tushunadi: `100 ming necha dollar`, `1,5 млн qancha evro`,
`100 dolar necha som`. Imlo xatolari va ruscha so'zlar ham tushuniladi.

## Imkoniyatlar

- **💵 Kurslar**: USD, EUR va RUB ning bugungi rasmiy kursi va kechagiga nisbatan o'zgarishi
- **🔄 Hisoblash**: so'm ↔ dollar, yevro, rubl, shuningdek valyutadan valyutaga
- **Turli yozuvlarni tushunadi**: `100000`, `100 000`, `100.000`, `100,000`, `100 ming`,
  `100 тыс`, `100k`, `1.5 mln`, `1,5 млн`
- **Valyuta so'zlari va belgilar**: `$`, `dollar`, `долл`, `€`, `yevro`, `евро`, `₽`, `rubl`,
  `руб`, `so'm`, `сум`
- **So'ralgan valyuta**: `100 ming necha dollar` yozilsa, asosiy javob dollarda bo'ladi
- **Imlo xatolari**: `dolar`, `dollr`, `evro`, `mng`, `mlн`, `milion`
- **Noaniq summa**: `100` yozilsa, bot so'raydi: "100 000 so'm", "100 $", "100 €" yoki "100 so'm"?
- **Shaffoflik**: har bir javob `📥 Siz kiritdingiz: ...` qatori bilan boshlanadi, ya'ni
  foydalanuvchi bot summani qanday tushunganini ko'radi
- **Tushunilmagan xabarlar** `logs/unrecognized.log` fayliga yoziladi. Shu fayldan
  lug'atga qaysi so'zlarni qo'shish kerakligini bilib olish mumkin

## Namuna

```
👤 100 ming necha dollar

🤖 📥 Siz kiritdingiz: 100 000 so'm → $

   🇺🇸 8,23 $

   Boshqa valyutalarda:
   🇪🇺 7,58 €
   🇷🇺 678,10 ₽

   1 USD = 12 147,71 so'm
   Markaziy bank kursi, 11.12.2026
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

## Texnologiyalar

- **Python 3.14**
- **[aiogram 3](https://docs.aiogram.dev/)**: Telegram Bot API uchun asinxron kutubxona
- **aiohttp**: cbu.uz API'siga so'rovlar
- **[rapidfuzz](https://github.com/rapidfuzz/RapidFuzz)**: imlo xatolariga chidamli so'z qidirish
- **pytest**: 190 ta test
- **python-dotenv**: tokenni `.env` faylidan o'qish

## Loyiha tuzilmasi

```
Kurs-bot/
├── main.py                  # ishga tushirish nuqtasi
├── bot/
│   ├── config.py            # .env dan sozlamalar
│   ├── keyboards.py         # menyu va inline tugmalar
│   ├── handlers/            # Telegram xabarlariga javoblar
│   │   ├── start.py         #   /start
│   │   ├── help.py          #   /help va "Yordam"
│   │   ├── rates.py         #   "Kurslar"
│   │   ├── converter.py     #   hisoblash
│   │   ├── fallback.py      #   noma'lum buyruq, stiker, eski tugma
│   │   └── errors.py        #   kutilmagan xatolar
│   ├── services/
│   │   └── cbu_api.py       # Markaziy bank API: kesh, qayta urinish
│   └── utils/
│       ├── parser.py        # summani "o'qish" (asosiy mantiq)
│       ├── formatting.py    # 12 147,71 ko'rinishi
│       └── unrecognized.py  # tushunilmagan xabarlar logi
└── tests/                   # pytest testlari
```

`handlers/` faqat Telegram bilan ishlaydi. Asosiy mantiq (`parser.py`, `cbu_api.py`,
`formatting.py`) Telegram'ga bog'liq emas, shuning uchun alohida test qilinadi.

## Ishga tushirish

1. Loyihani yuklab oling:
   ```bash
   git clone <repo-manzili>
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

5. Botni ishga tushiring:
   ```bash
   python main.py
   ```
   To'xtatish: `Ctrl+C`.

## Testlar

```bash
pytest
```

Testlar internetga ham, Telegram'ga ham murojaat qilmaydi: kurslar va Telegram metodlari
soxta (mock) qiymatlar bilan almashtiriladi.

## Summa qanday o'qiladi

`bot/utils/parser.py` matnni son, so'z va belgi (`$ € ₽`) bo'laklariga ajratadi.

**Ajratgich qoidasi.** Nuqta yoki verguldan keyin roppa-rosa 3 ta raqam kelsa, bu ming ajratgich
(`100.000` = 100 000), aks holda kasr (`1.5` = 1,5).

**So'zlarni tanish.** Har bir so'z avval lotin yozuviga o'giriladi (`млн` → `mln`,
`mlн` → `mln`), keyin uch bosqichda qidiriladi:
1. aniq moslik: `mln`, `necha`;
2. boshlanishi bo'yicha: `dollarga`, `долларов`;
3. imlo xatosi: `rapidfuzz` (`fuzz.ratio`), chegara **80**.

**Nima uchun aynan 80.** Chegara haqiqiy so'zlardagi o'lchovlar asosida tanlangan:
- tanilishi kerak bo'lgan so'zlarning eng past bali: `dolr` → dollar **80**, `buladi` → bo'ladi 83;
- tanilmasligi kerak bo'lganlarning eng yuqori bali: `milliy` → million **76,9**,
  `bolalar` → dollar 76,9.

Chegara 75 bo'lsa, `100 milliy` "100 million" bo'lib qolardi. Noto'g'ri tanish tanimay
qolishdan xavfliroq: tanilmagan so'z logga tushadi va keyin lug'atga qo'shiladi.

**So'ralgan valyuta.** Savol so'zidan (`necha`, `qancha`, `сколько`, `в`) keyingi valyuta
so'ralgan valyuta hisoblanadi: `100 dollar necha so'm` → dollardan so'mga.

## Xatolarga chidamlilik

- cbu.uz javob bermasa, 1 marta qayta urinadi. Sayt ishlamay qolsa, oxirgi ma'lum kurslar
  (24 soatgacha) ishlatiladi. Kurs sanasi javobda ko'rinadi
- Kurslar 10 daqiqa xotirada saqlanadi: har bir xabar uchun saytga murojaat qilinmaydi
- Kutilmagan xato bo'lsa, bot to'xtamaydi: xato logga yoziladi, foydalanuvchi xabar oladi
- Inline tugma ma'lumoti ishlatishdan oldin tekshiriladi
- Pul hisob-kitobi `float` emas, `Decimal` bilan qilinadi (`0.1 + 0.2` xatosi bo'lmaydi)

## Ma'lumot manbai

Kurslar: [O'zbekiston Respublikasi Markaziy banki](https://cbu.uz/uz/arkhiv-kursov-valyut/),
ochiq JSON API.
