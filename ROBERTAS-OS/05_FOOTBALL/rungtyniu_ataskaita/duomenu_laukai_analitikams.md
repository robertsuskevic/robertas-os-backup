# Rungtynių ataskaita: ką koduoti ir kaip skaičiuoti

_VFA analitikams. Šablonas: `rungtyniu_ataskaita_sablonas.html` (šiame aplanke). Sukurta 2026-11-27, atnaujinta 2026-11-30: 2026 m. sezono apžvalgos stilius, pataisos pagal žaidimo modelį._

**Pakeitimai 2026-11-30:** tikslus įrašo treneris (šablone tušti); plytelės lyginamos su einamojo sezono SAVG (vidurkis iki šiol) ir SB (geriausias iki šiol), kurie atnaujinami po kiekvienų rungtynių, todėl visus apibrėžimus laikykite nepakeistus visą sezoną (atnaujinta 2026-11-30 vakare, praeito sezono palyginimų nebeliko); vietoj „spaudimas per 3 s“ – pirmas spaudimas per 3–5 m ir jo rezultatas; pridėta: statymas ir išėjimas iš spaudimo, pusės keitimų tęsinys, 1v1 komandos lygiu, atakos per kraštus ir centrą (Deep before wide), GPS (prioritetas 3); tranzicija į ataką skaičiuojama per 10 s (kaip IDP); kamuolio valdymas perkeltas į kontekstą; paternų žymos tik klipams; žaidėjo ataskaita ima matavimus iš IDP katalogo.

**Tikslas:** trenerių ataskaita (2–3 psl.) ir trumpa žaidėjo ataskaita (1 telefono ekranas) per 24–48 val. po rungtynių, kiekvienos rungtynės tuo pačiu formatu, kad matytųsi tendencijos.

**Prioritetai:** **1** reikia pirmai versijai · **2** antras etapas · **3** kai bus pozicinių (GPS / tracking) duomenų.

---

## Ataskaitos tvarka

1. Rezultatas, įvarčiai (minutė, autorius, kaip gimė), sistema
2. Momentum per 90 min. (5 min. langai, xT balansas)
3. 10 pagrindinių rodiklių (6 pasaulinės praktikos + 4 mūsų modelio)
4. Fazės: ataka, gynyba, tranzicija į gynybą, tranzicija į ataką, standartai, rungtynių kontekstas
5. Zonos ir ryšiai: veiksmų žemėlapis, perdavimų tinklas, atgavimų žemėlapis, įėjimai į trečdalį pagal kanalą
6. Žaidėjų skaičiai (lentelė)
7. 3 išvados + savaitės treniruočių fokusas (MD-4 / MD-3 / MD-2)
8. 5–8 video klipai

---

## A. Kiekvieno įvykio baziniai laukai

| Laukas | Kaip koduoti | Prior. |
|---|---|---|
| Laikas | Kėlinys, min., sek. + video laikas (klipams) | 1 |
| Komanda, žaidėjas, gavėjas | Kas atliko; gavėjas paso atveju | 1 |
| Koordinatės x,y (pradžia ir pabaiga) | Aikštė 105×68 m (arba 0–100). Iš jų skaičiuojami kanalai, juostos, xT | 1 |
| Veiksmo tipas | Pasas, varymas, smūgis, skersas, dvikova (žemės / oro), perėmimas, atgavimas, praradimas, pražanga, standartas | 1 |
| Rezultatas | Sėkmingas / nesėkmingas | 1 |
| Posesijos ID | Kiekviena posesija sunumeruota: pradžia, pabaiga, kaip baigėsi (smūgis, praradimas, aut ir t.t.) | 1 |
| Fazė | Pozicinė ataka · gynyba · tranzicija į ataką · tranzicija į gynybą · standartas | 1 |

**Aikštės tinklelis:** 5 vertikalūs kanalai (po 13,6 m pločio, 1 = kairys kraštas puolimo kryptimi) × 6 juostos į gylį (po 17,5 m). Tai mūsų žaidimo modelio „5 channeliai“.

## B. Žymos (rankiniu būdu arba iš sistemos)

| Žyma | Apibrėžimas | Prior. |
|---|---|---|
| Priėmimas / pasas į AAA | Priėmimas tarp varžovo vidurio ir gynybos linijų arba už gynybos linijos, varžovo pusėje. Bandymas = pasas į AAA, sėkmingas = priimtas | 1 |
| Linijas laužiantis pasas | Pasas, praeinantis bent vieną varžovo liniją (puolimo, vidurio ar gynybos) | 1 |
| Pirmas spaudimas po praradimo | Ar artimiausias žaidėjas per 3–5 m spaudė kamuolį; rezultatas: atgauta / varžovas žaidė atgal ar į šoną / prasiveržė | 1 |
| Statymas | Posesija iš savo trečdalio: pasiekė vidurį ar AAA, ar prarasta; ar buvo varžovo spaudimas | 1 |
| Pusės keitimo tęsinys | Ar po keitimo sekė 1v1, 2v1 ar įėjimas į trečdalį (overload-isolate) | 1 |
| 1v1 puolime ir gynyboje | Bandymas ir rezultatas | 1 |
| Atgavimas ≤6 s | Kamuolys atgautas per 6 s po praradimo (6 sekundžių taisyklė) | 1 |
| Žaidėjai baudos aikštelėje skersų metu | 0 / 1 / 2 / 3+ (tikslas: min. 3) | 1 |
| Antras kamuolys | Kas laimėjo kamuolį po oro dvikovos, atšokimo ar išmušimo | 1 |
| Bėgimas už gynybos linijos | Bėgimas už nugarų; ar žaidėjas gavo kamuolį | 2 |
| Modelio paternai | UP-BACK-THROUGH, out-in-out, presingo spąstai. Tik klipams, statistikai nereikia | 2 |
| Kūno padėtis priimant | Atvira / uždara (individualiam planui) | 2 |
| Pirmas kontaktas gynyboje per standartus | Kas pirmas palietė kamuolį po varžovo kampinio / baudinio | 2 |

## C. Išvestiniai rodikliai (formulės)

| Rodiklis | Formulė | Tipas | Kodėl |
|---|---|---|---|
| **Momentum (xT balansas)** | Kiekvienam 5 min. langui: Σ xT pridėta mūsų sėkmingais pasais ir varymais − Σ varžovo. Jei sistema neturi xT, „pavojingumo indeksas“ = įėjimai į trečdalį ×1 + įėjimai į baudos aikštelę ×2 + smūgiai ×3 | Pasaulinė praktika (Opta, Hudl, StatsBomb naudoja panašiai) | Parodo, kas valdė rungtynių tėkmę, ne tik kas įmušė |
| **xG** | Iš tiekėjo modelio. Visada tas pats modelis | Pasaulinė | Smūgių kokybė; komandos tikslas „mažiau xG prieš“ |
| **Field tilt** | Mūsų pasai varžovo paskutiniame trečdalyje / (mūsų + varžovo pasai paskutiniuose trečdaliuose) | Pasaulinė | Teritorinis dominavimas tiksliau nei valdymas |
| **PPDA** | Varžovo pasai jo 60 % aikštės / mūsų gynybiniai veiksmai (atėmimai, perėmimai, dvikovos, pražangos) toje zonoje | Pasaulinė | Presingo intensyvumas (Defend forward). Mažiau = geriau |
| **Aukšti atgavimai** | Atgavimai ≤40 m nuo varžovo vartų; + kiek baigėsi smūgiu per 15 s | Pasaulinė (Opta high turnovers) | Pressing is the most offensive idea |
| **Įėjimai į baudos aikštelę** | Sėkmingas pasas ar varymas, pasibaigęs baudos aikštelėje | Pasaulinė | Stabilesnis už įvarčius puolimo rodiklis |
| **Kontrspaudimas ≤6 s %** | Atgavimai ≤6 s / praradimai | Mūsų modelis | 6 s taisyklė |
| **Pasai į AAA** | Sėkmingi / bandymai | Mūsų modelis | „Vertės skaičiavimas“ iš metodikos |
| **Kritinės minutės** | 4 langai (0–5, 40–45, 45–50, 85–90 + pridėtas laikas). Langas laimėtas, jei mūsų xT > varžovo ir neįleidome | Mūsų modelis | „Pirmos ir paskutinės 5 min kritinės“ |
| Pasai, kertantys ≥1 vertikalų kanalą | Pasai, kurių pradžios ir pabaigos kanalas skiriasi / visi pasai | Mūsų modelis | „Pasas turi kirsti bent 1 vertikalų sektorių“ |
| Į priekį nukreipti pasai % | Pasai, pajudėję ≥5 m link varžovo vartų / visi pasai | Pasaulinė | Play forward |
| Sėkmingi skersai % | Sėkmingi / visi skersai (tikslas 40 %) | Mūsų tikslas | Goals: „40 % successful crosses“ |
| Varžovo įėjimai per centrą % | Varžovo įėjimai į mūsų trečdalį per 2–4 kanalus / visi jo įėjimai | Mūsų modelis | Protect the middle, force wide |
| Gynybinių veiksmų aukštis | Vidutinis x (m nuo savų vartų) visų gynybinių veiksmų | Pasaulinė | Bloko aukštis be tracking |
| Varžovo smūgiai ≤15 s po mūsų praradimo | Kiekis + xG | Pasaulinė | Kiek kainuoja praradimai |
| Smūgiai per 10 s po atgavimo, pirmas veiksmas į priekį % | Kiekis + xG; pasas / varymas į priekį kaip pirmas veiksmas po atgavimo | Mūsų modelis | Decide fast: control or go |
| Standartai | Kampiniai, xG iš standartų (už / prieš), antri kamuoliai po kampinių | Pasaulinė | 25–30 % įvarčių pasaulyje gimsta iš standartų |
| Game state | Minutės pirmaujant / lygiosios / atsiliekant; xT 10 min. po įleisto įvarčio | Pasaulinė | Rodiklius vertinti kontekste |
| Perdavimų tinklas | Žaidėjo vidutinė pasų ir priėmimų pozicija iki pirmo keitimo; linijos ≥6 tarpusavio pasų | Pasaulinė | Ryšiai ir struktūra |
| Ryšiai (poros) | Perdavėjas → gavėjas: pasai, sėkmė %, kiek posesijų pasiekė trečdalį ar AAA, kiek baigėsi smūgiu, pridėtas xT | Pasaulinė | Žaidėjų bendradarbiavimas |
| Smūgį kuriantys veiksmai | Du paskutiniai atakuojantys veiksmai (pasas, driblingas, išprovokuota pražanga) prieš smūgį | Pasaulinė | Žaidėjo efektyvumas |
| Pridėtas xT žaidėjui | Žaidėjo sėkmingų pasų ir varymų xT suma | Pasaulinė | Kas kuria grėsmę |
| Trečio žaidėjo kombinacijos | A → B → C, kai C gauna kamuolį erdvėje, kurią sukūrė A ir B (žymima video) | Mūsų modelis | Combo / UP-BACK-THROUGH |
| Atstumai tarp linijų | Iš pozicinių duomenų | 3 | Tarpsezonio prioritetas: kompaktiškumas |
| Pirmo spaudimo sėkmė % | Pirmi spaudimai, po kurių atgauta arba varžovas žaidė atgal ar į šoną / visi pirmi spaudimai | Mūsų modelis | „Presingas tiek geras, kiek pirmas spaudimas“ |
| Statymo sėkmė % | Sėkmingi statymai / visi statymai | Pasaulinė | Take the ball out of pressure |
| Atakos per kraštus / centrą → smūgis | Įėjimai į trečdalį per 1,5 ir 2–4 kanalus, kiek baigėsi smūgiu | Mūsų tikslas | Deep before wide |
| GPS | Atstumas, didelio intensyvumo bėgimas, sprintai, sprintai per 6 s po praradimo | 3 | Intensity is the key |

## D. Žaidėjo ataskaita

- Matavimai imami tiesiai iš IDP katalogo (32 savybės, laukas „matavimas“). Rodoma: 2 rodikliai pagal žaidėjo pasirinktas IDP savybes + 1 pagal trenerio savybę + 1 komandinė užduotis pagal poziciją, kiekvienas su tikslu ir paskutinių 5 rungtynių tendencija.
- Savybės imamos iš individualaus plano (`05_FOOTBALL/individualus_planas/`), rungtynėse neišmatuojamas savybes (testai, trenerio vertinimas) vertina treneris.
- Treneris ranka: 1 stiprybė, 1 tobulinti (po sakinį), 2–3 klipai, šios savaitės stotis.

## E. Trenerio ranka pildoma

- 3 išvados: kas pavyko, kas ne, ką treniruojame (MD-4 / MD-3 / MD-2)
- 5–8 klipai komandai (laikas, fazė, kas klipe)

## F. Žaidėjo ataskaitos struktūra ir VFA reitingas (2026-11-30)

Žaidėjo ataskaitos tvarka: **1) bazė** (lietimai, pasai, kiek sekų dalyvavo, kiek jų pasiekė trečią zoną ir kokia dalis, praradimai) → **2) VFA reitingas pagal poziciją** (0–10) → **3) pozicijos rodikliai** → **4) IDP**, jei žaidėjas jį turi. Prie kiekvieno skaičiaus: einamojo sezono SAVG ir SB.

**Sekos žaidėjui:** kiekvienai posesijai pažymėti, kurie žaidėjai lietė kamuolį ir ar posesija pasiekė paskutinį trečdalį (prioritetas 1).

**Reitingas:** kiekvienas komponentas vertinamas 0–10 (6,0 = pozicijos sezono vidurkis, 9+ = sezono geriausio lygis), reitingas = svertinis vidurkis. Svoriai yra pasiūlymas, juos koreguoja treneris.

| Pozicija | Komponentai (svoris) |
|---|---|
| Vartininkas | Smūgių atrėmimas 30 · Žaidimas kojomis 25 · Baudos aikštelės kontrolė 20 · Statymas 15 · Klaidos 10 |
| Centro gynėjas | Gynyba 35 · Statymas 30 · Linijos valdymas 20 · Saugumas 15 |
| Kraštų gynėjas | 1v1 gynyboje 25 · Progresija 25 · Paskutinis trečdalis 25 · Tranzicijos 25 |
| Defensyvus saugas | Kamuolio išlaikymas ir pasai pirmyn 30 · Kontrspaudimas 30 · Dvikovos ir antri kamuoliai 20 · Progresija 20 |
| Centro saugas | Progresija 30 · Kūrybiškumas 25 · Kontrspaudimas 25 · Priėmimai AAA 20 |
| Kraštinis puolėjas | 1v1 25 · Grėsmė 30 · Bėgimai už nugarų 20 · Kontrspaudimas 25 |
| Puolėjas | Užbaigimas 35 · Buvimas baudos aikštelėje 25 · Susiejimas (UP-BACK) 20 · Pirmas spaudimas 20 |

## G. GPS ataskaita (2026-11-30)

Šablonas: `gps_match_report.html` / `.pdf`. Slenksčiai: HSR >19,8 km/h, sprintas >25,2 km/h, akceleracijos ir deceleracijos >3 m/s² (laikyti tuos pačius visą sezoną).

| Laukas | Kaip gauti | Prior. |
|---|---|---|
| Atstumas, m/min, HSR, sprinto atstumas, sprintai, acc/dec, maks. greitis, player load | Iš GPS tiekėjo kiekvienam žaidėjui | 1 |
| Tie patys rodikliai 15 min. blokais ir pagal kėlinius | GPS eksportas pagal laiką | 1 |
| Piko 1 min. m/min ir HSR (slenkantis langas) | GPS tiekėjo „peak/most demanding passage“ funkcija | 1 |
| Asmeninis maks. greitis ir žaidėjo sezono SAVG | Žaidėjo istorija | 1 |
| ACWR (7 d. / 28 d.) | Visų treniruočių ir rungtynių krūvis | 1 |
| HSR su kamuoliu / be kamuolio, sprintai per 6 s po praradimo, sprintai už nugarų | Sujungti GPS laiką su įvykių kodavimu (posesijos ID, praradimo laikas) | 2 |
