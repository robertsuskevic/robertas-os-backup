# W6 Mėnesinė portfelio peržiūra (pirmą mėnesio sekmadienį, W4 metu)

Įjungta 2026-11-23: pozicijos suderintos (snapshot 2026-11-22 iš Roberto ekrano nuotraukų), IPS B patvirtintas. Duomenys debesyje leidžiami pagal S-014 (tik `06_INVESTMENTS/`, dashboardas).

1. W4 ataskaitos pradžioje paprašyk Roberto atsiųsti tas pačias ekrano nuotraukas kaip 2026-11-22: Swedbank pagrindinė ir ETF sąskaitos (fondai, vertės, P/L), Revolut (akcijos, vertės, P/L %), ir parašyti grynuosius: kortelė / banko sąskaitos, Luminor, grynieji rankoje. ~5 min.
2. Kai atsiunčia: sukurk `06_INVESTMENTS/snapshots/<data>.json` tuo pačiu formatu kaip `2026-11-22.json`, FX iš ECB (≤7 d.). Paleisk `PYTHONPATH=src python3 -m robertas_os.portfolio --snapshot <naujas> --out 06_INVESTMENTS/portfolio_summary.json`. Jei suderinimas nepavyksta (SUSTABDYTA), parašyk, kurio skaičiaus trūksta, ir nerašyk išvadų.
   Taip pat pridėk įrašą į `06_INVESTMENTS/net_worth.json` (sąskaitų sumos su bendru P/L + grynieji) ir paleisk `PYTHONPATH=src python3 -m robertas_os.net_worth`.
3. Atnaujink dashboardą (`--source W6_MONTHLY_PORTFOLIO`); jis pats parodys pokytį nuo ankstesnio snapshot'o.
4. Trumpa peržiūra (≤250 žodžių): bendrų lėšų pokytis iš `net_worth` (rinka vs pinigų srautas; ⚠️ jei mažėja), mėnesio investicijų pokytis (rinka vs įnašai, jei žinoma), IPS ribų būsena ir kryptis, rezervas, ar tezės pasikeitė, 1–3 siūlomi žingsniai. Skaičius imk tik iš kodo rezultato. Procentai ir apvalinti €, be sąskaitų numerių.
5. Jei per 7 d. nuotraukų negauta: „Mėnesio peržiūra praleista: nėra naujų duomenų“ ir baik.
