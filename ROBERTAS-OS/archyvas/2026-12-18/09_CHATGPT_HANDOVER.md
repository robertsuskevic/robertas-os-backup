# 09. Perdavimas ChatGPT (nepriklausomai peržiūrai)

_Šį failą Robertas gali įklijuoti į ChatGPT visą. Tiesioginės Claude ↔ ChatGPT integracijos nėra._

## Kontekstas
ROBERTAS OS 2.0: asmeninė AI sistema futbolo vyr. treneriui, VFA bendraįkūrėjui ir plėtros direktoriui. Principas: sistema dirba žmogui, ne atvirkščiai. Strateginis auditas atliktas 2026-11-21; ši santrauka apima 1 įgyvendinimo etapą tą pačią dieną.

## Kas įgyvendinta
- Darbo erdvė su 12 valdymo dokumentų, registrais (prioritetai, sprendimai, delegavimas, karjera) ir workflow instrukcijomis lietuvių kalba.
- 4 workflow: W1 rytinis briefas d. d. (pirmadienį + savaitės planas, penktadienį + apžvalga), W4 savaitės investicijų intelektas sekmadienį, W5 Radar trečiadienį, W6 mėnesinė portfelio peržiūra (blokuota).
- Python: rizikos variklis (koncentracija, sektoriai, valiutos, look-through, nuosmukis, TWR, stresai, IPS ribos, pokyčiai; sustoja esant pasenusiems duomenims), FI scenarijų modelis, radinių dublikatų filtras ir heartbeat.
- IPS juodraštis (be skaičių), portfelio onboarding instrukcija, saugumo zonos Z0–Z4.

## Kas ištestuota ir faktiniai rezultatai
- 29/29 automatinių testų (sintetiniai duomenys).
- Rankiniai bandomieji paleidimai su viešais šaltiniais: Radar rado 3 P3 radinius (abu VFA finansavimo kvietimai jau uždaryti; vienas tyrimas). Investicijų teste ECB sprendimas patvirtintas, NVIDIA rezultatai pažymėti nepatvirtintais, nes pirminis šaltinis nepasiekiamas. Briefas be kalendoriaus yra teisingas, bet mažai vertingas.

## Apribojimai
- **Niekas dar nevyksta automatiškai.** Suplanuotos užduotys projekte išjungtos; laukia Roberto patvirtinimo.
- Kalendorius, paštas, užduotys neprijungti; briefas remiasi tik registrais.
- Debesies konteineris negali tiesiogiai kreiptis į ECB/SEC/FRED API (tinklo politika); naudojama paieška ir puslapių skaitymas.
- Portfelis nesuderintas; jokių portfelio-specifinių rekomendacijų.
- Ne realaus laiko stebėsena: tik periodinės patikros.

## Sprendimai, laukiantys Roberto
1. Aktyvuoti 3 suplanuotas užduotis shadow mode režimu.
2. Portfelio eksportas ir suderinimas.
3. Kalendoriaus prijungimas (read-only) ir užduočių įrankis.

## Klausimai nepriklausomai peržiūrai (ChatGPT)
1. Ar 7 pranešimai per savaitę nėra per daug? Ar briefą reikėtų daryti tik pirmadienį–ketvirtadienį, kol nėra kalendoriaus?
2. Ar Radar filtrai (≤5 radiniai, P1 tik jei terminas ≤21 d.) atitinka VFA strateginius prioritetus? Kokių šaltinių trūksta Lietuvos sporto finansavimui?
3. Ar IPS struktūra (16 skyrių) neperteklinė ~[€]k portfeliui?
4. Karjera: kokios realistiškos tikslinės lygos 2029 m. UEFA PRO treneriui iš Lietuvos? (Bus įrašyta į Radar.)
5. Ar yra paprastesnis būdas pasiekti tą patį be suplanuotų AI užduočių?

## Svarbūs failai
`00_MASTER_BLUEPRINT_V1.md`, `02_WORKFLOW_REGISTRY.md`, `05_INVESTMENT_SYSTEM_SPEC.md`, `06_TEST_RESULTS.md`, `07_AUTOMATIONS/prompts/`, `06_INVESTMENTS/IPS_DRAFT.md`.

## Rekomenduojamas kitas žingsnis
Aktyvuoti W1, W4, W5 shadow mode režimu ir per pirmą savaitę patikrinti realų suplanuotą paleidimą ir pristatymą.

## Atnaujinimas 2026-11-22
- Debesies suplanuotų užduočių kūrimas patikrintas (vienkartinė W0 patikra); kiekvienas paleidimas sukuria naują temą Claude projekte. Aktyvacijai reikia tik Roberto „aktyvuok“.
- Google Calendar: tik skaitymas; connectorius turi ir rašymo įrankius, todėl jie blokuojami nustatymuose, o instrukcija leidžia tik skaitymą. Apple Reminders/Notes integracijos nėra: vienas darbų sąrašas per Claude pokalbį.
- FI matrica (iliustracinė, nepatikrinti duomenys): [€]/mėn. pilnai FI reikia [€]–2,9 mln. likvidaus kapitalo (4–3 %), dalinei (su [€]/mėn. profesinių pajamų) [€]–1,6 mln.; dabartinė trajektorija po 10 m. [€]–0,36 mln. **Klausimas peržiūrai:** ar sutinki, kad FI iki 45 m. lems pajamų strategija (užsienio sutartis, VFA dalis), o ne investicijų grąža, ir kokį FI apibrėžimą siūlytum kaip realistišką?
- Karjeros rinkų vertinimas vykdomas atskiroje temoje; rezultatą verta duoti ChatGPT kaip antrą nuomonę.
- 20 d. piloto metrikos: `06_TEST_RESULTS.md` 3 sk.
