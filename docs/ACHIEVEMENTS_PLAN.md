# Achievements — ontwerp en voortgang tot en met fase 6

Stand: 24 december 2026. Doel: alle 50 gameplayprestaties van RA-game 6184 als referentie voor een eigen officiële RecompLauncher-set. Fase 1 beperkt zich tot de SDK-communicatie. De eigenaar heeft expliciet bepaald dat alle 50 achievementnamen een eigen naam krijgen. De RA-namen in de inventaris zijn uitsluitend referenties; ook de uiteindelijke beschrijvingen worden zelfstandig geformuleerd.

## Huidige situatie

- `CMakeLists.txt` bouwt de native cartridgecode met `gbarecomp_add_game`, met `src/game_entry.cpp` en `src/discord_presence.cpp`. Bootstrap-only keert eerder terug. De lokale preparation launcher bouwt uit de eigen ROM. Zie `docs/LAUNCHER.md`, `docs/PUBLICATION.md`, `docs/SOURCE_SETUP.md`, `docs/TECHNICAL.md` en `docs/TESTING.md`. `docs/RECOMPLAUNCHER.md` is historisch: manifest en catalogusregistratie bestaan inmiddels.
- `recomplauncher.json` format 1 gebruikt input `game`, `--prepare={input:game}`, daarna `--play`, beide met `--data={data}`. Het manifest noemt saves, config en keybinds. `src/local_launcher.cpp` start de voorbereide speler via CreateProcessW (Windows) of execv (Linux). De environment wordt geërfd. Test `RL_SESSION` en de levensduur van het ouderproces expliciet in fase 1.
- GBARecomp houdt guestgeheugen in `external/gbarecomp/src/gba/gba_bus.h`: EWRAM 256 KiB (0x02000000–0x0203FFFF), IWRAM 32 KiB (0x03000000–0x03007FFF), afzonderlijke IO, VRAM, palette, OAM, ROM en cartridge-save. `active_bus()` uit `runtime_bus_bridge.h` geeft de huidige bus. Const RAM-pointers en `native_ram_read<1/2/4>` bieden side-effectvrije reads. Voor de SDK is een begrensde bytekopie van beide canonieke RAM-gebieden voldoende. Controleer overflow, volledige range, null bus, endian en returnwaarde. Vermijd IO-reads en willekeurige hostpointers. De SDK roept de reader direct aan met het regeladres. RA-offsets vereisen afzonderlijke mappingverificatie.
- `RunOptions::extended_view_frame` wordt in `configure_game` gekoppeld aan `update_discord_scene`. In `runtime.cpp` roept `publish_extended_view_frame` deze callback vanuit de framestart-hook, bij setup en ook elders in de presentatie aan. De callback bevat `frame_count` en `state_epoch`. Eén aanroep is dus niet gegarandeerd één gameplayframe. Verifieer normale, headless/TCP-paden en dedupliceer op epoch/frame. Gebruik zo nodig een echte emulated-frame-hook.
- Discord gebruikt 32-bit Simoleons op `0x03003954` en locatie op `0x03004334`, met locatie-ID 0–49 en ongeveer één sample per seconde. Herbruikbare adreskennis; geen bewijs van een veilige gameplay- of save-ready-gate. Preserveer Discord en zijn aparte IPC-thread; gebruik SDK op runtime-thread. Linux Discord mist nog IPC, onafhankelijk van de Linux-support van SDK.
- Geen title-level quest-, skill-, relatie- of aankoopcallbacks aangetroffen in `src/game_entry.cpp`. Geen bestaande achievement-SDK in title-build of `external/`. `external/tsbodp` en `out/symbols/sims_rev0_symbols.tsv` bieden gerichte ingangen voor onafhankelijk geheugenonderzoek.
- Batterij-save wordt door runtime geladen en geflusht (`runtime.cpp`, `save_loaded path`), maar in-game slotselectie laadt later WRAM. Savestate-herstel verhoogt `g_runtime_state_epoch`; debug/replay, rewind, cheats en mod cheats bestaan. Epoch alleen dekt ingame slotload niet. `GBARECOMP_CHEATS` schrijft bij framestart. Zoek de succesvolle slotload/new-game/commit-routine en bevestig het laadmoment met private fixtures. Markeer savestate/rewind, cheats, debug-write, replay en beïnvloedende mods Casual vóór evaluatie. Geen saveformaatwijziging.

## Bronnen en compatibiliteit

- [RA game 6184](https://retroachievements.org/game/6184): auteur voiceofautumn, 50 prestaties, 400 oorspronkelijke punten, 2 missable. Publieke zoekweergave toont alle 50. Voor de eerste 20 zijn individuele linktargets gecontroleerd. De overige IDs en exacte missable-tags vragen een geautoriseerde RA-export. Omschrijvingen hieronder zijn eigen korte parafrases van de doelen.
- [RA supported hashes](https://retroachievements.org/game/6184/hashes): één ondersteunde bestandsnaam `Sims, The - Bustin' Out (USA, Europe) (En,Fr,De,Es,It,Nl).gba`, gelijk aan lokaal. Hashwaarde zelf kon niet worden uitgelezen. [API GetGameHashes](https://api-docs.retroachievements.org/v1/get-game-hashes) vereist een API-key. Lokaal met `Get-FileHash` vastgesteld: SHA-1 `fb5662172fadebf4577f6f6f163741fc041c11e6` (komt overeen met `game.toml` en `src/game_entry.cpp`); MD5 `e429ce307fe06dbcd7724552ff0339d7` (volledig ROM-bestand; geen bewezen RA-hash). Vergelijk de officiële RA GBA-hash met de geregistreerde set. Geen Rev 1 ondersteuning geclaimd.
- [Catalogus](https://recomplauncher.com/game/thesims-bustinagain): werkelijke game-ID `thesims-bustinagain`, onderscheiden van repository, mod-ID en RA-ID. Catalogusversie `0.2.0-alpha.2`; CMake-versie `0.1.0`, publicatiedocs noemen ook Linux alpha.3. Gebruik werkelijke releaseversie, verifieer prerelease-filtering; geen release is getest voor achievements.
- [SPEC.md](https://github.com/elripalda/RecompAchievements/blob/main/docs/SPEC.md) volledig gelezen. Ook [integratieguide](https://github.com/elripalda/RecompAchievements/blob/main/docs/adding-it.md), [header](https://github.com/elripalda/RecompAchievements/blob/main/sdk/include/rl_achievements.h), [implementatie](https://github.com/elripalda/RecompAchievements/blob/main/sdk/src/rl_achievements.c), [CMake](https://github.com/elripalda/RecompAchievements/blob/main/sdk/CMakeLists.txt) en [licentie](https://github.com/elripalda/RecompAchievements/blob/main/LICENSE).
- **Productregel:** de [RecompAchievements README](https://github.com/elripalda/RecompAchievements) en guide bepalen dat hun sets eigen werk zijn; RA-sets worden niet gekopieerd. Dezelfde in-game prestaties zelfstandig detecteren is een voorstel onder voorbehoud van akkoord van RecompAchievements. Gebruik eigen titels, teksten, triggers en ingebouwde iconen voor publicatie, tenzij uitdrukkelijke toestemming voor overname is verkregen. De optionele SDK-RA-integratie werkt rechtstreeks naar RA in Casual-modus en levert geen RecompLauncher-unlocks op. Dit valt buiten de opdracht.
- Officiële rauwe RA-regels en codenotes waren via de bekeken publieke route niet beschikbaar. Geen RA-conditie overgenomen. Vraag zo nodig auteur/onderhouders om toegestane technische informatie en verifieer ROM en adresruimte.

## Architectuur en SDK

| Optie | Beoordeling |
|---|---|
| A. Geheugen, `source: memory` | Aanbevolen. Guest-RAM blijft bestaan; één reader en SDK-framekoppeling, regels centraal beheerd; geen hooks per achievement. Onderzoek spelerstatus, transient waarden en samengestelde regels. |
| B. Events, `source: events` | Officieel ondersteund. Hier zijn nieuwe guest-hooks, indices en zelfgeschreven overgangslogica nodig. Geschikt waar een echte semantische gebeurtenis beschikbaar is. |
| C. Gecombineerd | SPEC-voorbeeld bevat trigger en event; de SDK kan beide berichten versturen. De lijst heeft één source en guide beschrijft aparte modellen. Zonder bevestiging van servervalidatie en event-routing voor een memory-lijst geen hybride lijst plannen. |

- Statische C-library `rl_achievements` via `add_subdirectory(.../sdk)` en link aan native speler. Bevat rcheevos en cJSON, Linux Threads/m. `RL_ACH_RETROACHIEVEMENTS=OFF`. Pin broncommit en behoud SDK- en MIT-notices. Controleer MinGW en Linux inclusief ROM-free source preparation.
- `rl_ach_set_info("thesims-bustinagain", releaseversie)` en `rl_ach_init("gba", read_ram, context)` bij geldige sessie en bus. `rl_ach_connected()` controleert verbinding. Init kan 0 geven terwijl reconnect mogelijk blijft. `rl_ach_shutdown()` bij echte shutdown.
- `RL_SESSION` bevat Windows named pipe of Linux socket. Newline JSON, SDK stuurt `hello` met SDK, console, memory en optioneel game/version. Launcher stuurt `list`, unlocked IDs en `quiet`. SDK evalueert rcheevos-regels per `rl_ach_frame` en meldt `list_ok`, `unlock`, `progress`, `broken`; `peek`/`mem` voor development.
- SDK herstelt verbinding ongeveer elke twee seconden via `hello` en `list`. Belangrijke berichten wachten in-process en worden opnieuw verstuurd. Launcher dedupliceert, toont toasts, bewaart voortgang en synchroniseert. Live progress kan verdwijnen tijdens disconnect; queue is geen duurzame offline-database. Test disconnect voor/na unlock, dubbele berichten en procesherstart.
- Events: `rl_ach_event(name)` en `rl_ach_event_earlier(name)` (bestaande saveprogress, Casual). Geen eventnamen gedefinieerd voor memory-ontwerp. `rl_ach_native`, `rl_ach_presence` en leaderboards buiten scope.
- `rl_ach_save_loaded()` zodra een succesvolle load voltooid is, vóór volgende evaluatie. `rl_ach_casual(reason)` bij save state, rewind, cheat/debug en relevante mods. Launcher bepaalt Ranked op actieve sessie, eigen save, timing, load, instellingen, plausibiliteit. Casual blijft zichtbaar. Een memoryregel wordt bij activatie pas gewapend na minstens één onwaar frame.
- **Laadvalkuil:** gelezen SDK-implementatie verzendt bij `rl_ach_save_loaded` alleen het bericht; bestaande rcheevos-regels worden niet expliciet gereset. Test false→load true, true→load true, load→false→live true en multi-stage/hit conditie. Vereis een correcte per-rule load/rearm-oplossing met upstream of aantoonbaar correcte trigger-guards vóór pilotpublicatie. Geen shutdown/re-init gokken, want dit kan de queue verliezen.
- Standalone zonder `RL_SESSION` is in normale SDK-mode inert. Officiële SDK-testmode (`RL_ACH_TEST`, `RL_ACH_TEST_LOG`) en `sdk/tests/fake_launcher.py` beschikbaar. Alleen private sessie of mock met synthetische waarden, geen echte accounts.

## Inventaris, mapping en voortgang

Nummer = voorgesteld stabiel RL-ID, nog niet gepubliceerd. RA-ID afzonderlijk. Bronnaam is identificatiemetadata, omschrijving eigen formulering. De categorie is een voorgesteld RL-type, `missable?` is een nog onbevestigd risico. Geen geïmplementeerde unlocks.

| Code | Benodigde gamestate en bewijs | Automatische geschiktheid en testmethode |
|---|---|---|
| P | Actieve doelenreeks wordt afgerond via condition_finish_group; zie fase 3 voor de geheugenindeling. | Headless getest met overgang en negatieve controles per hoofdstuk. |
| W | Laatste reeks (4,5) afronden met alle vijf eerdere reeksen voltooid. | Headless getest vóór/na finale, laden en herstart; credits nog in-game verifiëren. |
| S | Zes skillwoorden vanaf 0x030039E8, hoogste byte per woord. | Live overgang 9 naar 10 bij een vaardigheidsupdate; zie fase 4. |
| R | 24 signed relaties op 0x03003989 + 4 × NPC-index. | Bekende NPC naar +100 via display_menu_write_relation. Zie fase 4. |
| A | Signed gemiddelde op 0x03003982, berekend over 24 slots. | 98 naar minstens 99, controle van de som en van de UI-waarde. |
| N | Daddy Bigbucks, index 4, signed byte 0x03003999. | -99 naar -100; -128 is onbekend. |
| M | Simoleons op 0x03003954, 32-bit read in bestaande code. Bevestigde gameplay/ready-gate en strikt >50000 nodig. | Goed; fixture 49999/50000/50001, menu, slotload, reconnect en vergelijking UI. |
| L | Miniatuurllama 200 naar de actieve inventaris; huisdierindex 5 plus eigendomsvlag. | Aankoop, volle tas, ander dier, al in bezit bij laden. |
| J | Acht rangen vanaf 0x03004085. Zie fase 5 voor de volgorde. | Per baan rang 4 naar 5 én promotiescherm. |
| H | Artikel 210 via catalogus 11 met afgeronde betaling. | Verkeerde winkel, andere aankoop, mislukte transactie en slotwissel. |
| C | Stoel 82 oppakken in de riolen (scène 43) en bevestigde inventarisschrijving. | Enkel betreden, verkeerd meubel, thuis oppakken, volle tas en state-herstel. |

Status T = technisch mogelijk (bestaand adres, trigger nog onbewezen), O = onderzocht (doel en kandidaatbron, mapping ontbreekt), U = nog onbekend (mapping is hypothese). Moeilijkheden E = eenvoudig, G = gemiddeld, D = moeilijk. Automatische geschiktheid en tests volgen per rij de mappingcode. Publicatieblokkade is setacceptatie en SDK/compatibiliteitsvalidatie.

| RL | RA-ID | RA-naam | Doel / specifieke state | Pt | Type | Mapping | Moeilijkheid | Status |
|---:|---:|---|---|---:|---|---|---|---|
| 1 | 102814 | It's all in the family | Eerste doelenreeks afronden | 5 | progression | P | G | Headless getest |
| 2 | 102815 | Agriculture | Hoofdstuk 1 afronden | 5 | progression | P | G | Headless getest |
| 3 | 102816 | Into the Big Ben | Hoofdstuk 2 afronden | 10 | progression | P | G | Headless getest |
| 4 | 102818 | On the move | Hoofdstuk 3 afronden | 10 | progression | P | G | Headless getest |
| 5 | 102819 | Mansion Madness | Hoofdstuk 4 afronden | 10 | progression | P | G | Headless getest |
| 6 | 102820 | S.I.M. phone home | Laatste hoofdstuk voltooien | 25 | win | W | D | Headless getest |
| 7 | 102808 | Master Chef | Koken maximaliseren | 5 | overig | S | G | Headless getest |
| 8 | 102809 | Gnomish Engineering | Techniek maximaliseren | 5 | overig | S | G | Headless getest |
| 9 | 102810 | Michelangelo | Creativiteit maximaliseren | 5 | overig | S | G | Headless getest |
| 10 | 102811 | Arnold Schwarzenegger | Lichaamskracht maximaliseren | 5 | overig | S | G | Headless getest |
| 11 | 102812 | Albert Einstein | Logica maximaliseren | 5 | overig | S | G | Headless getest |
| 12 | 102813 | Insert random Admin name here | Charisma maximaliseren | 5 | overig | S | G | Headless getest |
| 13 | 102823 | Wanted: "Hogger" | Maximale vriendschap Dusty Hogg | 5 | overig | R | G | Headless getest |
| 14 | 102824 | W Gon Give It To Ya | Maximale vriendschap Mad Willy Hurtzya | 10 | overig | R | G | Headless getest |
| 15 | 102825 | I'm on my bulk! | Maximale vriendschap Eddie Renalin | 5 | overig | R | G | Headless getest |
| 16 | 102826 | Mad Bull Bucki | Maximale vriendschap Bucki Brock | 5 | overig | R | G | Headless getest |
| 17 | 102827 | Sugar Daddy | Maximale vriendschap Daddy Bigbuck | 5 | overig | R | G | Headless getest |
| 18 | 102828 | Lawful Chaotic | Maximale vriendschap Dan D. Mann | 5 | overig | R | G | Headless getest |
| 19 | 102829 | Fisherman's Friend | Maximale vriendschap O. Phil McClean | 5 | overig | R | G | Headless getest |
| 20 | 102830 | Ghosts Ahoy | Maximale vriendschap Ephram Earl | 5 | overig | R | G | Headless getest |
| 21 | — | Baywatch | Maximale vriendschap Misty Waters | 5 | overig | R | G | Headless getest |
| 22 | — | Pizza Time | Maximale vriendschap Chet R. Chase | 5 | overig | R | G | Headless getest |
| 23 | — | Seamen | Maximale vriendschap Olde Salty | 5 | overig | R | G | Headless getest |
| 24 | — | My trinket's on cooldown | Maximale vriendschap Nicki Knack | 5 | overig | R | G | Headless getest |
| 25 | — | Boku No Uncle | Maximale vriendschap je oom | 5 | overig | R | G | Headless getest |
| 26 | — | Smooth Criminal | Maximale vriendschap Giuseppi Mezzoalto | 5 | missable? | R | D | Headless getest |
| 27 | — | Slackin' Off | Maximale vriendschap Duane Doldrum | 5 | overig | R | G | Headless getest |
| 28 | — | What can I do for an A+? | Maximale vriendschap Daschell Swank | 5 | overig | R | G | Headless getest |
| 29 | — | Don't make me angry | Maximale vriendschap Vernon Peeve | 5 | overig | R | G | Headless getest |
| 30 | — | Borderline Personality Disorder | Maximale vriendschap Mel Odious | 5 | overig | R | G | Headless getest |
| 31 | — | PhD in Literature | Maximale vriendschap Claire Clutterbell | 5 | overig | R | G | Headless getest |
| 32 | — | PhD in Medicine | Maximale vriendschap Maximilian Moore | 5 | overig | R | G | Headless getest |
| 33 | — | Nora 2020! | Maximale vriendschap Nora Zeal-Ott | 5 | overig | R | G | Headless getest |
| 34 | — | Rockin' Out | Maximale vriendschap Vera Vex | 5 | overig | R | G | Headless getest |
| 35 | — | Book Buster | Maximale vriendschap Hester Primm | 5 | overig | R | G | Headless getest |
| 36 | — | I make it rain | Maximale vriendschap Lottie Cash | 5 | overig | R | G | Headless getest |
| 37 | — | I got 99 problems but a Sim ain't 1 | Populariteit 99 halen | 25 | missable? | A | D | Headless getest |
| 38 | — | Predicting the Time Skip | Relatie Daddy Bigbuck naar -100 | 25 | overig | N | G | Headless getest |
| 39 | — | Neo Daddy Bigbuck | Meer dan 50.000 Simoleons bezitten | 25 | overig | M | E | Headless getest |
| 40 | — | ASPCA Approved | Miniatuurllama verkrijgen | 10 | overig | L | D | Headless getest |
| 41 | — | Master Mower | Mower Madness rang 5 | 10 | overig | J | G | Headless getest |
| 42 | — | Brewmaster | Smoothie Slider rang 5 | 10 | overig | J | G | Headless getest |
| 43 | — | Mega-Hulk | Powerlifter rang 5 | 10 | overig | J | G | Headless getest |
| 44 | — | Cappy | Bait Flinger rang 5 | 10 | overig | J | G | Headless getest |
| 45 | — | The King! | Jam Session rang 5 | 10 | overig | J | G | Headless getest |
| 46 | — | Little Caesar | Pizza Pandemonium rang 5 | 10 | overig | J | G | Headless getest |
| 47 | — | Cliff Master | Cliff Diver X rang 5 | 10 | overig | J | G | Headless getest |
| 48 | — | Mutagen Master | Petri Dish rang 5 | 10 | overig | J | G | Headless getest |
| 49 | — | We're doing a sequel | Papiertje kopen bij Cheat Ninja | 10 | overig | H | D | Headless getest |
| 50 | — | Astronomical | Verborgen kamer vinden en sterrenstoel meenemen | 5 | overig | C | D | Headless getest |

Moeilijkheidsschatting: 1 eenvoudig, 43 gemiddeld, 6 moeilijk. De relatiecluster heeft één gedeelde mappingtaak; werkelijke moeilijkheid kan veranderen. De missable-kandidaten komen uit opmerkingen rond arrestatie en populariteit; bevestig officiële tags en alternatieve manieren in-game.

## Conceptlijst voor format 1

De actuele, lokale [fase-5-lijst](../config/achievements.json) bevat alle 50 prestaties en 400 punten. De lege memory-envelop hieronder is het historische ontwerp van fase 0. De concrete gebeurtenis en keuze voor `events` staan bij fase 2.

Bovenstaande 50-rijen metadata-inventaris dient als basis voor de eigen set. Alle punten zijn 5, 10 of 25; SDK staat ook 50 toe. `progression` voor 1–5, `win` voor 6, `missable` alleen na bevestigde classificatie, `type` weglaten voor gewone prestaties. `bonus: true` is voor extra uitdagingen buiten Beaten/Mastered; voorlopig geen bonus, zodat alle 50 meetellen voor Mastered. Beaten vereist alle progression en minstens één win. Iconen kunnen worden weggelaten (default ster) of officiële namen gebruiken zoals `coins:gold`, `heart`, `flag`, `trophy`. Gebruik geen RA-badges.

Format-1 envelop voor een handshake-test. Geen uploadklare achievementset: echte triggers ontbreken nog. `copies` is syntactisch geldige SHA-1 naar lokaal gecontroleerde ROM; Easy Setup-herkenning moet nog worden geverifieerd. `versions` ontbreekt tot de eerste versie echt getest is.

```json
{
  "format": 1,
  "game": "thesims-bustinagain",
  "source": "memory",
  "console": "gba",
  "copies": ["sha1:fb5662172fadebf4577f6f6f163741fc041c11e6"],
  "achievements": []
}
```

`copies` accepteert `sha1:` met hash of disc-serial. Setupcontrole. `versions` accepteert bijvoorbeeld `1.4.0`, `1.4.0, 1.4.2`, `1.4.x`, `>=1.4.0`, `>=1.2 <2.0`. Gebruik na test een echte release en verifieer prerelease-filtering; launcher stuurt buiten bereik geen lijst. `voids` bevat werkelijke bootprofiel-settingkeys die Casual maken; pas toevoegen nadat keys zijn vastgesteld. Elk item krijgt numerieke stabiele `id`, eigen `title` en `description`, toegestane `points`, optioneel `type`, `icon`, `bonus` en een echte door rcheevos geparseerde `trigger`. Voor rij 39 is bestaand 32-bit geldveld bewezen; exacte trigger uitgesteld wegens boot/save-gating, SDK-loadgedrag en controle van de UI-grenswaarde. Developer hub controleert de uiteindelijke lijst.

## Roadmap

Elke fase krijgt een kleine wijziging met gericht bewijs. Fase 6 is gedeeltelijk uitgevoerd.

| Fase | Werk | Acceptatiecriteria | Afhankelijkheden | Rollback |
|---|---|---|---|---|
| 0 | Analyse, inventaris, ontwerp | 50 rijen, 400 punten, onderbouwde architectuur en openstaande mapping vastgelegd. | Publieke bronnen, lokale broncode | Alleen document herzien. |
| 1 | Minimale SDK, geen echte unlocks | Mock ontvangt juiste `hello`, `list`, `list_ok`, sessie en reconnect; empty-list geeft nul unlocks; standalone en automatische tests zonder UI/geluid. Windows/Linux bronbuild en prepare-inclusie. | Gepinde SDK, ID, releaseversie, toolchain, mock | SDK-link/adapter en prepare-inclusie terugdraaien; oude speler behouden. |
| 2 | Geldprestatie (39) met nieuwe naam | UI-waarde en threshold bevestigd; read en player-ready/loadgates aantoonbaar; 50000 faalt, 50001 live werkt eenmaal; boot, save/load, reconnect, herstart, cheats en false positives getest. Verifieer in mock en officiële draft/testsession. | Fase 1, akkoord set, geldig testlist schema, load-rearm | Regel niet publiceren of draft intrekken, adapter uitzetten; ID reserveren. |
| 3 | Doelen, hoofdstukken, finale (1–6) | Individuele pre/post traces, geen unlock bij enkel betreden gebied; finalezekerheid; Beaten-semantiek. | Fase 2, quest/flagmapping en campagnevalidatie | Betreffende conceptregels terugtrekken. |
| 4 | Skills, relaties, negatieve relatie en populariteit (7–38) | Gevalideerde maxima/indices; signed en sentinel tests; 24 NPC-fixtures, 6 skills; missable en negatieve/positieve tests. | Fase 2, state layout en slotload | Per cluster conceptregels verwijderen, bewezen mapping bewaren. |
| 5 | Llama, jobs, aankoop, stoel (40–50) | Valide item-, job- en contextrules, specifieke negatieve scenario's, missable/bonus bevestiging. | Fase 2, gerichte traces | Nieuwe draftregels verwijderen; werkende set bewaren. |
| 6 | Integrale validatie | 50/50 positief en negatief getest, totaal 400, alle titels en beschrijvingen origineel voor Bustin' Again, Beaten/Mastered, Windows/Linux, Ranked/Casual, save/load/new game/reconnect, offline standalone, geen regressie in performance/presence of preparation. Akkoord developer hub. | Alle mappings, releasekwaliteit en setreview | Lijstversie herstellen of tijdelijk incompatibel maken; geen unlockgegevens wissen, SDK-feature in vorige playerbuild uitschakelen. |

### Eerstvolgende concrete taak

Werk de testbundel in RecompLauncher bij met de gecorrigeerde tas (zie [Geforceerde doelen](#geforceerde-doelen)) voordat daar verder op wordt getest. Alle 50 doelen zijn in de echte speler geforceerd; verder spelen met de conceptlijst beantwoordt nog of alles in een normaal spel haalbaar is. Leg de vragen over turbo en Ranked voor aan het launcherteam. De koppeling met de officiële launcher is op 24 december 2026 gecontroleerd.

### Stand per fase tegenover de oorspronkelijke opdracht

| Fase | Klaar | Nog open |
|---|---|---|
| 0 | Inventaris, ontwerp en roadmap | 30 RA-ID's, exacte RA-voorwaarden, missable-tags en de geregistreerde RA-hash |
| 1 | Communicatie op Windows en Linux met de fake launcher | Geen; de handshake met de officiële launcher werkt met een lokale build en conceptlijst |
| 2 | ID 39 in code en synthetische tests | Een unlock van ID 39 in een normaal spel; geforceerd in de echte speler werkt het doel |
| 3–5 | Overige 49 doelen in code en synthetische tests; ID 1 en 2 ook in echte gameplay | De overige 47 doelen in een normaal spel verdienen; in de echte speler zijn ze geforceerd getest |
| 6 | Headless matrix en regressies op Windows en Linux, echte Windows-speler | Officiële Ranked/Casual, Beaten/Mastered en synchronisatie, native Linux-speler |

De eigen titels en beschrijvingen vervangen de RA-teksten op besluit van de eigenaar.

## Teststrategie

1. Unit-test reader met synthetische arrays: juiste EWRAM/IWRAM-bytes, little-endian 8/16/32-bit, nul-lengte, null bus, grens en overflow, ongeldige regio. Geen daadwerkelijke buswrites. Test epoch/frame dedup en load-gate met fictieve snapshots.
2. SDK-tests met `RL_ACH_TEST=1` of fake launcher. Gebruik unieke pipe/socket, aparte test-data en savepaden en geen echte accounts. Test handshake en list-parse, reconnect inclusief afgebroken bericht, idempotentie, normal shutdown, versiefilter, geen sessie. Minimaal SDK-target bouwen vóór een volledige ROM-preparationbuild. Alleen noodzakelijke SDK-tests.
3. Pilot met geïsoleerde synthetische WRAM-buffers. Controleer geldgrens, reset en save load. Trace in headless mode uitsluitend kopie/private save met audio uit en zonder echte `RL_SESSION`. Vergelijk met bestaande UI-waarde, controleer ongeïnitialiseerd geheugen en callback tijdens pause/menu/reset. Geen lange gameplayrun als kleine trace volstaat.
4. Voor progression, skills, relaties en jobs gebruik gecontroleerde korte pre/post tracefixtures en snapshots. Leg exacte adressen, bitmaskers, data-eigenaarschap en bewijs per regel hier bij. Per cluster een positieve integratietrace en per rij synthetische validatie, voor release een echte geïsoleerde pre/post trace per unieke toestand.
5. Alleen indien geen fixture bestaat een gerichte handmatige test: laad via aparte testinstallation private save net vóór doel, observeer vooraf, voltooi precies die actie, controleer UI en SDK-log, herlaad vóór herhaling. Voor finale vlak vóór laatste missie. Voor missable vóór en na relevant verhaalmoment. Geen game zichtbaar starten zonder de gebruiker; documenteer benodigde save/procedure in betreffende fase. Geen geluid bij automatische tests.
6. Ranked/Casual: eigen verse save met live unlock; bestaande gevorderde save mag niet spontaan Ranked unlocken; save state/rewind/cheat meldt Casual vooraf; reconnect en opnieuw geladen lijst mogen geen extra toast/unlock veroorzaken. Launcher bepaalt ranking. Test releasecompatibiliteit tegen lokale testlauncher of developer draft zonder echte profielen automatisch aan te passen. Vergelijk standalone gameplay, Discord, saves en frame pacing vóór/na. Geen bestaande saves wijzigen.

## Openstaande problemen en voortgang

- 50/50 doelen geïnventariseerd, 20/50 originele IDs gecontroleerd. Overige RA-ID's, exacte missable-types en geregistreerde RA-hash ontbreken. Officiële rauwe RA-condities niet beschikbaar via bekeken publiek toegankelijke bronnen. Geen toestemming voor kopiëren bevestigd; officiële setreview vereist.
- 50/50 lokaal geïmplementeerd en getest via de fake launcher met synthetische fixtures. De officiële validatie staat nog open. Geen gepubliceerde unlocks.
- Catalogus-ID vastgesteld. SHA-1 lokale ROM bevestigd. De handshake van de echte Windows-speler werkt met de fake launcher. Easy Setup-herkenning, releaseversies en de handshake met de officiële launcher nog te testen.
- Ingame slotload, state epoch en cheats uit omgeving en mods zijn headless met de echte Windows-speler gecontroleerd (fase 6). SDK-loadsemantiek in de officiële launcher, overige mods en debug-instrumentatie zijn nog open. Bij bestaande gebruikers mag memory-load niet spontaan Ranked toekennen; bij volgende echte prestatie kan de regel afgaan. Bespreek officiële methode voor reeds behaalde irreversibele progression met launcherteam voordat die regels live gaan. Geen eigen achievementopslag nodig.
- Geen build/game-uitvoering voor fase 0 nodig. Volg bestaande headless/testdocumentatie en behoud saves.

## Fase 1 — implementatie en communicatiebewijs

- SDK-pinning: `external/RecompAchievements` op commit `493eca89f4951a6055008bcdba83e00ed39aeae5`. CMake linkt `rl_achievements` statisch aan de native speler, RA-client uit. De ROM-vrije bootstrap blijft onafhankelijk. Windows- en Linux-packaging nemen de tracked SDK-bronnen en licenties mee voor offline preparation.
- `src/achievements.cpp/.h` gebruikt read-only EWRAM/IWRAM-views tijdens de SDK-framecall. `src/game_entry.cpp` koppelt deze aan de bestaande framecallback, behoudt Discord en dedupliceert frame/epoch. Geen eigen databases, unlockevents, regels, savehooks of wijzigingen aan het manifest. De SDK is inert zonder `RL_SESSION` of expliciete SDK-testmode.
- `SIMS_ACHIEVEMENTS_VERSION` is een expliciete CMake-cachewaarde voor de catalogusrelease. Bij lokale development is de waarde leeg en wordt het optionele `version`-veld weggelaten; de testclient bewijst het veld met een afzonderlijke testversie. Aan de gepubliceerde release moet vóór een echte lijst de werkelijke releaseversie worden gekoppeld.
- Windows MinGW SDK en testclient: build geslaagd. Fake launcher via een unieke named pipe: `hello`, `quiet`, nul regels in `list_ok`, correcte EWRAM- en IWRAM-bytes, afwijzing van ongeldige regio/overloop, disconnect/reconnect met tweede `hello` en `list_ok`, normale shutdown; nul unlocks. Standalone zonder sessie geslaagd. Een extra test via de bestaande ROM-vrije `--play` launcher, met synthetische speler en privé marker/data, bewijst sessie-overerving en proceslevensduur op Windows. Syntaxcontrole van gewijzigde `game_entry.cpp` geslaagd. De negen bestaande lokale preparation-tests en twee Linux-bridge-unit-tests zijn geslaagd; de Linux-bridge-test controleert `RL_SESSION` met gemockte `execve`.
- Linux-test is voorbereid met dezelfde testclient en de Unix-socket-route van de fake launcher. Deze Windows-machine heeft geen WSL/Linux-runtime. Linux-uitvoering, echte native player-build, volledige offline preparation en catalogusversiefilter zijn nog niet empirisch bevestigd. Er is geen echte game gestart en geen save of echt profiel gebruikt.

Reproduceer (Windows, vanuit projectroot en MinGW op PATH):

```powershell
cmake -S tests/achievements -B out/achievements-phase1 -G Ninja -DCMAKE_C_COMPILER=C:/msys64/mingw64/bin/gcc.exe -DCMAKE_CXX_COMPILER=C:/msys64/mingw64/bin/g++.exe -DCMAKE_BUILD_TYPE=Release
cmake --build out/achievements-phase1 --parallel 4
python tests/achievements/fake_launcher.py out/achievements-phase1/achievement_client.exe
python tests/achievements/fake_launcher.py out/achievements-phase1/achievement_client.exe build-bootstrap/TheSimsBustinAgainLauncher.exe
```

Op Linux: dezelfde CMake-build met `gcc`/`g++`; gebruik `python3 tests/achievements/fake_launcher.py out/achievements-phase1/achievement_client` voor de Unix-socket-test. Er worden uitsluitend synthetische geheugenbuffers en een lege lijst gebruikt.

## Fase 2 — A Nest Egg in SimValley

ID 39, 25 punten, eigen titel en tekst. Het doel is een overgang van hoogstens 50.000 naar meer dan 50.000 Simoleons door een positieve geldmutatie. De [lokale lijst](../config/achievements.json) is een concept voor de developer hub. De launcher verzorgt koppeling, opslag, deduplicatie per profiel, notificaties en ranking. De game verstuurt het event `simvalley_savings_crossed` eenmaal per proces. De SDK bewaart nog niet verstuurde events tijdens een onderbreking in hetzelfde proces.

**Waarom events voor deze pilot?** De memoryregel voor een hoog saldo zou ook waar worden door een slot te laden. De SDK reset actieve regels bij `save_loaded` niet zelf. In de lokale revisie zijn intussen de geldmutatie en de twee wereldinitialisaties geïdentificeerd. De officiële eventroute combineert een geobserveerde functieaanroep met een controle van de werkelijke RAM-uitkomst. De adapter behoudt de fase-1-reader voor de geheugentests. De ene conceptlijst gebruikt uitsluitend `source: events`. Voor een grotere set moet de bronkeuze opnieuw worden beoordeeld.

### Bewijs en grenzen

- SHA-1 van het lokale originele ROM-bestand gecontroleerd tegen `copies`. De rev0-symbolen in `out/symbols/sims_rev0_symbols.tsv` en de voorbereide lokale code bevatten de drie functie-ingangen met een observatiecallback. Deze adressen gelden alleen voor de gecontroleerde revisie.
- `external/tsbodp/config/rev0/build.json` koppelt `g_resource_game_state` en `g_save_world_init_state` aan 0x03003950. `include/frame_actor_actions.h` plaatst het saldo op +4. `src/frame/frame_add_game_value.c` (0x0801BC1C) telt een signed bedrag in R0 op en begrenst op 0–999.999. `src/scene/scene_catalog_option.c` gebruikt dit bij verkoop. Dezelfde geldbron op 0x03003954 wordt door Discord gelezen. De adapter bevestigt het voorspelde resultaat bij de volgende transactie of framecallback. Een directe write, een corrupt hoog saldo of precies 50.000 levert geen event op.
- `src/scene/scene_prepare_load.c` onderscheidt nieuw spel (`save_world_initialize`, 0x0801B630) van slotload (`save_stream_load_game_state`, 0x0801B704 via load_buffer). `src/save/load_game_state.c` herstelt het saldo direct uit drie bytes met tekenuitbreiding. Beide ingangen wissen een lopende transactie. Pas na initialisatie met een geldig saldo gaat de detector aan. Slotload meldt `save_loaded`; savestate-herstel via epochwijziging of teruglopende frameteller meldt ook Casual. De runtime-cheatomgevingsvariabele markeert de sessie Casual. Andere mod- en debugpaden blijven onderdeel van de bredere validatie.
- De speler gebruikt de bestaande observer `g_runtime_fn_entry_hook` alleen bij actieve SDK-sessies. Een reeds bezette debughook blijft staan, waardoor detectie in die situatie uitblijft. Deze observer kan native optimalisaties uitschakelen; controleer daarom vóór release de frametijden. Interpreterpaden en andere saldo-updates die deze routine overslaan zijn nog niet empirisch afgedekt.

### Headless bewijs op Windows

Na de fase-1-testbuild uitvoeren:

```powershell
cmake --build out/achievements-phase1 --parallel 2
python tests/achievements/money.py out/achievements-phase1/achievement_client.exe
```

Geslaagd met de echte SDK en een eigen named pipe. De test gebruikt synthetisch IWRAM, gesimuleerde guest-ingangen en een nagebootste epochwissel. Getest: rijke boot, 49.999 → 50.000 → 50.001, negatieve bedragen, ongeldige waarden, onverwacht eindbedrag, laden boven de grens, annuleren van een open transactie bij slotload en herstel, Casual-meldingen, verbreken van de verbinding vóór het verdienen, opnieuw verbinden met precies één event, opnieuw passeren van de grens, herstart met rijke save en reeds vrijgespeeld ID. Ook de fase-1-test via `--play` slaagde met lege lijst. Er is geen echt profiel of save gebruikt.

**Nog te bevestigen vóór publicatie:** in een privétestomgeving met een afzonderlijke save en een officiële testsessie het getoonde saldo vergelijken met de reader. Verkoop via de catalogus een artikel dat het saldo van maximaal 50.000 erboven brengt. Controleer één toast, herlaad een rijk slot, herstart en controleer de bewaarde voortgang. De synthetische test bewijst de berichtvolgorde; de echte UI, het laden van een echte cartridge-save, Ranked-classificatie en de officiële launcher zijn nog niet getest. De conceptlijst is nergens geüpload.

## Fase 3 — eerste doelen, hoofdstukken en eindspel

De zes eigen titels staan in [de lokale eventlijst](../config/achievements.json). De eerste vijf hebben type `progression`, de laatste `win`. Volgens de gepinde SPEC vereist Beaten alle vijf progression-prestaties en de win. ID 39 blijft een afzonderlijke prestatie. Publicatie en de profielstatus zijn in handen van RecompLauncher.

| ID | Eigen titel | Voorwaarde (rij en kolom vanaf nul) | Punten |
|---:|---|---|---:|
| 1 | Small Steps, Big Plans | Groep (0,0) afronden | 5 |
| 2 | Beyond the Barn Doors | Alle vijf groepen in rij 0 | 5 |
| 3 | Clocking In | Alle zes groepen in rij 1 | 10 |
| 4 | Room to Grow | Alle zes groepen in rij 2 | 10 |
| 5 | Keys to the Good Life | Alle zes groepen in rij 3 | 10 |
| 6 | One Last Launch | Groep (4,5) afronden met de vijf andere groepen van rij 4 voltooid | 25 |

### Mapping en detectie

De lokale rev0-referentie in `external/tsbodp/src/resource/conditions/` onderbouwt de mapping. `condition_finish_display_kind.c` gebruikt een tabel van afrondingen. De lokale rev0-tabel op 0x0805FAB4 bevat 29 groepen; de rijdefinities op 0x08059A3C bevestigen de aantallen 5, 6, 6, 6, 6. `condition_finish_group.c` activeert na de vijf gewone groepen van de laatste rij de vier opdrachten van groep (4,5). Dat is pas het begin van de finale. De verhaalmapping is afgeleid uit de gamecode en de beschreven doelen; exacte RA-voorwaarden zijn niet geverifieerd.

De bestaande spelerobserver geeft bij `condition_finish_group` (0x0802A3C8, Thumb) R0 als rij en R1 als kolom door. Symbolentabel, rev0-build.json en de lokaal voorbereide shard bevestigen het ingangspunt. `condition_group_active.c` en `condition_group_complete.c` lezen twee opeenvolgende bytes op `0x03003950 + 0x444 + 144 × rij + 24 × kolom`. Alleen een actieve, onvoltooide groep opent een kandidaat. Op het volgende onderscheiden frame moet de voltooiingsbyte 1 zijn. Meerdere groepen in hetzelfde frame passen in één bitmasker. Het slot laden, een nieuwe wereld initialiseren of een savestate herstellen wist openstaande kandidaten. De rapportage per proces overleeft deze overgangen.

`condition_initialize_prior_rows.c` en `condition_initialize_selected_group.c` kunnen eerdere doelen direct invullen zonder een live afronding. Daarom volstaan een hoofdstukkeuze, bezoek aan een locatie, overgang van de rij-index en reeds ingevulde statusbytes niet. Geen aanpassing aan het saveformaat of eigen voortgangsbestand.

### Headless controle

Voer na de SDK-build uit vanuit de projectroot:

```powershell
cmake --build out/achievements-phase1 --parallel 3
python tests/achievements/story.py out/achievements-phase1/achievement_client.exe
python tests/achievements/money.py out/achievements-phase1/achievement_client.exe
python tests/achievements/fake_launcher.py out/achievements-phase1/achievement_client.exe
```

Windows, echte SDK en geïsoleerde fake launcher: alle zes events exact één keer in volgorde, drie tijdens de onderbreking en drie na reconnect. Negatieve controles omvatten boot, geladen voltooide campagne, inactieve/ongeldige groep, ontbrekende schrijfbevestiging, onvolledig hoofdstuk, alleen activeren van de finale, slotwissel en epochherstel vóór bevestiging, dubbele afronding en herstart. Een laadmelding tussen de vijfde en zesde achievement controleert dat een slot vlak voor de finale nog geen win oplevert. De geldtest en lege-lijsttest slaagden ook. De gewijzigde spelerkoppeling doorstond de MinGW-syntaxcontrole.

De test gebruikt synthetisch IWRAM en gesimuleerde gastaanroepen. Echte campagneframes en de officiële Beaten-status zijn nog niet getest. Voor gerichte handmatige verificatie bij een latere privérelease: gebruik per rij een aparte private save vlak vóór afronding, controleer eerst dat alleen openen van het doelenmenu niets triggert, voltooi de resterende taak en bevestig het afrondingsbericht. Vergelijk het event met de wijziging van de voltooiingsbyte. Controleer bij de finale de vijf voorbereidingen apart, voltooi de laatste missie, controleer de eindscène en herlaad de voltooide save. Controleer voor ID 1 ook de eerste doelenreeks afzonderlijk. Dit vereist geen aanpassing aan bestaande gebruikerssaves.

## Fase 4 — vaardigheden, vriendschappen, rivaliteit en populariteit

[De conceptlijst](../config/achievements.json) bevat 32 nieuwe eigen titels en teksten (205 punten). De zes vaardigheden hebben IDs 7–12. De NPC-prestaties volgen de interne recordindex + 13, onafhankelijk van de sorteervolgorde in het telefoonboek. ID 37 gaat over populariteit en ID 38 over de negatieve relatie met Daddy Bigbucks. Allemaal gewone eventprestaties. De mogelijke missable-tags van 26 en 37 blijven ter verificatie. De namen uit de referentietabel dienen alleen voor het koppelen van de doelen.

### Rev0-bewijs

- De skill- en NPC-volgorde is afgeleid uit de lokale menuweergave en gecontroleerd aan de hand van de door de speler aangeleverde rev0-ROM met dezelfde SHA-1 als de conceptlijst. In `external/tsbodp/src/scene/scene_relation_grid_initialize.c` staan de zes labels vanaf tekstindex 265 in dezelfde volgorde als de skillrecords. `scene_relation_grid_draw_detail.c` kiest de naam op 6025 + recordindex, na omzetting van de gesorteerde menupositie naar die index. De Engelstalige tabel is gecontroleerd via `display/text_select_bank.c`, `text_set_resource.c` en `text_load_string.c`. De lookup begon bij de banktabel op 0x08D7419C. Geen ROM- of savebytes opgenomen in het project.
- De rev0-symbolen, build.json en de lokale gegenereerde functie-ingangen bevestigen de observatiepunten. `frame_update_attachment_parameter` (0x0803D02C), `frame_advance_parameter_level` (0x0803D0E8) en `frame_increment_parameter_level` (0x0803D1D8) gebruiken R0 als recordadres en R1 als index. Alleen de speler op 0x030039E8 en indices 0–5 tellen. Het niveau staat op 0x030039EB + 4 × index. Alleen 9 naar 10 telt. De lage 24 bits beschrijven voortgang binnen het niveau. Volgorde: koken, techniek, creativiteit, lichaam, logica en charisma.
- `external/tsbodp/include/display_menu_relation.h` en `src/display/menu_write_relation.c` bevestigen de sociale basis 0x03003960, relatieblok +0x20, records +0x08 en score +1. `display_menu_write_relation` (0x08035FA8) krijgt in R0 de speler, in R1 de NPC-index en in R2 de nieuwe score. De score is een signed byte van -100 tot 100; -128 betekent onbekend. Alleen een geldige eerdere score met een aangevraagde en daadwerkelijk geschreven grenswaarde telt. Voor Daddy Bigbucks (index 4) zijn +100 en -100 onafhankelijke prestaties.
- `display/menu_refresh_relation.c` deelt de som van bekende relaties door 24, ook bij minder bekende Sims. `display/menu_read_relation_average.c` levert het getoonde gemiddelde op 0x03003982 als signed halfword. Bij een stijging tot minstens 99 moeten de berekende en de opgeslagen score overeenkomen. Met 23 relaties op 100 geeft een laatste relatie van 75 nog 98; bij 76 wordt dat 99.
- De bestaande observer geeft nu ook R2 door. De adapter bevestigt de nieuwe waarden op het volgende frame of bij de volgende relatieaanroep. Een nieuwe wereld, ladend slot of gewijzigde epoch verwijdert openstaande kandidaten. De eenmaal gemelde events blijven per proces gemarkeerd; profielopslag en de uiteindelijke deduplicatie blijven bij RecompLauncher.

### Headless tests

Na de bestaande testbuild vanuit de projectroot:

```powershell
cmake --build out/achievements-phase1 --parallel 3
python tests/achievements/stats.py out/achievements-phase1/achievement_client.exe
```

Geslaagd op Windows met de echte SDK en geïsoleerde fake launcher. Zes offline skill-events kwamen via reconnect in volgorde aan. Daarna volgden de negatieve relatie, de 24 vriendschappen en de populariteit, elk één keer. Negatieve controles gebruikten onder meer een reeds gemaximaliseerd slot, verkeerde pointer, ongeldige index, fractie onder niveau 10, onbekende relatie, een andere NPC op -100, annulering tijdens slotload en savestate-herstel, opnieuw passeren van grenzen en een herstart. Een laadmelding bij 98 scheidt de positieve populariteitstest van de eerdere vriendschappen. De geld-, verhaal- en communicatietests slaagden ook. De gewijzigde spelerkoppeling doorstond de MinGW-syntaxcontrole.

De fixtures gebruiken uitsluitend synthetisch IWRAM en gesimuleerde routineaanroepen. Voor latere gameplayverificatie op een privéprofiel: laad een afzonderlijk slot met niveau 9, voltooi de training en vergelijk het menu met het event; herhaal via een vaardigheidsitem. Controleer iedere NPC met een laatste positieve interactie van 99 naar 100, Daddy afzonderlijk van -99 naar -100, en populariteit bij 98 naar 99 terwijl de laatste relatie onder 100 blijft. Herlaad het slot en controleer de afwezigheid van spontane meldingen. Herhaal voor een verdwijnende NPC vóór het relevante verhaalmoment. De echte UI, slotbestanden, Linux-transport en het officiële profiel zijn nog niet empirisch getest.

## Fase 5 — banen, huisdier en bijzondere voorwerpen

De elf nieuwe prestaties hebben eigen titels en beschrijvingen in [de lokale eventlijst](../config/achievements.json). Samen 105 punten. De acht banen volgen de volgorde van de rev0-menutabel, die afwijkt van de ID-volgorde.

| ID | Eigen titel | Voorwaarde | Interne index of objectsoort |
|---:|---|---|---:|
| 40 | A Little Extra Fleece | Een miniatuurllama verkrijgen | 200 |
| 41 | The Last Blade Standing | Mower Madness niveau 5 | 0 |
| 42 | The Perfect Blend | Smoothie Slider niveau 5 | 2 |
| 43 | Gravity Takes a Day Off | Powerlifter niveau 5 | 7 |
| 44 | A Reel Career | Bait Flinger niveau 5 | 3 |
| 45 | Five Sets and an Encore | Jam Session niveau 5 | 6 |
| 46 | Top of the Toppings | Pizza Pandemonium niveau 5 | 4 |
| 47 | A Splash at the Summit | Cliff Diver X niveau 5 | 1 |
| 48 | Small Wonders Under Glass | Petri Dish niveau 5 | 5 |
| 49 | Fine Print in the Shadows | Papiertje bij Heidi Shadows kopen | 210 |
| 50 | A Seat Beneath the Streets | Sterrenstoel in de verborgen rioolkamer meenemen | 82 |

### Mapping voor rev0

De bestaande observer geeft nu ook het THUMB-linkregister R14 door. De vijf extra ingangspunten en retouradressen zijn vergeleken met lokale symbolen, gegenereerde functie-ingangen en aanroeplocaties voor rev0. De titelintegratie leest alleen IWRAM.

- **Banen.** In de lokale rev0-referentie onder `external/tsbodp/src/scene/` koppelt `scene_contact_initialize.c` de baan en rang aan de oorspronkelijke scèneaanvraag. Tekstindex 0x1859 + baan en de vijf ranglabels per record in de tabel op 0x0805971C zijn tegen de eigen ROM gecontroleerd. De acht opgeslagen bytes beginnen op 0x030039E8 + 0x69D = 0x03004085. Zie ook `save_stream_read_nibble_state` en `save_stream_write_nibble_state`. Bij `scene_contact_test_progress` (0x080290F8) vereist de observer een normale speelsessie (vorige aanvraag 1), baan 0–7 en optie én werkelijk niveau 3. Pas bij `scene_contact_show_completion` (0x08028FF0) en bevestigde waarde 4 op het volgende frame volgt het event. De resultatenroute in `scene_contact_step.c` slaat het promotiescherm bij mislukking over.
- **Inventaris.** De catalogus op 0x080616CC heeft records van 24 bytes. Naamveld +8 en bedrag +20, de lokale Engelse tekstbank, winkelvoorraad op 0x080535A4 en prijsfactoren op 0x0807FB6C zijn voor de drie doelartikelen gecontroleerd. Alleen de actieve tas op 0x03003AB8 (pointer op 0x03003A40) telt. `actor_entry_add` (0x080200C8) moet gevolgd worden door de succesvolle schrijfroute naar `actor_entry_mark_seen` (0x0800EB48, LR 0x0802015D). De aanroep volgt pas na het vullen van een vrije plek en het verhogen van de teller. De seen-bit zelf wordt voor ID’s boven 148 overgeslagen. Bron: `resource/actor_entries/actor_entry_prepare.c`, `actor_entry_add.c` en `actor_entry_mark_seen.c`.
- **Betaling.** De aankoop via `scene_catalog_confirm_original.c` gebruikt LR 0x08042A8D bij toevoegen. De verkoper volgt uit de selectiebyte op 0x030021CC. De detectie controleert na plaatsing de negatieve geldmutatie vanuit LR 0x08042BA3 en het exacte eindsaldo bij `scene_catalog_build` (0x080430A4, LR 0x08042BA7). Winkel 5 verkoopt de llama voor 3.200; winkel 11 verkoopt het papiertje voor 813. Een gesprek, selectie, verkeerde winkel of gratis terugplaatsing voldoet niet. De llama telt ook bij een geslaagde fysieke dierenpickup (LR 0x0800944B). Vereist: soort 5 op 0x03003D8D en aanwezigheidsbyte 1 op 0x03003D8E.
- **Stoel.** De objectcatalogus gebruikt soort 82 voor de sterrenstoel en `display/catalog_draw_name.c` selecteert een van twaalf sterrenbeelden. De observer vereist een daadwerkelijke pickup via `frame_need_effect_finish_action` (LR 0x0802E00F), de correcte stoel, de actieve inventaris en de rioolscène 43 volgens [de lokale locatietabel](LOCATION_STATUS.md). Een [GBA-walkthrough, onderdeel 9.9](https://gamefaqs.gamespot.com/gba/917846-the-sims-bustin-out/faqs/27281) beschrijft de schakelaar en de twee stoelen. Er is geen aparte kamerflag geverifieerd. De combinatie van locatie, object en geslaagde pickup is de huidige interpretatie; bevestig de scène-ID op het daadwerkelijke oppakmoment vóór publicatie.
- **Herstel.** Slotload, nieuwe wereld, teruglopende frameteller en savestate-epochwisseling annuleren alle lopende detecties. De per-procesmelding blijft bewaard. De officiële SDK verzorgt opnieuw verbinden en afleveren; het profiel blijft eigendom van de launcher.

### Headless tests

Na de bestaande testbuild vanuit de projectroot:

```powershell
cmake --build out/achievements-phase1 --parallel 3
python tests/achievements/activities.py out/achievements-phase1/achievement_client.exe
```

Windows met de officiële SDK en een privé named pipe: geslaagd. Acht rangovergangen tijdens de onderbreking in de juiste volgorde ontvangen na reconnect. Daarna precies één event per aankoop en stoelpickup. Negatieve controles: al maximale rangen bij laden en herstart, ongeldige baan, lagere rang, ontbrekende rangverandering of promotiebevestiging, linkmodus, afgebroken promotie, volle tas, verkeerd artikel, verkeerde bestemming, verkeerde winkel, afwijkende prijs, ontbrekende huisdierbevestiging, collectieherstel, stoel thuis, open aankoop tijdens een slotwissel, savestate-herstel tussen pickup en rapportage, herhaling na laden. De bestaande tests voor communicatie, geld, verhaal en sociale status zijn opnieuw geslaagd. De spelerkoppeling doorstond de MinGW-syntaxcontrole.

De test gebruikt synthetisch IWRAM en gesimuleerde registerwaarden. De lijst heeft 50 unieke titels, 50 unieke eventnamen en 400 punten. Geen officiële unlocks of bestaande saves gebruikt. De lokale tests bevestigen de verwerking van de gecontroleerde aanroepen; de werking van de echte gameplay, alternatieve verkrijgingsroutes, officiële profielopslag en de precieze RA-voorwaarden zijn nog niet empirisch bevestigd.

Voor latere privéverificatie: gebruik voor elk van de acht banen een apart testslot op niveau 4. Speel eerst onder de promotie-eis en daarna met alle vereisten gehaald. Controleer het bijbehorende niveau-5-label en het ene bijpassende event. Koop de llama met een vrij inventarisvak in het asiel en controleer de huisdierstatus. Koop bij Heidi eerst een ander artikel en daarna het papiertje; vergelijk de afschrijving en de verkrijging. Daal bij het park af naar het riool, loop over de schakelaar, noteer de scène-ID en neem één van de twee sterrenstoelen mee. Vergelijk met een andere stoel, een volle tas en opnieuw oppakken thuis. Herlaad het aparte slot en controleer dat er geen automatische toekenning volgt. Deze handmatige stappen zijn niet uitgevoerd.

## Fase 6 — tussentijdse validatie

Stand van 24 december 2026. De headless validatie is op Windows en Linux afgerond. De controles met de officiële launcher en de handmatige speelroutes staan nog open.

### Synthetische tests

- **Matrix.** Alle acht scenario's slagen op beide platformen: schoon spel, slot laden, cheats, mod-cheats, savestate-herstel, annuleren bij laden, herstart en reconnect. De test controleert 50 unieke titels, beschrijvingen en events, 400 punten en de ROM-hash uit game.toml. Alle 50 events komen in de verwachte volgorde binnen. Een herstart met alle ID's op het profiel en een geladen spel levert geen spontane events op.
- **Linux.** Alpine 3.22 (x86_64, musl, GCC 14.2, Python 3.12) in een geëmuleerde VM zonder netwerk. De vijf afzonderlijke suites, de matrix, de controle via `--play` met `recompl-linux.py` en vijf tests voor startscript en staging slagen via een Unix-socket. Eerst is commit 34b8257 volledig getest (toen zeven matrixscenario's), daarna de versie met de wijzigingen hieronder. Dit bewijst de adapter en het transport. Een native Linux-speler is hiermee niet gebouwd of gestart.
- **Windows.** Dezelfde suites, `--play` via de bootstraplauncher en 22 regressietests voor voorbereiding, staging, Linux-startscript, pictogrammen en publicatiecontrole slagen.

### Gevonden en aangepast

- **Mod-cheats.** Cheats die via het Mods-tabblad aanstaan, gebruiken `GBARECOMP_CHEATS` niet en werden daardoor niet gemeld. De speler stuurt nu vóór het eerste event `casual` met reden `mod_cheats`. Andere mods, de TCP-debugpoort en diagnostische replays geven geen eigen `casual`-melding. Beoordeel vóór publicatie welke daarvan de classificatie moeten beïnvloeden.
- **Testlauncher.** Na een reconnect mag het spel al een event sturen voordat het de nieuwe lijst heeft gelezen. De verhaaltest rekende dat fout en faalde daardoor één keer op een zwaarbelaste machine. Met een vertraagde lijst was de fout te herhalen. De testlauncher bewaart zulke berichten nu in volgorde. De speler had hier geen fout.

### Echte Windows-speler, headless

De volledige offline voorbereiding is met de achievementbroncode uitgevoerd in een privémap (ongeveer 3 minuten). `tests/achievements/player.py` start deze speler zonder venster, met een eigen kopie, save en pipe per scenario:

- Twee opgenomen sessies (1.973 frames vanaf het opstarten en 1.326 frames gameplay) worden bitgelijk herhaald, met en zonder actieve sessie. Geen dispatch-misses of geïnterpreteerde instructies. De observer verandert het spelverloop in deze opnamen dus niet.
- In de gameplayopname wordt het laden van een slot vanuit het menu herkend: scène 50 naar 1 en precies op dat frame `save_loaded`. De zes scènewissels daarna geven geen extra laadmelding en geen event.
- `GBARECOMP_CHEATS` en een synthetisch modpakket geven elk precies één `casual`-bericht. Beide runs bestrijken 600 opstartframes zonder geladen wereld; ze controleren de melding, niet het gedrag van cheats tijdens gameplay.
- Doorvoer op de gameplayopname, mediaan van zes runs: 3,21 s zonder achievementcode, 3,20 s met de code en 3,22 s met een actieve sessie. De verschillen vallen binnen de spreiding (3,03 tot 3,52 s). Dit meet geen frametijden in een venster.

Geen van deze opnamen bevat een behaald doel. De eerste echte unlocks staan bij handmatige test 1. Discord Presence is in deze tests bewust afgewezen met een ongeldig applicatie-ID en is niet vergeleken.

**Waarom releasebuilds op deze opnamen afwijken.** De releasebuilds van 16 en 20 december volgen de gameplayopname tot frame 661. De oorzaak is de timinginstelling van de recompiler, geen aangetoonde spelfout:

- De lokale `build-mingw` heeft `GBARECOMP_CPU_TIMING_IMPLEMENTATION=LLE` in de CMake-cache en telt cycli per instructie. De recompiler van de releases gebruikt `HLE` en telt per codeblok. `HLE` is ook de standaard en de instelling die GBARecomp voor releases eist.
- Met dezelfde achievementbron, dezelfde compiler en alleen de releaserecompiler wijkt de nieuwe speler ook af op frame 661. Hij herhaalt wel twee opnamen van een releasebuild (13 december, eerste segment van elk 1.999 frames) bitgelijk. De LLE-speler zonder achievementcode wijkt op die opnamen juist af.
- Een opname is dus alleen exact te herhalen met een speler met dezelfde timinginstelling. `stage-local-bundle.py` kopieert altijd de recompiler uit `build-mingw`. Controleer die instelling vóór een release.

De resultaten hierboven komen van de LLE-speler. Met de HLE-speler slagen ook de start met lege save en beide cheatmeldingen, en de releaseopname blijft bitgelijk met de achievementcode actief in de testmodus van de SDK. De doorvoer is met HLE niet gemeten.

De launcher bepaalt per unlock de classificatie Ranked of Casual. De fake launcher controleert alleen het berichtenverkeer.

### Herhalen

Python 3.11 of hoger, vanuit de projectmap. Gebruik op Windows het pad naar achievement_client.exe.

```sh
cmake -S tests/achievements -B out/headless
cmake --build out/headless
python tests/achievements/matrix.py out/headless/achievement_client
```

De echte speler vraagt een lokaal voorbereide build, de eigen ROM en eigen opnamen. Kies voor `--work` een nieuwe map onder `out/`. Met `--benchmark 6 --reference <oudere speler>` meet het script de doorvoer.

```powershell
python tests/achievements/player.py --exe <TheSimsBustinAgain.exe> --rom <rom.gba> --work out/player-check --replay <opname.replay>
```

### Geforceerde doelen

Op 24 december 2026 zijn alle 50 doelen in de echte Windows-speler geforceerd, zonder venster en met de fake launcher. `tests/achievements/forced.py` kopieert een controlepunt uit een privéopname, zet waarden in het werkgeheugen net voor de grens en speelt de opgenomen invoer of een kort knoppenscript verder af. De spelcode voert de laatste verandering zelf uit; het script stuurt nooit zelf een event. Alle 151 controles slagen, in ongeveer een minuut.

| Doelen | Handeling | Aangepast in de kopie | Tegenproef zonder event |
|---|---|---|---|
| ID 39 | Loon na een dienst als maaier | Saldo, zodat het eindigt op 50.001 | Eindsaldo 50.000; start boven de grens |
| ID 8 | Mechanica trainen | Niveau net onder 10 | Niveau 8 naar 9 |
| ID 13–36 | Gesprek met de oom | Relatie op 99 en welke Sim de gesprekspartner is | Relatie vanaf 90 |
| ID 37 | Zelfde gesprek | Relaties, zodat het gemiddelde 99 wordt | Gemiddelde blijft onder 99 |
| ID 38 | Ruzie met de oom | Relatie op -99 en gesprekspartner Bigbucks | Relatie vanaf -90 |
| ID 7–12 | Vaardigheidsdrank kopen bij Heidi Shadows en gebruiken | Winkel geopend, artikel vooraan, saldo en niveau 9 | Niveau 8 naar 9 |
| ID 40 | Llama kopen in het asiel | Winkel geopend en saldo 3.200 | Saldo 3.199; een ander dier |
| ID 49 | Papiertje kopen bij Heidi Shadows | Winkel geopend, artikel vooraan, saldo 813 | Saldo 812 |
| ID 50 | Sterrenstoel oppakken in het riool | Naar scène 43 gestuurd en naast de stoel gezet | Gaan zitten; volle tas |
| ID 41–48 | Einde van een dienst als maaier | Baan, niveau, score en vaardigheden | Promotie van rang 2 naar 3 |
| ID 1–6 | Gesprek dat een doelgroep afrondt | Doelvlaggen en welk gesprek loopt, voor alle 29 doelgroepen | Een andere groep staat nog open; in het laatste hoofdstuk ook groepen 1–5 zonder finale |

**Gevonden fout: het verkeerde tasadres.** De detectie verwachtte de actieve tas op 0x03003AB0. In alle 268 controlepunten met een geladen wereld wijst het spel zelf naar 0x03003AB8 (8 plaatsen); 0x03003AB0 is een lijst van 50 plaatsen, vermoedelijk de opslag thuis. Daardoor gaven de llama en het papiertje in de echte speler geen event, hoewel de aankoop slaagde. ID 50 gebruikt dezelfde controle. De synthetische tests misten dit, omdat ze hetzelfde verkeerde adres gebruikten. `src/achievements.cpp` en beide tests zijn gecorrigeerd. De 151 controles zijn uitgevoerd met een privéspeler waarin alleen dit bestand opnieuw is gecompileerd; de vijf synthetische suites slagen daarna ook. De testbundel in RecompLauncher bevat de fout nog. De stoel is in scène 43 opgepakt, wat de scène-ID op het oppakmoment bevestigt.

Dit bewijst dat de echte speler de verandering herkent en precies het bedoelde event stuurt. Het bewijst niet dat een doel in een normaal spel haalbaar is. De weg naar de winkels en de stoel is overgeslagen, en vijf vaardigheden zijn alleen met een drank getest, niet met trainen. Bij de vrienden, banen en hoofdstukken is ook de context van de handeling aangepast: de andere 23 gesprekken, de andere zeven minigames en de latere verhaalgesprekken zelf zijn niet gespeeld. Een geladen toestand telt als Casual (`save_state`), dus Ranked is hiermee niet getest.

Twee aandachtspunten voor wie de test aanpast. Een controlepunt vlak voor de promotietest mist het event, omdat de sessie eerst één frame moet zien; het script begint daarom binnen de aftelling ervoor. De opnamen horen bij een speler met dezelfde recompiler-timing.

```powershell
python tests/achievements/forced.py --exe <TheSimsBustinAgain.exe> --rom <rom.gba> --work out/forced-check --recording <opname-000001.replay> --argument <opname-met-ruzie-000001.replay>
```

De opnamen staan alleen lokaal en worden door Git genegeerd. De eerste moet een gesprek, mechanica, het eerste doel en een maaidienst bevatten, de tweede een ruzie met de oom.

### Handmatige test 1: eerste echte unlock

**Uitgevoerd op 24 december 2026 door de eigenaar, met de HLE-speler in een venster.**

- Sessie 1, nieuw spel, 37.994 frames: ID 1 "Small Steps, Big Plans" en ID 2 "Beyond the Barn Doors" zijn elk precies één keer gemeld, in die volgorde.
- Sessie 2, hetzelfde slot geladen, ongeveer 70 seconden: één laadmelding en geen unlock, terwijl beide doelen al voltooid in het slot staan.
- Beide opnamen zijn daarna headless frame voor frame bitgelijk herhaald, met dezelfde unlocks en zonder dispatch-misses. Alleen het laatste frame van elke sessie heeft geen controlewaarde.
- De checkpoints per 600 frames bevestigen de mapping: groep (0,0) is voltooid rond de eerste unlock en alle vijf groepen van rij 0 pas aan het einde, vlak voor hoofdstuk 2 begint.
- Beide sessies missen de normale afsluitregel in de opname en het logboek. De eigenaar sloot het spel af met End task vanuit de taakbalk, wat het proces direct afbreekt. Windows registreerde geen crash en de testsave was daarna gewoon te laden. Normaal afsluiten werkt; dat bleek bij handmatige test 2.

Deze test zegt niets over Ranked/Casual of de officiële launcher.

De testspeler staat klaar in `out/achievements-phase6/hle-bundle`, met de testsave in `out/achievements-phase6/hle-data`. Hij gebruikt geen bestaande save, account of launcher.

1. Sluit RecompLauncher af en open PowerShell in de projectmap.
2. Start de testspeler:

   ```powershell
   $w="$PWD\out\achievements-phase6"; $env:RL_ACH_TEST="$PWD\config\achievements.json"; $env:RL_ACH_TEST_LOG="$w\unlock-$(Get-Date -Format HHmmss).log"; & "$w\hle-bundle\TheSimsBustinAgainLauncher.exe" --play "--data=$w\hle-data" | Out-Host
   ```

3. Begin een nieuw spel en rond de eerste doelenlijst volledig af. Gebruik geen cheats of savestates. Sla daarna in het spel op en sluit het spel normaal af. Houd de sessie met de unlock onder een uur, want oudere delen van de opname worden gewist.
4. Verwacht bij een nieuw spel in het nieuwe logbestand `unlock-*.log` één unlock met de titel "Small Steps, Big Plans".
5. Start opnieuw met dezelfde opdracht, laad het slot, loop een minuut rond en sluit af. Verwacht in het tweede logbestand geen unlock.

De opnamen komen in `hle-data/diagnostics/replays`. Verwijder die map niet; daarmee is de unlock later headless te herhalen. Herhaal deze werkwijze voor andere ID's volgens de routes bij fase 2–5.

### Handmatige test 2: officiële launcher

**Gedeeltelijk uitgevoerd op 24 december 2026 door de eigenaar, met RecompLauncher 0.95.0-beta.2.**

- De lokale build wordt aan `thesims-bustinagain` gekoppeld. De launcher laadde de conceptlijst met 50 doelen en 400 punten.
- ID 1 is in echte gameplay behaald en verwerkt: 1 van 50, 5 van 400 punten, bron `event`, gesynchroniseerd met de site.
- De launcher toont Casual. Lokaal staat `casual: false` zonder reden; de server geeft `ranked: false` met reden `draft`. De conceptstatus veroorzaakt dit dus, niet een melding van het spel. Ranked is met een conceptlijst niet te testen.
- Zonder opgeslagen en gestarte conceptlijst kwam er geen lijst en geen unlock. Een headless herhaling van die sessie (40.463 frames, bitgelijk) laat zien dat ID 1 en 2 toen wel waren behaald.
- Die sessie eindigde normaal, met achievements actief.
- Daarna is een slot met een voltooid hoofdstuk 1 geladen. De launcher legde de laadmelding vast en gaf geen unlock.
- In dezelfde sessie zijn in een nieuw spel ID 1 en 2 behaald. ID 2 is nieuw toegevoegd; ID 1 werd niet dubbel opgeslagen maar bijgewerkt ("earned again live"). De checkpoints bevestigen beide doelen.
- In een aparte sessie is een savestate gemaakt en geladen. De launcher legde voor de sessie `casual: save_state` vast; de opname bevat het herstel. De Channel Log bleef leeg op het scherm, dus controleer dit in de sessiegegevens. Er is in die sessie geen doel behaald.
- Savestates komen als `.state1` tot en met `.state9` naast de ROM en niet in de datamap van de launcher. Verschillende builds delen ze dus. Beoordeel dit vóór een release.
- Versneld spelen (turbo) wordt door het spel niet gemeld. De sessies liepen gemiddeld sneller dan 60 beelden per seconde en kregen lokaal `casual: false`. De SDK-gids noemt `speedhack` als mogelijke Casual-reden. Beslis met het launcherteam of turbo Casual moet zijn.
- Nog open: Casual bij een cheat in de officiële launcher, Beaten, Mastered en offline verdiende voortgang.

Gebaseerd op de openbare [SDK-gids](https://recomplauncher.com/sdk-files/guide.md) en de teksten van de [List Builder](https://recomplauncher.com/achievements/make), bekeken op 24 december 2026. Ze vragen het eigen account en worden daarom door de eigenaar gedaan.

1. Open de List Builder en kies The Sims: Bustin' Again. Zet **Unlocks By** op **Events**. In de developer hub kan de lijst ook worden opgeslagen, maar daar staat geen testknop; laat **Live** daar uit.
2. Kies **Import JSON**, laad `config/achievements.json` en druk op **Save**. Dit bewaart een concept. Druk niet op **Send for Review**.
3. Klik onderaan bij **Test in Your Launcher** op **Start Testing**. Dat kan pas na het opslaan. Herstart daarna de launcher. Unlocks tijdens de test tellen niet mee voor punten en verdwijnen volgens de launcher als de test stopt.
4. Zet in RecompLauncher via Settings > Developers de Developer tools aan. Kies **Add a build** en de map `out/achievements-phase6/hle-bundle`. Stel de eigen ROM in. De launcher maakt een eigen voorbereiding en datamap; kopieer er geen bestaande save in.
5. Behaal het eerste doel opnieuw. Noteer de melding en de classificatie. Start opnieuw, laad het slot en controleer dat er geen tweede melding komt.
6. Start opnieuw, laad een slot, druk op Shift+F1 (savestate maken) en dan op F1 (laden). Verwacht bij de sessie in `achievements/store.json` van de launcher de waarde `"casual": "save_state"`. Een doel behalen is daarvoor niet nodig.

Nog onzeker: of een concepttest Beaten en Mastered volledig laat zien, en hoe Ranked vóór publicatie te controleren is. Vraag dit aan het launcherteam.

### Vergelijking met v0.2.0-alpha.2 voor een nieuwe release

Gecontroleerd op 24 december 2026:

- **Titelscherm.** Beide ontwerpbestanden op deze pc zijn gelijk aan die in de gepubliceerde Windows-zip. Een opname van een releasebuild met het eigen titelscherm (13 december, 1.999 frames) wordt door de speler met achievements en het gecorrigeerde tasadres bitgelijk herhaald, met de titelbestanden geladen. De RecompLauncher-testbundel bevat deze bestanden niet en toont daarom het originele titelscherm.
- **Spelercode.** Tussen de tag en deze branch verandert in `src/`, `patches/` en `config/` alleen de achievementcode, `config/achievements.json` en de koppeling in `game_entry.cpp`. Saves, instellingen, mods en Discord-code zijn niet gewijzigd.
- **Bron in de Windows-zip.** De broncode in die zip was ouder dan de tag: `sims_title_overlay.h`, `sims_aero.h` en `sims_launcher_shell.h`. Het nieuwe pakket bevat de versies uit de repository. Ze veranderen de voorbereide speler niet: de overlay wordt niet meegebouwd (`SIMS_TITLE_OVERLAY` staat uit) en de andere twee horen bij de launcher, waarvan het uitvoerbare bestand gelijk is gebleven.

### Releasepakketten v0.3.0-alpha.1

Gemaakt en gecontroleerd op 24 december 2026, zonder venster en zonder geluid:

- **Pakketscript.** `scripts/assemble-release-from-bases.py` gebruikt nu de openbare pakketten van v0.2.0-alpha.2 als basis en vervangt alle eigen broncode door de vastgelegde bestanden uit de repository, plus de SDK op de vastgezette commit. Het script zet `SIMS_ACHIEVEMENTS_VERSION` in de pakketten en weigert te werken met niet-vastgelegde wijzigingen.
- **Titelscherm.** Alle zes talen gebruiken dezelfde twee voorbereide logo's: groot op het startscherm, klein in het hoofdmenu en bij Opties. De logo's uit beide nieuwe pakketten zijn bytegelijk aan die van v0.2.0, en het in het geheugen aangepaste spel heeft dezelfde SHA-1 (`74c5e20f…`). De titelopname van 1.999 frames wordt op Windows en Linux bitgelijk herhaald.
- **Windows.** Volledige offline voorbereiding vanuit een schone map in 166 seconden. Daarna slaagden `player.py` en alle 151 gevallen van `forced.py`. Beide eigen speelopnamen gaven hetzelfde resultaat als eerder.
- **Linux.** Voor het eerst een native speler met achievements gebouwd en uitgevoerd, in een lokale QEMU-VM zonder netwerk en met de meegeleverde Ubuntu-toolchain en glibc. De titelopname, de speelopname met doelen 1 en 2 en de lamakoop (doel 40, met tegenproef) kloppen. De VM heeft geen Bash; daarom voerde de test dezelfde opdrachten uit als `launch-linux.sh`. Dat script zelf is met nagebootste hulpprogramma's getest. Venster, geluid en controller zijn daar niet getest.
- **Hersteld in Linux.** CMake zocht toml++ alleen binnen de toolchain en eiste daardoor Git op de pc. Een update over een bestaande installatie kon de oude speler laten staan, omdat Ninja alleen naar bestandstijden kijkt. Elk pakket krijgt nu via `bundle-id` een eigen voorbereiding, net als op Windows. Een map met een spatie in de naam werkt nu ook.
- **Let op.** `SIMS_ACHIEVEMENTS_VERSION` is een CMake-cachewaarde. Het is niet gecontroleerd of RecompLauncher na een update zelf opnieuw voorbereidt.

### Nog handmatig te controleren

- Start de Linux-release op een echte Linux-pc met venster, geluid en controller. De speler is alleen headless in een VM getest.
- Speel de routes uit fase 2–5 op Windows en Linux met aparte testsaves. Controleer per ID de grenswaarde, een mislukte poging, de geslaagde actie en herladen. Vergelijk ook alternatieve routes met de bedoelde voorwaarden.
- Controleer in een privétest met de officiële launcher de classificatie bij normaal spel, cheats, herstellen en laden. Controleer na reconnect en procesherstart de profielsynchronisatie, dubbele meldingen en offline verdiende voortgang.
- Controleer Beaten bij de vijf progression-doelen plus het win-doel en Mastered bij alle 50. Laat de teksten, voorwaarden en punten beoordelen door de developer hub.
- Controleer op beide platformen de start vanuit de launcher in een venster, en op Linux ook de volledige lokale voorbereiding. Vergelijk frametijden en Discord Presence met de vorige speler en controleer de zichtbaarheid van meldingen.
