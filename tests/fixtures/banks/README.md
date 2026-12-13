# Bank kurslari uchun test namunalari (fixtures)

Testlar internetga murojaat qilmaydi: ular shu papkadagi saqlangan javoblar bilan ishlaydi.
JSON faylga izoh yozib bo'lmaydi, shuning uchun har bir faylning kelib chiqishi shu yerda.

| Fayl | Manba | Olingan vaqt | Izoh |
|---|---|---|---|
| `poytaxt_rates.json` | `https://poytaxtbank.uz/en/services/open_data/rates/json/` | 2026-12-13 14:33 (+05:00) | Haqiqiy javob, o'zgartirilmagan (614 bayt). Shaxsiy ma'lumot yo'q: faqat sana, kanal, valyuta va kurslar |
| `open_data_blanks.json` | qo'lda yozilgan | 2026-12-13 | Bo'sh qiymatlar (`""`, `"-"`), `APP`/`ATM`/`IMT` kanallari, keraksiz valyuta (`KZT`) — 11.0 da Mikrokreditbank va Turonbank javoblarida ko'rilgan holatlar |

Namunani yangilash (masalan, sayt formati o'zgarsa): faylni yangi javob bilan almashtiring,
shu jadvaldagi sanani yangilang va testlardagi kutilgan qiymatlarni tekshiring.
