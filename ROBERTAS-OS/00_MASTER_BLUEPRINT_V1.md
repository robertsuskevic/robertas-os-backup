# 00. ROBERTAS OS 2.0 Master Blueprint V1

Data: 2026-11-21 · Būsena: V1, įgyvendinimo pradžia · Pagrindas: auditas `/robertas-os-audit/` (00–23) + 2026-11-21 įgyvendinimo direktyva.

## 1. Vienas sakinys
Vienas pokalbio langas (šis Claude projektas) + keli suplanuoti periodiniai paleidimai + deterministiniai skriptai + Markdown žinios. Jokių dashboardų, jokių agentų tinklų, jokių naujų prenumeratų.

## 2. Trys produktai
| Produktas | Ką daro | 1 etapo forma |
|---|---|---|
| **CORE** | Rytinis briefas, savaitės planas ir apžvalga, sprendimų žurnalas, delegavimo monitorius | W1 (su W2/W3 priedais) + pokalbio registrai `01_EXECUTIVE_OFFICE/` |
| **INVEST** | Savaitės investicijų intelektas, rizikos variklis, IPS, FI scenarijai, investicinis memo | W4 + `risk_engine.py` + `fi_model.py` + `06_INVESTMENTS/` |
| **RADAR** | VFA finansavimas, futbolo žinios, karjera, AI/tech | W5 (1×/sav., antras slotas tik jei reikės) |

Šešios funkcinės sritys (Executive Office, VFA, Futbolas, Karjera, Asmeninė, Investicijos) yra **workflow skyriai ir katalogai**, ne atskiri agentai.

## 3. Architektūra (tik tai, kas reikalinga dabar)
```
Robertas ── vienas kanalas: Claude projektas „Robertas OS“ (+ push pranešimai telefone)
   │
   ├─ Suplanuoti paleidimai (Claude cloud scheduled tasks, nauja sesija kiekvienam paleidimui)
   │     W1 Briefas d. d. 06:52 · W4 Investicijos sk. 17:47 · W5 Radar tr. 11:41   [Ready for activation]
   │     → WebSearch/WebFetch (vieši šaltiniai) → ataskaita reports/ → push
   │
   ├─ Deterministinis sluoksnis (Python, be tinklo): risk_engine · fi_model · registry (dublikatai + heartbeat)
   │
   ├─ Žinios (portatyvus Markdown/JSON): šis katalogas (Z0–Z1)
   │
   └─ Z2 asmeniniai finansai: tik Roberto Mac (lokalus katalogas), skriptas paleidžiamas ten
VFA platforma (Supabase/Next.js): atskira, neliečiama. Integracija tik po atskiro read-only audito.
ChatGPT: strateginis patarėjas ir antra nuomonė per 09_CHATGPT_HANDOVER.md (be tiesioginės integracijos).
```

## 4. Loginė vs fizinė struktūra
| Direktyvos loginis katalogas | Fizinė vieta dabar |
|---|---|
| 00_SYSTEM (blueprint, taisyklės, tikslai, būsena, registras) | Šakniniai `00–10_*.md` + `CLAUDE.md` |
| 01_EXECUTIVE_OFFICE | `01_EXECUTIVE_OFFICE/` (prioritetai, sprendimai, delegavimas) |
| 02_VFA_STRATEGY, 03_FOOTBALL | Radar radiniai `08_EVALUATIONS/findings.jsonl`; futbolo žinių bazė: NotebookLM pilotas (2 etapas) |
| 04_CAREER | `04_CAREER/opportunity_registry.md` |
| 05_PERSONAL | Kol kas nėra patvirtintų tikslų; nekuriama tuščia |
| 06_INVESTMENTS | `06_INVESTMENTS/` (IPS juodraštis, onboarding, ribų šablonas, FI konfigūracija, watchlist) + **Z2 duomenys tik Mac** |
| 07_AUTOMATIONS | `07_AUTOMATIONS/` |
| 08_EVALUATIONS | `08_EVALUATIONS/` + `tests/` |
| 09_SECURITY | `04_SECURITY_AND_PERMISSIONS.md` |

Tušti katalogai sąmoningai nekurti: jie atsiras, kai turės turinį.

## 5. Dizaino taisyklės
1. Jei galima eliminuoti, neautomatizuoti. Jei esamas įrankis tai daro, nekurti.
2. Pertraukti tik dėl P1. P3 tik suvestinėse. Joks pranešimas „kad sistema veikia“.
3. Skaičius skaičiuoja kodas; trūkstami ar pasenę duomenys sustabdo skaičiavimą.
4. Mažiausia veikianti autonomija (L0–L2). Jokių išorinių veiksmų, jokių finansinių operacijų.
5. Kiekvienas komponentas turi savininką, gedimo aptikimą ir gali būti pašalintas nepažeidžiant kitų (žr. 07).
6. Portatyvumas: visos žinios Markdown/JSON/CSV; prompt'ai neprisirišę prie tiekėjo; pakeitus AI tiekėją lieka viskas, išskyrus tvarkaraščių konfigūraciją.

## 6. Sėkmės matai (tikslai, ne pasiekimai)
Kasdienė sąveika 5–10 min. · savaitės peržiūra 20–30 min. · techninė priežiūra ≤30 min./sav. · diegimo įsitraukimas ≤3 val./sav. · ≤[€]/mėn. · ≥3 val./sav. grynojo sutaupymo po stabilizavimo. Matuojama `06_TEST_RESULTS.md` 4 sk. (shadow mode žurnalas). Vertinimas keturiomis dimensijomis: efektyvumas, intelektas, augimas, apsauga.
