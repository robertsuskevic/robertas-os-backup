# W1 14 dienų realaus naudojimo testas

Laikotarpis: 2026-11-23 (pr) – 2026-12-06 (sk), 10 darbo dienų. Naujų funkcijų kūrimas sustabdytas.
Hipotezė: W1 su tikru kalendoriumi ir Apple Reminders sutaupo laiko ir užima ≤5 min./d.

## Kaip tai veikia su Apple Reminders (be naujų programų)
1. 06:52 d. d. ateina briefas (nauja tema projekte + push).
2. Briefo skyriuje „Darau šiandien“ prie 1–2 darbų yra siūlomas laikas (nuo 11-24 tai pakeitė atskirą „Į Reminders“ eilutę, kad darbai nesikartotų).
3. Tu juos perkeli pats: nukopijuoji eilutę į Reminders arba pasakai Siri („Primink …“). ~30 s.
4. Toje pačioje temoje atsakai vienu skaičiumi 0–3 (pasirinktinai „, perkėliau N“). ~10 s.
5. Penktadienį: vienas skaičius, kiek valandų sutaupei arba praradai (gali būti neigiamas).
6. Sekmadienį 17:47 (W4 pradžioje): savaitės apžvalga, ~10 min. Padaryta, užstrigo, 3 tikslai kitai savaitei, vienas asmeninio gyvenimo pasiūlymas. Patvirtinti tikslai įrašomi į `priorities.md`.

**Riba:** Claude nemato Apple Reminders ir negali ten nieko įrašyti ar perskaityti, ar užduotis atlikta. Apple Reminders neturi debesies connectoriaus. Automatinė sinchronizacija įmanoma tik per Mac programas ar Shortcuts, o tai būtų nauja automatizacija, kurios šiame teste nekuriame.

## Testo ribos
- **El. paštas (Gmail):** atidėta iki testo pabaigos (Roberto sprendimas 2026-11-22). Po 12-07 sprendžiama atskirai.
- **Kalendoriaus įprotis:** briefe kasdien iki 1 pasiūlymo „Į kalendorių“, kad daugiau dalykų atsidurtų kalendoriuje (Roberto prašymas 2026-11-22).

## Bazinė linija (vieną kartą, 5 min., Robertas atsako pokalbyje)
| Klausimas | Valandos per savaitę dabar |
|---|---|
| (a) Planavimas ir prioritetai | ~0,5 val. |
| (b) Delegavimo sekimas | ~0,5–1 val. |
| (c) Pasiruošimas susitikimams / dienai pagal kalendorių | ~0,5–1 val. (priklauso nuo dienos) |
| (d) Priminimų tvarkymas Reminders | ~0,5 val. |
| **Iš viso** | **~2–3 val./sav.** |

Atsakyta 2026-11-22 (Robertas). **Apytiksliai įverčiai, realiai niekada neskaičiuota** [V]. Pastaba: jei visa bazinė linija ~2–3 val./sav., sutaupyti ≥2 val. reikštų sutaupyti beveik viską; sėkmės kriterijų vertinsime santykinai.

## Kasdienis žurnalas
| Data | Atėjo (Vilnius) | Kalendorius | Įvykių šiandien | Į Reminders punktų | Žodžių | Įvertis 0–3 | Perkelta |
|---|---|---|---|---|---|---|---|
| 2026-11-23 | 06:53 | ✓ | 1 | 3 | 251 (su W2 priedu) | 1 | – |
| 2026-11-24 | 06:54 | ✓ | 3 | 3 | 164 | 1 | – |
| 2026-11-25 | 06:54 | ✓ | 3 | 2 | 93 | 2 | – |
| 2026-11-26 | 06:55 | ✓ | 2 | 2 | 105 | 1 | – |
| 2026-11-27 | 06:56 | ✓ | 5 | 2 | 205 (su W3 priedu) | 1 | – |
| 2026-11-30 | 06:55 | ✓ | 2 | 2 | 152 (su pirmadienio priedu) | 2 | – |
| 2026-12-01 | 06:55 | ✓ | 5 | 2 | 114 | 2 | – |
| 2026-12-07 | 06:58 | ✓ | 2 | 2 | 175 (su pirmadienio priedu; po testo, pilotas) | – | – |
| 2026-12-02 | 06:58 | ✓ | 4 | 2 | 126 | – | – |
| 2026-12-03 | 06:53 | ✓ | 2 | 2 | 112 | – | – |
| 2026-12-04 | – (nutrūko 06:52, nepristatyta) | – | – | – | – | – | – |

Patikra 2026-11-23 (Claude): briefo kalendoriaus eilutė sutampa su Google Calendar (VFA 11x11 meet 13:00–14:00, vienintelis įvykis); W1 sesija kvietė tik `list_events`, rašymo įrankių nekvietė.

Robertas 2026-11-23: įvertis 1, „dar yra kur patobulėti“. Pageidavimas: interaktyvumas Command Center (išskleisti, gilintis, komentuoti), tai tvarko Command Center tema.

Robertas 2026-11-24: įvertis 1, „visur info ir ne iki galo aišku, reikia tiksliau, aiškiau“; klaidingas „Sistema: DĖMESIO“ (W6/W14 dar nepasiekė pirmos datos). Tą pačią dieną formatas pertvarkytas: kiekvienas darbas tik kartą, be [F]/[R] žymių ir ID, tušti skyriai nerodomi, sistemos eilutė tik tikros problemos atveju. Nuo 11-25 stulpelis „Į Reminders punktų“ = darbų su siūlomu laiku skaičius.

## Penktadienio sutaupymas
| Savaitė | Robertas: sutaupyta (+) / prarasta (−) val. | Pastaba |
|---|---|---|
| 1 (11-23–11-29) | −2 | Iš Command Center 11-28 (Roberto įvertis) |
| 2 (11-30–12-06) | – | |

## Sėkmės kriterijai (vertinama 2026-12-07)
- Kalendorius ✓ bent 9 iš 10 paleidimų, ir briefo kalendoriaus eilutė sutampa su tikrais įvykiais (Claude tikrina atsitiktinai).
- 0 praleistų paleidimų.
- Vidutinis įvertis ≥1,5; bent 4 dienos su „3“.
- Bent 5 „Į Reminders“ punktai tikrai perkelti.
- Antrą savaitę tavo įvertintas grynasis sutaupymas ≥2 val.

**Jei nepasiekta:** kasdienį briefą išjungiame ir paliekame tik pirmadienio planą bei penktadienio apžvalgą (2×/sav.). Tai geras rezultatas, ne nesėkmė. Sprendimą priimi tu.
