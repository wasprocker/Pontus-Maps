# Pontus Maps

Experiment för Sensus IHU 3.0. Testa två sätt att visa en karta med samma app. Testbilderna är fiktiva. Appen läser ingen position, tar inte emot CarPlay-video och ger ingen vägledning.

## Installera

Lägg till `wasprocker/Pontus-Maps` manuellt i Homebrew under Repositories. Välj Pontus Maps under Apps. Appen ligger utanför Discover och har eget ID `0x000000B8`. Avbryt om en annan app redan använder det ID:t. Pontus Diagnostics har ett separat ID.

## Testa när bilen står parkerad

Det finns ingen automatisk kontroll av hastighet eller växelläge. Avsluta före körning. Avbryt direkt om instrumenten beter sig oväntat.

1. Välj **B Andra bildytan** först. Bekräfta att bilen är parkerad. Appen ber grafikbiblioteket öppna bildyta 2, läser storleken om öppningen lyckas och släpper objektet. Ingen bild skickas till mätarna. Vi vill veta om storleken är 640 × 480, annan eller om försöket nekas. Storleken bevisar varken att bilen visar ytan eller att Navigation+ kan ersättas.
2. Välj **A Egen mediakälla** med Visa nuvarande media valt i bilens inställningar. Testet kan avbryta pågående musik. Appen begär underhållningsljudet och väntar upp till 1,5 sekunder på besked. Om Sensus ger ljudfokus skickas text och bild A1 och efter fyra sekunder A2. Se efter vad som verkligen syns mellan mätarna. Appen spelar inget ljud.
3. Vid stopp eller efter åtta sekunder försöker appen rensa sina uppgifter om den har kvar ljudfokus och meddelar att uppspelningen upphört. Välj din vanliga ljudkälla igen vid behov. Om Sensus nekar, tar tillbaka ljudet eller inte svarar avbryts försöket.
4. Markera vad som syntes under A i helskärm och fotografera båda resultatraderna. 2/2 avser accepterade anrop. Svaren försvinner när appen stängs. Appen skickar inga data över nätet.

## Teknik och begränsningar

Detta är ett experiment med inofficiella gränssnitt. Appen kan misslyckas eller stängas. Resultat i simulatorn garanterar inte samma beteende i bilen. B visar inga kartor och använder inga bildbuffertar, register eller funktioner för att ändra synlighet. A ändrar medieprioriteten i appens manifest till 0. Den använder endast underhållningsljudets resursgränssnitt. Appen kan inte garantera att förra ljudkällan återgår automatiskt.

Referenser för gränssnitten är [grafik på IHU 3.0](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/clusterout.c), [ljudfokus](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/sound.c) och [medieinformation](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/dim.c). Mediegränssnittet uppges enbart ge text på IHU 3.0. Vi testar både text och bilder.

Bygget använder [SPAppstore](https://github.com/aaayd/SPAppstore/tree/a5ff9c18846f41927f01d5d5110e9dc9ea142e59). Se [.github/workflows/build.yml](.github/workflows/build.yml) för beroenden. Kör `python build.py`, `python simulate.py` och `python screen.py` i en ren arbetskatalog med källfilerna. ARM-simulatorn testar den packade binärfilen mot simulerade gränssnitt. Qt-testet kontrollerar tryckytor och skapar [förhandsbilder](preview/). Inget av dessa test kan verifiera bilens faktiska visning.

Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)

SPAppstore-komponenter och anpassningar omfattas av [PolyForm Noncommercial 1.0.0](https://github.com/aaayd/SPAppstore/blob/a5ff9c18846f41927f01d5d5110e9dc9ea142e59/LICENSE.md). Licenstexter för SPAppstore och OpenIHU följer med installationspaketet.
