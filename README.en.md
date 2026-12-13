<p align="center">
  <img src="docs/avatar.png" alt="Kurs-bot logo" width="120">
</p>

<h1 align="center">💱 Kurs-bot</h1>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14"></a>
  <a href="https://docs.aiogram.dev/"><img src="https://img.shields.io/badge/aiogram-3.34-2CA5E0?logo=telegram&logoColor=white" alt="aiogram 3.34"></a>
  <img src="https://img.shields.io/badge/tests-713%20passed-brightgreen?logo=pytest&logoColor=white" alt="713 tests">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-yellow" alt="MIT license"></a>
</p>

<p align="center">
  <a href="README.md">O'zbekcha</a> · <a href="README.ru.md">Русский</a> · <b>English</b>
</p>

A Telegram bot that shows the official exchange rates of the Central Bank of Uzbekistan
(cbu.uz), compares bank exchange rates and converts amounts. The bot speaks **4 languages**: Uzbek (Latin and Cyrillic),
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
- **🏦 Banks**: cash desk rates for dollars, euros and roubles at banks: where to buy cheaper
  and sell for more ([see below](#-banks))
- **🔄 Convert**: UZS ↔ dollar, euro, rouble, and currency to currency; the reply shows the
  best price at banks and an [🏦 All banks] button ([see below](#-convert))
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

## 🔄 Convert

```
👤 100 $

🤖 📥 You entered: 100 $ → UZS

   🏛 At the Central Bank rate:
   🇺🇿 1,218,577 UZS
   🇪🇺 92.73 € · 🇷🇺 8,277.25 ₽

   🏦 At banks:
   💰 Sell 100 $ — you get:
        1,215,000 UZS — NBU
   🛒 Buy 100 $ — you pay:
        1,224,000 UZS — NBU, Hamkorbank

   1 USD = 12,185.77 UZS
   Central Bank rate, Dec 13, 2026
   [ 🏦 All banks ]
```

- **🏛 At the Central Bank rate**: the main result in bold, the other currencies on one line.
- **🏦 At banks**: the best price at banks (only from rates updated in the last 24 hours).
  The verb says exactly who gives what and who gets what.
  - an amount in a currency (`100 $`): first how much UZS you get if you sell (the bank that
    buys for the most), then how much you pay to buy the same amount (the cheapest seller);
  - an amount in UZS with a currency asked (`1 million in dollars`): first how much of the
    currency you get for it, then the reverse;
  - UZS only (`1 million`): the buying price for all three currencies, one line each;
  - currency to currency (`100 dollars in euros`): no bank block (at a cash desk that is two
    operations).

  Banks with the same price are separated by commas; more than 2 become `+N`. With no fresh
  rates there is one ⚠️ line (nothing is computed from old rates); with no bank data at all
  the reply only uses the Central Bank rate. Lines fit a phone screen (≤ 33 characters,
  checked by a test): the number goes on the line under the verb, and a long line wraps
  between words.
- **[🏦 All banks]**: opens the [bank list](#-banks) for that currency **in a new message**.
  The conversion stays, and the button itself is removed (a double tap does not send a
  second list).

```
👤 100 apples

🤖 📥 You entered: 100 apples

   ❌ I did not understand the word “apples”.

   ✍️ For example:
   • 100 000, 250k, 1.5 million — UZS to other currencies
   • 100 $, 50 euro, 1000 rub — a currency to UZS
   • 100k UZS in dollars, 100 dollars in euros
```

## 🏦 Banks

The "🏦 Banks" button shows the dollar rate at once. The buttons under the message switch the
currency: no new message is sent, the same one is updated.

```
👤 🏦 Banks

🤖 🏦 Dollar rates at banks

   🛒 Cheapest to buy dollars:
        NBU, Hamkorbank — 12,240 UZS
   💰 Best price to sell dollars:
        NBU — 12,150 UZS

   NBU · 🕒 15:01
      Buy 12,240 · Sell 12,150
   Hamkorbank · 🕒 15:16
      Buy 12,240 · Sell 12,130
   Poytaxt bank · ⚠️ Dec 12, 09:00
      Buy 12,230 · Sell 12,120

   ⚠️ — updated more than 24 hours ago
   🏛 Central Bank: 12,185.77 UZS
   Cash exchange rates at bank branches.
   Source: bank.uz, bank websites

   [ 🇺🇸 USD ✓ ] [ 🇪🇺 EUR ] [ 🇷🇺 RUB ]
```

- **Buy / Sell** from the user's point of view: "Buy" — you buy the currency (the bank's
  selling rate), "Sell" — you sell the currency (the bank's buying rate).
- **Banks and sources:**
  - NBU and Hamkorbank — [bank.uz](https://bank.uz/currency) (rates published by the banks
    themselves);
  - Poytaxt bank — the bank's open data (JSON on its website).

  Adding a bank takes one line in `bot/services/banks/sources.py`.
- **Updates:** a background task writes the rates to the database every 30 minutes, and the
  bot answers from the database instantly. Every rate shows when the bank itself updated it:
  rates older than 24 hours get ⚠️, rates older than 3 days are hidden. The best rates are
  picked only from rates younger than 24 hours.
- **Validation:** clearly wrong rates (a lost zero, swapped columns, more than ±35% away from
  the Central Bank rate) are not stored.

> **Note:** the rates are for information only. The actual rate at a bank's cash desk may
> differ: check with the bank before exchanging money.

## Tech stack

- **Python 3.14**
- **[aiogram 3](https://docs.aiogram.dev/)**: async framework for the Telegram Bot API
- **aiohttp**: requests to the cbu.uz API, bank.uz and bank websites
- **[aiosqlite](https://github.com/omnilib/aiosqlite)**: SQLite database (user language, bank rates)
- **[rapidfuzz](https://github.com/rapidfuzz/RapidFuzz)**: typo-tolerant word matching
- **TOML** (`tomllib`): translation files
- **pytest**: 713 tests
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
│   │   ├── users.py         # user language
│   │   └── banks.py         # banks and their latest rates
│   ├── handlers/            # replies to Telegram updates
│   │   ├── start.py         #   /start
│   │   ├── language.py      #   /til, /language, language buttons
│   │   ├── help.py          #   /help and "Help"
│   │   ├── rates.py         #   "Rates"
│   │   ├── banks.py         #   "Banks" and currency buttons
│   │   ├── converter.py     #   conversion
│   │   ├── fallback.py      #   unknown command, sticker, outdated button
│   │   └── errors.py        #   unexpected errors
│   ├── services/
│   │   ├── cbu_api.py       # Central Bank API: cache, retry
│   │   ├── scheduler.py     # background task: run a job every N seconds
│   │   └── banks/           # bank rates
│   │       ├── base.py      #   shared types, provider interface, checks
│   │       ├── sources.py   #   list of banks (which bank, where from)
│   │       ├── bankuz.py    #   bank.uz pages (with Crawl-delay)
│   │       ├── open_data.py #   banks' open data (JSON)
│   │       ├── offers.py    #   conversion at the best bank price
│   │       └── service.py   #   refresh (background task) and read (bot)
│   └── utils/
│       ├── parser.py        # amount parsing (core logic)
│       ├── formatting.py    # numbers, dates and the som sign per language
│       └── unrecognized.py  # log of unrecognized messages
├── data/                    # kursbot.db (created automatically, not in Git)
├── docs/                    # work plan (PLAN.md), logo and screenshots
├── tests/                   # pytest tests
│   └── fixtures/banks/      #   saved copies of website responses
└── LICENSE                  # MIT
```

`handlers/` deals only with Telegram. The core logic (`parser.py`, `cbu_api.py`,
`formatting.py`, `services/banks/`) does not depend on Telegram and is tested on its own.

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
one transaction, so it can never be half-applied. Migration 1 adds users, migration 2 adds
banks and their rates. Future tables (rate alerts) will be added as new migrations too.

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
- If one bank's website is down, the other banks are still shown; that bank's last saved
  rate is shown with its time, and the site is asked again after 5 minutes
- When the bot stops, the background task shuts down cleanly before the database is closed

## Data sources

- Central Bank rates: [Central Bank of the Republic of Uzbekistan](https://cbu.uz/en/arkhiv-kursov-valyut/),
  public JSON API.
- Bank rates: [bank.uz](https://bank.uz/currency) (NBU, Hamkorbank) and the banks' open data
  (Poytaxt bank). Cash desk rates only.

## License

[MIT](LICENSE) © 2026 Yakubjonov. Free to use, modify and distribute, as long as the license
notice is kept.
