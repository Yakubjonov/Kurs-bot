# Bank kurslari uchun test namunalari (fixtures)

Testlar internetga murojaat qilmaydi: ular shu papkadagi saqlangan javoblar bilan ishlaydi.
JSON faylga izoh yozib bo'lmaydi, shuning uchun har bir faylning kelib chiqishi shu yerda.

| Fayl | Manba | Olingan vaqt | Izoh |
|---|---|---|---|
| `poytaxt_rates.json` | `https://poytaxtbank.uz/en/services/open_data/rates/json/` | 2026-12-13 14:33 (+05:00) | Haqiqiy javob, o'zgartirilmagan (614 bayt). Shaxsiy ma'lumot yo'q: faqat sana, kanal, valyuta va kurslar |
| `open_data_blanks.json` | qo'lda yozilgan | 2026-12-13 | Bo'sh qiymatlar (`""`, `"-"`), `APP`/`ATM`/`IMT` kanallari, keraksiz valyuta (`KZT`) — 11.0 da Mikrokreditbank va Turonbank javoblarida ko'rilgan holatlar |
| `bankuz_nbu.html` | `https://bank.uz/currency/bank/nbu` | 2026-12-13 14:43 (+05:00) | Haqiqiy sahifaning **bir qismi** (pastga qarang). Jadval: USD 12 150 / 12 240, EUR 13 040 / 13 250, RUB 120 / 155, vaqti 13.12.2026 14:31 |
| `bankuz_hamkorbank.html` | `https://bank.uz/currency/bank/hamkorbank` | 2026-12-13 14:43 (+05:00) | Haqiqiy sahifaning **bir qismi**. Jadval: USD 12 130 / 12 240, EUR 12 500 / 13 260, RUB 122 / 148, vaqti 13.12.2026 14:36 |
| `bankuz_no_table.html` | qo'lda yozilgan | 2026-12-13 | Kurs jadvali yo'q (dizayn o'zgargan / texnik ishlar), lekin boshqa banklar ro'yxati bor |

**bank.uz sahifalari nega to'liq saqlanmagan:** to'liq sahifa ~400 KB va unda sessiya kaliti
(`bitrix_sessid`), skriptlar, reklama va yangiliklar bor. Fixture'ga faqat
`<div class="more-information-bank-italic-text">` dan "eng yaxshi kurslar"ning USD
yorlig'i oxirigacha bo'lgan qism olingan: bankning kurs jadvali, bank haqida ma'lumot
(manzil, rasmiy telefonlar, litsenziya: tashkilot ma'lumoti) va boshqa banklarning USD
kurslari (parser ularni olmasligini tekshirish uchun). Tekshirildi: sessiya kaliti, token,
skript, email va odamlarning ismlari yo'q.

Namunani yangilash (masalan, sayt formati o'zgarsa): faylni yangi javob bilan almashtiring,
shu jadvaldagi sanani yangilang va testlardagi kutilgan qiymatlarni tekshiring.
