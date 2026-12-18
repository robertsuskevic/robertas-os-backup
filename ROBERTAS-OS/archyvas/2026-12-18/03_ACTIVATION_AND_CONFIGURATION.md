# 03. Aktyvacija, konfigūracija ir išjungimas

Atnaujinta: 2026-11-22.

## 1. Kas patikrinta šioje aplinkoje
| Galimybė | Faktas | Įrodymas |
|---|---|---|
| Claude debesies suplanuotos užduotys | **Kūrimas veikia** iš šio projekto (2026-11-22 sukurta vienkartinė W0 užduotis) | Užduotis `trig_015xMsm9…`, būsena CREATED |
| Ar paleidžiama be Mac | **Taip.** W0 paleista 2026-11-22 08:00:35 UTC Anthropic debesyje (atskira sesija, ne Mac), baigta per ~20 s, statusas SUCCEEDED | run_log `W0_VERIFY` |
| Kur atsiranda rezultatas | Kiekvienas paleidimas sukuria **naują temą (thread) šiame projekte** ir naudoja projekto nustatymus | Sistemos atsakymas kuriant užduotį |
| Ar paleidimas mato projekto failus | **Taip.** Paleidimas perskaitė katalogą, paleido testus (31/31), atliko WebSearch ir įrašė run_log | run_log `W0_VERIFY` |
| Connectoriai suplanuotose užduotyse | Iš šios sesijos connectorių perduoti negalima. Paleidimai naudoja **projekto nustatymus**, todėl Google Calendar turi būti prijungtas Roberto paskyroje / projekte | Sistemos įspėjimas kuriant užduotį |
| Google Calendar connectorius | Yra kataloge, neprijungtas. Turi ir rašymo įrankius (`create_event`, `delete_event`, `respond_to_event`) | Connectorių katalogo paieška |
| Apple Reminders / Apple Notes | **Debesies connectoriaus nėra.** Mac programas galima valdyti tik kai Mac įjungtas (computer use), todėl suplanuotoms užduotims netinka | Katalogo paieška; įrenginio informacija |
| Claude Desktop (Cowork) užduotys | Veiktų tik kai Mac įjungtas; nenaudojama | – |
| Tiesioginis HTTP į ECB/SEC/FRED API iš debesies | Užblokuota tinklo politikos; naudojama WebSearch/WebFetch | curl 403 |

## 2. Aktyvacija: ATLIKTA 2026-11-22 10:30 Vilniaus laiku

Sukurta: W1 `trig_01UDjQiHyDkMa35KP8huPoyk`, W4 `trig_013wcQep1TVwJb5QrACiPToH`, W5 `trig_01GckG2dtDbTexHHPTFFmSjp`. W1 ir W5 paleisti po kartą rankiniu būdu; W4 pirmą kartą paleidžiamas pagal tvarkaraštį 2026-11-22 17:47.

**Patikrinti apribojimai:** (a) kiekvienas paleidimas = nauja tema projekte, pranešimai pagal projekto nustatymus (užduoties push nustatymas gali būti netaikomas); (b) Claude gali užduotį išjungti, bet **vėl įjungti gali tik Robertas** claude.ai naršyklėje; (c) užduoties teksto keisti negalima, tik ištrinti ir sukurti iš naujo (instrukcijos laikomos failuose, todėl to beveik nereikia); (d) connectoriai (pvz., Google Calendar) į šias užduotis iš Claude sesijos neperduodami: prijungus kalendorių, W1 užduotį reikės pridėti connectorių claude.ai suplanuotų užduočių lange arba Claude ją sukurs iš naujo iš sesijos, kuri turi kalendorių.

### Pradinė instrukcija (istorinė)
1. Parašyti šioje temoje **„aktyvuok“**.

Tai viskas. Claude tada:
- sukuria 3 suplanuotas užduotis (nauja sesija kiekvienam paleidimui, push pranešimai įjungti):
  - `ROS W1 Rytinis briefas` · darbo dienomis 06:52 Vilniaus laiku (`CRON_TZ=Europe/Vilnius 52 6 * * 1-5`)
  - `ROS W4 Investicijos` · sekmadienį 17:47 (`47 17 * * 0`)
  - `ROS W5 Radar` · trečiadienį 11:41 (`41 11 * * 3`)
- kiekvieną paleidžia vieną kartą iškart ir patikrina rezultatą bei run_log;
- pažymi pilotą pradėtu (20 darbo dienų, shadow mode).

## 3. Pasirinktina konfigūracija (kai patogu)
| Žingsnis | Laikas | Nauda | Rizika ir kaip ją valdome |
|---|---|---|---|
| **Google Calendar prijungimas** (claude.ai → Settings → Connectors → Google Calendar → Connect) | 2 min. | Briefas mato realius įvykius, konfliktus, perkrautas dienas, pasiruošimo trūkumą | Connectorius turi rašymo įrankius. Tame pačiame lange nustatyti `create_event`, `delete_event`, `respond_to_event` (ir kitus keičiančius) į **neleidžiama / reikia patvirtinimo**. Be to, W1 instrukcija leidžia tik skaitymo įrankius |
| **Portfelio eksportas** (`06_INVESTMENTS/PORTFOLIO_ONBOARDING.md`) | 45–60 min. vieną kartą | Atrakina W6 ir portfelio-specifinę W4 dalį | Failai lieka Mac; jokių prisijungimo duomenų |
| Apple Reminders | 0 min. | – | Integracijos nėra. Darbo užduotis sakyk Claude (tekstu ar balsu) → `01_EXECUTIVE_OFFICE/tasks.md`. Reminders palik tik asmeniniams žadintuvams |

## 4. Pranešimų konsolidavimas
- Iš viso ≤7 pristatymų per savaitę: 5 briefai (pirmadienį + savaitės planas, penktadienį + apžvalga), 1 Investicijos, 1 Radar (vieningas: VFA, futbolas, karjera, AI).
- P3 niekada nesiunčiami atskirai. P1 rodomas kitame briefe pirmoje eilutėje; atskiras pranešimas tik jei terminas ≤72 val.
- W6 mėnesinė peržiūra neturi tvarkaraščio, kol nėra patvirtintų duomenų; po to pirmą mėnesio sekmadienį **įjungiama vietoje** tos savaitės W4 (ne papildomai).
- Jei briefas be naujienų: 3 eilutės.

## 5. Išjungimas ir atstatymas (rollback)
| Situacija | Ką daryti | Poveikis |
|---|---|---|
| Sustabdyti viską | Parašyti **„sustabdyk viską“** → Claude išjungia visas `ROS` užduotis (išlieka; vėl įjungti gali Robertas claude.ai naršyklėje) | Iškart; duomenys ir failai nepaliečiami |
| Sustabdyti vieną workflow | „sustabdyk Radar“ (ar kitą) | Kiti veikia |
| Pašalinti visam laikui | „ištrink ROS užduotis“ → Claude ištrina užduotis | Failai lieka |
| Be Claude pagalbos | claude.ai suplanuotų užduočių sąraše išjungti `ROS …` užduotis arba projekto nustatymuose išjungti suplanuotas užduotis | Iškart |
| Atjungti kalendorių | claude.ai → Settings → Connectors → Google Calendar → Disconnect | Briefas toliau veikia be kalendoriaus |
| Grąžinti ankstesnę versiją | Išskleisti `ROBERTAS-OS_export_2026-11-22.zip` | Grąžinamos instrukcijos, kodas, testai |

## 6. Konfigūracijos failai
`07_AUTOMATIONS/schedules.json` (tvarkaraščiai) · `07_AUTOMATIONS/prompts/` (instrukcijos) · `06_INVESTMENTS/ips_limits.template.json` (ribos, visos nepatvirtintos) · `06_INVESTMENTS/fi_config.template.json` (FI prielaidos).
