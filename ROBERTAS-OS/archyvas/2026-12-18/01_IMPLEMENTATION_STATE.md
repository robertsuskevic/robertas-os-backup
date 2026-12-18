# 01. Įgyvendinimo būsena

> **2026-12-17 · Refinement Phase (Robertas patvirtino P0).** Žemiau esanti lentelė yra 2026-11-24 istorija; tikroji šiandienos būsena: `07_AUTOMATIONS/status_board.json` (Command Center → Sistema). P0 įgyvendinta 12-17: atsarginės kopijos `tools/backup.py` (kasdien per W1, `/mnt/project-files/backups/`), kasdienis 0–3 įvertis pakeistas sekmadienio 📊 klausimu (`08_EVALUATIONS/value_log.jsonl`), ≤3 🔴 taisyklė ir pavadinimų higiena (`_COMMON_RULES.md` 14, `tests/test_tasks_hygiene.py`), Radar pasenę/dubliuoti signalai (`radar.py`), 💭 trys klausimai ir „🌿 Noriu išbandyti“. Testai 95/95. Kas laukia sprendimo: `08_DECISION_LOG.md` 2026-12-17.

Atnaujinta: 2026-11-24 07:10 UTC (naujų funkcijų kūrimas sustabdytas; 14 d. realaus naudojimo testas 2026-11-23–2026-12-06)

**Statusų taisyklė:** „veikia“ rašoma tik tada, kai patikrintas ataskaitos turinys. Užduoties „SUCCEEDED“ reiškia tik, kad sesija paleista. **Testuojama** = suplanuota ir paleidžiama, turinys netikrintas.

## Aplinkos galimybės (patikrinta 2026-11-21)
| Galimybė | Būsena | Įrodymas |
|---|---|---|
| Claude cloud scheduled tasks (veikia be Mac) | **Patikrinta: veikia debesyje be Mac.** W0 2026-11-22 08:00 UTC: failai pasiekiami, testai 31/31, paieška veikia, run_log įrašytas | `trig_015xMsm9…` |
| Push pranešimai iš suplanuotų užduočių | Palaikoma kaip parinktis kuriant užduotį; nepatikrinta | – |
| Ar nauja suplanuota sesija mato projekto failus (`/mnt/project-files/`) | **Taip** (W0) | run_log W0_VERIFY |
| WebSearch / WebFetch debesyje | **Veikia** (7 paieškos, 6 puslapių skaitymai; 1 šaltinio klaida, 2 sutrumpinti) | `08_EVALUATIONS/sample_runs/` |
| Tiesioginis HTTP iš debesies konteinerio (ECB, SEC, FRED API) | **Užblokuota** tinklo politikos (403) | curl testas |
| Connectoriai (kalendorius, el. paštas, Drive) | **Google Calendar: W1 skaito tikrus įvykius** (patikrinta 11-23 ir 11-24, kviestas tik `list_events`). Gmail ir Drive atidėti iki 12-07. Apple Reminders/Notes debesies connectoriaus nėra | run_log, W1_14D_TEST.md |
| Python 3.13 + pytest debesyje | Veikia | 29/29 testų |
| Roberto Mac (MacBook Pro) | Įrenginio naudojimas šiam projektui **išjungtas** (Robertas, 2026-11-22 ~16:57 UTC); aplankų prieigos nebėra | list_devices atsakymas |
| Claude Desktop (Cowork) scheduled tasks | Nepatikrinta; veiktų tik kai Mac įjungtas | – |
| GitHub repozitorija | Nėra prijungtos (ir nereikia 1 etape) | – |

## Komponentų būsena
| Komponentas | Būsena | Pastaba |
|---|---|---|
| Darbo erdvė `/ROBERTAS-OS/` ir 12 privalomų failų | Implemented | |
| Command Center Investicijų ekranas v2 (`invest_view.py`: situacija, pokyčiai, IPS matuokliai, cooling-off, siūlomi žingsniai) | **Tested** (vienetų testai + naršyklės patikra 2026-11-23) | Dienos pokytis tik kai Robertas pateikia programėlės skaičius |
| W13 Investicijų sargas (`invest_agent.py`: portfelio įvertis pagal indeksus, įspėjimų taisyklės, nekartojimas) | **Testuojama** (suplanuota An–Št 06:23 nuo 2026-11-28; iki tol Pr–Pn 23:17 nuo 2026-11-23; vienetų testai praeina) | Įvertis, ne fondų NAV. 2026-11-26: + `daily_plan.py` (dienos sprendimas, kategorija kiekvienai pozicijai, naujų pinigų planas; 7 testai), Command Center „Šiandienos planas“ |
| `risk_engine.py` (koncentracija, sektoriai, valiutos, regionai, look-through, grynieji, spekuliatyvi dalis, likvidumas, nuosmukis, TWR, stresai, ribos, pokyčiai) | **Tested** (sintetiniai duomenys) | Laukia realių duomenų |
| `fi_model.py` (realios grąžos, mokesčiai, fees, infliacija, gautinos pagal tikimybę, FI matrica €6k/8k/10k × 3/3,5/4 % × pilna/dalinė/verslo) | **Tested** | 7 testai |
| `registry.py` (dublikatai, heartbeat, sveikatos būsena) | **Tested** | |
| W1 Rytinis briefas (+W2 pirmadienį, +W3 penktadienį) | **Testuojama** (suplanuota d. d. 06:52) | 11-23 ir 11-24 atėjo laiku su kalendoriumi; formatas pertvarkomas atskiroje temoje |
| W4 Savaitės investicijų intelektas | **Testuojama** (1 suplanuotas paleidimas 2026-11-22 17:48 įvyko ir pristatė ataskaitą) | Turinio kokybė netikrinta; vienas paleidimas nėra patikimumas |
| W5 Radar | **Testuojama** (pirmas suplanuotas paleidimas 11-25) | Iki šiol tik rankinis paleidimas: 4 karjeros signalai, 0 VFA, 0 futbolo, 0 AI. v2 (11-24): Roberto įvertinimai Command Center, rinkų žemėlapis, `radar.py`; promptas atnaujintas, realiai dar nepaleistas |
| Command Center (2026-11-24 valymas) | **Tested** (naršyklės patikra telefone ir kompiuteryje) | Įspėjimai tik dėl tikrų klaidų; techninės detalės suskleistos; bandomieji radiniai nerodomi |
| W6 Mėnesinė portfelio peržiūra | **Testuojama** (vykdoma W4 užduotyje pirmą mėnesio sekmadienį) | Pirmas paleidimas 2026-12-06 |
| Sprendimų žurnalas, delegavimo monitorius | Implemented | Pokalbio workflow, be formų |
| IPS juodraštis | Implemented (juodraštis) | Ribos nepatvirtintos |
| Portfelio onboarding instrukcija | Implemented | Laukia Roberto eksporto |
| NotebookLM futbolo žinių pilotas | Proposed | 2 etapas |
| Google Calendar (tik skaitymas) | **Testuojama** | W1 skaito įvykius (2/2 paleidimų); rašymo įrankiai Roberto nustatyti „Never allow“ |
| Vienas darbų sąrašas (`01_EXECUTIVE_OFFICE/tasks.md`) | Implemented | Užduotys per pokalbį; Apple Reminders be sinchronizacijos |
| Karjeros rinkų vertinimas | Proposed (tyrimas vyksta) | Atskira tema „Rank international coaching markets 2027–2029“ |
| Trenerio skaitykla (02 First Team, `05_FOOTBALL/skaitykla.json`) | Implemented | 14 patikrintų straipsnių 2026-11-23; W14 sk. 20:13 Testuojama (patvirtinta 11-23) |
| VFA integracija | Blocked | Reikia atskiro read-only audito ir sprendimo D-04 |

## Kas suplanuota (testuojama, ne „veikia“)
W1 (d. d. 06:52), W4 (sk. 17:47), W5 (tr. 11:41) suplanuoti debesyje nuo 2026-11-22. 14 d. testas: `08_EVALUATIONS/W1_14D_TEST.md`. **Operational** nėra nė vienas.

**Finansiniai duomenys (Z2):** S-014 patvirtinta 2026-11-22 (variantas 1): sumos tik `06_INVESTMENTS/` ir dashboardo duomenyse, bendra paieška jų nemato. Visų kopijų sąrašas: `04_SECURITY_S014_FINANSU_KOPIJOS.md`. Žr. `03_ACTIVATION_AND_CONFIGURATION.md`.
