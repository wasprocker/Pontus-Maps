# Pontus Maps

Experiment för Sensus IHU 3.0. Testa två sätt att visa en karta med samma app. Testbilderna är fiktiva. Appen läser ingen position, tar inte emot CarPlay-video och ger ingen vägledning.

## Installera

Lägg till `wasprocker/Pontus-Maps` manuellt i Homebrew under Repositories. Välj Pontus Maps under Apps. Appen ligger utanför Discover och har eget ID `0x000000B8`. Avbryt om en annan app redan använder det ID:t. Pontus Diagnostics har ett separat ID.

## Testa när bilen står parkerad

Det finns ingen automatisk kontroll av hastighet eller växelläge. Avsluta före körning. Avbryt direkt om instrumenten beter sig oväntat.

### Version 0.3.0

Testerna fungerar utan inkopplad iPhone. Kör med bilen parkerad. Håll uppsikt över instrumenten och avsluta före körning. Det här är inofficiella tester på IHU 3.0 med osäker kompatibilitet. Låt bilens ordinarie varningar gå först.

* **Visa B** körs endast separat. Appen mäter den andra bildytan och kontrollerar att Qt dessutom erbjuder exakt två skärmar med en separat sekundär skärm på 640 × 480. Om båda kontrollerna lyckas försöker den visa ett litet fönster med B och TEST i 2,5 sekunder. Appen gömmer fönstret vid stopp, vybyte eller förlorat skärmval. Kontrollera själv om något syns. Det går att ha 640 × 480 i GraphicsLib men bara en Qt-skärm. Fönstret kan då inte visas. Inga register eller gemensamma bildbuffertar skrivs. **Mät B** finns kvar utan fönster.
* **Kör serien** mäter B, kör minikartan, försöker spela lokal video och testar pekytan. Avbrott vid vybyte, förlorat ljud eller fel i återställningen. Om serien avbryts kan resten köras separat.
* **Minikarta** begär ljudfokus. I läget Visa nuvarande media ska du titta mellan mätarna efter M1–M4 (två sekunder vardera) och M5–M8 (en sekund vardera). Varje uppdatering har ett eget filnamn. Notera var bilderna eventuellt börjar släpa eller hoppas över. Markera vad som syntes. Räknaren avser accepterade anrop. **Text + bild** upprepar det ursprungliga testet med A0, A1 och A2.
* **Ljud** kan pausa musiken. Bildrensning och återlämning av ljudet redovisas separat. Appen begär återlämning när den är klar. Om bilen redan tagit över kvitterar appen stoppet. En accepterad begäran garanterar inte att en tidigare källa spelar igen. Välj den själv vid behov. Om frigöringsfunktionen saknas avstår appen från att begära ljudet.
* **Video** provar en sex sekunder lång, ljudlös film med en fiktiv rutt i 748 × 840. Tryck på kartan för att se omräknade koordinater. Spelaren kräver att bilens Qt har QtMultimedia och en användbar avkodare. Om de saknas kan du ändå köra pektestet. Tiden gäller spelarens tidslinje. Bekräfta själv om bilden rör sig.
* **Pektest** har 15 mål. Tryck på de gröna cirklarna i appens helskärmsläge, 748 × 840 och 748 × 480. Resultaten visar träffar, största avstånd från mitten bland träffarna och eventuella missar.

Ta ett foto av resultatsidan innan du går hem. Resultaten ligger i minnet. Ingen bild eller bilinformation laddas upp.

### Mottagare för helskärm

Målet är Apple CarPlay på mittskärmen oberoende av förardisplayen. [OpenIHU för 3.0](https://github.com/x119/OpenIHU/tree/main/docs/carplay-fullscreen) beskriver bildformaten. `Receiver.h` testar videodelen vid bygge. Den läser längdprefixade AVC-enheter i kompletta sampel, kontrollerar storlek, väntar på SPS, PPS och nyckelbild och lämnar Annex B till en avkodare. Testet i `video_test.py` genererar en egen sekvens, kör den genom mottagarkoden och kontrollerar alla 90 avkodade bilder efter ompaketering. Byggdatorn använder FFmpeg och en C++-kompilator. Endast testfilmen spelas upp på Sensus. Qt-testet använder simulerad spelarstatus. Faktisk uppspelning måste kontrolleras i bilen. Transport, iPhone-session, strömmande avkodning, ljud och återföring av tryck till telefonen återstår. Inga ändringar görs i bilens firmware.

Referenser för ljud och bild är [ljudfokus](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/sound.c), [återlämning](https://github.com/klusekP/SensusCarPlay-Source/blob/main/src/voice.h) och [grafik på IHU 3.0](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/clusterout.c). Den separata fönstervägen använder Qt och har inte verifierats i bil.

Bygget använder [SPAppstore](https://github.com/aaayd/SPAppstore/tree/a5ff9c18846f41927f01d5d5110e9dc9ea142e59). Se [.github/workflows/build.yml](.github/workflows/build.yml) för beroenden. Kör `python build.py`, `python simulate.py` och `python screen.py` i en ren arbetskatalog med källfilerna. ARM-simulatorn testar den packade binärfilen mot simulerade gränssnitt. Qt-testet kontrollerar tryckytor och skapar [förhandsbilder](preview/). Inget av dessa test kan verifiera bilens faktiska visning.

Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)

SPAppstore-komponenter och anpassningar omfattas av [PolyForm Noncommercial 1.0.0](https://github.com/aaayd/SPAppstore/blob/a5ff9c18846f41927f01d5d5110e9dc9ea142e59/LICENSE.md). Licenstexter för SPAppstore och OpenIHU följer med installationspaketet.
