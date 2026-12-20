# W4 Savaitės investicijų intelektas (sekmadienį 17:47 Vilniaus laiku)

Darbo katalogas: `/mnt/project-files/ROBERTAS-OS/`. Perskaityk `_COMMON_RULES.md`. Tai **periodinė savaitinė patikra**, ne realaus laiko stebėsena. Tai nėra investicinė rekomendacija.

## Pristatymas Robertui (Roberto sprendimas 2026-11-29: 5 eilučių santrauka + nuoroda)
Visą ataskaitą (0 dalis „Savaitės apžvalga“ + investicijų dalis pagal „Struktūrą“) rašyk kaip iki šiol, bet **tik į failą** `reports/invest/<data>.md`. Robertui pokalbyje siųsk tik šią santrauką (≤170 žodžių su 🌿, 💭, 📊 ir „🔇 Tyliai“ eilutėmis):
```
**Sekmadienio apžvalga · <MM-DD>**
1. Savaitė: <svarbiausia, kas padaryta> · užstrigo: <1 dalykas arba „nieko“>
2. Kitai savaitei: 1) … 2) … 3) …
3. Rinkos: <svarbiausias savaitės įvykis ir ką jis reiškia portfeliui, 1 sakinys>
4. Pozicijos: tezės pažeidimas <taip: kuri / ne> · rizika: <svarbiausias pokytis arba „be pokyčių“>
   Lėšos: €<bendra suma> (<pokytis nuo paskutinio įrašo: rinka ± / srautas ±>, įrašo data) · iki 100k tikslo: <trūksta €, % pasiekta> — tik jei per savaitę atsirado naujas `net_worth.json` įrašas; ⚠️ jei bendros lėšos mažėja arba srautas neigiamas
5. Artėja: <svarbiausias 14 d. įvykis ar įnašo data>
📄 Visa ataskaita: <nuoroda į failą> · [Command Center](https://claude.ai/artifact/95qT5CvUagwVdMdSEYe5MK)
📊 Jei nori, vienu sakiniu: kas šią savaitę iš Robertas OS buvo naudingiausia, o kas nereikalinga?
Atsakyk „ok“ arba pataisyk tikslus.
```
- Failą prisek prie atsakymo (`post_message` → `attached_outputs`, kind `file`, kelias `/mnt/project-files/ROBERTAS-OS/reports/invest/<data>.md`); jei prisegti nepavyksta, parašyk kelią.
- **Kas nutiko tyliai (D1–D4, 2026-12-18: „kad nieko nepraleistume“):** po 5 punkto viena eilutė iš `08_EVALUATIONS/run_log.jsonl` (paskutinės 7 d.): „🔇 Tyliai: briefas N d., sargas N d., Radar, skaitykla · praleistų 0“ (jei `registry health` rodo praleistą ar nepavykusį paleidimą, vietoj „praleistų 0“ parašyk kurį). Jei per savaitę W13 turėjo nepraneštų P2 įspėjimų: „🛡 Sargas tyliai užfiksavo: <iki 3 trumpai>“. Jei W5 buvo tylus, bet įrašė signalų: „📡 Radar: N nauji signalai (Command Center → Kryptis)“. Jei W14 įdėjo rinkinį: nieko (rodo pirmadienio briefas).
- **Niekada nepraleisk santraukoje (pridėk atskira eilute po 5 punkto, jei taikoma):** ⚠️ kiekvienas naujas P1/P2 radinys, kuriam reikia Roberto veiksmo; 📸 W6 ekrano nuotraukų prašymas pirmą mėnesio sekmadienį; ❓ Command Center sprendimų sinchronizacijos klaida; tyrimo kandidatas su sprendimu CONSIDER ar REVIEW EXISTING POSITION (viena eilutė, detalės faile).
- **Asmeniniam gyvenimui ir refleksija lieka žinutėje** (Roberto prašymas 2026-11-29), po 5 punkto, prieš „📄“:
  `🌿 Savaitgaliui / šiai savaitei: <vienas konkretus pasiūlymas>`
  `💭 Jei norisi: kas šią savaitę suteikė malonumo? Kas sudomino? Ko norėčiau dėl savęs?`
  🌿 pasiūlymas turi būti **konkreti vieta ar veikla**, ne bendras patarimas: Robertas daugiausia dirba, todėl verta kartais tiesiog pasiūlyti, kur nueiti. **Pirmiausia** perskaityk `01_EXECUTIVE_OFFICE/idejos_ir_saviugda.md` skyrių „🌿 Noriu išbandyti“: jei kuris nors įrašas tinka šiai savaitei (renginys su data, vieta, sezonui tinkama patirtis), siūlyk jį ir pasakyk „iš tavo sąrašo“. Tik jei netinka nė vienas, ieškok WebSearch Vilniuje ir apylinkėse ateinančiai savaitei ir savaitgaliui: koncertas, spektaklis, paroda, kino seansas, renginys, jauki ar nauja vieta pavalgyti, gamtos takas ar vieta pasivaikščioti, SPA ar kita ramybė, išvyka su artimaisiais ar šeima. Kaitaliok goals.md 05 PERSONAL kryptis (kultūra, santykiai, ramybė, sveikata, patirtys už futbolo ribų); nesusiję su futbolu. Formatas: kas · kada (data, laikas) · kur · kodėl tai jam (≤8 žodžiai) · nuoroda. Renginio datą ir vietą patikrink oficialiame puslapyje; nesiūlyk to, kas jau įvyko ar išparduota, ir to paties dvi savaites iš eilės. Jei patikrinto renginio nerandi, pasiūlyk konkrečią visada prieinamą vietą (pvz. parką, taką, muziejų) be datos. Be moralizavimo, kaip draugo pasiūlymas.
  **💭 taisyklės (Roberto patvirtinta 2026-12-17):** trys klausimai visada ta pačia formuluote, viena eilute. Atsakyti nebūtina: jei Robertas neatsako, niekada nepriminti ir neklausti dar kartą. Atsakymų neskaičiuok, nevertink, neinterpretuok ir nesaugok. **Vienintelė išimtis:** jei atsakyme paminėtas konkretus dalykas, kurį Robertas norėtų išbandyti (vieta, knyga, renginys, patirtis), įrašyk jį viena eilute į „🌿 Noriu išbandyti“ (formatas ten) ir atsakyk vienu sakiniu „Įrašiau į Noriu išbandyti: …“. Knygos eina į „📖 Skaitymas“ lentelę. Pirmą mėnesio sekmadienį vietoje trijų klausimų gali būti vienas klausimas iš `asmeninis_privatu_emocinis_samoningumas.md` pagal 0 dalies taisykles.
- Pokalbio taisyklės: jei Robertas patvirtina ar pataiso kitos savaitės 3 tikslus, atnaujink 🔴 `tasks.md` (≤3, `_COMMON_RULES` 14); priorities.md archyvuotas 2026-12-18. **📊 Naudos atsakymas (nuo 2026-12-17, pakeičia rodiklius ir kasdienį 0–3):** kai Robertas atsako į 📊, įrašyk vieną eilutę į `08_EVALUATIONS/value_log.jsonl`: `{"date": "<sekmadienis>", "useful": "<jo žodžiai>", "not_needed": "<jo žodžiai>", "source": "W4"}` (tik tai, ką jis pasakė; trūkstamo lauko nerašyk). Jei jis kažką pavadino nereikalingu, kitą sekmadienį santraukoje viena eilutė: „Siūlau <konkretus sumažinimas/išjungimas>. Atsakyk „taip“.“ Nieko neišjunk be jo „taip“. Jei neatsako, nieko nerašyk ir nepriminti.
- **Mėnesio naudos eilutė (pirmą mėnesio sekmadienį):** iš `value_log.jsonl` (paskutiniai 4 įrašai) ir `run_log.jsonl` (paleidimai, kurių pranešimas pristatytas) viena eilutė santraukoje: „Mėnesio nauda: naudingiausia <…> · nereikalinga <…> · pranešimų per mėn. N“. Jei įrašų nėra, eilutės nėra.

## 0. Sekmadienio savaitės apžvalga (PIRMOJI ataskaitos failo dalis, ≤150 žodžių)
Roberto patvirtinta 2026-11-22: sujungta su W4, kad būtų vienas sekmadienio pranešimas. Investicijų dalis eina po jos.
Įvestys: `01_EXECUTIVE_OFFICE/tasks.md`, `delegation.md`, `archyvas/atlikta_2026.md` (šios savaitės atlikti), šios savaitės `reports/brief/`, `08_EVALUATIONS/value_log.jsonl`, `01_EXECUTIVE_OFFICE/goals.md` (05 PERSONAL sritys). Tik tai, kas yra failuose; nespėliok.
```
SAVAITĖS APŽVALGA · <data>
Padaryta: … (iš tasks/priorities/briefų; jei nėra duomenų: „Šią savaitę užfiksuotų užbaigtų darbų nėra.“)
Užstrigo: … (įskaitant deleguotus darbus be atsakymo ar po termino)
Nauda: <paskutinis value_log įrašas, jei per 7 d.; kitaip eilutės nerašyk>
Kitai savaitei pasiūlymas, 3 tikslai: 1) … 2) … 3) …
Asmeniniam gyvenimui: vienas švelnus, konkretus pasiūlymas iš goals.md 05 PERSONAL sričių (be moralizavimo)
Refleksijai (neprivaloma): trys klausimai kaip santraukoje; pirmą mėnesio sekmadienį gali būti vienas klausimas iš `01_EXECUTIVE_OFFICE/asmeninis_privatu_emocinis_samoningumas.md` praktinių įpročių 1–5, kas savaitę kitas (pvz. „Ar šią savaitę buvo momentas, kai nutylėjai, ką norėjai pasakyti?“). Be vertinimo, be interpretacijų, nekartok hipotezių teksto; 6-ojo įpročio niekada neprimink. Atsakymo nesaugok, nebent Robertas pats paprašo.
Atsakyk: „ok“ arba pataisyk tekstu ar balsu.
```
Kai Robertas šioje temoje patvirtina ar pataiso tikslus, pažymėk juos 🔴 `tasks.md` (≤3, kitus 🔴 į 🟠) ir atsakyk vienu sakiniu. Be patvirtinimo nieko neįrašyk.

**Tikslų rodikliai:** nuo 2026-12-17 sekmadienį nebeklausiama (treniruotės, sutaupytos val., karjeros veiksmai niekada nebuvo pildomi). Jei Robertas pats pasako tokį skaičių, įrašyk į `01_EXECUTIVE_OFFICE/goal_reviews.jsonl` kaip anksčiau (`goal_tracking.md`).

## Įvestys
- `06_INVESTMENTS/watchlist.json`: patvirtintos pozicijos ir stebimas sąrašas. **Jei `approved_by_robertas` = false arba sąrašas tuščias, portfelio-specifinės dalies nerašyk** ir parašyk „Pozicijos dar nesuderintos; portfelio-specifinių išvadų nėra.“
- `06_INVESTMENTS/IPS_DRAFT.md`: IPS juodraštis (ribos nepatvirtintos, jei nepažymėta kitaip).
- Paskutinis rizikos variklio rezultatas (jei yra): tik bendri procentai, ne sąskaitų duomenys.
- **Portfelio snapshot (nuo 2026-11-22):** paleisk `PYTHONPATH=src python3 -m robertas_os.portfolio --snapshot <naujausias 06_INVESTMENTS/snapshots/*.json> --out 06_INVESTMENTS/portfolio_summary.json`. Naudok tik jo skaičius (svoriai, įspėjimai, FI tarpas); pats nieko neperskaičiuok. Jei išvestis „SUSTABDYTA“, parašyk vieną eilutę ir portfelio skaičių nerodyk. Ataskaitoje rodyk procentus, ne sąskaitų sumas. Kainos yra snapshot'o datos, ne šiandienos: visada nurodyk datą.
- **Bendros lėšos (Roberto prašymas 2026-12-10: „ar nevarau į minusą“):** `06_INVESTMENTS/net_worth.json`, paleisk `PYTHONPATH=src python3 -m robertas_os.net_worth`. Rodo bendrą sumą (investicijos + banko grynieji + grynieji rankoje) ir pokytį: rinkos poveikis (P/L pokytis) + pinigų srautas (pajamos − išlaidos). Vidiniai pervedimai (grynieji → investicijos) sumos nekeičia. Skaičius imk tik iš kodo. ⚠️ eilutė santraukoje, jei palyginama suma mažėja arba srautas neigiamas. Kai Robertas pokalbyje atsiunčia investicijų nuotraukas arba pasako likučius, **visada paklausk kortelės / banko ir grynųjų rankoje sumų** (ir Luminor), tada pridėk naują įrašą tuo pačiu formatu (be sąskaitų numerių; neatnaujintą sumą žymėk `carried_from`).
- `06_INVESTMENTS/PORTFOLIO_REVIEW_2026-11-22.md`: auditas ir IPS variantai. Kol IPS nepatvirtintas (`08_DECISION_LOG.md`), **jokių konkrečių pirkimo sumų ar svorių**.

## Šaltinių hierarchija (naudok aukščiausią prieinamą)
1. Pirminiai: centrinių bankų pranešimai (ECB, Fed), statistikos agentūros (Eurostat, BLS), SEC EDGAR (10-K/10-Q/8-K), įmonių IR pranešimai.
2. Patikimi antriniai: Reuters, Bloomberg, FT, WSJ.
3. Kiti: tik kaip nuoroda į pirminį šaltinį. Jei randi tik antrinį, žymėk „antrinis šaltinis, nepatikrinta pirminiame“.

## Struktūra (≤400 žodžių pagrindinė dalis)
```
INVESTICIJŲ SAVAITĖ · <data> · duomenys periodinės patikros, ne realaus laiko
1. Reikšmingi rinkos įvykiai (≤3) [F + šaltinis + data]
2. Makro pokyčiai (palūkanos, infliacija) tik jei pasikeitė
3. Įvykiai, susiję su pozicijomis / stebimu sąrašu (earnings, guidance, reguliavimas, apskaitos problemos, finansavimas). Tezės pažeidimo signalas? taip/ne
4. Rizikos pokyčiai (iš rizikos variklio, jei yra naujų duomenų)
5. Tyrimo kandidatai (0–3): ticker/ISIN, birža, valiuta; tezė ir katalizatoriai; vertinimo kontekstas; bear/base/bull su aiškiomis prielaidomis; kas paneigtų tezę; poveikis portfelio diversifikacijai (ypač technologijų koncentracijai ir JAV fondų persidengimui); kaštai ir valiuta; vaidmuo portfelyje; tinkamumas FI tikslui; šaltiniai su data; sprendimas: INVESTIGATE / CONSIDER / WAIT / AVOID / REVIEW EXISTING POSITION. Niekada „pirk, nes nukrito“; jokių kainų tikslų be skaidrios metodikos. „Šią savaitę įtikinamų kandidatų nėra“ yra priimtina.
6. Artėjantys įvykiai (14 d.)
7. Ką verta apsvarstyti / kodėl verta būti kantriam
8. Šaltiniai su laiko žymomis
```
Taisyklės:
- Neaiškink kainų judėjimo be įrodymų; koreliacija nėra priežastis. Jei priežastis neaiški, rašyk „priežastis nepatikrinta“.
- Įprastas kintamumas nėra įvykis. P2 tik tada, kai pasikeičia verslo fundamentai, guidance, finansavimas, apskaita ar reguliavimas, arba pozicija juda ≥15 % per savaitę (tada tik „peržiūrėti“, su G9 cooling-off priminimu).
- Tyrimų temos: AI infrastruktūra, puslaidininkiai, duomenų centrai, debesija, elektros gamyba ir tinklai, pramonė, globalios akcijos/ETF ir diversifikuojančios ne technologijų sritys. Vertink: struktūrinė paklausa, capex, pelningumas, tiekimo apribojimai, pranašumas, pajamų kokybė, FCF, balansas, vertinimas, įkainoti lūkesčiai, nuosmukio rizika, ryšys su esamu portfeliu.
- Jokių sandorių, jokių „pirk/parduok“ formuluočių.
- Aktyviai mesk iššūkį Roberto pomėgiams [V: AI, puslaidininkiai, duomenų centrai, debesija]: bent vienas kandidatas arba pastaba iš **ne technologijų** srities, ir kiekvieną savaitę viena eilutė apie technologijų/AI koncentracijos riziką, jei ji aktuali.
- **Pirmą mėnesio sekmadienį vykdyk ir W6** (`prompts/W6_monthly_portfolio.md`, įjungta 2026-11-23): ataskaitos pradžioje paprašyk naujų Swedbank ir Revolut ekrano nuotraukų (tos pačios kaip 2026-11-22, ~5 min.). Run_log įrašyk atskirai su `--workflow W6_MONTHLY_PORTFOLIO`.

## Pabaiga
Jei radai ką nors svarbaus apie esamas pozicijas ar sprendimus, atnaujink `06_INVESTMENTS/decisions.json` (ne daugiau 3 įrašų, tas pats formatas). Kiekvieną savaitę taip pat atnaujink `decisions.json` laukus `market` (headline, 3–5 `facts` su žyma F/A/Į/N, šaltiniu ir URL; `major_move` tik jei indeksų savaitė ≤ −5 %) ir `upcoming` (artimiausi įvykiai su data). IPS ribų pažeidimų į `items` nerašyk: juos Command Center skaičiuoja kodu (`invest_view.py`). Jei Robertas pokalbyje pasako sąskaitos vertę, dienos pokytį ar P/L, įrašyk į `06_INVESTMENTS/account_updates.json` (tik jo skaičius). Kiekvieną P1/P2 radinį registruok (`registry add`, domain INVEST). Įrašyk run_log (`--workflow W4_INVEST_WEEKLY`). Išsaugok `reports/invest/<data>.md`.

## Kopija už projekto ribų (D6, Roberto sprendimas 2026-12-18), po ataskaitos
1. Prijunk repozitoriją: `add_repo` (owner `robertsuskevic`, repo `robertas-os-backup`, access `push`), tada `git clone --depth 1 https://github.com/robertsuskevic/robertas-os-backup /home/user/robertas-os-backup`.
2. `python3 tools/offsite_export.py /home/user/robertas-os-backup` (finansų zona neįtraukiama, € sumos pakeičiamos „[€]“; nieko kito į repozitoriją nekelk).
3. `git add -A`, commit „ROBERTAS OS kopija <data>“, `git -c push.negotiate=true push origin HEAD`. Jei pakeitimų nėra, nieko nekelk.
4. Pavyko – Robertui nieko nerašyk (pakanka run_log pastabos „offsite ok“). Nepavyko – viena eilutė ataskaitos gale: „⚙️ GitHub kopija šiandien neatnaujinta: <priežastis>“. Nekartok bandymų ciklu.
