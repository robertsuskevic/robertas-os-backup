# 07. Kaštai ir priežiūra

## 1. Kaštai
| Elementas | €/mėn. | Statusas |
|---|---|---|
| Claude prenumerata (esama) | Esama; tikslus planas nepatvirtintas [N] | Suplanuoti paleidimai naudoja plano limitus; papildomų mokesčių nesitikima, bet nepatikrinta |
| ChatGPT (esama) | Esama | D-03 sprendimas po 30 d. palyginimo |
| Nauji įrankiai | **€0** | Nieko nepirkta |
| Galimi vėliau (tik su patvirtinimu, mėnesinis) | Sharesight 0–~20; Koyfin Plus ~$39 | Tik jei pilotas įrodys poreikį |
Biudžeto riba: ≤[€]/mėn. iš viso, įskaitant esamas AI prenumeratas.

## 2. Roberto laikas (įverčiai, bus matuojami)
| Veikla | Laikas |
|---|---|
| Rytinis briefas (5×) | 1–2 min./d. → ~10 min./sav. |
| Pirmadienio plano patvirtinimas | ~5 min. |
| Penktadienio 2 min. atsakymas | ~5 min. |
| Sekmadienio investicijų ataskaita | ~5–10 min. |
| Radar | ~5–10 min. |
| **Iš viso** | **~30–40 min./sav.** (5–8 min. darbo dieną) |
| Techninė priežiūra | ~0 min., kol sistema OK (viena eilutė briefe) |
| Vienkartinė pradžia | ~10 min. aktyvacija + 45–60 min. portfelio eksportas + 10 min. atsakymai |
| Mėnesinis portfelio eksportas (nuo 2 mėn.) | ~20–30 min./mėn. |

## 3. Komponentų priežiūros kortelės
| Komponentas | Kas prižiūri | Gedimas | Aptikimas | Atsistatymas | Reikia Mac? | Rankinis įvedimas? | API raktai? | Kaina? | Galima pašalinti? |
|---|---|---|---|---|---|---|---|---|---|
| W1/W4/W5 suplanuotos užduotys | Claude | Nepasileido / nepristatė | run_log + health eilutė W1 | Claude perkuria užduotį; kitas paleidimas | Ne | Ne | Ne | Ne | Taip |
| WebSearch/WebFetch | Anthropic | Šaltinis nepasiekiamas | Ataskaitoje [N] ir „partial“ | Automatiškai kitą kartą | Ne | Ne | Ne | Ne | – |
| risk_engine / fi_model | Claude | Kodo klaida / blogi duomenys | Testai; išėjimo kodas 2 | Pataisyti, paleisti testus | Taip (Z2 lokaliai) | Mėnesinis eksportas | Ne | Ne | Taip |
| registry (dublikatai, heartbeat) | Claude | Sugadintas JSONL | Testai; health klaida | Atkurti iš ataskaitų | Ne | Ne | Ne | Ne | Taip |
| Markdown registrai | Claude (per pokalbį) | Pasenę | W1 rodo tuščius | Pokalbyje atnaujinti | Ne | Ne (balsu/tekstu) | Ne | Ne | Taip |

## 4. Konsoliduota priežiūros būsena
W1 briefe sistemos eilutė (⚙️) rodoma tik esant tikrai problemai (nepavyko, praleista, nepristatyta); workflow, kurio pirmas suplanuotas paleidimas dar neatėjo, nelaikomas problema (2026-11-24). Kartą per mėnesį (pirmą pirmadienį) W1 prideda 2 eilutes: paleidimų sėkmės %, kiek radinių buvo naudingi, ar kas nors siūloma išjungti. Atskiro dashboardo nėra.

## 5. Atsarginės kopijos ir eksportas
Visa sistema yra šiame kataloge (Markdown, JSON, CSV, Python). Atsarginė kopija (įgyvendinta 2026-12-17): `tools/backup.py`, paleidžia W1 kasdien → `/mnt/project-files/backups/` (14 kasdienių, 8 savaitinių, 3 mėnesinės pilnos, manifestai su sha256). Būsena: `python3 tools/backup.py --status`; failo istorija: `--history <failas>`; atkūrimas tik į atskirą katalogą: `--restore`. Perkeliama į bet kurį kitą AI ar Git repozitoriją be pakeitimų.
