# 💱 Kurs-bot

[O'zbekcha](README.md) · [Русский](README.ru.md) · **English**

A Telegram bot that shows the official exchange rates of the Central Bank of Uzbekistan
(cbu.uz) and converts amounts.

The bot understands amounts the way people actually type them: `100 ming necha dollar`,
`1,5 млн qancha evro`, `100 dolar necha som`. It copes with typos and Russian words too.

> The bot talks to users in Uzbek, so the reply examples below are in Uzbek.

## Features

- **💵 Kurslar (Rates)**: today's official USD, EUR and RUB rates and the change since yesterday
- **🔄 Hisoblash (Convert)**: so'm ↔ dollar, euro, rouble, and currency to currency
- **Many number formats**: `100000`, `100 000`, `100.000`, `100,000`, `100 ming`,
  `100 тыс`, `100k`, `1.5 mln`, `1,5 млн`
- **Currency words and symbols**: `$`, `dollar`, `долл`, `€`, `yevro`, `евро`, `₽`, `rubl`,
  `руб`, `so'm`, `сум`
- **Asked currency**: for `100 ming necha dollar` ("how many dollars is 100 thousand"), the
  main answer is in dollars
- **Typos**: `dolar`, `dollr`, `evro`, `mng`, `mlн`, `milion`
- **Ambiguous amounts**: for a bare `100`, the bot asks: "100 000 so'm", "100 $", "100 €"
  or "100 so'm"?
- **Transparency**: every reply starts with `📥 Siz kiritdingiz: ...` ("You entered: ..."),
  so users see how the bot read their input
- **Unrecognized messages** are written to `logs/unrecognized.log`, which shows which words
  are worth adding to the vocabulary

## Example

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

## Tech stack

- **Python 3.14**
- **[aiogram 3](https://docs.aiogram.dev/)**: async framework for the Telegram Bot API
- **aiohttp**: requests to the cbu.uz API
- **[rapidfuzz](https://github.com/rapidfuzz/RapidFuzz)**: typo-tolerant word matching
- **pytest**: 190 tests
- **python-dotenv**: reads the token from `.env`

## Project structure

```
Kurs-bot/
├── main.py                  # entry point
├── bot/
│   ├── config.py            # settings from .env
│   ├── keyboards.py         # menu and inline buttons
│   ├── handlers/            # replies to Telegram updates
│   │   ├── start.py         #   /start
│   │   ├── help.py          #   /help and "Help"
│   │   ├── rates.py         #   "Rates"
│   │   ├── converter.py     #   conversion
│   │   ├── fallback.py      #   unknown command, sticker, outdated button
│   │   └── errors.py        #   unexpected errors
│   ├── services/
│   │   └── cbu_api.py       # Central Bank API: cache, retry
│   └── utils/
│       ├── parser.py        # amount parsing (core logic)
│       ├── formatting.py    # 12 147,71 number format
│       └── unrecognized.py  # log of unrecognized messages
└── tests/                   # pytest tests
```

`handlers/` deals only with Telegram. The core logic (`parser.py`, `cbu_api.py`,
`formatting.py`) does not depend on Telegram and is tested on its own.

## Getting started

1. Clone the project:
   ```bash
   git clone <repository-url>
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

5. Run the bot:
   ```bash
   python main.py
   ```
   Stop it with `Ctrl+C`.

## Tests

```bash
pytest
```

The tests touch neither the internet nor Telegram: rates and Telegram methods are replaced
with mocks.

## How amounts are parsed

`bot/utils/parser.py` splits the text into numbers, words and symbols (`$ € ₽`).

**Separator rule.** A dot or comma followed by exactly 3 digits is a thousands separator
(`100.000` = 100 000); otherwise it is a decimal point (`1.5` = 1.5).

**Word matching.** Each word is first transliterated to Latin (`млн` → `mln`,
`mlн` → `mln`) and then looked up in three steps:
1. exact match: `mln`, `necha`;
2. prefix match: `dollarga`, `долларов`;
3. typo match: `rapidfuzz` (`fuzz.ratio`) with a threshold of **80**.

**Why 80.** The threshold comes from measured scores on real words:
- lowest score among words that should match: `dolr` → dollar **80**, `buladi` → bo'ladi 83;
- highest score among words that must not match: `milliy` ("national") → million **76.9**,
  `bolalar` ("children") → dollar 76.9.

At 75, `100 milliy` would be read as "100 million". A false match is worse than a miss:
a missed word lands in the log and can be added to the vocabulary later.

**Asked currency.** A currency after a question word (`necha`, `qancha`, `сколько`, `в`)
is the one being asked for: `100 dollar necha so'm` converts dollars to so'm.

## Resilience

- If cbu.uz does not answer, the bot retries once. If the site is down, it falls back to the
  last known rates (up to 24 hours old); the rate date is shown in the reply
- Rates are cached for 10 minutes, so the site is not hit on every message
- An unexpected error does not stop the bot: it is logged and the user gets a message
- Inline button data is validated before use
- Money is calculated with `Decimal`, not `float` (no `0.1 + 0.2` surprises)

## Data source

Rates: [Central Bank of the Republic of Uzbekistan](https://cbu.uz/en/arkhiv-kursov-valyut/),
public JSON API.
