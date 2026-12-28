# Pontus Maps

Trådbunden CarPlay för Sensus IHU 3.0. Pontus RX ingår i appen. Du kan visa CarPlay på mittskärmen och en karta i mediarutan mellan mätarna. Separata lokala GPX-verktyg finns kvar.

## 0.12.0 • Starta CarPlay

1. Parkera och välj **Visa nuvarande media** i förardisplayens inställningar. Koppla ur telefonen och avsluta andra CarPlay-appar.
2. Välj **Starta CarPlay**. Anslut din iPhone via USB och godkänn anslutningen på telefonen. Öppna Apple Kartor och välj en rutt.
3. Öppna **Meny** för att dölja kartan eller visa den igen. Om en annan ljudkälla har tagit över behöver du själv välja **Visa kartan igen**. Du kan återgå med **Visa CarPlay** eller välja **Avsluta CarPlay**. Hemknappen och vybyten avslutar sessionen.

Standardläget väntar upp till 90 sekunder på den första bilden. En aktiv session har ingen testnedräkning. Om kartströmmen tystnar rensas mediarutan efter fyra sekunder. Visningen återupptas vid ny bild om appen hade ljudfokus. Vid avbrott, koppla ur telefonen och välj **Starta CarPlay igen**.

Ljuduppspelning, mikrofon och Siri saknas. Musik kan pausas. Tillfälliga skärmbilder och kartor kan ligga kvar vid fel. Starta och hantera appen när bilen är parkerad. Den har ingen automatisk rörelsekontroll. Förlita dig inte på den lilla mediarutan som enda vägledning.

![Startvyn](preview/start.png)

## Installera

Lägg till `wasprocker/Pontus-Maps` manuellt i Homebrew under Repositories. Välj Pontus Maps under Apps. Appen ligger utanför Discover och har eget ID `0x000000B8`. Avbryt om en annan app redan använder det ID:t. Pontus Diagnostics har ett separat ID.

## 0.11.0 • Hel kartvy mellan mätarna

Två separata prov under **Testlägen**. Endast när bilen står parkerad. Avsluta direkt om instrumenten påverkas. Ingen automatisk kontroll av hastighet eller växelläge.

1. Välj **Testram** med telefonen urkopplad. I tio sekunder visas en grön ytterram på 640 × 480 och en orange ram på 640 × 384. Kontrollera vilka hörn (1–4) som syns mellan mätarna. Den stora bilden på mittskärmen är en förhandsvisning.
2. Välj **Hel kartvy**. Starta och anslut sedan din iPhone. Välj en rutt i Apple Kartor. Testet begär en separat kartström på 640 × 384 och visar hela bilden utan beskärning med start på rad 40. Provet varar högst 60 sekunder och stoppas om skärmen försvinner eller kartan slutar uppdateras i 2,5 s. Ingen mediaruta eller ljudbegäran används här. Kartbilder kan finnas kvar i den tillfälliga mappen vid fel.
3. Läs resultatet efter stopp. **Ingen separat Qt-skärm** innebär att bara mittskärmen kan användas av det här provet, även om bildytan mäter 640 × 480. **Separat fönster öppnades** behöver bekräftas visuellt. Kartbilder räknar färdiga bilder, oberoende av var de visades. Välj **Bara karta** i det vanliga testet för mediarutan.

[Stormbreaker 0.1.3](https://github.com/mazzarin/sensus-apps/blob/main/sources/Stormbreaker-0.1.3.zip) beskriver ett befintligt kartlager och förutsätter att bilens egen karta redan kan visas. Här används samma bildstorlek och vertikala placering med Pontus RX. Endast ett separat Qt-fönster på en verifierad sekundär skärm används för instrumenten. Inga ändringar i displaychipet, Volvos CarPlay-process eller bilens utrustningsval. Detta aktiverar inte Sensus Navigation.

![Testram i simulator med en skärm](preview/wide-test.png)

## Testlägen för mottagaren

**Parkerat försök i högst 60 sekunder.** PontusRX ingår i paketet och körs bara på begäran. Inga andra Homebrew-appar behövs. Starta inte samtidigt med en annan mottagare. Originalet i Sensus kan hinna ansluta först. Stäng av delat Wi-Fi, använd bara din egen telefon och koppla ur den innan du startar testet. Huvudenheten måste redan ha CarPlay. Välj **Visa nuvarande media** i förardisplayen.

1. Öppna **Testlägen**, välj **Båda** och starta. Anslut telefonen när appen ber om det. Ge tillstånd på telefonen om den frågar. Välj Apple Kartor och en rutt på telefonen. Telefonen väljer kartapp och om den skickar en separat bild för förardisplayen.
2. **Mittskärm** avkodar bara huvudbilden. **Bara karta** avkodar bara instrumentbilden. Båda kanalerna begärs i varje läge för att jämföra. Vänta tills mottagaren stannat och koppla ur telefonen mellan försöken.
3. Fotografera räknarna efter testet, utan adresser eller personuppgifter. Svar är telefonens HTTP-status. Anslutningar visar om telefonen nådde mottagaren. Verifierad 1 betyder slutförd verifiering. Skärmval 1 betyder att telefonen känner till den andra skärmen. Kontrollera antal inkomna och avkodade bilder separat. Godkänt bildanrop visar inte vad som syntes i bilen.
4. Avsluta före körning. Återanslut telefonen för vanlig CarPlay. Kontrollera att ljud och backkamera fungerar som vanligt.

**Begränsningar** Det nya kontinuerliga läget har testats i simulator. Funktionen i olika bilar kan variera. Testet ändrar inga brandväggsregler och stoppar inte Volvos mottagare. Om bilen stoppar inkommande trafik kan telefonen tacka ja utan att någon session startar. Upptäckt gäller en lokal CarPlay-tjänst via Bonjour och IPv6 link-local. Gränssnittet identifieras inte fysiskt som USB. Parkoppling sparas inte. Ingen ljuduppspelning, mikrofon eller Siri. Musik kan pausas. Den vanliga Sensus-ytan används, ingen ändring av navigationsutrustning. De tre vanliga lägena begär 748 × 856 och 640 × 480. Huvudbilden visas nerskalad till 374 × 428 i hela appytan med upp till fyra bilder per sekund. Enkla tryck stöds. Kartan beskärs till mitten och visas i mediarutan med upp till en bild per sekund. Den kan vara för liten för att läsa.

**Integritet** Huvudbild och karta kan visa privat information. Tillfälliga BMP- och PNG-bilder i `\\Temp\\PMX…` kan ligga kvar vid avbrott eller låsta filer. Ingen molnöverföring. Inga skärmbilder i rapporten.

Byggtestet växlar mellan två syntetiska H.264-strömmar, 12 bilder per skärm i vardera av två körningar med olika kartformat. Den portabla C-avkodaren jämförs med FFmpeg för varje färgkanal. Testet körs på byggdatorn. ARM-simuleringen använder simulerade svar från mottagaren. Ingen telefon är ansluten i dessa tester.

![Pontus RX i simulatorn](preview/carplay.png)

### Källkod till mottagaren

PontusRX.exe är ett separat kommandoradsprogram under GPLv3. Det byggs med `python rxbuild.py` i samma miljö som byggflödet. Mappen RX i paketet innehåller licenser, ändringar och källhänvisningar. Baserat på LIVI av Lasse Heitgres och [SensusCarPlay av klusekP](https://github.com/klusekP/SensusCarPlay-Source/tree/e9e8c5f6351948a73a8d050e7a2f2966ccda2b5b). FFmpeg och anpassningen för ARM kommer från [aaayd/SensusAndroidAutoPlus](https://github.com/aaayd/SensusAndroidAutoPlus/tree/93e9860196d650f248c2351cb865b2ebbd9f1fd3). Byggskriptet hämtar dessa exakta källversioner och bygger endast de delar som behövs. Programmet använder sin egen identitet, bilens befintliga autentisering och en egen session. Inga ingrepp i andra program, displayregister eller firmware. Simulatortesterna använder syntetiska mottagarsvar och bilder. De verifierar inte iPhone, parkoppling eller mottagning i bil.

## Testa när bilen står parkerad

Det finns ingen automatisk kontroll av hastighet eller växelläge. Avsluta före körning. Avbryt direkt om instrumenten beter sig oväntat.

### Tre vyer via albumomslaget i 0.8.0

Välj **Visa nuvarande media** i Sensus. I Pontus Maps väljer du **Översikt → Visa demo** med bilen parkerad. Du behöver varken telefon eller USB. Demot visar en fiktiv sträcka i 30 sekunder. Jämför bilderna i mediarutan och på mittskärmen. Sensus kan godkänna bilden utan att den syns. Välj **Pilar** om bilden fastnar. Musiken kan pausas. Återställ din vanliga ljudkälla efteråt.

* **Nära** håller spårets riktning uppåt med fast skala. Nästa sväng närmar sig den blå pilen.
* **Översikt** visar hela spåret med norr uppåt. Den blå punkten flyttar sig mot den orange målringen.
* **Pilar** visar nästa riktningsändring. Om du startar ett eget GPX-spår med Pilar används inga tillfälliga kartbilder. Starta om med en kartvy för att tillåta dem.

Byt vy medan demot eller GPX-uppspelningen pågår. Pausa och hoppa tio sekunder åt gången för att jämföra samma punkt. Efter två minuter avslutas visningen även vid paus. GPS-matchning har ingen tidsstyrning för uppspelning. Knappen **Öppna appen** gäller Pontus Maps. Det här separata testet ändrar inte CarPlay.

![Nära och Översikt vid samma fyra punkter under demot](preview/album.png)

Blå markör visar positionen på spåret, grönt visar den återstående vägen, grått den passerade och orange nästa beräknade riktningsändring eller mål. Linjen längst ned visar hur långt spåret har kommit. Mediarutan har den storlek som Sensus väljer. Appen aktiverar inget navigationspaket.

För **Spela upp** och **Matcha** ritas den egna GPX-linjen på huvudenheten. Appen försöker behålla högst tre tillfälliga PNG-bilder i `\\Temp` med unika namn. De kan visa hela spårets form utan utskrivna koordinater. Appen försöker radera dem när visningen avslutas. Vid strömavbrott, krasch eller låst fil kan bilder bli kvar. Välj **Pilar** för att undvika bildfiler från din rutt. Om en bild inte kan sparas eller Sensus nekar den växlar appen till pilar. Du kan välja kartvyn igen. GPS-bortfall, vybyte eller förlorat ljudfokus avbryter testet.

### Kartläge i 0.6.0

Välj **Kartläge → Läs från bilen**. Två lokala läsningar jämförs. Varje fält visar ett stabilt råvärde, **Varierar** om svaren skiljer sig eller **Okänt** om läsfunktionen saknas. En pil visar skillnaden mot föregående avläsning. Uppgifterna finns bara kvar i den öppna appen. Vid vybyte markeras resultatet som tidigare avläst.

Märk den avlästa bakgrunden med **Tom**, **Media** eller **Karta** utifrån vad som redan är valt i Sensus. Om du vill jämföra två lägen kan du välja en annan tillgänglig bakgrund i Sensus och läsa igen. Märkningen är manuell. Om kartvalet saknas i Sensus kan appen inte lägga till det.

Instrument och IHU-nivå använder samma läsgränssnitt som [SPAppstore](https://github.com/aaayd/SPAppstore/blob/main/core/platform/hardware.c). Bakgrund följer [SensusAndroidAutoPlus](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/car.c). För navigation provas bara ett exakt, ännu obekräftat funktionsnamn `GetNavigationSystemAndInternetMap`. Det kan saknas helt. Ingen koppling till OrBits parameter 223 har verifierats. Varken en viss kod eller en bildyta på 640 × 480 bevisar navigationsstöd.

Den här sidan läser inga fordonsidentifierare och begär varken GPS eller ljud. Den saknar anslutning till OrBit och skriver inga bilinställningar. Simulatorn använder påhittade värden.

### Biltest i 0.5.0

Välj **Visa nuvarande media** i förardisplayen. Öppna Pontus Maps i helskärm och tryck **Biltest → Kör hela testet → Parkerad, kör**. Första gången rekommenderas utan andra projektionsappar. Räkna med 35 sekunder. Musik kan pausas. Du behöver varken telefon, USB-minne eller fabriksnavigation.

* Självtestet använder egna provdata för tio kontroller av spår, avstånd, svängar, GPS-format och tvetydiga positioner.
* Appen mäter den andra bildytan och räknar Qt-skärmar. Den begär mediarutan och mäter svarstid. Den ritar aldrig direkt i instrumentens bildminne.
* T1–T2 är enbart text. P1–P7 visar fem olika pilar och målsymboler, sedan samma högersväng med 120 respektive 60 meter. M1–M8 visar en serie kartbilder. D1–D3 innehåller egna avståndssiffror i bilden, 300, 150 och 50. Titta efter skillnaden mellan vad som syntes och vad Sensus godkände.
* GPS mäts parallellt i 20 sekunder. Antal svar, avlästa värdepar, ändringar och svarstider visas. Tider inkluderar appens avläsningsintervall. Ett identiskt upprepat värde kan vara en parkerad bil eller ett gammalt svar. Med en egen Pontus.gpx visas även träffar på spåret och längsta följden. Testbilderna är alltid fiktiva.
* Om GPS saknas fortsätter bilddelen. Om ljudfokus nekas fortsätter GPS-delen. Vid förlorat fokus, vybyte eller Stopp avbryts serien. Kontrollera alltid bild och ljud efteråt. OK betyder att en begäran accepterades.
* Markera allt som syntes och fotografera resultatet. Kör **Bara bild** för att jämföra med en annan ljudkälla eller **GPS + GPX** utan att begära mediarutan. Bläddra med knappen uppe till höger. De fyra senaste rapporterna finns i minnet medan appen är öppen. Inga koordinater eller filer ingår i rapporten.
* Video, pektest, ljudton och läsning av instrumentinställningar finns kvar under **Tester**. De ingår inte i Biltest. Biltest mäter inte en CarPlay-session.

### Separata navigationsprov

Välj **Visa nuvarande media** i förardisplayen. Stäng andra projektionsappar. Ljudet kan pausas. Välj din vanliga ljudkälla igen vid behov.

1. **Visa demo** kör en fiktiv sträcka på 540 meter i 30 sekunder. Leta efter högerpil, vänsterpil och mål mellan mätarna. Siffran för skickade bilder visar bara att Sensus godkänt begäran.
2. **Läs GPS** räknar svar och koordinatpar som inte är helt noll i 15 sekunder. Det visar att data finns, inte att bilen har en giltig position. Ingen mediaruta begärs.
3. **Spela upp** läser `Pontus.gpx` i roten på ett USB-minne och spelar upp rutten på en minut utan GPS. Appen söker i UH0–UH9, USB0–USB9, övriga UH-volymer och sedan i sin egen data-mapp. Sökvägar och GPS-gränssnitt återstår att bekräfta i bilen.
4. **Matcha** läser samma fil och begär bilens GPS i högst två minuter. Prova parkerad nära en enkel del av spåret. Två mätningar nära spåret krävs före visning. Appen avslutar vid förlorad matchning, uteblivna uppdateringar eller byte av vy. Appen använder inget nätverk. Se information om tillfälliga bilder ovan.

Använd ett enkelt GPX-spår med en enda trkseg eller en rte, UTF-8, vanliga lat/lon i decimalgrader, högst 512 KiB, 3 000 punkter, 20 m–100 km totalt, högst 2 km mellan punkterna. XML-kommentarer, DTD, CDATA och prefix på GPX-taggar stöds inte. Punkter närmare än en meter filtreras bort. Avstånd och pilar bygger på spårets geometri. Kurvor kan ge falska svängar och vägskäl kan missas. Ingen vägdatabas eller omräkning. GPS-formatet är experimentellt. En unik tolkning inom 30 m från spåret krävs. En gammal position som upprepas kan inte skiljas från en parkerad bil. Använd aldrig för körning.

[Lysview för 3.0](https://github.com/Zephyre195/lysviewv2.0/tree/main/ihu30) och [Mjolnir samt Stormbreaker](https://github.com/mazzarin/sensus-apps) skiljer på mittskärmens bild och instrumentens kartvy. Här används en separat, långsam visningsloop med högst en begäran per sekund i mediarutan och stopp vid förlorat fokus. GPS-gränssnittets namn och anropsform bygger på [Lysviews positionskod](https://github.com/Zephyre195/lysviewv2.0/blob/main/view/online.c). Inget byte av instrumentläge eller modifiering av CarPlay görs.

### Tidigare tester under Tester

Kör utan CarPlay till att börja med. Filmerna är avsiktligt ljudlösa. Bara knappen **Testton** spelar ljud.

1. **Kör serien** mäter B, jämför tre kartformat via A, visar en referenssekvens och provar tre filmer följt av 15 pekmål. Avbryt om instrument eller ljud beter sig oväntat. Efter ett avbrott kan du köra enskilda tester.
2. **Testton** är ett eget val. Kontrollera att volymen är låg. Lyssna efter en kort ton. Kontrollera sedan om den vanliga ljudkällan fungerar. Välj den själv vid behov.
3. **Läs B** är separat. Kör sist. Notera värdena för instrumenttyp och vy. Fotografera hela resultatsidan innan du stänger. Resultaten finns bara i minnet.

#### B · Förardisplay

**Mät B** öppnar och mäter den andra bildytan två gånger. 4/4 betyder att fyra funktioner finns i GraphicsLib. Appen anropar ingen av dem. Den räknar skärmarna som Qt rapporterar och kontrollerar om AppSettingLib har en funktion för att läsa valet av bakgrund. Bara **Läs B** anropar läsfunktionerna för instrumenttyp och bakgrundsval. De två råvärdena har ingen verifierad tolkning på IHU 3.0. Frågetecken betyder att värdet saknas. Läs igen efter ett manuellt byte i bilens meny för att jämföra. Om appen startar om försvinner tidigare mätningar. Om Qt-antalet inte kan läsas visas ett frågetecken. En bildyta på 640 × 480 kan finnas även när Qt bara ser en skärm.

Om Qt rapporterar två skärmar ersätts Mät B med **Visa B**. Den försöker öppna ett litet fönster i 2,5 sekunder om det finns exakt två olika Qt-skärmar, en verifierad primär skärm och en separat på 640 × 480. Ett avslag visar inte att en licens saknas. Appen ändrar inga inställningar i bilen, låser inte upp Sensus Navigation och skriver inte direkt till register eller bildbuffertar.

#### A · Kartformat

Välj **Visa nuvarande media** i bilen. **Format** jämför blå 1 (200 × 200 med text), gul 2 (640 × 480 med kort text) och grön 3 (640 × 480 utan text). Titta efter de fyra hörnprickarna, om någon bild blev större och om någon uteblev. Markera resultatet på mittskärmen. Sensus bestämmer bildstorleken. Antalet skickade bilder visar accepterade anrop.

**Minikarta** behåller M1–M8 från 0.3.0. **Text + bild** upprepar A0, A1 och A2. Båda kan pausa musiken. Bildrensning och begäran om att släppa ljudet visas var för sig.

#### C · Mittskärm

Först visas 16 bilder från en avkodad film som en animerad bildserie utan videospelare. Sedan provas H.264 i 748 × 840, 576 × 648 och 748 × 480. Appen kontrollerar att filerna finns vid start. PNG OK betyder att Qt laddade bildserien. En separat MediaPlayer provar i tur och ordning fil-URL, absolut sökväg och relativ sökväg, med fördröjd uppspelningsstart. Appen visar koder för varje försök och lämnar bakgrunden genomskinlig under filmtestet. Det gör att ett eventuellt videolager under fönstret får synas. Testa om kartan rör sig i varje del. Ett millisekundvärde visar enbart hur långt spelaren kom. Vid 0 ms står S för Qt-status, P för uppspelningsläge, A för tillgänglighet, U för att en källa registrerats och T för startsteg. T3 anger att uppspelning begärts. Olika filmer och sökvägar testas tillsammans. Ett lyckat försök behöver följas upp för att isolera vilken faktor som gjorde skillnad. Fel följt av en siffra är spelarens felkod. Pekvärdena gäller appens yta, 748 × 840 och 748 × 480 i den ordningen.

#### D · Ljud

En kort, mjukt tonad signal på ungefär 60 ms skickas bara till Sensus musikkanal efter beviljat ljudfokus. Sex buffertar på 1 920 byte ersätter den stora bufferten. Vid förberedelsefel 11 görs ett andra försök i 44,1 kHz efter att den första kanalen stängts. B följt av en siffra anger vilken buffert som gav fel. Ingen ändring av volym eller ljudavstängning. Buffert klar betyder att drivrutinen lämnat tillbaka ljuddata. Bara du kan verifiera att tonen hördes. Appen försöker stänga kanalen och släppa ljudet även vid avbrott. Testet sparar det tidigare kartresultatet.

### Mottagare för helskärm

I 0.10.0 ingår PontusRX. Följande äldre tester av lokal video finns kvar för felsökning. [OpenIHU för 3.0](https://github.com/x119/OpenIHU/tree/main/docs/carplay-fullscreen) beskriver bildformaten. `Receiver.h` testar videodelen vid bygge. Den läser längdprefixade AVC-enheter i kompletta sampel, kontrollerar storlek, väntar på SPS, PPS och nyckelbild och lämnar Annex B till en avkodare. Testet i `video_test.py` genererar en egen sekvens, kör den genom mottagarkoden och kontrollerar alla 90 avkodade bilder efter ompaketering. Byggdatorn använder FFmpeg och en C++-kompilator. På Sensus körs lokala filmer och en bildserie. Qt-testet använder simulerad spelarstatus. Faktisk uppspelning måste kontrolleras i bilen. Den äldre testspelaren är oberoende av PontusRX. Inga ändringar görs i bilens firmware.

Referenser för ljud och bild är [ljudfokus](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/sound.c), [återlämning](https://github.com/klusekP/SensusCarPlay-Source/blob/main/src/voice.h) och [grafik på IHU 3.0](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/src/clusterout.c). Den separata fönstervägen använder Qt och har inte verifierats i bil.

Bygget använder [SPAppstore](https://github.com/aaayd/SPAppstore/tree/a5ff9c18846f41927f01d5d5110e9dc9ea142e59). Se [.github/workflows/build.yml](.github/workflows/build.yml) för beroenden. Kör `python build.py`, `python simulate.py` och `python screen.py` i en ren arbetskatalog med källfilerna. ARM-simulatorn testar den packade binärfilen mot simulerade gränssnitt. Qt-testet kontrollerar tryckytor och skapar [förhandsbilder](preview/). Inget av dessa test kan verifiera bilens faktiska visning.

Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)

SPAppstore-komponenter och anpassningar omfattas av [PolyForm Noncommercial 1.0.0](https://github.com/aaayd/SPAppstore/blob/a5ff9c18846f41927f01d5d5110e9dc9ea142e59/LICENSE.md). Licenstexter för SPAppstore och OpenIHU följer med installationspaketet.
