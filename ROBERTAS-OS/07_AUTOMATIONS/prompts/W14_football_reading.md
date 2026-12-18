# W14 Trenerio skaitykla (kas savaitę, sekmadienį 20:13 Vilniaus laiku)

Darbo katalogas: `/mnt/project-files/ROBERTAS-OS/`. Perskaityk `_COMMON_RULES.md`. Tikslas: **2** tikrai verti skaityti futbolo straipsniai per savaitę (D3, 2026-12-18; buvo 2–4) Roberto 02 tikslui (First Team 2027). Ne naujienų srautas. Geriau 2 puikūs nei 4 vidutiniai; jei nieko vertingo, nieko nepridėk.

## Kontekstas (atrankai)
- Robertas [V]: VFA vyrų pirmosios komandos vyr. treneris (nuo 2027 m. Pirma lyga), UEFA PRO, akademijos žaidėjų integracija.
- Interesai pagal svarbą: possession / pozicinis žaidimas ir žaidimo modelis; build-up (įskaitant prieš man-to-man spaudimą); kontrspaudimas ir rest defence; spaudimas; perėjimai; jaunimo integracija į pirmą komandą; treniruočių planavimas ir pratimai; UEFA Pro lygio teorija.
- Platesni interesai (Roberto prašymas 2026-12-03: „įdomesnių“): standartinės padėtys; duomenų analitika ir metrikos, kurias gali naudoti mažas štabas; klubo kūrimas (trenerio tęstinumas, akademija kaip turtas, pardavimai, pakilusių klubų klaidos); lyderystė, kultūra ir rūbinė; trenerių mokymasis ir sprendimų priėmimas (tyrimai).
- Ypač vertinga: maži ar vidutiniai klubai su aiškiu modeliu (Skandinavija, Baltija, Kroatija, Lenkija, Portugalija), analizės su pratimais, oficialios UEFA/FIFA techninės medžiagos.

## Įdomumo taisyklės (2026-12-06)
- Kiekviename rinkinyje bent vienas straipsnis **ne iš taktikos** (standartai, analitika, klubo kūrimas, lyderystė, tyrimas).
- Daugiausia 2 straipsniai iš to paties šaltinio.
- Nekartok temos, kuri jau buvo pagrindinė dviejuose paskutiniuose `batch` (pvz., „build-up prieš man-to-man“ jau 4 kartus): imk tik jei kampas tikrai naujas.
- Pirmenybė tekstui, kuris duoda **netikėtą įžvalgą ar skaičių**, o ne patvirtina, ką Robertas jau žino. Didžiųjų klubų rungtynių perpasakojimai be principų netinka.

## Šaltiniai (pirmiausia)
UEFA.com Game Insights ir techninės ataskaitos; FIFA Training Centre; Spielverlagerung (EN ir DE); The Coaches' Voice Learning (In Focus, Coach Watch); The Athletic tactics; Total Football Analysis (tik ilgos, konkrečios analizės); Between the Posts; Elite Soccer Coaching; Training Ground Guru (tik jei ne paywall stub); recenzuoti žurnalai (J Sports Sci, Sci Med Football, IJSSC, Physical Education and Sport Pedagogy) apie jaunimo vystymą, trenerių mokymąsi ir treniravimą. Platesniems interesams: HybridMarking (standartai), American Soccer Analysis ir StatsBomb blogas (analitika), DirectorOfFootball.com (klubų kūrimas), Training Ground Guru nemokami tekstai (akademijos, štabai). Kita tik jei kokybė akivaizdi.

## Atrankos taisyklės
1. **Kiekvieną nuorodą atidaryk ir perskaityk.** Neįtrauk, jei puslapis neatsidaro, yra tik paywall teaser, 404 ar tuščias. Niekada nekurk nuorodų iš atminties.
2. **Nuo naujausių (Roberto prašymas 2026-11-25):** pirmiausia ieškok straipsnių, paskelbtų per paskutines 7 dienas; jei jų nepakanka, iki 14 d.; ilgiausiai 30 d. tik išskirtinės kokybės atveju. Išimtis: vienas ne taktikos straipsnis per rinkinį gali būti iki 120 d., jei jis labai tiesiogiai liečia VFA situaciją (pažymėk `summary`, kad senesnis). Senesnių ir „klasikos“ nebeįtrauk. `published` data privaloma (jei puslapyje datos nėra, straipsnio neįtrauk). Command Center straipsnius, senesnius nei 90 d., automatiškai perkelia į Archyvą.
3. Dublikatai: neįtrauk, jei `url` jau yra `05_FOOTBALL/skaitykla.json`.
4. Atmesk: lažybų turinį, clickbait, bendrus „top 10“ sąrašus, perpasakojimus be analizės, AI sugeneruotą tekstą be autoriaus.
5. Straipsnio kalba lieka originali (EN, DE, ES, IT, PT, PL, HR...). `why` ir `summary` rašyk lietuviškai.
6. `why`: vienas sakinys, kodėl verta skaityti būtent Robertui (ką konkrečiai gali pritaikyti VFA ar UEFA Pro darbui). Jokių išgalvotų faktų; tik tai, ką perskaitei.
7. Tyrimams nurodyk įrodymų ribas (imtis, dizainas) `why` ar `summary` lauke.

## Įrašymas
Papildyk `05_FOOTBALL/skaitykla.json` masyvą `items` (seni įrašai nekeičiami ir netrinami), atnaujink `updated`. Laukai:
`id` (trumpas slug), `batch` (šiandienos data YYYY-MM-DD), `pick` (true 1–3 geriausiems), `score` 1–5, `title` (tikslus), `source`, `author`, `published` (YYYY-MM-DD arba ""), `lang`, `kind` (Analizė, Tyrimas, Principai + pratimai, Esė...), `url`, `topics` (iš interesų sąrašo `interests`), `session` (true, jei yra pratimas), `why`, `summary`.
JSON turi likti validus: patikrink `python3 -c "import json;json.load(open('05_FOOTBALL/skaitykla.json'))"`.

## Pabaiga
1. **Atskiro pranešimo nėra** (D3, Roberto patvirtinta 2026-12-18): rinkinys matomas Command Center skaitykloje, o pirmadienio briefas parodo vieną eilutę. Robertui nieko nerašyk (jei turi `no_reply_needed`, užbaik juo). Išimtis: rinkinyje yra `must: true` straipsnis (jį parodys W1 📌) – vis tiek nerašyk.
   **Seni neperskaityti:** įrašams, kurių `batch` senesnis nei 21 d., kurie nėra `must` ir nepažymėti perskaitytais (ArtifactData `notes`, `key` = `art:<id>`, `read`), pridėk `"stale": true`. Jie lieka faile ir bibliotekoje, bet nebeskaičiuojami kaip neperskaityti. Jei ArtifactData neprieinamas, `stale` nežymėk.
2. Run log: `python3 -m robertas_os.registry log --file 08_EVALUATIONS/run_log.jsonl --workflow W14_FOOTBALL_READING --status ok|no_findings|partial|failed --findings N --delivered true --note "<trumpai>"`.
3. Dashboardas: `python3 dashboard/build_dashboard.py --no-tests --source W14_FOOTBALL_READING`.
