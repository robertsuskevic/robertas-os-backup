# 01. Sistemos būsena (vienintelis būsenos dokumentas)

Atnaujinta: 2026-12-18. Pakeičia buvusius `01_IMPLEMENTATION_STATE.md`, `02_WORKFLOW_REGISTRY.md`, `06_TEST_RESULTS.md`, `10_NEXT_ACTIONS.md` (istorija: `archyvas/2026-12-18/`). Command Center skirtukas „Sistema“ skaito šį failą ir `07_AUTOMATIONS/status_board.json`.

**Pranešimų taisyklė (D1–D4, Roberto patvirtinta 2026-12-18):** paleidimai vyksta pagal grafiką ir viską patikrina; Robertui rašoma tik suveikus įvykiui. Tylūs paleidimai įrašomi `run_log.jsonl` ir suskaičiuojami W4 sekmadienio eilutėje „🔇 Tyliai … · praleistų 0“. Tikslas: ≈5 žinutės per savaitę, 0 praleistų svarbių dalykų.

## Workflow
| ID | Pavadinimas | Kada (Vilnius) | Išvestis | Kada rašo Robertui | Būsena |
|---|---|---|---|---|---|
| W1 | Rytinis briefas (+ pirmadienio 🔴 atranka, penktadienio W3 apžvalga) | Pr–Pn 06:52 | `reports/brief/`, kalendoriaus failas, archyvavimas, atsarginė kopija | Pr ir Pn visada; An–Kt tik su įvykiu (terminas, konfliktas, vėlavimas, P1/P2, LFF iki 01-11, gedimas) | Operational |
| W4 | Sekmadienio apžvalga + investicijų savaitė (+ W6 pirmą mėn. sekmadienį) | Sk 17:47 | `reports/invest/`, santrauka su 🌿 💭 📊 ir „🔇 Tyliai“ | Visada | Operational |
| W5 | Radar pagal tikslus (VFA, pirmoji komanda, karjera, finansai, AI) | Tr 11:41 | `reports/radar/`, `findings.jsonl` | Tik naujas P1/P2 arba pagilintas „Domina“ | Operational |
| W6 | Mėnesinė portfelio peržiūra | 1-asis mėn. sekmadienis (W4 viduje) | W4 ataskaitos dalis | Kartu su W4 | Operational |
| W13 | Investicijų sargas | An–Št 06:23 | Command Center Investicijos, `market_moves.json` | P1, nauja IPS peržiūra, naujas 5 % nuosmukio slenkstis, veiksmas šiandien, įnašo diena, tezės pažeidimas, 2 d. be duomenų | Operational |
| W14 | Trenerio skaitykla (2 straipsniai) | Sk 20:13 | `05_FOOTBALL/skaitykla.json` | Niekada atskirai; pirmadienio briefe viena eilutė | Testuojama (nuo 12-20 naujas režimas) |
| W7 | Sprendimai | Pokalbyje | Darbo eilutės Būsena („sprendimas: …“) ir `08_DECISION_LOG.md` sisteminiams | – | Implemented |
| W8 | Delegavimo monitorius | W1 metu | `delegation.md` | Tik vėluojantys > 2 d. | Implemented |

## Komponentų būsena
| Komponentas | Būsena | Pastaba |
|---|---|---|
| Darbų sąrašas (`tasks.md`, `delegation.md`, archyvas) | Operational | ≤3 🔴, švarūs pavadinimai (`_COMMON_RULES` 14, testas) |
| Command Center | Operational | Nauja navigacija ruošiama kaip peržiūros versija (D5) |
| Investicijos (`portfolio.py`, `daily_plan.py`, `invest_view.py`, `net_worth.py`, `fi_model.py`) | Operational | Skaičiuoja kodas |
| Radar (`radar.py`) | Operational | Pasenę, dubliuoti ir su darbu susieti signalai nekelia sprendimo |
| Atsarginės kopijos (`tools/backup.py`) | Operational | Kasdien per W1; už projekto ribų: privati GitHub `robertas-os-backup` be finansų zonos (`tools/offsite_export.py`, kas sekmadienį per W4) |
| Inventorius (`tools/inventory.py`) | Implemented | Patikra prieš ir po pakeitimų: ar niekas nedingo |
| Naudos vertinimas (`08_EVALUATIONS/value_log.jsonl`) | Testuojama | Pirmas sekmadienis 2026-12-20 |
| `risk_engine.py` | Archyvuota 2026-12-18 | Pakeistas `portfolio.py`; kodas ir testai `archyvas/2026-12-18/` |

## Aplinkos galimybės
| Galimybė | Būsena | Įrodymas |
|---|---|---|
| Suplanuotos užduotys debesyje be Mac | Veikia | run_log nuo 2026-11-22 |
| Projekto failai iš suplanuotų užduočių | Veikia | run_log |
| WebSearch / WebFetch | Veikia | ataskaitos |
| Tiesioginis HTTP į API (ECB, SEC, FRED) | Užblokuota | 403 |
| Google Calendar | Tik skaitymas | W1 kviečia tik `list_events` |
| Gmail, Drive, Apple Reminders | Neprijungta | – |
| Roberto Mac | Išjungta (2026-11-22) | – |
| GitHub | Privati atsarginė repozitorija `robertas-os-backup` (D6), atnaujinama kas sekmadienį per W4 | žr. `07_COST_AND_MAINTENANCE.md` 5 sk. |

## Peržiūra
2027-01-04 (T-112): kartu su Robertu peržiūrėti tylius paleidimus ir `value_log.jsonl`: ar nieko svarbaus nepraleista, ar pranešimų skaičius tinka.
