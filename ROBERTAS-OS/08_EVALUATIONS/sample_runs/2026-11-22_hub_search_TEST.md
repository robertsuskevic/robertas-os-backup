# hub_search bandymas · 2026-11-22 (TEST)

Šaltinis: projekto aplankas `/mnt/project-files/` (ROBERTAS-OS + robertas-os-audit). Tik skaitymas, indeksas laikinas (scratchpad), niekas nekopijuota į kitą debesį.
Įrankis: `ROBERTAS-OS/tools/hub_search.py` (Python standartinė biblioteka, SQLite FTS5, diakritikai ignoruojami).

## Rezultatai
- Indeksuota 93 failai per 1,4 s (pirmas paleidimas 10,2 s dėl tinklo disko); 4 praleisti (ne tekstas); 28 atmesti pagal saugumo taisykles (06_INVESTMENTS, uploads, cache).
- Indekso dydis 1,4 MB.
- Užklausos atsako per 1–4 ms; rezultatas = kelias + ištrauka.

| Užklausa | Pirmas rezultatas | Teisingas? |
|---|---|---|
| VFA finansavimo kvietimas | robertas-os-audit/10_VFA_BUSINESS_INTELLIGENCE.md | Taip |
| Supabase RLS | robertas-os-audit/15_SECURITY_AND_GOVERNANCE.md | Taip |
| IPS ribos | robertas-os-audit/09_PORTFOLIO_RISK_FRAMEWORK.md | Taip |
| Google Calendar rašymo įrankiai | ROBERTAS-OS/08_DECISION_LOG.md | Taip |
| paraiska terminas (be diakritikų) | sample_runs/2026-11-21_W5_radar_TEST.md („paraišką“) | Taip |
| vienas darbų sąrašas Apple Reminders | ROBERTAS-OS/01_IMPLEMENTATION_STATE.md | Taip |
| UEFA PRO licencija | 04_CAREER/rinku_prioritetai_2027-2029.md | Taip |
| trenerio karjera Skandinavija | 0 rezultatų | Teisinga (tokio žodžio dokumentuose nėra) |

## Rasti trūkumai
1. **Draudžiamų kelių sąrašo nepakanka.** `06_INVESTMENTS/` atmestas, bet portfelio sumos pateko per `dashboard/data.json`. Išvada: Mac bandymui naudoti tik **leidžiamų aplankų sąrašą** (whitelist), ne draudžiamų.
2. Pirmoje versijoje šablonas `*personal*` atmetė ir nejautrų `02_PERSONAL_OPERATING_MODEL.md`; pataisyta į `*personalas*`, `*personnel*`.
3. Prefiksų paieška duoda triukšmo („pro“ → „productivity“).
4. Sinonimų nėra: „Skandinavija“ nerado „Norvegija“. Semantinę dalį daro Claude, ne indeksas.
