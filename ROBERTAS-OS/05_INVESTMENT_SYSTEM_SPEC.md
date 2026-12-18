# 05. ROBERTAS OS INVEST: sistemos specifikacija

**Ne investicinė rekomendacija. Jokių sandorių, pervedimų ar sverto. Ankstesni skaičiai (~[€]k investicijų, ~[€]k grynųjų, ~[€]k gautinų) yra istoriniai ir nepatikrinti.**

## 1. Komponentai
| Komponentas | Sprendimas | Būsena |
|---|---|---|
| Portfelio apskaita | 1 žingsnis: vienkartinis CSV momentinis vaizdas iš išrašų (`PORTFOLIO_ONBOARDING.md`). 2 žingsnis: Portfolio Performance (€0, lokalus) arba Sharesight, jei rankinis darbas >1 val./mėn. | Laukia eksporto |
| Rizikos variklis | `src/robertas_os/risk_engine.py`, 15 testų | Tested |
| FI modelis | `src/robertas_os/fi_model.py`, 5 testai | Tested (iliustraciniai duomenys) |
| IPS | `06_INVESTMENTS/IPS_DRAFT.md` | Juodraštis, ribos nepatvirtintos |
| Savaitės intelektas | W4 | Ready for activation |
| Mėnesinė peržiūra | W6 | Blocked |
| Investicinis memo | 7 sk. šablonas | Implemented |

## 2. Portfelio apskaitos pasirinkimas
| Variantas | Kaina | Pasikartojantis darbas | Eksportas | Privatumas | Vertinimas |
|---|---|---|---|---|---|
| Vienkartinis CSV + risk_engine | €0 | ~30 min./mėn. (eksportas + perkėlimas) | CSV | Lokalu | **Pradžiai** |
| Portfolio Performance | €0 | Importas kas mėn.; kainos automatiškai | CSV/XML | Lokalu | **Rekomenduojama**, jei pozicijų >10 arba norima TWR istorijos |
| Sharesight | Nemokamas planas iki 10 pozicijų; mokami planai kainos nepatikrintos šiandien [N]; audite Standard [€]/mėn. mokant metams | Revolut importas oficialiai palaikomas; Swedbank rankinis | CSV | Debesis | Tik mėnesinis planas, jei PP per daug darbo. **Ne metinė prenumerata pilote** |
| Savas tracker / DB | Kūrimo laikas | Priežiūra | – | – | **Atmesta**: esami įrankiai tai išsprendžia |

## 3. Rizikos variklio aprėptis
Pozicijų koncentracija · sektoriai · valiutos · geografija · fondų persidengimas (look-through, kai pateikta sudėtis) · grynieji · nuosmukis (maks. ir dabartinis) · TWR · spekuliatyvi dalis · likvidumo pakopos · stresų scenarijai · rizikos pokyčiai nuo praeito karto · IPS ribų patikra.
Apsaugos: pasenę (>7 d.) ar trūkstami duomenys, nežinomos valiutos ar turto klasės **sustabdo** skaičiavimą (išėjimo kodas 2). Likvidus investicinis turtas atskirtas nuo pensijų, gautinų, NT ir įsipareigojimų. Nepatvirtintos ribos niekada netampa taisyklėmis.
Neįgyvendinta (sąmoningai): MWR/XIRR (reikia sandorių istorijos; PP tai daro), koreliacijos (reikia kainų istorijos; ketvirtinė užduotis vėliau).

## 4. Įvykių stebėsena
- Tik pozicijos ir patvirtintas stebimas sąrašas (`watchlist.json`, `approved_by_robertas: true`).
- **Periodinė** savaitinė patikra (W4). Ne realaus laiko. Earnings datos įtraukiamos į „artėjančius įvykius“.
- P2 signalai: guidance pokytis, apskaitos problemos, reguliavimas, finansavimo/likvidumo įvykis, vadovybės pasikeitimas, fundamentų pokytis, ≥15 % savaitės judesys (tik peržiūrai + G9 cooling-off). Įprastas kintamumas nėra signalas.
- Jei pirminis šaltinis nepasiekiamas, informacija žymima [N] (patikrinta teste su NVIDIA).

## 5. Tyrimų galimybių procesas
Ketvirtinis tyrimų prioritetų sąrašas, savaitėje 0–3 kandidatai. Kiekvienam: struktūrinė paklausa, capex, pelningumas, tiekimo apribojimai, pranašumas, pajamų kokybė, FCF, balansas, vertinimas, įkainoti lūkesčiai, nuosmukio rizika, ryšys su portfeliu. Rangai yra tyrimo prioritetai, ne pirkimo signalai.

## 6. Šaltiniai
Pirminiai: ECB, Fed, Eurostat, SEC EDGAR, įmonių IR, fondų faktų lapai. Nemokami įrankiai: Koyfin Free, justETF, TradingView nemokamas. Mokami (Fiscal.ai, Koyfin Plus, TradingView mokamas): **ne dabar**.

## 7. Investicinio memo šablonas (W9)
1. Svarstomas sprendimas, įskaitant „nieko nedaryti“ · 2. Tezė · 3. Patikrinti įrodymai su šaltiniais ir datomis · 4. Verslo fundamentai · 5. Vertinimas ir įkainoti lūkesčiai · 6. Bazinis, palankus, nepalankus scenarijai · 7. Katalizatoriai · 8. Kodėl tezė gali žlugti (stipriausias priešingas argumentas) · 9. Poveikis portfeliui (risk_engine) · 10. Alternatyvos (core ETF, esama pozicija, grynieji) · 11. Pasitikėjimas ir neapibrėžtumas · 12. Sąlygos, kurioms esant tezė peržiūrima · 13. Cooling-off data · 14. ChatGPT antra nuomonė (tik reikšmingiems sprendimams).

## 8. Mėnesinės ataskaitos struktūra (W6)
Veikla (TWR) · poveikis (sektoriai, valiutos, regionai) · rizika (stresai, nuosmukis) · įmokos · pokyčiai portfelyje · laukiantys sprendimai · tezių pokyčiai · IPS atitiktis · artėjantys įvykiai · šaltiniai ir `as_of`.

## 9. Finansinė nepriklausomybė
`fi_model.py` (`--matrix` ir scenarijai). Gyvenimo būdo biudžetas yra **tikslas [V]**, ne faktinės išlaidos. Prielaidos [P]: +10 % nereguliarioms išlaidoms; 15 % GPM nuo prieaugio, kai prieaugis sudaro 50 % išimamos sumos; dalinė FI = [€]/mėn. neto profesinių pajamų; verslo/NT FI = [€]/mėn. pasikartojančių pajamų. Viskas realiomis (šiandienos) kainomis. Pensijos, NT ir gautinos į likvidų kapitalą neįtraukiamos.

Reikalingas **likvidus** kapitalas (iliustracinis, 2026-11-22):
| €/mėn. neto | FI tipas | 3,0 % | 3,5 % | 4,0 % |
|---|---|---|---|---|
| 6 000 | Pilna | [€] mln. | [€] mln. | [€] mln. |
| 6 000 | Dalinė (profesinės pajamos) | [€] mln. | [€] mln. | [€] mln. |
| 6 000 | Su verslo/NT pajamomis | [€] mln. | [€] mln. | [€] mln. |
| 8 000 | Pilna | [€] mln. | [€] mln. | [€] mln. |
| 8 000 | Dalinė | [€] mln. | [€] mln. | [€] mln. |
| 10 000 | Pilna | [€] mln. | [€] mln. | [€] mln. |
| 10 000 | Dalinė | [€] mln. | [€] mln. | [€] mln. |

Dabartinė trajektorija (nepatikrinti duomenys: ~[€]k likvidaus, €6–18k/m. įmokos, 0,8–5,7 % reali grąža): po 10 m. **[€]–0,36 mln.** 

**Kritinė išvada [A]:** [€]/mėn. pilna FI iki ~45 m. dabartine trajektorija nepasiekiama. Net dalinei FI ([€] mln. prie 4 %) per 10 m. reikėtų ~[€]/m. įmokų. Realūs svertai yra pajamos (užsienio klubo sutartis), VFA dalies vertė ar dividendai, NT pajamos, gautinų sumų atgavimas ir išlaidų lygis, ne akcijų atranka. Todėl INVEST turi saugoti kapitalą ir disciplinuoti sprendimus, o ne vaikytis grąžos. Peržiūra kas ketvirtį, ne dažniau.
