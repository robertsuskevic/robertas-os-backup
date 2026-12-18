# Command Center (MVP, 2026-11-22)

Stebėjimo langas, ne administravimo sistema. Vienas failas `index.html`, be duomenų bazės, be serverio, be išorinių užklausų.

## Kaip atidaryti (pagrindinė nuoroda nuo 2026-11-22)
- **https://claude.ai/artifact/95qT5CvUagwVdMdSEYe5MK**: atsidaro Chrome ar kaip atskiras langas (Chrome → ⋮ → Cast, save and share → Install page as app). Kiekvieną kartą skaito naujausią `dashboard/data.json`.
- Atsarginė kopija: `dashboard/index.html` (savarankiškas failas); šaknies kopija nebedaroma nuo 2026-12-18.

## Iš kur duomenys (tik esami failai)
| Skiltis | Šaltiniai |
|---|---|
| Tikslai (pagrindinis) | `goals.md` (6 tikslai, susietos automatizacijos ir Radar sritys), `reports/brief/`, `reports/invest/`, `findings.jsonl` |
| Executive Office | `tasks.md`, `delegation.md` (asmeniniai ir VFA atskirai pagal „Sritis“) |
| Investment Desk (pertvarkyta 2026-11-23) | snapshot + `account_updates.json` (dienos pokytis iš Roberto programėlės) → `src/robertas_os/invest_view.py`: situacija, pokyčiai ir veiksniai, IPS ribų matuokliai, 72 val. cooling-off, siūlomi žingsniai; `decisions.json` (`items`, `market`, `upcoming`, `new_money`, `holding_notes`, `daily_comment` pildo W4/W13/Claude); nuo 2026-11-26 „Šiandienos planas“ iš `src/robertas_os/daily_plan.py`, `ips_variants.json`, `reports/invest/` |
| Skaitykla (02 First Team, `#library`) | `05_FOOTBALL/skaitykla.json` (W14 arba Claude pokalbyje) |
| Opportunity Radar (v2, 2026-11-24) | `findings.jsonl` → `src/robertas_os/radar.py` (rinkos, terminai); Roberto įvertinimai Domina/Stebėti/Nedomina: `notes.triage`; `opportunity_registry.md`, `reports/radar/` |
| Sistema | `schedules.json`, `run_log.jsonl`, `01_BUSENA.md`, `07_COST_AND_MAINTENANCE.md`, pytest |

Rankiniai testai (`note` prasideda „TEST“) rodomi žurnale, bet būklės neveikia.

## Interaktyvumas (2026-11-30)
- „Šiandien“ kortelės (darbai, sekti, sprendimai, kitas įvykis) paspaudus atidaro sąrašą, ką jos skaičiuoja.
- Darbus ir perduotus darbus Robertas gali pažymėti ✓ (sąraše, darbo kortelėje arba ant numerio „Darau šiandien“). Žyma saugoma ArtifactData `notes` (`done`, `done_at`), puslapyje iškart rodoma išbraukta. Į `tasks.md`/`delegation.md` perkelia Claude (`_COMMON_RULES.md` 13 p.) per ryto briefą arba pokalbyje. Kol neperkelta, žymą galima atšaukti.

## Atnaujinimas
- **Automatiškai po kiekvieno W1/W4/W5 paleidimo** (`_COMMON_RULES.md` 9 p., patvirtinta 2026-11-22): `python3 dashboard/build_dashboard.py --no-tests --source <ID>`.
- **Kiekvieną kartą atidarius** perskaičiuojama: užduočių būsena, kitas paleidimas, šviežumas.
- **Šviežumas:** „Pasenę“, jei po paskutinio sėkmingo atnaujinimo turėjo įvykti suplanuotas paleidimas (+90 min.), bet atnaujinimo nebuvo.
- **Klaidos atveju:** `index.html` neperrašomas nauju turiniu; paliekami paskutiniai patikimi duomenys, o puslapio viršuje rodoma raudona klaidos juosta. Įrašymas atominis (niekada pusinis failas). Visi bandymai: `refresh_log.jsonl`.
- Klaidos testas: `--simulate-failure --out <kopija>` (2026-11-22 rezultatas: `test/2026-11-22_klaidos_testas.png`).

## Ko nėra (pažymėta „Neprijungta“)
Kalendorius, portfelio pozicijų detalės (`data.json` ir `index.html` turi portfelio sumas pagal S-014; bendra paieška jų nemato), realaus laiko kainos (debesyje API blokuojamos), VFA vidinės sistemos, faktinis Claude naudojimas/kaštai (nėra API).

## Failai
`build_dashboard.py` (generatorius, tik Python standartinė biblioteka) · `template.html` (dizainas) · `index.html` (sugeneruotas, neredaguoti).
