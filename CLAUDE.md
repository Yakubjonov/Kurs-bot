# CLAUDE.md

Bu fayl Claude Code uchun: har sessiya boshida o'qiladi. Batafsil reja va holat: [`docs/PLAN.md`](docs/PLAN.md).

## Ish qoidalari

1. **Til:** har doim o'zbek tilida (lotin) javob ber.
2. **Foydalanuvchi o'rganuvchi:** oddiy tilda, yangi boshlovchiga tushuntirgandek yoz.
   Yangi tushunchalarni (masalan, middleware, migratsiya, tranzaksiya) qisqa va
   misol bilan tushuntir.
3. **Oldin tushuntir, keyin qil:** har bir buyruqni ishga tushirishdan va har bir faylni
   yaratish/o'zgartirishdan oldin u nima qilishini oddiy tilda ayt.
4. **Bosqichma-bosqich:** har bir bosqich (8-bosqichda har bir 8.x qism) oxirida:
   - `docs/PLAN.md` da bajarilganini `[x]` bilan belgila;
   - git commit qil;
   - nima qilinganini va qaysi yangi tushunchalar ishlatilganini qisqa tushuntir;
   - **to'xta** va "davom etamizmi?" deb so'ra. Ruxsatsiz keyingi bosqichga o'tma.
5. **Commit xabarlari inglizcha** (masalan, `Add language selection`), oxirida
   `Co-Authored-By` qatori. PowerShell 5.1 qo'shtirnoqlarni buzadi, shuning uchun
   xabarni vaqtinchalik faylga yozib `git commit -F <fayl>` ishlat.
6. **Maxfiylik:**
   - tokenni **hech qachon so'rama**: foydalanuvchi uni `.env` ga o'zi yozadi;
   - `.env` faylini **o'qima** va uning mazmunini chiqarma;
   - `.env`, `venv/`, `logs/`, `data/` Git'ga tushmasligi kerak.
7. **Matnlar:** bot matnlari faqat `locales/*.toml` da. O'zbek kirill matnlari qo'lda,
   to'g'ri imlo bilan (ў, қ, ғ, ҳ; ruscha o'zlashmalar `ь` bilan: январь, рубль),
   avtomatik transliteratsiya qilinmaydi. Ingliz tilida so'm = `UZS`.

## Loyiha haqida

O'zbekiston Markaziy banki (cbu.uz) kurslarini ko'rsatuvchi va summani
hisoblovchi Telegram bot (portfolio loyiha). GitHub: https://github.com/Yakubjonov/Kurs-bot

**Texnologiyalar:** Python 3.14, aiogram 3.34, aiohttp (cbu.uz API, `User-Agent` shart),
aiosqlite (SQLite), rapidfuzz (xato yozilgan so'zlar), python-dotenv, pytest, TOML (`tomllib`).
Pul hisoblari `Decimal` bilan. Tillar: `uz_latn`, `uz_cyrl`, `ru`, `en`.

### Papka tuzilmasi

```
main.py                 botni ishga tushiradi
bot/config.py           .env dan sozlamalar (BOT_TOKEN, DB_PATH, LOG_LEVEL)
bot/i18n.py             til fayllarini yuklash/tekshirish, t(lang, key)
bot/filters.py          MenuButton: menyu tugmasini 4 tilda tanish
bot/keyboards.py        menyu va inline tugmalar
bot/middlewares/        language.py: har xabarda foydalanuvchi tili
bot/handlers/           start, language, help, rates, converter, fallback, errors
bot/services/cbu_api.py kurslarni olish (kesh, qayta urinish)
bot/db/                 SQLite: database.py (migratsiyalar), users.py (til)
bot/utils/              parser.py (summani o'qish), formatting.py, unrecognized.py
locales/                4 tildagi matnlar (.toml)
tests/                  pytest testlari
docs/                   PLAN.md (reja va holat), README rasmlari
data/  logs/            baza va loglar (Git'ga yuklanmaydi)
```

### Buyruqlar (PowerShell, loyiha papkasidan)

```powershell
.\venv\Scripts\python.exe -m pytest -q     # barcha testlar
.\venv\Scripts\python.exe main.py          # botni ishga tushirish (Ctrl+C bilan to'xtatish)
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```
