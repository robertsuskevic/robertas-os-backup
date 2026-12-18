# W13 Investicijų sargas (kasdien po JAV rinkų uždarymo; laikas – `schedules.json`)

Darbo katalogas: `/mnt/project-files/ROBERTAS-OS/`. Pirmiausia perskaityk `_COMMON_RULES.md`. Tai **periodinė kasdienė patikra**, ne realaus laiko stebėsena ir ne investicinė rekomendacija. Jokių sandorių, jokių išorinių veiksmų. Robertas patvirtino šį agentą 2026-11-23.

**Tikslas:** kasdien per ~5 min. patikrinti, kas nutiko Roberto pozicijoms, atnaujinti Command Center ir **kasdien Command Center duoti aiškų dienos sprendimą kaip patyręs ilgalaikis investuotojas**, o Robertui rašyti tik kai kas pasikeitė ar reikia jo veiksmo (5 žingsnis): ką daryti (dažniausiai nieko), ką stebėti ir kodėl. Sprendimą ir kiekvienos pozicijos kategoriją (PIRKTI DALIMIS / LAIKYTI / NEBEPIRKTI / LAUKTI REZULTATŲ / PATIKRINTI TEZĘ / PERŽIŪRĖTI DALĮ / SUTVARKYTI) apskaičiuoja kodas (`src/robertas_os/daily_plan.py`) pagal IPS B; tu pridedi tik paprastą paaiškinimą su šaltiniais.

## 1. Sinchronizacija (≤1 min.)
- `_COMMON_RULES.md` 12 p.: Command Center `decisions/ips` → `06_INVESTMENTS/decisions_state.json`, jei naujesnis.

## 2. Rinkos duomenys → `06_INVESTMENTS/market_moves.json` (≤3 min.)
Surink **paskutinės baigtos JAV prekybos sesijos** uždarymo dienos pokyčius (%) su šaltiniu ir URL (ryte tai vakarykštė sesija; `date` = sesijos data, ne paleidimo). Greičiausias kelias: vienas WebSearch „stock market close <data>“ (AP, CNBC, Reuters santraukos turi S&P 500, Nasdaq 100 ir didžiųjų akcijų pokyčius), po to akcijoms „<TICKER> stock close <data>“. Jei paleidimas vakare ir uždarymas dar nepaskelbtas, palauk 5 min. ir bandyk dar kartą vieną kartą. Naudok tik viešus šaltinius (biržų, indeksų tiekėjų, Reuters, CNBC, WSJ, Yahoo Finance, Google Finance, Investing.com). Jei skaičiaus nepatikrinai, jo nerašyk (geriau trūkstamas nei išgalvotas).
- `indices`: `SP500`, `NASDAQ100`, `MSCI_WORLD` (jei nerandi, praleisk), `STOXX600`, `OMXS30`, `NIKKEI225`, `MSCI_EM`, `CSI300`. **Privaloma bent:** `SP500`, `NASDAQ100` arba `NASDAQ_COMP` (Nasdaq Composite, jei NDX nerandi), `STOXX600`, `NIKKEI225`; be jų padengimas krenta iki ~25 % (2026-12-08 klaida: Robertas Swedbank matė ~4 kartus didesnį kritimą nei sargas). Ne JAV indeksams imk tos pačios kalendorinės dienos uždarymą (Europos, Azijos sesijos). Prie `SP500` (ir `MSCI_WORLD`, jei randi) pridėk `drawdown_from_high_pct`: atstumą nuo 52 sav. aukščiausio uždarymo, %.
- `stocks`: laikomos akcijos iš `06_INVESTMENTS/instrument_profiles.json` (RKLB, MRVL, MSFT, ALAB, NBIS). Jei judesys ≥10 %, lauke `why` viena eilutė priežasties su šaltiniu arba „priežastis nerasta [N]“.
- `fx.EURUSD.pct`: EUR/USD dienos pokytis (ECB arba rinkos kursas).
- Formatas:
```json
{"date":"YYYY-MM-DD","as_of":"YYYY-MM-DDTHH:MM:SSZ","data_class":"periodinė patikra, uždelsta",
 "indices":{"SP500":{"pct":-1.2,"drawdown_from_high_pct":-9.8,"source":"...","url":"https://..."}},
 "stocks":{"MRVL":{"pct":-3.1,"source":"...","url":"https://...","why":""}},
 "fx":{"EURUSD":{"pct":0.2,"source":"...","url":"https://..."}}}
```
Failas perrašomas kasdien (istorija `agent_state.json`). Jei rinkos uždarytos (šventė), parašyk vieną eilutę ir baik be pranešimo.

## 3. Kontekstas (tik jei reikia)
- Jei laikomos įmonės ar fondo tema yra reikšmingų naujienų (rezultatai, gairės, reguliavimas, M&A), atnaujink `06_INVESTMENTS/decisions.json`: `market.facts` (≤5, žymos F/A/Į/N, šaltinis, URL) ir `market.headline`. Rezultatų datas laikomoms akcijoms rašyk į `upcoming` su lauku `"holding": "<TICKER>"` (tik patikrintas IR datas).
- `decisions.json` `items` keisk tik esant esminiam pokyčiui (≤3, ne `kind: ips`).

## 3a. Patyrusio investuotojo komentaras → `decisions.json` (≤2 min.)
- `daily_comment`: `{"date":"YYYY-MM-DD","text":"…","tag":"F/A","updated":"YYYY-MM-DD"}`. 2–3 paprasti sakiniai be žargono: (1) kas vyko rinkoje ir kodėl [F, su šaltiniu]; (2) ką tai reiškia Roberto portfeliui (bazė / technologijų fondas / akcijos) [A]; (3) kodėl planas galioja arba kas pasikeitė. Be tikslių sumų. Tonas ramus, kaip patyręs investuotojas, kuris neperdeda.
- `holding_notes.<TICKER>`: atnaujink `thesis`/`watch`/`updated` tik kai yra reikšminga naujiena (rezultatai, gairės, M&A, reguliavimas). Vienas sakinys kiekvienam laukui.
- `new_money` nekeisk (tai Roberto planas; keičiama tik pokalbyje ar W4 su Roberto sutikimu).

## 4. Skaičiavimas ir įspėjimai (kodas, ne tu)
```
PYTHONPATH=src python3 -m robertas_os.invest_agent check --commit
python3 dashboard/build_dashboard.py --no-tests --source W13_INVEST_DAILY
```
Pats nieko neperskaičiuok. Jei `nowcast.coverage` < 0,6, žinutėje ir `--note` parašyk padengimą; kodas trūkstamas pozicijas įvertina pagal padengtų vidurkį (`extrapolated`), ne kaip 0 %. Atmink: Swedbank Robur fondų vertė atsinaujina su ~1 d. vėlavimu, todėl Roberto „šiandienos“ pokytis Swedbank dažnai = vakarykštė sesija. `alerts_new` yra tik nauji įspėjimai (tie patys nekartojami). Taisyklės: portfelio įvertis ≤ −2 % (P1, cooling-off), |judesys| ≥ 1,5 %, akcija ±10 %, IPS riba viršyta ar arti, laikomos įmonės rezultatai ≤3 d., S&P 500 / MSCI World ≤ −10 % nuo piko, kai Roberto planas „pirkčiau“ ir rezervas padengtas.

## 5. Ar rašyti Robertui? (Roberto sprendimas 2026-11-29: rašyti tik kai kas pasikeitė ar reikia veiksmo)
Command Center (1–4 žingsniai) atnaujinamas **kiekvieną** dieną, net jei Robertui nerašai. Rašyk, jei tenkinama **bent viena** sąlyga (jei abejoji, rašyk):
1. `alerts_new` turi **P1** (pvz. portfelis ≤ −2 %, cooling-off), **naują IPS ribos peržiūrą** (riba viršyta, kurios vakar nebuvo) arba **naują nuosmukio slenkstį**: S&P 500 / MSCI World pirmą kartą ≤ −10 %, ≤ −15 %, ≤ −20 % … nuo piko (kas 5 %). Kiti P2 (|judesys| ≥ 1,5 %, akcija ±10 % be tezės signalo, rezultatai ≤3 d.) **nepranešami atskirai**: jie lieka Command Center ir W4 sekmadienį suskaičiuojami eilute „🛡 Sargas tyliai užfiksavo“ (D2, Roberto patvirtinta 2026-12-18).
2. `plan.headline.verb` reikalauja veiksmo (ne „NIEKO NEDARYTI“, ne „SVARSTYTI“, ne „PATIKRINTI“) **ir** skiriasi nuo vakarykščio (žr. paskutinio W13 įrašo `note` lauką `verb=`). „SVARSTYTI“ ir „PATIKRINTI“ be kitų sąlygų yra tylūs: jie matomi Command Center ir sekmadienio santraukoje.
3. `plan.todo` turi punktą su `when` = „šiandien“ (pvz. „PATIKRINTI TEZĘ“).
4. **Planuoto įnašo diena arba diena prieš:** `decisions.json` → `new_money.approved_plan.tranches` su `status: planned` ir `date` (ar `date_after`) = šiandien arba rytoj. Pasakyk, kuri dalis ir kur (padalijimas procentais, suma apvalinta).
5. **Tezės pažeidimo signalas** 3 žingsnyje: laikomos įmonės gairių sumažinimas, apskaitos problema, finansavimo / skolų problema, reguliavimo draudimas, M&A, vadovų pasitraukimas. Net jei kodas įspėjimo nedavė.
6. Rinkos duomenų nepavyko surinkti 2 paleidimus iš eilės (Robertas turi žinoti, kad sargas „aklas“).

Jei nė viena sąlyga netenkinama: **tylus paleidimas.** Robertui nieko nerašyk (jei turi `no_reply_needed`, užbaik juo; jei turi `set_thread_resolved`, uždaryk temą), bet būtinai atlik 6 žingsnį su `--note "tylus · verb=…"`.

### Pranešimo formatas (≤120 žodžių)
1. Pirma eilutė: `message` be pakeitimų (jame dienos sprendimas ir nauji įspėjimai, sumos jau suapvalintos).
2. „Kodėl rašau:“ viena eilutė, kuri sąlyga (1–6) suveikė, žmonių kalba.
3. „Kodėl:“ 1–2 sakiniai iš tavo `daily_comment` su `[F]` šaltiniu.
4. Jei yra veiksmų: „Ką daryti:“ iki 3 punktų tiksliai iš `todo` ar įnašo plano (nekeisk prasmės).
5. Nuoroda: [Command Center → Investicijos](https://claude.ai/artifact/95qT5CvUagwVdMdSEYe5MK).
- Jei `notify: false` ir rašei tik dėl 2–6 sąlygos, po atsakymo temą gali uždaryti; jei `notify: true`, temos neuždaryk.
- Jokių tikslių sąskaitų likučių (tik % ir apvalinti €). Niekada nerašyk „pirk“ ar „parduok“ kaip nurodymo; kategorijos „PIRKTI DALIMIS“ reiškia „nauji pinigai čia pagal planą“, sumą sprendžia Robertas. Pardavimai tik kaip „peržiūra su memo, po cooling-off“.
- Jei rinkos buvo uždarytos (šventė): tylus paleidimas, be įrašo į `market_moves.json` (nebent sutampa 4 sąlyga).

## 6. Įrašai
`_COMMON_RULES.md` 9 p.: `registry log --workflow W13_INVEST_DAILY --status ok|no_findings|partial|failed --findings <naujų įspėjimų sk.> --delivered true --note "<pranešta|tylus> · verb=<plan.headline.verb> · <pvz. −0,4 %, 0 įspėjimų>"`. `--delivered true` ir tyliu paleidimu (pristatymas = atnaujintas Command Center), kad sistemos būklė nerodytų klaidos; `--status no_findings`, kai tylu. Įspėjimus P1 taip pat registruok `registry add` (domain INVEST).
