# S-014: kur yra finansinių duomenų kopijos

Patikrinta 2026-11-22 16:45 UTC. **S-014 patvirtinta 2026-11-22 ~17:01 UTC: variantas 1** (`08_DECISION_LOG.md`). Niekas neištrinta ir neperkelta.

## Įgyvendinta (2026-11-22)
- `tools/hub_search.py`: papildomai neindeksuojami `dashboard/data.json`, `dashboard/index.html`, `dashboard/command_center_app.html`, `ROBERTAS_OS_Command_Center.html`, `tests/`, `robertas-os-audit*`, `*_export_*.zip`.
- `tests/test_portfolio.py`: tikros sumos pašalintos; laukiamos reikšmės skaičiuojamos iš snapshot.
- `tests/test_security_boundaries.py`: naujas testas, kad tikslios sąskaitų ir grynųjų sumos būtų tik `06_INVESTMENTS/` ir dashboardo duomenyse.
- `CLAUDE.md`, `04_SECURITY_AND_PERMISSIONS.md` suderinti.
- Neliesta: auditų failai su apytiksliais skaičiais (už ROBERTAS-OS ribų; paieška jų nebeindeksuoja), originalios ekrano nuotraukos pokalbyje, Mac indeksas.
Paieška: projekto failuose ieškota tikslių sumų (pvz. sąskaitų sumų, gautinų [€]) ir „€ / EUR“ skaičių. Sąskaitų numerių ir IBAN projekto failuose nerasta (tai tikrina ir `tests/test_security_boundaries.py`).

## A. Tikslūs asmeniniai duomenys (sumos, pozicijos, gautinos)
| # | Vieta | Kas ten | Ar mato bendra paieška (hub_search) |
|---|---|---|---|
| 1 | `06_INVESTMENTS/snapshots/2026-11-22.json` | Pirminis snapshot: sąskaitos, pozicijos, sumos, gautinos (skolininkai koduoti) | Ne (`*/06_INVESTMENTS/*` atmestas) |
| 2 | `06_INVESTMENTS/portfolio_summary.json` | Apskaičiuota suvestinė su sumomis | Ne |
| 3 | `06_INVESTMENTS/PORTFOLIO_REVIEW_2026-11-22.md` | Peržiūra su sumomis | Ne |
| 4 | `06_INVESTMENTS/decisions.json`, `fi_config.template.json` | Gautinos [€], VFA dalis, FI prielaidos | Ne |
| 4a | `06_INVESTMENTS/account_updates.json` (nuo 2026-11-23) | Sąskaitų vertės, dienos pokytis ir P/L iš Roberto programėlės | Ne |
| 5 | `dashboard/data.json` | Visa suvestinė Command Centeriui | Ne (nuo 2026-11-22) |
| 6 | `dashboard/index.html` | Ta pati suvestinė įterpta į puslapį | Ne (nuo 2026-11-22) |
| 7 | `ROBERTAS_OS_Command_Center.html` (projekto šaknyje) | `index.html` kopija | Ne (nuo 2026-11-22) |
| 8 | ~~`tests/test_portfolio.py`~~ | Sumos pašalintos 2026-11-22 | – |

## B. Apytiksliai skaičiai (pvz. „~[€] portfelis“, „~[€] grynųjų“)
`robertas-os-audit/` (00, 01, 08, 09, `_calculations/fi_scenarios.py`), `robertas-os-audit_export_2026-11-21.zip`, `robertas-os-audit-2/…AUDITAS…md`, `09_CHATGPT_HANDOVER.md`. Bendra paieška juos mato.
`ROBERTAS-OS_export_2026-11-22.zip` tikslių sumų neturi (patikrinta).

## C. Už projekto failų ribų
| Vieta | Kas ten | Pastaba |
|---|---|---|
| Command Center puslapis (claude.ai artifact `95qT…`) | Pats sumų nesaugo, bet atidarius **skaito ir rodo** `dashboard/data.json` | Privatus, matai tik tu |
| To puslapio duomenų bazė (`decisions/ips`) | IPS variantas, būtinos mėnesio išlaidos, reakcija į nuosmukį | Privatus |
| Pirminis pokalbis su Swedbank / Revolut ekrano nuotraukomis | Originalios nuotraukos | claude.ai pokalbio istorija |
| Mac: `~/hub/work.sqlite` | Desktop ir Downloads paieškos indeksas (ne ROBERTAS OS failai); ~550 failų su IBAN, ištraukos paslėptos | Lieka Mac, kol ištrinsi pats |
| Mac: atsisiųstos kopijos | **Nepatikrinta.** Jei buvai atsisiuntęs `ROBERTAS_OS_Command_Center.html` ar ZIP, kopija gali būti Downloads | Netikrinau sąmoningai, nes nori atšaukti prieigą |

## Variantai (pasirinktas 1)
**Variantas 1 (rekomenduoju): laikyti projekte, bet vienoje vietoje.**
1. Vienintelis tikslių sumų šaltinis: `06_INVESTMENTS/`.
2. `hub_search` papildomai atmesti `dashboard/data.json`, `dashboard/index.html`, `ROBERTAS_OS_Command_Center.html`, `tests/`, `robertas-os-audit*` (vienas pakeitimas `DEFAULT_EXCLUDE`).
3. `tests/test_portfolio.py` tikras sumas pakeisti sintetinėmis.
4. Saugumo testas tikrina ir turinį: tikslios EUR sumos leidžiamos tik `06_INVESTMENTS/` ir dashboardo failuose.
Laikas: ~30 min. Claude. Rizika: maža, viskas atstatoma.

**Variantas 2: grąžinti S-005 „Z2 tik Mac“.** Reikėtų pašalinti 8 A grupės kopijas iš projekto, o Command Center investicijų skiltis liktų tuščia. Tam reikia tavo aiškaus leidimo trinti.

Kol nepasirinksi, naujų Z2 kopijų nekuriama (`CLAUDE.md`).

## Atsarginės kopijos (2026-12-17)
`/mnt/project-files/backups/` (daily, weekly, monthly ZIP ir manifestai) turi tas pačias Z2 sumas kaip `06_INVESTMENTS/` ir dashboardas. Vieta už `ROBERTAS-OS` ribų, `hub_search` jos neindeksuoja, niekur nesiunčiama. Off-site kopija tik su Roberto sprendimu.
