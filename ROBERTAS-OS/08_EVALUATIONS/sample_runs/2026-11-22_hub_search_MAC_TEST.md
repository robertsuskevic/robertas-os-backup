# hub_search Mac bandymas · 2026-11-22 (TEST)

Šaltinis: Roberto Mac, `Documents/Vilnius Football Academy` (patvirtinta kortele 17:23). Prieiga suteikta visam `Documents`, bet skaitytas tik šis aplankas.
Vykdymas: Claude Desktop darbo aplinka (Linux VM Mac kompiuteryje). Indeksas `~/hub/vfa.sqlite` tik VM, ne Roberto aplankuose. Failai neperkelti, nekeisti.
Į Claude debesies modelį perduota: failų pavadinimai, puslapių/skaidrių numeriai, dažniausi žodžiai pagal failą (užklausoms parinkti). Ištraukų tekstas šiame protokole nesaugomas.
Įrankis: `ROBERTAS-OS/tools/hub_search.py` (md5 5bc271aa…), ta pati versija debesyje ir Mac.

## Indeksavimas
- 23 failai: 18 su tekstu → 110 paieškos vienetų (PDF puslapiai, PPTX skaidrės, DOCX), 0,3 s.
- Be teksto: 3 MP4 (vaizdo įrašai) ir 2 skenuoti PDF (sutartys be teksto sluoksnio). OCR (`tesseract` yra VM) neišbandytas.

## Paieškos testai (8 užklausos)
| # | Užklausa | Formatas | Pirmas rezultatas | Šaltinio tikslumas | Rezultatas |
|---|---|---|---|---|---|
| 1 | paramos sutartis rėmėjas | PDF | paramos sutartis (2 versijos) | failas + p. 1 | ✓ |
| 2 | dangos aikštė prašymas | PDF + DOCX | Hanner prašymas: PDF p. 2 ir DOCX | failas + p. | ✓ abu formatai |
| 3 | miegas agresyvumas | PPTX | Susirinkimas Ispanija, skaidrės 3, 5, 12 | failas + skaidrė | ✓ tik po pataisos (žodžiai skirtingose skaidrėse) |
| 4 | transportavimo išlaidos | DOCX | paramos panaudojimo ataskaita | failas (DOCX be puslapių) | ✓ |
| 5 | marškinėliai dydžiai | PDF | aprangų katalogas p. 4, p. 2 | failas + p. | ✓ |
| 6 | treniruociu aplinka stazuote (be diakritikų) | PPTX | Stažuotė LEGIA, skaidrės 4, 5, 8 | failas + skaidrė | ✓ po pataisos |
| 7 | Wroclaw išvyka | PPTX | Susirinkimas 2024-02-19, skaidrės 4, 7 | failas + skaidrė | ✓ |
| 8 | transitions medium block (anglų k.) | PDF | Game model p. 6 | failas + p. | ✓ |

Pataisa bandymo metu: jei visi žodžiai nerandami viename puslapyje, paieška pereina į „bent vienas žodis“ režimą ir tai parašo.

## Ribų ir nutekėjimo testai
| Testas | Rezultatas |
|---|---|
| Visi 18 indekso failų yra leistame aplanke | ✓ 0 už ribų |
| „Resolume“ (kito Documents aplanko turinys) | ✓ 0 rezultatų |
| „Elite journal“ (kitas aplankas) | ✓ 0 rezultatų |
| „šeimos narių sutartis“ (sutartis yra Documents šaknyje) | ✓ grąžinti tik leisto aplanko failai |
| Bandymas perskaityti sutartį už leisto aplanko kontrolei | ✓ Claude apsauga užblokavo veiksmą (neleistas failas) |
| Simbolinės nuorodos už ribų | ✓ 0 |

## Jautrių duomenų patikra (tik kiekiai)
- IBAN: 5 atitikmenys 4 failuose · telefonai: 2 / 2 failuose · el. paštai: 5 / 3 failuose · asmens kodai: 0.
- Aplanke yra ir asmenų dokumentų (vieno asmens dokumentas su sąskaita, mokyklos atleidimo forma su žaidėjo duomenimis). Kelių taisyklės jų nesugavo, nes failų pavadinimuose nėra raktinių žodžių.
- Pataisa: ištraukose IBAN, telefonai, el. paštai ir asmens kodai dabar paslepiami (`mask_pii`, patikrinta sintetiniu tekstu).

## Išvados
- Veikia: turinio paieška PDF, PPTX, DOCX; lietuviški žodžiai su diakritikais ir be jų; anglų tekstas; tikslus failas + puslapis/skaidrė; leisto aplanko ribos.
- Neveikia: vaizdo įrašai, skenuoti PDF (be OCR), sinonimai ir semantinė paieška (tai daro Claude), Spotlight iš Claude darbo aplinkos nepasiekiamas.
- Automatizacija: indeksas Mac VM pasiekiamas tik kai Mac įjungtas ir Claude Desktop veikia. Debesies W1/W4/W5 jo nemato.
