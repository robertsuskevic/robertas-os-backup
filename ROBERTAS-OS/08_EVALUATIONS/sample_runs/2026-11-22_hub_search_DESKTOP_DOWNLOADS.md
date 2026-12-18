# hub_search Desktop + Downloads (modelis A) · 2026-11-22

Prieiga: `~/Desktop`, `~/Downloads` (Roberto patvirtinta 17:39). Indeksas `~/hub/work.sqlite` tik Claude darbo aplinkoje Mac. Failai nekeisti, neperkelti.
Į Claude debesies modelį perduota: apžvalgos skaičiai, poaplankių pavadinimai, testinių užklausų rezultatai (failų keliai ir puslapiai, be ištraukų). Failų keliuose pasitaiko asmenų vardų.

## Galiojanti versija: griežtesnės taisyklės (Roberto pasirinkimas)
- Failai, kuriuose rastas asmens kodas, neindeksuojami visai.
- Aplankas `Downloads/ROBERTUI` neindeksuojamas.
- IBAN, telefonai ir el. paštai lieka indekse, bet ištraukose paslepiami (`mask_pii`); ištraukos išjungtos pagal nutylėjimą.
- Failai su slaptažodžiais / API raktais neindeksuojami visai.

| | Desktop | Downloads | Iš viso |
|---|---|---|---|
| Suindeksuota su tekstu | 202 | 1 346 | 1 548 |
| Praleista: yra asmens kodas | 8 | 130 | 138 |
| Atmesta pagal kelio taisykles (įsk. ROBERTUI) | 36 | 1 624 | 1 660 |
| Praleista: slaptažodis / raktas | 0 | 2 | 2 |
| Be teksto (nuotraukos, video, skenai) | ~470 | 1 894 | |

Patikra po perindeksavimo: asmens kodų indekse 0; failų iš ROBERTUI 0; failų už leistų aplankų 0.

Likę jautrūs duomenys (tik paslėpti ištraukose):
| Šablonas | Atitikmenys | Failai |
|---|---|---|
| IBAN (LT) | 739 | 548 |
| IBAN (kitos šalys) | 768 | 562 |
| Telefonas | 566 | 360 |
| El. paštas | 1 043 | 491 |

Kontrolinės užklausos po perindeksavimo grąžina tuos pačius dokumentus: LFF licencijavimo taisyklės, savivaldybės dokumentai, paslaugų sutartis p. 4, LFF TD strategija p. 15, licencijavimo komiteto forma, paramos statistikos XLSX, aiškinamasis raštas p. 4.

Kelio taisyklės (be numatytųjų): `*kontaktai*`, `*players profiles*`, žaidėjo kontrakto aplankas, užsienio klubo asmens dokumentų aplankas, `*facebook_files*`, `*isras*`, `*išraš*`, `*pasas*`, `*deklarac*`, `*injur*`, `*atlyg*`, `*robertui*`. Kelių palyginimas su NFC normalizacija (macOS diakritikai).

## Pirmas paleidimas (prieš griežtesnes taisykles, istorijai)
2 553 failai (Desktop 210, Downloads 2 343). Asmens kodai: 395 atitikmenys 311 failų. Indeksavimas: Desktop 1,7 s, Downloads 26 s (tęsiamuoju režimu, nes fone paleistas procesas nutrūksta).

| Užklausa | Rado | Vertinimas |
|---|---|---|
| UEFA PRO licencija | LFF licencijavimo taisyklės, p. 18, 171, 3 | ✓ |
| Vilniaus savivaldybė projektas 2026 | Savivaldybės dokumentų nuorašai, p. 1–2 | ✓ |
| rėmimo sutartis | Paslaugų sutartis (PDF p. 4 ir DOCX) | ✓ |
| II lyga licencijavimas | LFF TD strategija p. 15; taisyklės p. 18 | ✓ |
| finansinių kriterijų forma | Licencijavimo komiteto forma; taisyklės p. 116–117 | ✓ |
| rekomendacinis raštas | 3 raštai (atsarginis režimas) | ~ rado raštus, ne rekomendacinius |
| metinis sportinių grupių planas | paramos statistikos XLSX | ✓ lentelės veikia |
| vartininkų trenerių mokymai | tėvų susirinkimo PDF, sąskaita | ✗ aplankas daugiausia be teksto |
| skolos tiekėjams | balansas p. 3; aiškinamasis raštas p. 4 | ✓ |
| VFA x SPLIT prezentacija | NSA prezentacija | ✗ SPLIT aplanke nuotraukos, ne tekstas |
Rezultatas: 7 ✓, 1 ~, 2 ✗ (abu dėl failų be teksto). Atsakymas 1–23 ms.

## Išvados
- Turinio paieška per abu aplankus veikia ir nurodo tikslų failą ir puslapį; griežtesnės taisyklės paieškos kokybės darbo dokumentams nesumažino.
- Neveikia: skenuoti PDF, nuotraukos, video (OCR neišbandytas).
- Veikia tik kai Mac įjungtas ir Claude Desktop atidarytas; indeksas neatsinaujina pats (reikia paleisti iš naujo).
