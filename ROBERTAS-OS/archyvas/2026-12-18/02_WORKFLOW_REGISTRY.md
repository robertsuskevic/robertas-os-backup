# 02. Workflow registras

Atnaujinta 2026-11-22 16:40 UTC. **Testuojama** = užduotis suplanuota ir paleidžiama, bet ataskaitų turinys dar nepatikrintas. Užduoties būsena „SUCCEEDED“ reiškia tik, kad sesija paleista. **Operational** niekas nėra.

| ID | Pavadinimas | Produktas | Kada (Vilnius) | Vykdymas | Įvestys | Išvestis | Autonomija | Savininkas | Būsena |
|---|---|---|---|---|---|---|---|---|---|
| W1 | Rytinis vadovo briefas | CORE | Pr–Pn 06:52 | Cloud scheduled task | priorities, delegation, decision_journal, findings, run_log; vėliau kalendorius | `reports/brief/`, push | L2 | Claude | Testuojama (suplanuota nuo 11-22; Google Calendar užduočiai dar neprijungtas; turinys netikrintas) |
| W2 | Savaitės planas (≤5 prioritetai, ko nedaryti, ką deleguoti) | CORE | Pirmadienio W1 priedas | Kartu su W1 | tas pats + Roberto 2 min. atsakymas | Pasiūlymas; priorities.md po patvirtinimo | L1 | Claude | Implemented (dar nė karto nevyko) |
| W3 | Penktadienio apžvalga | CORE | Penktadienio W1 priedas | Kartu su W1 | tas pats | Trumpa apžvalga + 1 klausimas | L1 | Claude | Implemented (dar nė karto nevyko) |
| W4 | Sekmadienio savaitės apžvalga (≤150 ž.) + Savaitės investicijų intelektas | CORE + INVEST | Sk 17:47 | Cloud scheduled task | watchlist.json, IPS, vieši pirminiai šaltiniai | `reports/invest/`, push | L2 | Claude | Testuojama (1 suplanuotas paleidimas 11-22; turinio kokybė netikrinta) |
| W5 | Radar (VFA, futbolas, karjera, AI) | RADAR | Tr 11:41 | Cloud scheduled task | vieši oficialūs šaltiniai | `reports/radar/`, findings.jsonl | L2 | Claude | Testuojama (pirmas suplanuotas paleidimas 11-25; iki šiol tik rankinis) |
| W6 | Mėnesinė portfelio peržiūra | INVEST | 1-asis mėn. sekmadienis | Lokaliai Mac | Lokalus eksportas + risk_engine | Lokali ataskaita | L0+L1 | Claude + Robertas (eksportas) | Blocked |
| W7 | Sprendimų žurnalas | CORE | Pagal pokalbį | Pokalbis | Roberto žodžiai | decision_journal.md | L1 (patvirtinama) | Claude | Implemented |
| W8 | Delegavimo monitorius | CORE | W1 metu | Kartu su W1 | delegation.md | Tik išimtys | L0 | Claude | Implemented |
| W9 | Investicinis memo (komitetas) | INVEST | Pagal poreikį | Pokalbis + ChatGPT antra nuomonė | 05 spec 7 sk. šablonas | Memo | L1 | Robertas sprendžia | Implemented (šablonas) |
| W10 | FI scenarijai | INVEST | Ketvirtį | Pokalbis + fi_model.py | fi_config.json | Scenarijų lentelė | L0 | Claude | Tested (iliustraciniai duomenys) |
| W11 | Sistemos būklė (heartbeat) | Visi | W1 eilutė | registry health | run_log.jsonl | 1 eilutė briefe | L0 | Claude | Tested |
| W12 | Futbolo žinių bazė (NotebookLM) | RADAR | – | NotebookLM | Autorizuota nejautri medžiaga | – | – | Robertas | Proposed |
| W13 | Investicijų sargas (kasdienis portfelio įvertis ir įspėjimai) | INVEST | An–Št 06:23 | Cloud scheduled task | market_moves.json (vieši šaltiniai), snapshot, account_updates, IPS | Command Center Investicijos → „Šiandienos planas“ (`daily_plan.py`); kasdien trumpa žinutė su dienos sprendimu ir veiksmais (nuo 2026-11-26) | L2 | Claude | Testuojama (patvirtinta 2026-11-23) |
| W14 | Trenerio skaitykla (2–4 verti futbolo straipsniai) | RADAR | Sk 20:13 | Cloud scheduled task | vieši taktikos ir trenerystės šaltiniai | `05_FOOTBALL/skaitykla.json` → Command Center 02 First Team, trumpa žinutė | L2 | Claude | Testuojama (patvirtinta 2026-11-23; pirmas paleidimas 11-29) |

**Pranešimų ritmas po aktyvacijos:** 5 trumpi briefai + 1 investicijų + 1 Radar per savaitę. Atskiras pranešimas tik P1. Antras Radar slotas ir išimtiniai įspėjimai įjungiami tik jei pilotas parodys poreikį.

**Kodėl sujungta:** savaitės planas ir apžvalga yra W1 priedai, ne atskiri pranešimai; delegavimas ir sprendimų peržiūros patenka į W1. Tai sumažina pranešimų skaičių nuo 9 iki 7 per savaitę.
