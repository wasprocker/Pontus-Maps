# Pontus Maps

Experiment för Sensus IHU 3.0. Testa två sätt att visa en karta med samma app. Testbilderna är fiktiva. Appen läser ingen position, tar inte emot CarPlay-video och ger ingen vägledning.

## Installera

Lägg till `wasprocker/Pontus-Maps` manuellt i Homebrew under Repositories. Välj Pontus Maps under Apps. Appen ligger utanför Discover och har eget ID `0x000000B8`. Avbryt om en annan app redan använder det ID:t. Pontus Diagnostics har ett separat ID.

## Testa när bilen står parkerad

Det finns ingen automatisk kontroll av hastighet eller växelläge. Avsluta före körning. Avbryt direkt om instrumenten beter sig oväntat.

### Version 0.2.0

Öppna helskärm och välj **Kör serien**. Du kan också köra varje del separat. Testet frågar om bilen står parkerad, men kontrollerar inte rörelse. Avbryt om bilen eller ljudet beter sig oväntat.

1. **B Förardisplay** öppnar den separata bildytan och jämför två storleksavläsningar. Målet är 640 × 480. Ett instabilt svar gör att storleken kasseras. Appen kontrollerar om funktionerna Show (1), Hide (2), Flip (4) och WaitForFlipDone (8) finns utan att anropa dem. Summan 15 visar bara att alla fyra finns. B skriver aldrig till instrumentens bildminne. Det kan inte avgöra om bilen visar kartan utan Navigation+.
2. **A Egen mediakälla** väntar upp till tre sekunder på ljudfokus. Musik kan pausas. Titta mellan mätarna efter A0 med bara text, därefter A1 med blå etta och A2 med orange tvåa. Varje steg varar normalt tre sekunder. T, 1 och 2 anger vilka anrop Sensus accepterade. En saknad bild hindrar inte övriga steg. När ljudfokus försvinner avbryts försöket. Välj din vanliga ljudkälla igen vid behov.
3. **C CarPlay** testar ytan och koordinaterna på mittskärmen med en lokal testbild. Tryck mitt i den gröna cirkeln fem gånger per format. Ramen visar bildens gräns. Appen testar sin tilldelade helskärmsyta, 748 × 840 och 748 × 480 utan att sträcka bilden. Tryck utanför bilden skickas aldrig vidare. Resultatet visar träffar, största avstånd från målet bland träffarna i skärmpixlar och eventuella missar. Måttet inkluderar hur noggrant du siktar. Vid storleksändring eller 30 sekunders tidsgräns per format avbryts testet.
4. Markera vad du såg under A. Ta ett foto av resultatet. Gå om du vill till hemvyn och tillbaka. Räknaren visar om appen överlevde bytet och fick tillbaka helskärmen. Resultaten finns bara i appens minne. En pågående serie avbryts vid vybyte och återstartar inte automatiskt.

Om B nekas eller A inte får ljudfokus kan du koppla bort CarPlay och köra bara det testet igen. Anteckna om telefonen var inkopplad. Ett misslyckat B hindrar normalt inte A eller C. Serien stoppas om grafikbiblioteket beter sig oväntat eller om ljudfokus förloras eller återställningen misslyckas.

## Mål för Apple CarPlay

Målet är Apple CarPlay över hela den tilldelade mittskärmen med rätt proportioner och pekkoordinater. Det ska fungera även när den separata kartan i förardisplayen är otillgänglig. [OpenIHU för 3.0](https://github.com/x119/OpenIHU/tree/main/docs/carplay-fullscreen) beskriver bilens 748 × 480 och 748 × 840. Appens egen yta mäts vid körning. `Viewport.js` innehåller anpassningen av bildstorlek och pekkoordinater. C använder lokala mål för att testa samma beräkning.

Version 0.2.0 ansluter inte till telefonen. En kompatibel mottagare, avkodning, styrning, ljud och återanslutning efter vybyte återstår. Inga ändringar görs i bilens firmware eller ordinarie CarPlay. En godkänd C-serie säger inget om video, ljud eller anslutning.

## Teknik och begränsningar

Referenser för gränssnitten är [grafik på IHU 3.0](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/clusterout.c), [ljudfokus](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/sound.c) och [medieinformation](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/dim.c). Mediegränssnittet uppges enbart ge text på IHU 3.0. Vi testar både text och bilder.

Bygget använder [SPAppstore](https://github.com/aaayd/SPAppstore/tree/a5ff9c18846f41927f01d5d5110e9dc9ea142e59). Se [.github/workflows/build.yml](.github/workflows/build.yml) för beroenden. Kör `python build.py`, `python simulate.py` och `python screen.py` i en ren arbetskatalog med källfilerna. ARM-simulatorn testar den packade binärfilen mot simulerade gränssnitt. Qt-testet kontrollerar tryckytor och skapar [förhandsbilder](preview/). Inget av dessa test kan verifiera bilens faktiska visning.

Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)

SPAppstore-komponenter och anpassningar omfattas av [PolyForm Noncommercial 1.0.0](https://github.com/aaayd/SPAppstore/blob/a5ff9c18846f41927f01d5d5110e9dc9ea142e59/LICENSE.md). Licenstexter för SPAppstore och OpenIHU följer med installationspaketet.
