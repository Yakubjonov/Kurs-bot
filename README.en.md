<p align="center">
  <img src="docs/avatar.png" alt="Kurs-bot logo" width="120">
</p>

<h1 align="center">💱 Kurs-bot</h1>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14"></a>
  <a href="https://docs.aiogram.dev/"><img src="https://img.shields.io/badge/aiogram-3.34-2CA5E0?logo=telegram&logoColor=white" alt="aiogram 3.34"></a>
  <img src="https://img.shields.io/badge/tests-420%20passed-brightgreen?logo=pytest&logoColor=white" alt="420 tests">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-yellow" alt="MIT license"></a>
</p>

<p align="center">
  <a href="README.md">O'zbekcha</a> · <a href="README.ru.md">Русский</a> · <b>English</b>
</p>

A Telegram bot that shows the official exchange rates of the Central Bank of Uzbekistan
(cbu.uz) and converts amounts. The bot speaks **4 languages**: Uzbek (Latin and Cyrillic),
Russian and English.

<table>
  <tr>
    <td align="center" valign="top" width="33%">
      <img src="docs/language.jpg" alt="Language choice" width="250"><br>
      <sub><b>Language choice</b>: the first <code>/start</code> asks in all 4 languages</sub>
    </td>
    <td align="center" valign="top" width="33%">
      <img src="docs/rates.jpg" alt="Rates" width="250"><br>
      <sub><b>Rates</b>: today's Central Bank rates</sub>
    </td>
    <td align="center" valign="top" width="33%">
      <img src="docs/convert.jpg" alt="Convert" width="250"><br>
      <sub><b>Convert</b>: <code>100k</code> → dollars, euros, roubles</sub>
    </td>
  </tr>
</table>

The bot understands amounts the way people actually type them: `100 thousand in dollars`,
`how much is 100 dollars in som`, `100 ming necha dollar`, `1,5 млн сколько евро`.
It copes with typos too.

## Features

- **💵 Rates**: today's official USD, EUR and RUB rates and the change since yesterday
- **🔄 Convert**: UZS ↔ dollar, euro, rouble, and currency to currency
- **4 languages**: the first `/start` asks for a language; change it later with `/language`,
  `/til` or the "🌐 Language" button. The choice is stored in a database
- **Many number formats**: `100000`, `100 000`, `100.000`, `100,000`, `100k`, `100 thousand`,
  `2 billion`, `100 ming`, `100 минг`, `100 тыс`, `1.5 mln`, `1,5 млн`
- **Currency words and symbols**: `$`, `dollar`, `dollars`, `доллар`, `€`, `euro`, `euros`,
  `евро`, `₽`, `ruble`, `roubles`, `рубль`, `руб`, `UZS`, `soum`, `so'm`, `сўм`, `сум`
- **Asked currency**: for `100 thousand in dollars`, `100 ming necha dollar` or
  `100 тыс сколько долларов`, the main answer is in dollars
- **Typos**: `dolars`, `thousnd`, `milion`, `bilion`, `dollr`, `evro`, `mng`, `mlн`
- **Ambiguous amounts**: for a bare `100`, the bot asks: "100,000 UZS", "100 $", "100 €"
  or "100 UZS"?
- **Transparency**: every reply starts with `📥 You entered: ...`, so users see how the bot
  read their input
- **Unrecognized messages** are written, with the user's language, to
  `logs/unrecognized.log`, which shows which words are worth adding to the vocabulary

## Languages

| Language | Menu | Som | Number | Date |
|---|---|---|---|---|
| O'zbekcha (Latin) | 💵 Kurslar | so'm | 12 147,71 | 11.12.2026 |
| Ўзбекча (Cyrillic) | 💵 Курслар | сўм | 12 147,71 | 11.12.2026 |
| Русский | 💵 Курсы | сум | 12 147,71 | 11.12.2026 |
| English | 💵 Rates | UZS | 12,147.71 | Dec 11, 2026 |

If a user changes the language and then presses a button from the old menu, the bot still
recognizes it and replies in the new language. Until a language is chosen, the Telegram app
language is used.

## Example

```
👤 100 thousand in dollars

🤖 📥 You entered: 100,000 UZS → $

   🇺🇸 8.23 $

   In other currencies:
   🇪🇺 7.58 €
   🇷🇺 678.10 ₽

   1 USD = 12,147.71 UZS
   Central Bank rate, Dec 11, 2026
```

```
👤 100 apples

🤖 📥 You entered: 100 apples

   ❌ I did not understand the word “apples”.

   ✍️ For example:
   • 100 000, 250k, 1.5 million — UZS to other currencies
   • 100 $, 50 euro, 1000 rub — a currency to UZS
   • 100k UZS in dollars, 100 dollars in euros
```

## Tech stack

- **Python 3.14**
- **[aiogram 3](https://docs.aiogram.dev/)**: async framework for the Telegram Bot API
- **aiohttp**: requests to the cbu.uz API
- **[aiosqlite](https://github.com/omnilib/aiosqlite)**: SQLite database (user language)
- **[rapidfuzz](https://github.com/rapidfuzz/RapidFuzz)**: typo-tolerant word matching
- **TOML** (`tomllib`): translation files
- **pytest**: 420 tests
- **python-dotenv**: reads the token from `.env`

## Project structure

```
Kurs-bot/
├── main.py                  # entry point
├── locales/                 # every text in 4 languages
│   ├── uz_latn.toml         #   reference file: the others have exactly the same keys
│   ├── uz_cyrl.toml
│   ├── ru.toml
│   └── en.toml
├── bot/
│   ├── config.py            # settings from .env
│   ├── i18n.py              # loads and validates translations, t(lang, key)
│   ├── filters.py           # MenuButton: matches a menu button in any of 4 languages
│   ├── keyboards.py         # menu and inline buttons
│   ├── middlewares/
│   │   └── language.py      # finds the user's language for every update
│   ├── db/
│   │   ├── database.py      # SQLite connection and migrations
│   │   └── users.py         # user language
│   ├── handlers/            # replies to Telegram updates
│   │   ├── start.py         #   /start
│   │   ├── language.py      #   /til, /language, language buttons
│   │   ├── help.py          #   /help and "Help"
│   │   ├── rates.py         #   "Rates"
│   │   ├── converter.py     #   conversion
│   │   ├── fallback.py      #   unknown command, sticker, outdated button
│   │   └── errors.py        #   unexpected errors
│   ├── services/
│   │   └── cbu_api.py       # Central Bank API: cache, retry
│   └── utils/
│       ├── parser.py        # amount parsing (core logic)
│       ├── formatting.py    # numbers, dates and the som sign per language
│       └── unrecognized.py  # log of unrecognized messages
├── data/                    # kursbot.db (created automatically, not in Git)
├── docs/                    # work plan (PLAN.md), logo and screenshots
├── tests/                   # pytest tests
└── LICENSE                  # MIT
```

`handlers/` deals only with Telegram. The core logic (`parser.py`, `cbu_api.py`,
`formatting.py`) does not depend on Telegram and is tested on its own.

## Getting started

1. Clone the project:
   ```bash
   git clone https://github.com/Yakubjonov/Kurs-bot.git
   cd Kurs-bot
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # Linux / macOS:
   source venv/bin/activate
   ```

3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Get a bot token from [@BotFather](https://t.me/BotFather). Copy `.env.example` to `.env`
   and put the token in:
   ```
   BOT_TOKEN=123456789:AAH...
   ```
   Optional: `DB_PATH=` moves the database file (default `data/kursbot.db`).
   `LOG_LEVEL=` sets the terminal log level: `DEBUG`, `INFO` (default), `WARNING`, `ERROR`.
   The line for every Telegram update is shown only at `DEBUG`.

5. Run the bot:
   ```bash
   python main.py
   ```
   The database is created on the first run. Stop it with `Ctrl+C`.

**Commands:** `/start`, `/help`, `/language` (or `/til`).

## Tests

```bash
pytest
```

The tests touch neither the internet nor Telegram: rates and Telegram methods are replaced
with mocks. Database tests run in a temporary folder.

## How the multilingual part works

**Texts live outside the code.** Every text the bot sends is in `locales/*.toml`; the code
only holds a key: `t(lang, "menu.rates")`. Adding a language needs a new file, not new code.

**Validation at startup.** If a language misses a key, has an extra one, spells a placeholder
like `{name}` differently or has an empty text, the bot **refuses to start** and names the
file and key. The mistake never reaches a user. Tests also check that the parser understands
every `<code>` example in the texts.

**Where the language comes from.** A middleware reads the user's language from the database
(cached in memory) before every handler and passes it in as `lang`.

**Buttons.** The `MenuButton("rates")` filter matches a button by key, not by text, so
"💵 Kurslar", "💵 Курсы" and "💵 Rates" all work the same.

**Database.** SQLite with migrations tracked by `PRAGMA user_version`. Each migration runs in
one transaction, so it can never be half-applied. Future tables (rate alerts, bank rates)
will be added as new migrations.

## How amounts are parsed

`bot/utils/parser.py` splits the text into numbers, words and symbols (`$ € ₽`).

**Separator rule.** A dot or comma followed by exactly 3 digits is a thousands separator
(`100.000` = 100 000, `100,000` = 100 000); otherwise it is a decimal point (`1.5` = 1.5).

**Word matching.** Each word is first transliterated to Latin (`сколько` → `skolko`,
`қанча` → `qancha`, `mlн` → `mln`), so Cyrillic needs no separate vocabulary. Then it is
looked up in three steps:
1. exact match: `mln`, `necha`, `thousand`;
2. prefix match: `dollarga`, `долларов`, `euros`;
3. typo match: `rapidfuzz` (`fuzz.ratio`) with a threshold of **80**, only among words with
   the same first letter.

**Why 80.** The threshold comes from measured scores on real words:
- lowest score among words that should match: `dolr` → dollar **80**, `buladi` → bo'ladi 83;
- highest score among words that must not match: `milliy` ("national") → million **76.9**,
  `bolalar` ("children") → dollar 76.9.

At 75, `100 milliy` would be read as "100 million". A false match is worse than a miss:
a missed word lands in the log and can be added to the vocabulary later.

**Why the first letter.** `trillion` → `million` scores 80 and `zillion` → `million` 85.7:
without the first-letter rule, `1 trillion` would be read as "1 million". People usually mistype the middle of a
word (`dolar`, `thousnd`), not its start.

**Asked currency.** A currency after a question word (`in`, `to`, `necha`, `qancha`,
`сколько`, `в`) is the one being asked for: `100 dollars in euros` converts dollars to euros.
In `how many dollars is 100 thousand` the currency comes before the number and is still the
asked one.

## Resilience

- If cbu.uz does not answer, the bot retries once. If the site is down, it falls back to the
  last known rates (up to 24 hours old); the rate date is shown in the reply
- Rates are cached for 10 minutes, so the site is not hit on every message
- An unexpected error does not stop the bot: it is logged and the user gets a message in
  their language
- Inline button data (amount, currency, language) is validated before use
- Money is calculated with `Decimal`, not `float` (no `0.1 + 0.2` surprises)

## Data source

Rates: [Central Bank of the Republic of Uzbekistan](https://cbu.uz/en/arkhiv-kursov-valyut/),
public JSON API.

## License

[MIT](LICENSE) © 2026 Yakubjonov. Free to use, modify and distribute, as long as the license
notice is kept.
