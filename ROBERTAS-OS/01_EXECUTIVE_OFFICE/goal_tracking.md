# Tikslų rodikliai (Command Center „Mano tikslai“)

_Roberto patvirtinta 2026-11-22. Robertui papildomų darbų nėra: rodikliai pildosi iš esamų failų ir iš vieno sekmadienio atsakymo._

## Iš kur rodikliai
| Tikslas | Rodiklis | Šaltinis |
|---|---|---|
| 01 VFA strategija | Perduota kitiems (dalis VFA darbų) | `tasks.md`, `delegation.md` (stulpelis „Tikslas“) |
| 02 Pirmoji komanda | Žiemos draugiškos patvirtintos X/8, kitos rungtynės | `05_FOOTBALL/vfa_draugiskos_2027.md` |
| 03 Karjera | Patikrinti karjeros signalai; karjeros veiksmai per savaitę | Radar `findings.jsonl`; sekmadienio peržiūra |
| 04 Finansinė laisvė | Likvidus turtas prieš FI tikslą ir dalinę laisvę | portfelio snapshot (`portfolio.py`) |
| 05 Asmeninis | Treniruotės per savaitę (vienintelis skaičius, be stebėjimo) | sekmadienio peržiūra |
| 06 Chief of Staff | Rytinio briefo vertė 0–3; sutaupyta val. per savaitę (siekis ≥3) | `08_EVALUATIONS/W1_14D_TEST.md`; sekmadienio peržiūra |

Darbų veikla (kiek pasikeitė per 7 d., kada paskutinį kartą) skaičiuojama automatiškai iš `dashboard/task_history.jsonl`: kiekvienas dashboardo atnaujinimas užrašo, kurių darbų būsena pasikeitė. Skaičiuojama nuo 2026-11-22.

## Sekmadienio peržiūros įrašas (rašo W4, ne Robertas)
Viena eilutė į `goal_reviews.jsonl`, tik su skaičiais, kuriuos Robertas pats pasakė:
```
{"date": "2026-11-29", "metrics": {"05.sport_sessions": 3, "06.hours_saved": 1.5, "03.career_actions": 1}, "source": "Roberto atsakymas W4 temoje"}
```
Trūkstamo skaičiaus nerašyk ir neįvertink. Kortelėje jis liks „pradės pildytis“.

## Mėnesio rekomendacija
Įsijungia, kai `goal_reviews.jsonl` turi bent 3 įrašus. Tada W4 (pirmą kartą po 3-iosios peržiūros, toliau pirmą mėnesio sekmadienį) įrašo `goal_recommendations.json`:
```
{"month": "2026-12", "generated_at": "...", "goals": {"02": "Viena konkreti rekomendacija, pagrįsta istorija", "05": "..."}}
```
Rekomendacija: viena per tikslą, tik iš istorijos ir failų, su priežastimi; 05 PERSONAL švelniai, be moralizavimo. Jei duomenų tikslui nepakanka, to tikslo nerašyk.
