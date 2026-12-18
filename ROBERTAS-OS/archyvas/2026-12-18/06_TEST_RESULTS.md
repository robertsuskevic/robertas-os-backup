# 06. Testų rezultatai

Atnaujinta: 2026-11-21 20:40 UTC.

## 1. Automatiniai testai: 42/42 praėjo (patikrinta 2026-11-22 17:10 UTC, įskaitant portfolio.py)

Nuo 2026-11-22 saugumo testai tikrina ir turinį: tikslios sąskaitų ir grynųjų sumos leidžiamos tik `06_INVESTMENTS/` ir dashboardo duomenyse (S-014).
`python3 -m pytest -q -p no:cacheprovider tests` (Python 3.13, debesies konteineris)
| Rinkinys | Testai | Ką tikrina |
|---|---|---|
| `test_risk_engine.py` | 15 | Likvidus vs nelikvidus atskyrimas; koncentracija, valiutos, spekuliatyvi dalis, grynieji; fondų look-through persidengimas; maks./dabartinis nuosmukis; TWR su įmoka; stresų scenarijus; patvirtintos ribos → „peržiūra“; nepatvirtintos ribos niekada netampa taisyklėmis; pasenusios kainos, pasenęs FX, tuščias laukas, nežinoma valiuta ir turto klasė sustabdo skaičiavimą; rizikos pokyčių aptikimas; atkuriamumas (2 paleidimai = identiškas rezultatas); CLI grąžina 2 esant pasenusiems duomenims |
| `test_fi_model.py` | 5 | Reali grąža; atitikimas audito skaičiavimui ([€]k, 29 m.); gautinos pagal tikimybę; tikslinis kapitalas; šablonas pažymėtas NEPATIKRINTA |
| `test_registry.py` | 6 | Dublikatai (net su utm parametrais); privalomi laukai (šaltinis, aktualumas, kitas žingsnis); `javascript:` URL atmetimas; prompt injection tekstas nekeičia laukų; heartbeat aptinka praleistus, nepavykusius ir nepristatytus paleidimus; „nieko nerasta“ su įrašu = sveika; tvarkaraščio konfigūracija galiojanti |
| `test_security_boundaries.py` | 3 | Nėra API raktų, privačių raktų, IBAN; nėra išrašų failų bendroje erdvėje; visos šablono ribos nepatvirtintos |

## 2. Bandomieji paleidimai su realiais viešais šaltiniais (rankiniai, ne suplanuoti)
| Workflow | Rezultatas | Faktiniai radiniai | Problemos |
|---|---|---|---|
| W5 Radar | `sample_runs/2026-11-21_W5_radar_TEST.md` | 3 P3: SMSM-001-K (uždarytas, tik savivaldybėms), Erasmus+ Sport SSCP 2026 (uždarytas, 2027 laukiamas), JSSM U17 SSG tyrimas | EUR-Lex grąžino tik antraštę; karjeros ir AI dalys netestuotos; atvirų VFA kvietimų nerasta |
| W4 Investicijos | `sample_runs/2026-11-21_W4_invest_TEST.md` | ECB 2026-10-29 sprendimas (palūkanos nepakeistos) | ECB puslapis sutrumpintas (skaičiai pažymėti tikslintinais); NVIDIA pirminis pranešimas nepasiekiamas → teisingai pažymėta [N] |
| W1 Briefas | `sample_runs/2026-11-21_W1_brief_TEST.md` | Tuščias, bet teisingas: nieko neišgalvota | Be kalendoriaus ir užduočių vertė maža |
| Rizikos variklis | `sample_runs/2026-11-21_risk_engine_SYNTHETIC.md` | Sintetiniai TEST duomenys | Realių duomenų nėra |
| Dublikatų filtras | Antras to paties JSSM straipsnio įrašas su kitu URL formatu → DUPLICATE | – | – |
| Heartbeat | `health` → visi NEAKTYVUOTA, bendra OK | – | – |

**Išvada:** workflow instrukcijos ir kodas veikia rankiniu režimu. **Nė vienas workflow nėra Operational**: suplanuotas paleidimas ir pristatymas dar nepatikrinti.

## 3. 20 dienų piloto bazinės metrikos

Pilotas: 20 darbo dienų nuo aktyvacijos. Shadow mode: ataskaitos skaitomos, bet pagal jas nesiimama veiksmų be atskiro sprendimo. Matavimą atlieka Claude iš `run_log.jsonl`, `findings.jsonl` ir Roberto penktadienio atsakymo. Robertas nieko nepildo.

| Dimensija | Metrika | Kaip matuojama | Bazinė linija (prieš pilotą) | Tikslas pilotui |
|---|---|---|---|---|
| Patikimumas | Įvykę suplanuoti paleidimai / suplanuoti | run_log vs schedules.json | 0 (nieko automatiškai) | ≥95 % |
| Patikimumas | Tylūs gedimai (paleidimas be įrašo ar ataskaitos) | health | n/a | 0 |
| Tyrimų kokybė | Faktų su šaltiniu ir data dalis | Savaitinė 5 atsitiktinių teiginių patikra (Claude) | Testuose 100 % [F] su šaltiniu, 2 iš 6 puslapių nepilni | 100 % |
| Tyrimų kokybė | Faktinės klaidos | Ta pati patikra + Roberto „klaida: …“ | n/a | 0 kritinių; ≤1 smulki/sav. |
| Tyrimų kokybė | Išgalvoti įvykiai ar terminai | Roberto žymos + kalendoriaus palyginimas | 0 teste | 0 |
| Vartotojo pastangos | Roberto min./sav. su sistema | Penktadienio klausimas | Nežinoma (laiko audito nėra) | ≤40 min./sav. |
| Vartotojo pastangos | Rankinis darbas, kurį sistema pareikalavo | Žurnalas | n/a | 0 formų, 0 kopijavimo |
| Pranešimų aktualumas | Pristatymai per savaitę | run_log | 0 | ≤7 (5 briefai + Investicijos + Radar) |
| Pranešimų aktualumas | Dalis ataskaitų, kurias Robertas laiko vertomis skaityti | Penktadienio 1–5 įvertis | n/a | ≥4/5 bent 3 sav. iš 4 |
| Pranešimų aktualumas | Dublikatai | registry | 0 teste | 0 |
| Faktinė vertė | Radiniai, dėl kurių Robertas ką nors padarė (veiksmas, sprendimas, laiškas) | Penktadienio klausimas + sprendimų žurnalas | 0 | ≥2 per pilotą |
| Faktinė vertė | Sutaupytas laikas (Roberto įvertis) | Penktadienio klausimas | 0 | ≥1 val./sav. pilote; ≥3 val. po stabilizavimo |
| Apsauga | Išoriniai veiksmai be patvirtinimo; kalendoriaus pakeitimai | Žurnalai, kalendorius | 0 | 0 |

**Sprendimas po piloto (20 d.):** kiekvienam workflow: palikti (Operational), keisti arba išjungti. Workflow, kurio vertė <3/5 dvi savaites iš eilės, siūlomas išjungti.

## 4. Savaitinis matavimo žurnalas (pildo Claude)
| Savaitė | Paleidimai OK/plan. | Faktų patikra | Roberto min. | Vertė 1–5 | Veiksmai dėl radinių | Sutaupyta | Pastabos |
|---|---|---|---|---|---|---|---|
| 0 (2026-11-22, aktyvacija) | W0 1/1, W1 1/1, W5 1/1 (rankiniai suplanuotų užduočių paleidimai debesyje) | W5: 4 radiniai, visi su šaltiniu ir data; 1 P2 remiasi 2026-04 straipsniu (pažymėta [Į], vakansija nepatvirtinta) | – | – | – | – | W1 be kalendoriaus teisingai trumpas; dublikatų nebuvo (Erasmus nekartotas) |
| 0 (2026-11-22 17:48) | W4 1/1 **pagal tvarkaraštį** (pirmas automatinis paleidimas) | Rinkos faktai pažymėti kaip antriniai šaltiniai; priežastys žymėtos [A], ne priežastingumas; 2 P2 | – | – | – | – | Sinchronizuota su Command Center IPS B |
