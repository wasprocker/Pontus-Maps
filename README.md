# Pontus Maps

Experiment för Sensus IHU 3.0. Testa två sätt att visa en karta med samma app. Testbilderna är fiktiva. Appen läser ingen position, tar inte emot CarPlay-video och ger ingen vägledning.

## Installera

Lägg till `wasprocker/Pontus-Maps` manuellt i Homebrew under Repositories. Välj Pontus Maps under Apps. Appen ligger utanför Discover och har eget ID `0x000000B8`. Avbryt om en annan app redan använder det ID:t. Pontus Diagnostics har ett separat ID.

## Testa när bilen står parkerad

Det finns ingen automatisk kontroll av hastighet eller växelläge. Avsluta före körning. Avbryt direkt om instrumenten beter sig oväntat.

1. Öppna helskärm. Välj **A Albumomslag** och **Kör A**. Bekräfta att bilen är parkerad. Titta på Nu spelas mellan mätarna. Appen ber Sensus visa A1 med en blå etta och efter fyra sekunder A2 med en orange tvåa. Efter åtta sekunder eller vid stopp försöker appen rensa sina uppgifter. Låtinformationen kan påverkas. Välj om musikkällan om den gamla informationen inte återkommer.
2. Markera vad som syntes **mellan mätarna**. Siffran 2/2 betyder bara att medieanropen accepterades. Aktiv ljudkälla kan påverka resultatet. Appen begär ingen ljudprioritet under testet. Vid utebliven bild kan testet upprepas med CarPlay frånkopplat. Anteckna vilken ljudkälla som var aktiv.
3. Välj **B Kartvy** och **Kör B**. Under åtta sekunder visas en simulerad rutt på mittskärmen. Appen kontrollerar om sex grafikfunktioner finns, utan att anropa dem. Grafikmask 63 innebär att alla hittades. Det säger inget om möjligheten att visa kartan bakom ratten. Ingen yta öppnas och inget bildminne i förardisplayen ändras.
4. Fotografera båda resultatraderna i helskärm efteråt. Svaren försvinner när appen stängs. Appen skickar inga data över nätet.

## Teknik och begränsningar

[Mediegränssnittet](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/dim.c) uppges på IHU 3.0 kunna visa enbart text. Att bilens egen CarPlay-funktion visar omslag innebär inte att en fristående app har samma stöd. [Kartvisning på förardisplayen](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/clusterout.c) kräver separat hantering av bildytor. B testar därför bara förutsättningarna och en lokal bild. Bitarna i masken är Open (1), GetWidth (2), GetHeight (4), Show (8), Flip (16) och WaitForFlipDone (32).

Bygget använder [SPAppstore](https://github.com/aaayd/SPAppstore/tree/a5ff9c18846f41927f01d5d5110e9dc9ea142e59). Se [.github/workflows/build.yml](.github/workflows/build.yml) för beroenden. Kör `python build.py`, `python simulate.py` och `python screen.py` i en ren arbetskatalog med källfilerna. ARM-simulatorn testar den packade binärfilen mot simulerade gränssnitt. Qt-testet kontrollerar tryckytor och skapar [förhandsbilder](preview/). Inget av dessa test kan verifiera bilens faktiska visning.

Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)

SPAppstore-komponenter och anpassningar omfattas av [PolyForm Noncommercial 1.0.0](https://github.com/aaayd/SPAppstore/blob/a5ff9c18846f41927f01d5d5110e9dc9ea142e59/LICENSE.md). Licenstexter för SPAppstore och OpenIHU följer med installationspaketet.
