# Android-Prüfprotokoll

## Würfel für Spielvorschläge – 22.12.2026

Die Sammlungsleiste zeigt im eigenständigen Modus und im Servermodus den Würfel direkt links neben der Lupe. Die Schaltfläche „Was soll ich spielen?“ verwendet denselben Dialogzustand wie der frühere Textbutton. Die Beschriftung der Schaltfläche steht für TalkBack zur Verfügung. Beim engen Layout kürzt die obere Leiste Titel und Begrüßung einzeilig.

`./gradlew testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. Alle 76 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. `aapt` und `apksigner` bestätigen Paket `de.gamescollection.viewer`, Version 0.70, VersionCode 17 und v2-Signatur der [lokalen APK](android/app/build/outputs/apk/release/Games-Collection-0.70-release.apk). Würfelpfad und zugänglicher Name sind im kompilierten Code enthalten. Das passende [R8-Mapping](android/app/build/outputs/mapping/release/mapping.txt) liegt bei. ADB meldete kein angeschlossenes Gerät. Die Sichtprüfung auf einem Gerät steht aus.

## Android 0.70 – 22.12.2026

`testReleaseUnitTest lintRelease assembleRelease bundleRelease --offline --no-daemon` war auf `android/serverless` erfolgreich. 76 JVM-Tests bestanden und Release-Lint meldete keine Befunde. APK und App-Bundle tragen Version 0.70 und VersionCode 17. Der APK-Code enthält „Android-Version 0.70“. Die Signaturen entsprechen dem erwarteten lokalen Zertifikat. Das R8-Mapping im Bundle ist bytegleich mit der lokalen `mapping.txt`. ADB meldete kein angeschlossenes Gerät. Die Sichtprüfung steht aus.

## Eigenständiger Android-Modus – 22.12.2026

Der Lokalmodus schreibt direkt in einen eigenen atomar gespeicherten Sammlungsbestand. Spiele behalten stabile IDs, Exemplare, Spielzeiten, eigene Cover und gespeicherte IGDB-Daten. Die Wunschliste speichert den gewählten Termin je Plattform und Region und meldet neu erschienene Titel nach erneuter IGDB-Bestätigung. Import über die Android-Dateiauswahl prüft das versionierte Backup vor dem Ersetzen der Sammlung. Die bestehende Server-Warteschlange nutzt weiterhin ihre ursprüngliche Ablage und ihr unverändertes Netzwerkprotokoll.

`./gradlew testReleaseUnitTest lintRelease assembleRelease --offline` mit JDK 17 war erfolgreich. Alle 76 Release-JVM-Tests bestanden. Die sechs neuen Tests prüfen die lokale Speicherung ohne Warteschlange, Exemplare und eigene Cover, den Backup-Rundlauf mit Wunschliste, ungültige Importdaten, die Token-Prüfung mit simulierten Twitch-/IGDB-Antworten sowie die Auswertung taggenauer Termine. Release-Lint meldete keine Befunde. `apksigner` bestätigte die v2-Signatur. `aapt` bestätigte `de.gamescollection.viewer`, 0.60 und VersionCode 16. Lokale [APK](android/app/build/outputs/apk/release/Games-Collection-0.60-release.apk) und [R8-Mapping](android/app/build/outputs/mapping/release/mapping.txt). ADB fand kein Gerät. Native Sichtprüfung, Geräte-Update und Live-Test mit einem persönlichen Token stehen aus.

## Native Zwei-Faktor-Anmeldung – 21.12.2026

Android zeigt die Codeabfrage nach der Serverantwort `totp_required`. Der API-Client übernimmt den für die zweite Stufe ausgegebenen CSRF-Token. Die Anfrage der zweiten Stufe enthält nur den Code. Die native Einstellung unter Profil → Einstellungen → Sicherheit zeigt QR-Code, kopierbaren Schlüssel und die einmalig angezeigten Wiederherstellungscodes. Schlüssel, App-Codes und Wiederherstellungscodes werden im Dialog nur im Arbeitsspeicher gehalten. Kopierte Inhalte markiert Android als sensibel.

`testReleaseUnitTest lintRelease assembleRelease` mit JDK 17 bestand. 70 Release-JVM-Tests liefen erfolgreich, darunter der neue Transporttest für die Codeabfrage und die CSRF-Rotation. Release-Lint meldete keine Befunde. `apksigner` bestätigte die v2-Signatur, `aapt` Paket `de.gamescollection.viewer`, Version 0.60 und Code 16. Lokale [APK](android/app/build/outputs/apk/release/Games-Collection-0.60-release.apk) und [R8-Mapping](android/app/build/outputs/mapping/release/mapping.txt). Die Bereitstellung und Geräteprüfung stehen aus.
## Android-Release aus dem GitHub-Stand 0.60 – 20.12.2026

Für Commit `e12442d` war `./gradlew --offline --no-daemon testReleaseUnitTest lintRelease assembleRelease bundleRelease` erfolgreich. 69 Release-JVM-Tests bestanden und Lint meldete keine Befunde. APK und App-Bundle führen `de.gamescollection.viewer`, 0.60 und VersionCode 16. Beide enthalten die unveränderten Update-Hinweise. APK-v2-Signatur und Bundle-Signatur stimmen mit dem erwarteten lokalen Release- und Uploadzertifikat überein. Das eingebettete R8-Mapping des Bundles ist bytegleich mit `android/app/build/outputs/mapping/release/mapping.txt`. Eine erneute Geräteprüfung steht aus.

## Android-Update-Hinweise – 20.12.2026

Der Startdialog verwendet die Versionsnummer aus dem Build und lädt die dazu passende Markdown-Datei aus den APK-Assets. Androids Installationszeitpunkte unterscheiden die Neuinstallation vom Update einer älteren App, auch wenn dort noch keine Versionsbestätigung gespeichert wurde. Die App speichert das Schließen lokal. CommonMark wertet das Markdown aus, Compose stellt es in den Farben des aktiven Designs dar.

`./gradlew testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 69 JVM-Tests bestanden. Sechs neue Tests prüfen die Startentscheidung, leere Hinweise, Listen und Überschriften sowie Hervorhebungen und Weblinks. Release-Lint meldete 0 Befunde. Für `Games-Collection-0.60-release.apk` wurden Version 0.60, Code 16 und v2-Signatur verifiziert. Die APK enthält die unveränderte Markdown-Datei und die Überschrift „Neu in Version 0.60“. ADB fand kein angeschlossenes Gerät. Die Sichtprüfung beider Designs und der tatsächliche Installations- und Update-Ablauf auf einem Gerät stehen aus.

## IGDB-Themen und kombinierte Spielvorschläge – 20.12.2026

Android zeigt „Genre“ und „Thema“ nebeneinander am Ende der Spieldaten. Der Vorschlagsdialog kombiniert die getrennten Listen mit Plattform und Status. Die Themen werden mit dem vorhandenen Offline-Spieldatensatz gespeichert. Die App berücksichtigt den Themen-Nachimport bei der Online-Synchronisierung in 0.60. Der Testsatz prüft die getrennte Einordnung von „Action“, das Laden aus einem alten Offline-Bestand und den Erhalt bereits versuchter Schreibpayloads.

`./gradlew testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 63 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. `aapt` und `apksigner` bestätigen Paket `de.gamescollection.viewer`, Version 0.60, VersionCode 16 und v2-Signatur der aktualisierten APK `android/app/build/outputs/apk/release/Games-Collection-0.60-release.apk`. Das R8-Mapping liegt in `android/app/build/outputs/mapping/release/mapping.txt`. Die Geräteprüfung und die Bereitstellung stehen aus.

## Genres in den Spieldaten – 20.12.2026

Android zeigt die Genrezeile am Ende der Spieldaten in Details und Editor, mit derselben Typografie und denselben Theme-Farben wie Release und Entwickler. Die App speichert die Genres mit dem Offline-Spieldatensatz und verwendet sie im Vorschlagsfilter. Ein bereits versuchter Offline-Vorgang sendet weiterhin denselben Payload. Nach dem Sammlungsabruf stößt 0.60 den Nachimport für das angemeldete Konto an. Web und Android teilen sich den Fortschritt. Die App übernimmt die Ergebnisse mit einem weiteren Sammlungsabruf.

`./gradlew testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 63 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. Die neuen Prüfungen decken den Vorschlagsfilter, die Übernahme aus der IGDB-Antwort und gespeicherte Genres beim erneuten Öffnen eines Offline-Bestands mit bereits versuchtem Statusvorgang ab. `aapt` und `apksigner` bestätigen Paket `de.gamescollection.viewer`, Version 0.60, VersionCode 16 und v2-Signatur der aktualisierten APK `android/app/build/outputs/apk/release/Games-Collection-0.60-release.apk`. Das zugehörige R8-Mapping liegt in `android/app/build/outputs/mapping/release/mapping.txt`. Die Sichtprüfung auf einem Gerät und die Bereitstellung stehen aus.

## Versionsanzeige 0.60 – 20.12.2026

`./gradlew testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 63 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. `aapt` und `apksigner` bestätigen Paket `de.gamescollection.viewer`, Version **0.60**, **VersionCode 16** und die v2-Signatur von `android/app/build/outputs/apk/release/Games-Collection-0.60-release.apk`. Das Paket enthält „Android-Version 0.60“ im kompilierten Code. Das passende R8-Mapping liegt in `android/app/build/outputs/mapping/release/mapping.txt`. Die Geräteprüfung und die Verteilung stehen aus.

## Spielvorschläge aus der Sammlung – 20.12.2026

Der native Dialog zieht aus der eigenen Sammlung einschließlich lokaler Titel und ihrer ausstehenden Änderungen. Er verwendet die Besitzplattformen der Exemplare und den gespeicherten Spielstatus. Bereits abgerufene IGDB-Genres bleiben je Server und Konto offline verfügbar. Ohne Genreangaben lassen sich weiterhin Plattform und Spielstatus einschränken. Die Aktion „Spiel öffnen“ verwendet die vorhandenen Spieldetails.

`./gradlew testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 63 JVM-Tests bestanden. Die neuen Tests prüfen die Filterkombination, das Überspringen des aktuellen Titels, die Unterscheidung zwischen Besitz und IGDB-Plattformangebot und die Wiederverwendung des Genre-Caches. Release-Lint meldete 0 Befunde. `aapt` und `apksigner` bestätigen 0.56 / Code 15 und die v2-Signatur der lokalen APK `android/app/build/outputs/apk/release/Games-Collection-0.56-release.apk`. Das R8-Mapping liegt in `android/app/build/outputs/mapping/release/mapping.txt`. Über ADB war kein Gerät verbunden. Geräte-Sichtprüfung und Bereitstellung stehen aus.

## DLC-Besitz je Exemplar – 20.12.2026

Der native Exemplardialog zeigt den DLC-Katalog unter der Ausgabe. „Mein Besitz“ zeigt die erfassten Namen je Exemplar. „Übernehmen“ bearbeitet den Spielentwurf, „Exemplar speichern“ aus den Spieldetails nutzt die Offline-Warteschlange. Die App verwendet `game_copy_addons` für neue Schreibvorgänge. Bereits versuchte alte Anfragen behalten Vorgangskennung und Payload. Der Offline-Bestand kann die migrierten DLCs anzeigen, auch wenn zu demselben Titel noch ein unveränderter Altvorgang gespeichert ist.

`./gradlew testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 61 JVM-Tests bestanden, einschließlich eindeutiger Auswahl bei identischen Exemplaren, Abwahl der vorausgewählten DLCs und unveränderter Altanfragen nach Neustart. Release-Lint meldete 0 Befunde. `aapt` und `apksigner` bestätigen Paket `de.gamescollection.viewer`, Version **0.56 / Code 15** und v2-Signatur der lokalen APK `android/app/build/outputs/apk/release/Games-Collection-0.56-release.apk`. Das passende R8-Mapping liegt in `android/app/build/outputs/mapping/release/mapping.txt`. Über ADB war kein Gerät verbunden. Sichtprüfung auf Android und Bereitstellung stehen aus.

## Servergesteuerte Wartezeit bei der Anmeldung – 18.12.2026

Der vorhandene Android-Client übernimmt den Meldungstext aus der HTTP-429-Antwort und gibt ihn über die bestehende Fehleranzeige weiter. Ein MockWebServer-Test bestätigt den Wartehinweis und dass die App die abgewiesene Anmeldung nicht automatisch wiederholt. `testReleaseUnitTest lintRelease` bestand mit 59 JVM-Tests und ohne Lint-Befunde. Die Anzeige auf einem physischen Gerät wurde dafür nicht geprüft.

## IGDB-Daten im PlayStation-Import – 18.12.2026

Die Vorschau markiert vorhandene Titel mit „IGDB-Daten ergänzen“, wenn der Server nach Bestätigung fehlende Felder übernehmen kann. Die App akzeptiert weiterhin Serverantworten ohne diese Angabe. Der bestehende Sammlungsabruf übernimmt die ergänzten Spieldaten in den Offline-Bestand.

`./gradlew testReleaseUnitTest lintRelease --offline` war erfolgreich. Alle 58 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. Der aktualisierte Importtest prüft die Vorschau mit und ohne Hinweis sowie IGDB-ID, Releasejahr und Entwickler im erneut geöffneten Offline-Bestand. Geräte-Sichtprüfung und Bereitstellung stehen aus.

## Android-Release-Bundle 0.56 – 11.12.2026

`./gradlew testReleaseUnitTest lintRelease bundleRelease --offline --no-daemon --rerun-tasks` war erfolgreich. 58 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. Der DEX-Marker bestätigt R8 8.13.19 im Full Mode und stimmt mit der eingebetteten `proguard.map` überein. Diese ist mit der lokalen `mapping.txt` identisch. Die Zuordnung belegt die Verschleierung des Sammlungs-ViewModels und enthält den aktuellen Zertifikatscode. Der Info-Text „Android-Version 0.56“ ist im kompilierten Code enthalten. Das Paket `de.gamescollection.viewer`, VersionCode 15, SDK 26/36 und das bisherige Play-Uploadzertifikat wurden geprüft. Für diesen Bundle-Build gab es keine neue Geräte-Sichtprüfung. [Play-Dokumentation](android/PLAY_STORE.md#signiertes-app-bundle-056--11122026)

## Spieldaten-Beschriftungen – 11.12.2026

Nach Mockup-Freigabe sind die sechs Feldbeschriftungen im Android-Spieldatenbereich fett, 12 sp und in `MaterialTheme.colorScheme.primary` gesetzt. Damit gelten die bestehenden Akzentfarben für Cinematic Dark und Editorial Shelf. Die gemeinsame `Metadata`-Komponente erhält dafür eine nur in `GameMetadata` aktivierte Option; Werte sowie Metadaten unter Info und die eigene Spielzeit behalten ihre Darstellung.

58 Release-JVM-Tests bestanden, keine Fehler oder übersprungenen Tests. Release-Lint erfolgreich. Der reguläre Prüflauf verwendet JDK 17, SDK 36, vorhandene private Signierung und R8. Nach dem bekannten Socket-Fehler innerhalb der Sandbox wurde Gradle außerhalb gestartet. Keine neue Geräte-/Emulator-Sichtprüfung, insbesondere keine Prüfung vergrößerter Systemschrift; die Freigabe bezog sich auf das Mockup. Version 0.56 / Code 15 unverändert; kein Commit, Push, Upload oder Release.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` insgesamt erfolgreich (63 Tasks, 18 ausgeführt). Lint meldet 0 Befunde, `git diff --check` ohne Befunde. Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.56-release.apk`; v2-Signatur mit `apksigner verify --verbose` gültig. Zugehörige R8-Zuordnung unter `android/app/build/outputs/mapping/release/mapping.txt` vorhanden. Bestehende Hinweise zu experimenteller Ressourcenverkleinerung, SDK-XML und Gradle-9-Kompatibilität bleiben bestehen. Das ältere Play-Bundle wurde nicht neu gebaut.

## PlayStation-Cover in Android – 11.12.2026

Die Importvorschau zeigt „Cover ergänzen“ zusätzlich zur vorhandenen Importaktion. Server ohne dieses Feld bleiben mit der Vorschau kompatibel. Ein JVM-Test mit simuliertem Server prüft beide Antworten, die bestätigte Auswahl ohne Ersetzen der eigenen Spielzeit und die Sony-Cover-Adresse im wieder geöffneten Offline-Bestand. Die Bilddatei selbst lädt die App online über ihren vorhandenen Bildlader.

58 Android-Release-JVM-Tests sowie alle 14 PlayStation-Backendtests mit temporären Datenbanken bestanden. Release-Lint meldete 0 Befunde. Die lokal gebaute APK `android/app/build/outputs/apk/release/Games-Collection-0.56-release.apk` wurde mit Version 0.56, Code 15 und gültiger v2-Signatur geprüft. Die Android-Sichtprüfung auf einem Gerät und der Abruf der persönlichen PSN-Bibliothek stehen aus.

## Eigene HTTPS-Zertifikate – 11.12.2026

Der Serverdialog importiert auf ausdrückliche Auswahl ein öffentliches Einzelzertifikat. Der konfigurierte HTTPS-Ursprung einschließlich Port begrenzt den Client mit dieser Vertrauenseinstellung. Die Standard-Zertifikatsprüfung bleibt ohne Auswahl aktiv. Der Plattform-TrustManager prüft die Kette anhand des importierten Vertrauensankers. Zusätzliche Prüfungen decken dessen Gültigkeit und den exakten Abgleich bei einem importierten Endzertifikat ab. OkHttp prüft weiterhin den Hostnamen. Die lokale Lint-Ausnahme betrifft ausschließlich den delegierenden TrustManager.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. Alle 56 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. Die neuen Tests prüfen PEM und DER, deaktivierte Freigabe, ein anderes Zertifikat, einen abweichenden Hostnamen und ein abgelaufenes Zertifikat. Ein zusätzlicher isolierter OpenSSL-/OkHttp-Test mit eigener CA bestätigte HTTP 200 über TLS und die Sperre eines abweichenden Ursprungs. Die APK `android/app/build/outputs/apk/release/Games-Collection-0.56-release.apk` meldet 0.56 / Code 15, ihre v2-Signatur wurde verifiziert. Sichtprüfung in beiden Designs, Android-Dateiauswahl und Geräteverbindung im Heimnetz stehen aus.

Der DEX-Marker des ersten Zertifikats-Builds bestätigte R8 8.13.19 im Full Mode und die Übereinstimmung mit seiner `mapping.txt`. Das Mapping enthielt umbenannte Klassen der neuen Zertifikatsprüfung. Diese APK enthielt 2.875.988 Byte unkomprimierten DEX-Code. Die aktuelle Diagnose-APK steht im folgenden Abschnitt. Das bereits am 10.12. erzeugte Play-Bundle hat eine eigene eingebettete Mapping-Datei und stammt aus dem Quellstand vor der Zertifikatsfunktion.

## Caddy mit lokalem TLS geprüft – 11.12.2026

Die aktuelle Heimnetzinstanz antwortete am veröffentlichten HTTPS-Port 7000 mit `/api/session` und HTTP 200. OpenSSL validierte mit `root.crt` aus dem laufenden Caddy-Datenvolume die IP im Serverzertifikat und dessen Kette über TLS 1.2 und 1.3 ohne SNI. Der App-TLS-Code erreichte denselben Endpunkt über JDK 17 mit SunJSSE und Conscrypt auf der JVM. Beide Clients lehnten die Kette mit ihren Standard-Vertrauensspeichern ab.

Ein isoliertes Caddy 2.11.9 mit unterschiedlicher Listener- und Zertifikats-IP brach einen IP-Aufruf ohne SNI mit TLS-Alert 80 ab. Mit `default_sni` für die externe IP war derselbe Aufruf erfolgreich. Der bereits konfigurierte Laufzeitstand der Heimnetzinstanz funktionierte lesend. Die Ursache des früheren Gerätefehlers ist ohne dessen genaue TLS-Meldung offen. [Caddy-Option `default_sni`](https://caddyserver.com/docs/caddyfile/options#default_sni)

Android unterscheidet im Serverdialog zwischen Aushandlung, Hostname, Gültigkeit und Vertrauenskette. `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 57 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. Die v2-signierte APK 0.56 / Code 15 unter `android/app/build/outputs/apk/release/Games-Collection-0.56-release.apk` enthält 2.879.136 Byte DEX. R8 Full Mode und Zuordnung zur lokalen `mapping.txt` wurden am DEX-Marker bestätigt.

Der Betreiber bestätigte am 11.12.2026 nach dem Abgleich des Caddy-Pfads `/data/caddy/pki/authorities/local/root.crt`, dass die Android-Verbindung im Heimnetz funktioniert. Konkreter Gerätestand und APK-Build wurden dabei nicht angegeben.

## Android 0.56 – 10.12.2026

`./gradlew testReleaseUnitTest lintRelease assembleRelease bundleRelease --offline --no-daemon` war erfolgreich. 54 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. APK und AAB melden `de.gamescollection.viewer`, Version 0.56 und VersionCode 15. In der APK sind die v2-Signatur und der Info-Text „Android-Version 0.56“ bestätigt. Die Versionsanzeige wurde im kompilierten APK-Code geprüft. `bundletool validate` und die Signaturprüfung des AAB waren erfolgreich. Das Uploadzertifikat entspricht dem bisherigen Zertifikat und das eingebettete Mapping ist mit der Ausgabedatei von R8 identisch. [Play-Dokumentation](android/PLAY_STORE.md#signiertes-app-bundle-056--10122026)

## R8 und randlose Anzeige – 10.12.2026

Release verwendet R8 mit `proguard-android-optimize.txt` und für AGP 8.13 aktivierter optimierter Ressourcenverkleinerung. Die ViewModel-Factory übergibt `Application` und `SavedStateHandle` ausdrücklich. Damit hängt der Start des Sammlungs-ViewModels nicht von einer reflektiven Konstruktorsuche ab. Die R8-Zuordnung bestätigt unter anderem die Umbenennung von `CollectionViewModel` und `Game`.

Die Activity nutzt weiterhin `enableEdgeToEdge()`. Sammlung, Adminansicht und Vollbilddialoge verbrauchen die vom Scaffold gelieferten Insets. App-Leisten berücksichtigen zusätzlich Ausschnitte. Icons der Systemleisten in Vollbilddialogen folgen dem App-Design. Filter und schwebendes Suchfeld berücksichtigen sichere Bereiche. IGDB-Formular und Treffer scrollen gemeinsam, auch bei verkleinerter Ansicht durch die Tastatur. Der Hinzufügen-Button erhält einen eigenen seitlichen Inset, weil Material 3 1.3.2 den Slot trotz verfügbarer Insets am Fensterrand platziert. Im Emulator hatte der System-Zurück-Button ihn im Querformat überlappt.

`testReleaseUnitTest lintRelease assembleRelease bundleRelease --offline --no-daemon` war erfolgreich. 54 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. APK und AAB bestätigen Paket `de.gamescollection.viewer`, Version 0.55 / Code 14 sowie minSdk 26 und targetSdk 36. APK-v2-Signatur, AAB-Signatur, Übereinstimmung mit dem bisherigen Uploadzertifikat und `bundletool validate` wurden geprüft. Das AAB enthält dieselbe R8-Zuordnungsdatei wie `app/build/outputs/mapping/release/mapping.txt`. Die lokal gemessene DEX-Größe sank um 87,2 %. Das AAB sank von 8,11 auf 4,32 MB, die direkte APK von 8,44 auf 1,84 MB. [Play-Dokumentation](android/PLAY_STORE.md#play-hinweise-zu-dex-und-randloser-anzeige--10122026)

Im Android-15-Emulator mit isolierter SQLite-Datenbank liefen App-Start, Servereinrichtung, Anmeldung und Laden der Sammlung mit der optimierten APK. Cinematic Dark wurde mit Gestennavigation, schwebender Suche, Vollbildsuche mit Tastatur und Spieleditor geprüft. In Editorial Shelf mit Drei-Tasten-Navigation und simuliertem Displayausschnitt blieb „Spiel hinzufügen“ im Querformat vollständig vor der seitlichen Systemleiste. Der Button öffnete die Suche, die Tastatur ließ eine Titeleingabe zu und ein dort manuell angelegter Titel wurde über die Spiel-API gespeichert (HTTP 201). Physische Geräte und Live-IGDB-Suche waren nicht Teil dieser Prüfung.

## Android 0.55 – 09.12.2026

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich. 54 JVM-Tests bestanden und Release-Lint meldet keine Befunde. Die lokale APK `android/app/build/outputs/apk/release/Games-Collection-0.55-release.apk` meldet 0.55 / Code 14. Der Info-Text ist im APK-Code vorhanden. Die v2-Signatur wurde verifiziert. Die Sichtprüfung auf einem Gerät steht aus.

## Impressum unter Info – 09.12.2026

Unter Einstellungen → Info erscheint „Impressum“ direkt nach der Datenschutzerklärung, wenn `/api/session` die Veröffentlichung meldet. Der Eintrag öffnet die Seite `/impressum` der verbundenen Instanz im Systembrowser. Android-Release-JVM-Tests (54) und Release-Lint erfolgreich. Der Aufruf auf einem Gerät steht aus.

## Datenschutzerklärung unter Info – 09.12.2026

Profil → Einstellungen → Info bietet „Datenschutzerklärung“, wenn die verbundene Instanz die Erklärung veröffentlicht hat. Die App übernimmt den Zustand aus `/api/session` und aktualisiert ihn unter anderem beim Öffnen der Einstellungen. Der Button öffnet `/datenschutz` im Systembrowser. `testReleaseUnitTest lintRelease --offline --no-daemon` erfolgreich, 54 Tests bestanden, Release-Lint ohne Befunde. Der Browseraufruf auf einem Gerät steht aus.

## Systemmeldungen für Freundschaftsanfragen – 09.12.2026

Systemkanal „Freundschaftsanfragen“, Berechtigung im Freundesdialog, Anzahl im Profil und kontogebundener Einstieg über die Meldung. Die Abfrage läuft mit bestätigter Sitzung im Vordergrund. Ein verspäteter Abruf wird nach einem Kontowechsel oder einer inzwischen gestarteten Freundschaftsaktion verworfen. Netzwerkfehler verändern die zuletzt bestätigte Anzahl nicht. Die Entdoppelung verwendet die Kennung des Absenders. Eine zwischen zwei Abrufen zurückgezogene und erneut gesendete Anfrage desselben Absenders kann daher als bereits gemeldet gelten.

Die Einträge sind datierte Prüfnachweise. Die GitHub-APK und ihr Abgleich mit dem lokalen Artefakt stehen im [Projektkontext](PROJECT_CONTEXT.md). Die Geräteprüfung in beiden Designs sowie persönliche Import- und Synchronisierungsprüfungen stehen aus.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich (64 Aufgaben, 18 ausgeführt). 54 JVM-Tests bestanden und Lint meldet null Befunde. Der erste Lauf meldete eine fehlende API-33-Prüfung beim Berechtigungsdialog. Der Aufruf ist jetzt explizit auf unterstützte Android-Versionen begrenzt. APK-Signatur v2 gültig, Version 0.51 und Code 13 per `aapt` geprüft. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.51-release.apk`. Geräteprüfung für Berechtigung, Systemmeldung, Wiedereinstieg und Kontowechsel offen.

## Lokaler Versionsstand 0.51 – 07.12.2026

Android liest **0.51** aus `files/VERSION` und verwendet VersionCode **13**. `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 54 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. Versionsname, VersionCode, v2-Signatur und der Text „Android-Version 0.51“ im APK-Code wurden geprüft. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.51-release.apk`. Die Prüfung der Anzeige auf einem Gerät steht aus.

## Quellcodeprüfung und Release-Build – 07.12.2026

Der Editor behält eingegebene Stunden und Minuten, wenn einem bestehenden Spiel eine IGDB-ID zugeordnet wird. Eine lokal gespeicherte Exemplaränderung ist bereits vor der Serverantwort in den Details sichtbar. Beim folgenden Sammlungsabruf werden die offenen Spieldetails mit der aktuellen Spielversion aktualisiert. Ist ein lokaler Titel bereits unter einer Server-ID übernommen worden, schließt die Detailansicht für die alte temporäre ID. Geöffnete Spielentwürfe behalten bei der Aktualisierung ihre Eingaben.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit JDK 17 und SDK 36 erfolgreich. 54 JVM-Tests bestanden und Release-Lint meldete 0 Befunde. Die APK `android/app/build/outputs/apk/release/Games-Collection-0.50-release.apk` weist 0.50 / Code 12 und eine gültige v2-Signatur auf. ADB meldete kein verbundenes Gerät. Die Sichtprüfung in beiden Designs und die Bedienprüfung der korrigierten Abläufe auf einem Android-Gerät stehen aus.

## Import-Einstellungen und DLC-Editor – 06.12.2026

Beide Importe sind in den Einstellungen regulärer Konten sichtbar. Android liest die Freigaben beim Öffnen neu. Die PlayStation-Anzeige verwendet den optionalen serverseitigen Sperrgrund und zeigt bei älteren Serverantworten einen allgemeinen Hinweis. DLCs lassen sich direkt aus den eigenen Spieldetails im Editor bearbeiten. Bei einem Titel ohne IGDB-ID öffnet „IGDB-Titel zuordnen“ die vorhandene Suche. Nur die ID und der Link werden übernommen. Bekannte leere Kataloge werden ausgeblendet. Ladefehler zeigen einen erneuten Abruf an.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 54 JVM-Tests bestanden, einschließlich IGDB-Zuordnung und DLC-Auswahl nach erneuter Deserialisierung eines Warteschlangeneintrags. Release-Lint meldete 0 Befunde. `aapt` und `apksigner` bestätigen Paket `de.gamescollection.viewer`, Version **0.50 / Code 12** und v2-Signatur. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.50-release.apk`. ADB meldete kein verbundenes Gerät. Die Sichtprüfung in beiden Designs sowie persönliche Import- und Synchronisierungsprüfungen am Gerät stehen aus.

## Gemeinsame Versionsnummer – 06.12.2026

Gradle liest den Versionsnamen aus derselben `files/VERSION` wie der Server und gibt ihn über `BuildConfig.VERSION_NAME` an die Info-Ansicht weiter. `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. APK-Metadaten bestätigen 0.50 / Code 12. Die v2-Signatur wurde verifiziert. Eine Geräte-Sichtprüfung steht aus.

## Lokaler Stand 0.50 – 06.12.2026

Android 0.50 verwendet VersionCode 12. Release-Build und Lint erfolgreich, 53 JVM-Tests bestanden. Metadaten, Info-Text im APK-Code und v2-Signatur geprüft. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.50-release.apk`. Geräte-Sichtprüfung steht aus.

## PlayStation-Eintrag dauerhaft sichtbar – 06.12.2026

53 JVM-Tests bestanden. Release-Lint ohne Befunde und signierter Release-Build erfolgreich. Die APK-Signatur wurde erneut verifiziert. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk`. Geräte-Sichtprüfung steht aus.

## Admin-Anmeldung – 06.12.2026

Wenn die Sitzung `is_admin` enthält und der Server `admin_control_panel` meldet, zeigt Android einen eigenen Einstieg in die Serververwaltung. **Verwaltung im Browser öffnen** verwendet den Systembrowser für `/admin`. App- und Browsersitzung bleiben getrennt. Für die Admin-Sitzung werden Sammlungsnavigation, Offline-Vorgänge und IGDB-Zugang in der App nicht geladen. Vorhandene lokale Sammlungsdateien werden beim Rollenwechsel nicht gelöscht. Server ohne die neue Capability und reguläre Konten nutzen den bisherigen Einstieg.

53 JVM-Tests, Release-Lint und der Release-Build mit JDK 17 und SDK 36 waren erfolgreich. Die lokale APK 0.12 / Code 11 wurde v2-signiert und die Signatur verifiziert. Sichtprüfung und Browserübergang auf einem Android-Gerät stehen aus.

## Native Profilbilder – 06.12.2026

Profil → Profilbild ändern verwendet die sechs Vorlagen des Servers und die native System-Fotoauswahl. Der Editor zeigt die runde Vorschau und speichert ausdrücklich bestätigte Änderungen direkt im Online-Konto. Die App lädt die aktuelle Auswahl mit der Sitzung. Profilbilder bestätigter Freunde werden über den bestehenden servergebundenen Bildclient geladen. Eigene Fotos bleiben außerhalb der Offline-Sammlung.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war mit JDK 17 und SDK 36 erfolgreich. 53 JVM-Tests bestanden und Release-Lint meldete keine Befunde. Die v2-Signatur der lokalen APK `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk` wurde verifiziert. Sichtprüfung und System-Fotoauswahl auf einem Android-Gerät stehen aus.

## Merge der Importfunktionen – 06.12.2026

Im kombinierten Arbeitsbaum mit den lokalen DLC-Änderungen waren Release-Build und Lint erfolgreich. 53 JVM-Tests bestanden. Die v2-Signatur der lokalen APK `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk` wurde verifiziert. Sichtprüfung auf einem Android-Gerät steht aus.

## Separate Trophäenaktualisierung – 05.12.2026

Unter Profil → Einstellungen → PlayStation erscheint „Trophäen aktualisieren“, wenn der Server `playstation_trophy_refresh` meldet. Bei abgelaufenem PSN-Zugang erscheint das maskierte Sitzungscodefeld. Nach erfolgreicher Übernahme liest Android den neuen Sammlungsstand ein. Die Offline-Warteschlange wird für diese Aktion nicht gesendet, ihre Nutzdaten und Spielversionen bleiben erhalten.

51 JVM-Tests, Release-Lint und `assembleRelease` erfolgreich. Die lokale APK 0.12 / Code 11 wurde v2-signiert und die Signatur verifiziert. Sichtprüfung auf einem Android-Gerät und ein Live-Abgleich dort stehen aus.

## PlayStation-Import – 05.12.2026

Die Capability `playstation_import` schaltet Profil → Einstellungen → PlayStation frei. Die App öffnet die Sony-Seiten im Systembrowser und nimmt den Sitzungscode in einem maskierten Feld entgegen. Der Code bleibt beim Start des Abrufs nur für den laufenden Aufruf im Speicher und wird weder in Entwürfe noch in die Offline-Sammlung geschrieben. Ausstehende lokale Änderungen werden vor der Vorschau synchronisiert. Die native Vorschau beginnt ohne Vorauswahl und verlangt bei abweichender persönlicher Spielzeit eine Auswahl zum Überschreiben. Imports mit unklarem Ausgang sind mit denselben Entscheidungen wiederholbar.

Die eigene Offline-Sammlung enthält PSN-Zeit und Trophäenfortschritt. Die Anzeige prüft die passenden Exemplare. Der zusätzliche JVM-Test bestätigt, dass ein übernommener Trophäensatz einen Neustart übersteht, beim Titelwechsel ausgeblendet wird und den Schreib-Payload der Offline-Warteschlange unverändert lässt. Einzelne Trophäen werden online geladen.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich. 51 JVM-Tests bestanden und Release-Lint ohne Befunde. Die lokale APK 0.12 / Code 11 liegt im PS-Worktree unter `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk`. Die Android-Sichtprüfung auf dem Gerät und die Live-PSN-Anmeldung stehen aus.

## Steam-Import – 05.12.2026

Unter Profil → Einstellungen ist „Steam“ verfügbar, wenn `/api/session` die Capability `steam_import` meldet. Bei der Verknüpfung öffnet die App den Systembrowser auf ihrem Server. Der Benutzer meldet sich dort mit demselben Games-Collection-Konto an und bestätigt die Verbindung bei Steam. Zurück in der App wird der Verbindungsstatus neu geladen. Die Bibliotheksvorschau und die Auswahl sind nativ. Vor der Vorschau werden ausstehende lokale Änderungen synchronisiert. Die App lädt nach bestätigtem Import die Sammlung und den bestehenden Offline-Bestand neu.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich. 50 JVM-Tests bestanden. Release-Lint ohne Befunde, APK-v2-Signatur verifiziert. Lokale APK 0.12 / Code 11 unter `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk` im Steam-Arbeitsbaum. Die Geräteprüfung einschließlich Browser-Wechsel, Layout und Live-Steam-Anmeldung steht aus.

Beim Folgeauftrag zur Statusregel zeigt die native Vorschau den vom Server berechneten neuen Status. Die App übernimmt den bestätigten Status über den regulären Sammlungsabruf. Erneut 50 JVM-Tests, Release-Lint und Release-Build erfolgreich. Die lokale APK 0.12 / Code 11 wurde im Steam-Arbeitsbaum aktualisiert und ihre v2-Signatur verifiziert.

## Einheitliche Spielinformationen in Android – 05.12.2026

Die eigenen Spieldetails und der Editor zeigen unter Titel und Cover die zweispaltigen Spieldaten, dann „Spielzeit laut IGDB“ und anschließend „Mein Besitz“. Vorhandene eigene Spielzeit folgt in den Details den IGDB-Richtwerten. Besitz und DLCs bleiben zusammen. Die Änderung nutzt die vorhandenen Metadaten, Richtwerte und Exemplare des jeweiligen Titels.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 52 JVM-Tests bestanden und Release-Lint meldete keine Befunde. Die v2-Signatur der lokalen `Games-Collection-0.12-release.apk` wurde verifiziert. `aapt` bestätigt 0.12 / Code 11. Die Android-Sichtprüfung auf einem Gerät steht aus.

## DLC-Besitz im Editor und offline – 05.12.2026

Der native Editor zeigt DLCs und Erweiterungen direkt unter „Mein Besitz“. Antippen der Zeile ändert die Checkbox im Entwurf. Die Fußzeile hält „Abbrechen“ und „Speichern“ beziehungsweise „Lokal speichern“ bei langen Listen sichtbar. Die Spieldetails zeigen die als Besitz markierten Einträge. Beide Android-Designs nutzen ihre vorhandenen Material-Farben.

Bereits geladene Kataloge und Auswahl sind im kontogebundenen Offline-Bestand verfügbar. Der Speichervorgang nutzt die bestehende Spielwarteschlange und erfordert für DLC-Änderungen die Server-Capability `game_addons`. JVM-Tests prüfen Erhalt von Löschungen und ihren Vorgangskennungen nach Neustart sowie unveränderte ältere Payloads bei neu geladenem Besitz vom Server.

Der signierte Release-Build `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 52 JVM-Tests bestanden. Release-Lint meldete keine Befunde. APK-v2-Signatur und Metadaten 0.12 / Code 11 verifiziert. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk`. Für die Sichtprüfung und den Offline-Synchronisationstest auf einem Gerät stand kein angeschlossenes Android-Gerät zur Verfügung.

## Gespeicherte IGDB-Spielzeiten – 21.11.2026

Die Sammlung und ihre lokale Offline-Kopie übernehmen die IGDB-Spielzeiten aus der API. Die Detailkarte stellt die drei möglichen Zeiten mit getrennten Beschriftungen und Werten dar. Für bereits geprüfte Titel bleibt die Karte auf Basis der gespeicherten Daten sichtbar. Für ungeprüfte Titel ist der Abruf beim Öffnen weiterhin möglich. Der neue JVM-Test prüft Werte und bestätigte leere Antworten nach dem Offline-Neustart sowie unveränderte Schreib-Payloads.

50 JVM-Tests, Release-Lint und signierter Build erfolgreich. APK-v2-Signatur und Metadaten 0.12 / Code 11 verifiziert. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk`. Die Sichtprüfung auf einem Android-Gerät steht aus.

## Lokale Version 0.12 – 21.11.2026

Der signierte Release-Build mit `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 49 JVM-Tests bestanden, Lint meldete keine Befunde. APK-Signatur v2, Metadaten 0.12 / Code 11 und Info-Text im kompilierten APK-Code geprüft. Die Sichtprüfung auf einem Android-Gerät steht aus. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk`.

## Spielzeit – 21.11.2026

Die Spieldetails und der Editor laden IGDB-Richtwerte beim aktiven Titel über den Sammlungsserver. Bei „Gespielt“ zeigt der Editor optionale Stunden- und Minutenfelder. Die eigene Zeit bleibt offline lesbar. Änderungen laufen über die bestehende Warteschlange und werden nur mit `game_playtime`-Capability übertragen. Der JSON-Test prüft gespeicherte Werte, explizites Leeren, unveränderte bereits versuchte Anfragen nach Wiederherstellung und den Erhalt der bestätigten Zeit nach einem Statuswechsel.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich. 49 JVM-Tests, Release-Lint ohne Befunde und APK-v2-Signatur gültig. Lokale APK 0.11 / Code 10 unter `android/app/build/outputs/apk/release/Games-Collection-0.11-release.apk`. Geräteprüfung der beiden Designs und der Tastatureingabe steht aus.

## Sammlungskarten und Titelposition – 21.11.2026

„Spieltitel in der Sammlung“ unter Profil → Einstellungen → Darstellung auf diesem Gerät schaltet den Titel in beiden Designs zwischen unterhalb des Covers (Standard) und einer kontrastierten Einblendung im Cover um. Die App speichert die Auswahl lokal in den Darstellungseinstellungen und übernimmt sie beim Serverwechsel. Die Exemplarzahl steht in einer eigenen Zeile unter den Besitzplattformen.

`testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich. 48 JVM-Tests, Release-Lint ohne Befunde. Signatur nach APK Signature Scheme v2 und Metadaten 0.11 / Code 10 verifiziert. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.11-release.apk`. Offen bleibt die Sichtprüfung in beiden Designs auf einem Android-Gerät, insbesondere mit drei Postern pro Reihe und großer Schrift.

## Lokaler Build 0.11 – 10.11.2026

Release-Prüfung mit 48 JVM-Tests und Lint ohne Befunde erfolgreich. APK-Metadaten (0.11 / Code 10), Info-Text im kompilierten Code und APK-v2-Signatur verifiziert. Die lokale APK liegt unter `android/app/build/outputs/apk/release/Games-Collection-0.11-release.apk`. Die Geräteprüfung steht aus.

## Info unter Einstellungen – 10.11.2026

Profil → Einstellungen → Info öffnet eine eigene Compose-Ansicht mit Projektangaben und Links zum Browser. Die App liest ihre Version aus der generierten Build-Konfiguration. Die Ansicht ist auch im Offline-Modus verfügbar. Die Release-Prüfung `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich (48 JVM-Tests, Lint ohne Befunde, gültige APK-v2-Signatur). Die Sichtprüfung auf einem Android-Gerät steht aus. Die lokale APK liegt unter `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk` (0.10 / Code 9).

## Formatsymbole in der Exemplarliste – 10.11.2026

Download- und Disc-Kontursymbole aus dem freigegebenen Entwurf in „Mein Besitz“, 20 dp mit Theme-Farbe und zusätzlichem Formattext. Native Vektoren ohne weitere Abhängigkeit; dekorative Symbole ohne doppelte Screenreader-Beschriftung. Releaseprüfung erfolgreich: 48 JVM-Tests, Lint 0 Befunde, signierte APK v2 gültig. Lokale APK `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`; Version 0.10 / Code 9 unverändert, keine Veröffentlichung. Echte Android-Sichtprüfung beider Designs steht aus.


## Einzelne Exemplare – 10.11.2026

- `GameCopy` und `GameCopies.kt` ergänzen Mein Besitz in Spieldetails/Editor, eigenes Formular mit optionaler Ausgabe, Entfernen mit Bestätigung und Wischsperre während der Bearbeitung. Gemeinsame Formbausteine und Theme-Farben. Im Spieleditor Übernahme in Entwurf, aus Details direkte dauerhafte lokale Speicherung; Netzwerkfehler verwerfen die Warteschlange nicht. Ein offener Exemplardialog bleibt nach abgelehnten Vorgängen schließbar. Wird eine zuvor offline neu angelegte Spielkarte beim direkten Exemplarspeichern synchronisiert, schließt der alte negative lokale Eintrag nach Erfolg; weitere Bearbeitungen verwenden die neu geladene Server-ID und erzeugen keine zweite Anlage.
- Nullbare Exemplarliste unterscheidet historische Payloads von neuen Anfragen. Bereits versuchte alte Offline-Vorgänge behalten Kennung und Inhalt; normale neue Bearbeitungen verwenden Exemplare. `game_copies` schützt vor Schreiben an einen zu alten Server, vor Markierung als versucht. Gespeicherte Sammlungen/Entwürfe aus alten Versionen bleiben lesbar. Filter verbinden Plattform und Format je Exemplar; Statistik zählt Besitzexemplare, Titelkennzahlen unverändert. Freunde lesen Exemplare ohne eigene Offlineübernahme.
- `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich; **48 JVM-Tests**, keine Fehler/übersprungenen Tests, **Lint 0 Befunde**. Neue Tests prüfen JSON-/Entwurfs-/Offline-Roundtrip einschließlich identischer Exemplare und leerer Liste, exakten historischen Payload samt UUID nach Wiederherstellung, kombinierte Filter, Server-Capability und Zählweise. APK-v2-Signatur gültig; Version 0.10 / Code 9 unverändert.
- Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`. Keine Installation oder Veröffentlichung. Offen: echte Geräteprüfung beider Designs, Rotation/Prozesswiederherstellung im Exemplareditor, Tastatur/TalkBack, Offline-Neustart, Antwortverlust und Konflikte. Bestehende Gradle-/SDK-Hinweise bleiben. Updateablauf für beide Nutzer: [Exemplare](docs/EXEMPLARE.md).


## Statussymbole und Anzeigeschalter – 10.11.2026

- Freigegebener Entwurf umgesetzt: weiße Statussymbole, 32-dp-Hintergrund mit 48-dp-Trefffläche, Symbol plus Text im Menü; lokaler Schalter unter Darstellung, auch nach Serverwechsel erhalten. Bestehender Offline-Schreibpfad unverändert.
- Release-Build, 43 JVM-Tests und Lint erfolgreich (0 Befunde); APK-v2-Signatur verifiziert. Lokale APK `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`, unverändert 0.10 / Code 9, nicht veröffentlicht.
- Offen: Geräteprüfung in beiden Designs, Anzeige nach App-Neustart sowie Statuswechsel online/offline und mit TalkBack. Build/Lint ersetzen diese Prüfung nicht.

## Animierter Kartenwechsel in Spieldetails – 06.11.2026

- Freigegebenen Entwurf mit dem horizontalen Compose-Pager umgesetzt. Die Detailkarten bewegen sich direkt mit der Geste. Beim Einrasten wird der tatsächlich angezeigte Titel über den vorhandenen Öffnungspfad übernommen. Pfeile und Positionsanzeige ergänzen die Geste.
- `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich. 43 JVM-Tests bestanden, Lint ohne Befunde, APK-v2-Signatur und Version 0.10 / Code 9 verifiziert. Auf dem Gerät noch in beiden Designs prüfen: langsam ziehen und loslassen, schnell wischen, Listenenden, Pfeile, vertikales Scrollen und Bearbeiten nach Titelwechsel.

## Standardwerte – Prüfung 06.11.2026

Profil → Einstellungen: Titeltyp, Format, Status und Mehrfachauswahl der Besitzplattformen, expliziter Speichern-Button und Fehleranzeige. Kontoweite Serverwerte, lokaler Cache pro Server/Konto für Offline-Neuanlage. Session lädt aktuellen Stand; ältere Server zeigen einen Updatehinweis. Laufende Entwürfe und vorhandene Spiele behalten ihre Werte. Neue Spiele aus Suche/manueller Anlage/Entdecken übernehmen Vorgaben.

43 Release-JVM-Tests bestanden, Lint ohne Befunde, Release-APK gebaut und v2-Signatur geprüft. Tests ergänzen JSON-Roundtrip aller Titeltypen, Metadatenerhalt bei Vorbelegung und Schutz gespeicherter sowie negativer lokaler Spiel-IDs. APK: `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`. Keine Geräteprüfung: Darstellung beider Designs, Rotation des Einstellungsentwurfs und kontoübergreifender Offline-Neustart noch praktisch prüfen. Kein Upload, Version 0.10 / Code 9 unverändert.

## Wisch-Navigation in Spieldetails – 06.11.2026

- Horizontales Wischen wechselt in der Reihenfolge des eigenen Sammlungsrasters. Der vorhandene Öffnungspfad bleibt für den Titelwechsel zuständig. Die Geste ist beim Bearbeiten, während laufender Aktionen und bei einem offenen Schreibvorgang im Dialog gesperrt.
- `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich: 40 JVM-Tests bestanden, Release-Lint ohne Befunde. APK-v2-Signatur und 0.10 / Code 9 verifiziert. Kein Android-Gerät verbunden. Zur Geräteprüfung in beiden Designs eine gefilterte Liste öffnen, in beide Richtungen und an den Listenenden wischen sowie vertikales Scrollen und Bearbeiten prüfen.

## Lokaler Release-Build 0.10 – 06.11.2026

- Für die manuelle Coverauswahl `versionName` auf 0.10 und `versionCode` auf 9 gesetzt. Release-Build und Lint erfolgreich. Die 40 JVM-Tests waren aktuell, Signatur und Versionsmetadaten der neuen lokalen APK wurden geprüft. Der ausstehende Gerätetest betrifft insbesondere den System-Fotodialog.

## Eigene Cover aus der System-Fotoauswahl – 06.11.2026

- Auswahl ohne breite Galerie-Berechtigung über den Android-Systemdialog. Das verkleinerte JPEG verbleibt im kontogebundenen Entwurf und nach dem lokalen Speichern mit unverändertem Payload in der Offline-Warteschlange. Der Server muss `custom_covers` anbieten. Nach der Synchronisierung ruft Android eigene Cover angemeldet vom Sammlungsserver ab. Offline fällt die Anzeige bei bereits synchronisierten Bildern auf das verfügbare IGDB-Cover oder den Platzhalter zurück. Bilder fremder Sammlungen werden ohne Speicher- und Diskcache geladen.
- `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich, 40 JVM-Tests bestanden. Der neue Test prüft die Wiederherstellung von Entwurf und Warteschlange mit stabiler UUID sowie die getrennten Fälle Cover beibehalten, ersetzen und entfernen. Release-Lint ohne Befunde, APK-v2-Signatur gültig. Lokale APK `android/app/build/outputs/apk/release/Games-Collection-0.9-release.apk`. System-Fotoauswahl, Geräte-Lifecycle und Darstellung auf einem Smartphone stehen zur praktischen Prüfung aus.

## Android-App 0.9 veröffentlicht – 02.11.2026

- Betreiber hat eigene Beschreibung und Screenshot ergänzt und die APK angehängt. Direkt verifiziert: [Android-App v0.9](https://github.com/mehmet-b-90/games_collection/releases/tag/android-v0.9) veröffentlicht, kein Draft/Prerelease; Tag `android-v0.9` am Commit `352efc72e253d026fe880b30f4f3f861ac6cd58f`. Dessen Android-Quellcode entspricht dem geprüften Build 0.9 / Code 8; dazwischen nur Server-Workflow/Dokumentation geändert.
- Asset **`games_collection-v0.9.apk`**, **8.240.122 Bytes**, Status `uploaded`. GitHub-Digest **`sha256:4b83008b646bf1e5d359e2c6bc5da24c509d9535c25883a4d90939a1f97e026d`** stimmt exakt mit der lokalen `android/app/build/outputs/apk/release/Games-Collection-0.9-release.apk` überein. Erneut lokal bestätigt: gültige APK-v2-Signatur und Metadaten **0.9 / Code 8**. Der vom Betreiber gewählte Asset-Dateiname bleibt erhalten; README-Links zeigen auf diesen tatsächlichen Namen. Reguläre lokale Build-Dateinamen bleiben `Games-Collection-<versionName>-release.apk`.
- Betreiberbeschreibung unverändert unter `release-notes/android-v0.9.md` gesichert; Onlinebeschreibung nicht umgeschrieben. Bisherige Releaseprüfung: 39 erfolgreiche JVM-Tests (zuletzt UP-TO-DATE), Lint 0 Befunde. Für diesen reinen Dokumentationsabgleich kein erneuter Build/Testlauf. `git diff --check` ohne Befunde; keine neue Installation oder Smartphone-/Lifecycle-Prüfung.
- READMEs, AGENTS.md und aktuelle Freundschaftshinweise auf beide veröffentlichten 0.9-Versionen abgeglichen; bestehende historische Protokolle erhalten. Keine Tags verschoben, keine Assets ersetzt. Play bleibt zuletzt bestätigt interner Test **0.7 / Code 4**, kein AAB-/Play-Upload oder Produktivdeployment. Abschlussdokumentation im bestehenden Veröffentlichungsauftrag nach `main` übertragen.

## Versionsbezeichnung auf 0.9 korrigiert – 02.11.2026

- Verifiziert: Server-Import meldet `APP_VERSION = 0.9` im vorhandenen Container ohne Netzwerk. Android-Release-Prüfung erfolgreich (63 Tasks, 17 ausgeführt / 46 aktuell); Unit-Tests UP-TO-DATE, vorhandene Berichte mit 39 erfolgreichen Tests, Lint 0 Befunde. APK-v2-Signatur gültig; `aapt` bestätigt **0.9 / Code 8**. Bekannte SDK-XML-/Gradle-9-Hinweise bleiben. Beide offenen Releaseformulartitel auf 0.9 korrigiert, leere Beschreibungen erhalten. Korrektur wird im bestehenden Commit-/Push-Auftrag nach `main` übertragen; keine neue Geräte-/Sichtprüfung oder Releaseveröffentlichung.
- Betreiberkorrektur: Server/Web und Android heißen **0.9**, nicht 9.0. `APP_VERSION` und `versionName` sowie aktuelle READMEs, AGENTS.md und Freundschaftsdokumentation abgeglichen. Android-`versionCode` bleibt **8**, da dieser Stand noch nicht als installierbares Release veröffentlicht wurde.
- Frühere datierte Angaben zu 9.0 darunter dokumentieren den damaligen Prüf-/Übertragungsstand und sind als aktuelle Versionsbezeichnung überholt. Neue lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.9-release.apk`. Vorgesehene Tags: `server-v0.9` und `android-v0.9`; keine Tags/Veröffentlichungen durch diese Korrektur. Beschreibungen bleiben dem Betreiber vorbehalten.

## Android: kompaktere Statusbuttons – 02.11.2026

- Folgeauftrag anhand des Betreiber-Screenshots: sichtbare Mindesthöhe der Statusbuttons von 48 auf **32 dp** reduziert, vertikales Innenpadding von 6 auf 4 dp. Die Material-3-Mindestgröße wird ausschließlich für diesen Coverbutton lokal aufgehoben, damit sie die sichtbare Höhe nicht wieder auf 48 dp vergrößert. Text darf bei schmalen Karten/großer Schrift weiter zweizeilig wachsen. Auswahlmenü und Speicherablauf unverändert, gilt für beide Designs.
- Verifiziert: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich (63 Tasks, 17 ausgeführt / 46 aktuell); 39 Tests ohne Fehler/übersprungen, Lint 0 Befunde, APK-v2-Signatur gültig. Bestehende Toolchain/Signierung außerhalb der Sandbox verwendet; bekannte SDK-XML-/Gradle-9-Hinweise. Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-9.0-release.apk`, weiterhin 9.0 / Code 8; keine Veröffentlichung, Installation, Commits, Pushes oder Tags. Bestehende lokale Änderungen erhalten.
- Die frühere Angabe „mindestens 48 dp hohe Bedienfläche“ im ursprünglichen Statusbutton-Protokoll darunter beschreibt den überholten Stand vor dieser Screenshotkorrektur. Keine neue Geräte-/Sichtprüfung; genaue Darstellung und Touchverhalten auf dem Smartphone noch prüfen.


## Android: Status direkt auf dem Cover ändern – 02.11.2026

- Betreiberauftrag umgesetzt: Das schwebende Statuslabel der eigenen Sammlung ist ein antippbarer Button mit Pfeil und Auswahlmenü für „Nicht gespielt“, „Gespielt“, „Abgebrochen“; aktueller Wert mit Häkchen. Mindestens 48 dp hohe Bedienfläche, auf schmalen Karten zweizeilige Beschriftung mit Überlaufbegrenzung. Gemeinsame Darstellung für Cinematic Dark und Editorial Shelf; Tippen auf das übrige Cover öffnet weiterhin Details. Fremde Sammlungen bleiben schreibgeschützt.
- `CollectionViewModel.changeStatus` verwendet den aktuellen lokalen Titel anhand seiner ID und die vorhandene atomare Offline-Warteschlange samt Synchronisierung, Versionsprüfung und UUID-Idempotenz. Nur der Status wird geändert; ungesendete andere Bearbeitungen und lokale Neuanlagen bleiben erhalten. Bereits versuchte Übertragungen werden nicht ersetzt; Fehler erscheinen über den vorhandenen Hinweisdialog, ausstehende Vorgänge bleiben unter „Details“ sichtbar. Auswahl des bestehenden Wertes erzeugt keinen Schreibauftrag. Editorentwürfe werden nicht geschlossen oder zurückgesetzt. Statusoptionen für Filter, Editor und Cover zentral zusammengeführt.
- Verifiziert: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit vorhandener JDK-17-/SDK-36-Toolchain und privater Signierung erfolgreich: 63 Tasks, 18 ausgeführt / 45 aktuell; **39 Tests**, keine Fehler/übersprungen, darunter drei neue Regressionstests zu Statuswechsel/Persistenz, lokalem Create und Schutz bereits versuchter Writes. Lint **0 Befunde**; APK-v2-Signatur gültig, Metadaten **9.0 / Code 8**. Gradle lief nach lokalem Socketfehler außerhalb der Sandbox; bekannte SDK-XML-/Gradle-9-Hinweise bleiben.
- Lokale signierte APK: `android/app/build/outputs/apk/release/Games-Collection-9.0-release.apk`. Keine Installation, keine neue Geräte-/Sichtprüfung in beiden Designs; kleine Displays, große Schrift, 1–3 Poster, Menüberührung gegenüber Cover-Klick sowie Online-/Offline- und Konfliktverhalten noch am Smartphone prüfen. Backend unverändert. Vorbestehende lokale Änderungen erhalten; keine Versionserhöhung, kein Commit/Push, Tag, GitHub-/Play-Upload oder Deployment.


## Android-Version 9.0 vorbereitet – 02.11.2026

- Auf ausdrücklichen gemeinsamen Versionsauftrag nun `versionName '9.0'`, `versionCode 8`; zuvor lokal 0.8.2 / Code 7. Bestehende Freundschafts-/Navigationsänderungen erhalten, Signierung unverändert.
- `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich (63 Tasks, 17 ausgeführt, 46 aktuell). Unit-Test-Task UP-TO-DATE; vorhandene 36 Tests ohne Fehler/übersprungen. Lint 0 Befunde; APK-v2-Signatur gültig und 9.0 / Code 8 per `aapt` bestätigt. Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-9.0-release.apk`.
- Kein neuer Geräte-/Sichttest, Installation, Upload oder Release. Bekannte Toolchainhinweise bleiben. GitHub-Download weiterhin 0.8.1 / Code 6, Play zuletzt bestätigt intern 0.7 / Code 4. Aktuelle Dokumentation angepasst, datierte ältere Prüfstände bleiben historisch.

## Freundschaften: lokaler Prüfstand – 01.11.2026

- Native Profilaktion „Freunde und Anfragen“: Anfragen senden/annehmen/ablehnen/zurückziehen, Freunde entfernen mit Bestätigung, fremde Sammlung mit Titelsuche und weiteren Spieldaten ansehen. Nur Lesen; kein Aufruf des eigenen Editors oder Offline-Schreibspeichers. Zurück aus der Sammlung lädt die Freundesliste neu.
- Eigener ViewModel-Zustand/Job, Requests auf IO, Abbruch und Prüfung von API-Instanz und Server-/Kontobindung; fremde Sammlungen nur im Arbeitsspeicher, beim Schließen/Konto-/Serverwechsel sowie vor neuem Abruf verworfen. Fehler bleiben im Dialog sichtbar. Alter Server benötigt Update, API-401 fordert erneutes Verbinden. Keine Änderung des bestehenden Hinzufügen-Fixes und der Offline-Warteschlange.
- Abschlussprüfung `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit vorhandener JDK-17-/SDK-36-Toolchain und Signierung erfolgreich, 63 Tasks (17 ausgeführt, 46 aktuell); **36 JVM-Tests bestanden**, keine Fehler/übersprungen; **Lint 0 Befunde**. Neuer MockWebServer-Test für CSRF, Freundschaftsannahme, separaten Sammlungspfad, Besitz/Bewertung und verweigerten Folgeabruf nach Entzug. APK-v2-Signatur gültig; 0.8.2 / Code 7 bestätigt. Bekannte SDK-XML-/Gradle-9-Hinweise bleiben.
- Lokale signierte APK: `android/app/build/outputs/apk/release/Games-Collection-0.8.2-release.apk`. Kein Upload/Release oder Installation; veröffentlichte GitHub-APK weiterhin 0.8.1 / Code 6 und Play weiterhin zuletzt bestätigt intern 0.7 / Code 4. Smartphone-/Lifecycle-/Keystore-Prüfung in beiden Designs, Kontowechsel bei laufendem Request und große fremde Sammlungen bleiben offen. `docs/FRIENDS.md` beschreibt Nutzung, Servervoraussetzung und Grenzen.

## Android-Version 0.8.2 vorbereitet – 01.11.2026

- Expliziter Auftrag: nur Android auf **0.8.2** setzen. `versionName '0.8.2'`, `versionCode 7` (zuvor 0.8.1 / Code 6), damit das nächste Update eine höhere interne Versionsnummer erhält. Der lokale Navigationsfix vom selben Tag bleibt enthalten.
- READMEs und AGENTS.md unterscheiden den lokalen Quellstand von der veröffentlichten GitHub-APK 0.8.1 / Code 6. Lokale Build-/Installationspfade folgen 0.8.2. Server/Web bleibt 0.8.1; Play zuletzt bestätigt intern 0.7 / Code 4. Downloadlinks und vorhandene Tags bleiben bei den veröffentlichten Artefakten.
- Verifiziert: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich (63 Tasks, 17 ausgeführt, 46 aktuell). Unit-Test-Task UP-TO-DATE; bestehende Berichte mit 35 erfolgreichen Tests, kein erzwungener Neulauf. Release-Lint 0 Befunde. APK-Signatur v2 gültig; `aapt` bestätigt 0.8.2 / Code 7. Bekannte SDK-XML-/Gradle-9-Hinweise bleiben. Lokale signierte APK: `android/app/build/outputs/apk/release/Games-Collection-0.8.2-release.apk`. Keine Installation oder Geräteprüfung.
- Kein Commit, Push, Tag oder Upload beauftragt; keine neuen Release Notes angelegt. Geräteprüfung des Navigationsfixes bleibt offen.

## Android: Zurück aus dem Hinzufügen-Editor – 01.11.2026

- Betreiber meldet: Nach Auswahl eines IGDB-Treffers führt Zurück unerwartet zur Sammlung. Ursache im Quellcode bestätigt: Die Auswahl ersetzte den Hinzufügen-Zustand durch einen unabhängigen Spieleditor.
- Suchauswahl erhält nun `EditorState.adding`; der Suchdialog bleibt unter dem Editor eingebunden. Zurück über Systemnavigation oder den Pfeil entfernt nur den gewählten Entwurf und zeigt wieder „Spiel hinzufügen“ mit Suchtext, Jahr, Titeltyp und Treffern. Gilt auch für manuelle Titelanlage und beide Designs. Die Suche selbst bleibt ausdrücklich abbrechbar; Sammlung und Entdecken behalten ihre bisherigen Editorwege.
- Erfolgreiche dauerhafte lokale Übernahme schließt weiterhin den gesamten Ablauf (Offline-Warteschlange bleibt möglich); bei fehlgeschlagener lokaler Speicherung bleibt der Editor offen. Keine Änderung am Synchronisierungsvertrag.
- Verifiziert: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit bestehender JDK-17-/SDK-36-Toolchain und Release-Signierung erfolgreich, 63 Tasks (18 ausgeführt, 45 aktuell). **35 JVM-Tests bestanden**, keine Fehler/übersprungen; Lint **0 Befunde**; APK-v2-Signatur gültig. Gradle musste wegen gesperrter lokaler Netzwerkschnittstellen außerhalb der Sandbox laufen. Bekannte SDK-XML-/Gradle-9-Hinweise bleiben.
- Lokale Prüf-APK: `android/app/build/outputs/apk/release/Games-Collection-0.8.1-release.apk`. Version bleibt 0.8.1 / Code 6. Keine Installation, Veröffentlichung, Tags, Commits oder Pushes; die veröffentlichte GitHub-APK enthält diese Korrektur noch nicht.
- Offen: Geräteprüfung von System-Zurück und Toolbar-Pfeil, erneutem Auswählen, manueller Anlage, erfolgreichem/fehlgeschlagenem Speichern, Rotation und beiden Designs. Build/JVM-Tests belegen keine korrekte Darstellung oder Dialognavigation am Smartphone.

## Veröffentlichung 0.8.1 abgeschlossen – 31.10.2026

- Geprüften gemeinsamen Quellstand nach `main` committed und per SSH nach GitHub gepusht. Release-Commit: `55f1fe253cae6facbfe3b17d959fd632bc67f0bb`. Die Git-Konfiguration enthielt keine Autorenidentität; ausschließlich für Commit/Tag dieselbe Identität wie in den letzten Projektcommits verwendet (keine dauerhafte globale Konfigurationsänderung). Alle bestehenden lokalen Titeltypfilter-, Versions- und Dokumentationsänderungen einschließlich OCR-Verwerfungsnotiz enthalten; keine Secrets/Nutzdaten.
- **Server/Web veröffentlicht:** [Games Collection v0.8.1](https://github.com/mehmet-b-90/games_collection/releases/tag/server-v0.8.1), Tag `server-v0.8.1` am Release-Commit; GitHub-Label **Latest** bestätigt. [Docker-Workflow 41150785641](https://github.com/mehmet-b-90/games_collection/actions/runs/41150785641) abgeschlossen mit **success**; Tests im Image, Containerstart, AMD64-/ARM64-Upload und Server-Release-Job erfolgreich.
- GHCR direkt geprüft: `ghcr.io/mehmet-b-90/games_collection:0.8.1` und `:latest` zeigen beide auf `sha256:e1f99156da28454284e30d79fa21e5f5bbaa97e762024f4b97cea2ccdb62ba98`; Manifest enthält **linux/amd64** und **linux/arm64**. Digest stimmt mit dem automatisch ergänzten Server-Release überein. Keine vorhandenen Versionstags verschoben.
- **Android veröffentlicht:** [Android-App v0.8.1](https://github.com/mehmet-b-90/games_collection/releases/tag/android-v0.8.1), Tag `android-v0.8.1` ebenfalls am Release-Commit. Asset `Games-Collection-0.8.1-release.apk`, 8.207.358 Bytes, Status `uploaded`; veröffentlicht, kein Draft/Prerelease. GitHub-Asset-Digest und lokale APK stimmen überein: `sha256:452d297b5349c0e3abfdb421d3b5c676226eee016c9085c82ccecd78c7339139`. Upload über bestehende angemeldete GitHub-Weboberfläche, da die GitHub-Anbindung keine Release-Asset-Uploadfunktion anbietet.
- Release Notes, README-Downloadlinks und AGENTS.md auf den veröffentlichten Stand abgeglichen. Vorprüfung: 46 Backendtests im lokalen Image erfolgreich; Android-Berichte 35 Tests ohne Fehler, Lint ohne Befunde, v2-Signatur und 0.8.1 / Code 6 bestätigt. Aktueller Android-Release-Prüflauf nutzte vorhandene Ergebnisse; kein erzwungener Neulauf. Einzelheiten und Einschränkungen in den vorangehenden datierten Prüfprotokollen und Release Notes.
- Keine Play-Veröffentlichung (weiterhin zuletzt bestätigt intern 0.7 / Code 4), keine App-Installation/-Deinstallation und kein Austausch eines laufenden Produktivservers. Geräte-/Lifecycle-/Keystore-Prüfung und vollständiger neuer Live-End-to-End-Test gegen IGDB bleiben offen. Das Serverupdate muss der Betreiber separat mit seiner Compose-Konfiguration ausführen. Ein nachfolgender reiner Dokumentationscommit hält diesen verifizierten Abschluss fest; Versions-Tags und Release-Artefakte bleiben am Release-Commit.

## Veröffentlichung 0.8.1 beauftragt – 31.10.2026

- Neuer expliziter Auftrag: aktuellen Server-/Web- und Android-Stand committen, nach GitHub pushen und als Docker-Image bzw. signierte APK veröffentlichen. Dieser Auftrag ersetzt die früheren Aussagen „nicht beauftragt“ in den datierten Abschnitten darunter. Google Play und laufendes Produktivdeployment bleiben außerhalb dieses Auftrags.
- Ausgangsstand auf `main`: frisch per SSH gefetcht und mit Remote-main identisch; Tags `server-v0.8.1` und `android-v0.8.1` vor Beginn nicht vorhanden. Alle 19 bereits lokal geänderten Dateien geprüft: Titeltypfilter, Versionierung und zugehörige Dokumentation einschließlich des vorhandenen OCR-Verwerfungsnachtrags. Keine Secrets oder Nutzdaten im Commit.
- Release Notes `release-notes/server-0.8.1.md` und `release-notes/android-v0.8.1.md` erstellt; README-Links, Android-Version 0.8.1 / Code 6 und APK-Dateiname konsistent vorbereitet. Server-Push nach `main` fordert über die neue Notes-Datei die automatische Veröffentlichung für AMD64/ARM64, `server-v0.8.1`, Titel „Games Collection v0.8.1“ und Latest an. Android separat unter `android-v0.8.1`, Titel „Android-App v0.8.1“; keine bestehenden Tags verschieben.
- Lokale Veröffentlichungsvorprüfung: Image `localhost/games-collection:0.8.1` im Docker-Format mit Podman gebaut; **46 Tests im Image ohne Netzwerk bestanden**, ausschließlich temporäre Testdaten. Separater Container ohne Netz mit frischer Containerdatenbank: Gunicorn-Healthcheck **HTTP 200 / status ok**; nur diesen Testcontainer anschließend entfernt. Erster Tmpfs-Versuch war mit lokalen Podman-Mountoptionen inkompatibel; erfolgreicher Lauf ohne diesen Mount. Keine Datenbank oder Produktivcontainer verändert.
- Android erneut `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon`: erfolgreich, 63 Tasks (2 ausgeführt, 61 aktuell). Vorhandene Berichte: **35 Tests**, keine Fehler/übersprungen; Lint 0 Befunde. Kein erzwungener Testneulauf. Signierte APK `android/app/build/outputs/apk/release/Games-Collection-0.8.1-release.apk`: v2-Signatur gültig, Release-Zertifikat und 0.8.1 / Code 6 bestätigt. Bekannte Toolchain-/Flask-Login-Hinweise bleiben. Keine neue Geräteprüfung.
- Veröffentlichung läuft erst nach dem Commit/Push; CI-Abschluss, Image-Digest und tatsächlicher APK-Upload werden als eigener Nachtrag verifiziert und dokumentiert. Lokale Commit-ID mit `git log -1` ermitteln.

## Versionsstand 0.8.1 vorbereitet – 31.10.2026

- Expliziter Auftrag: Versionszahlen für Android und Web/Server auf **0.8.1** setzen. Android `versionName '0.8.1'`, `versionCode 6` (zuvor 0.8 / Code 5). Für Web/Server erstmals zentrale Produktversionskonstante `APP_VERSION = '0.8.1'` in `files/config.py` ergänzt und in die Flask-Konfiguration übernommen. API-Protokollversion 1 unverändert; die neue Konstante ersetzt keine Release-Tags oder Image-Tags.
- READMEs und AGENTS.md unterscheiden den lokalen Quellstand von veröffentlichten Artefakten. Lokale Build-/Installationspfade auf 0.8.1 aktualisiert; bestehende GitHub-Downloadlinks, Tags und Image-Beispiele bleiben bei der tatsächlich veröffentlichten 0.8. Play bleibt separat bei 0.7 / Code 4. Keine neuen Release-Notes-Dateien angelegt, da nur die Versionsanpassung beauftragt ist; eine neue Server-Notes-Datei würde beim späteren Main-Push eine Veröffentlichung anfordern.
- Verifiziert: 46 Backendtests erneut erfolgreich in isolierter Python-3.12-Umgebung mit temporärer Testdatenbank; Flask-Konfiguration zeigt 0.8.1. Android `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich (63 Tasks, 17 ausgeführt, 46 aktuell); Unit-Test-Task UP-TO-DATE, kein erzwungener Neulauf der zuvor 35 erfolgreichen Tests. Lint 0 Befunde. APK-v2-Signatur gültig; `aapt` bestätigt 0.8.1 / Code 6. Bekannte SDK-XML-/Gradle-9-/Flask-Login-Hinweise bleiben. `git diff --check` ohne Befunde.
- Lokale signierte Prüf-APK: `android/app/build/outputs/apk/release/Games-Collection-0.8.1-release.apk`. Keine neue Geräteprüfung, Installation, Containerprüfung oder Veröffentlichung; kein Commit, Push, Tag, GitHub-Upload oder Play-Upload. Bestehende lokale Titeltypfilter- und Dokumentationsänderungen erhalten.

## IGDB-Titeltypfilter in Android – 30.10.2026

- Technische Machbarkeit vor Umsetzung anhand der [offiziellen IGDB-Dokumentation](https://api-docs.igdb.com/#game) und einer erfolgreichen Live-Abfrage geprüft: `game_type` verweist auf `game_types`; das frühere `category` ist veraltet. Alle 15 aktuellen Typen mit IDs 0–14 live bestätigt. Gefilterte Battlefield-6-Suche über `game_type.type` liefert Hauptspiel und Phantom Edition als `Main Game`; Editionen sind daher nicht automatisch ausgeschlossen. Ein ergänzender Live-Lauf für numerische Typ-/Jahr-/ID-Kombinationen scheiterte anschließend mit `URLError`; diese Kombinationen sind durch lokale Tests, nicht durch diesen weiteren Live-Lauf belegt. Keine Zugangsdaten ausgegeben oder gespeichert.
- Unter dem optionalen Release-Jahr im Android-Hinzufügen-Dialog das Dropdown **Titeltyp** ergänzt. Standard **Alle Typen**, dazu Spielevollversion, DLC und sämtliche weiteren aktuell bestätigten IGDB-Typen. Vorhandener `ChoiceField` mit gemeinsamen Formularmaßen und Theme-Farben wiederverwendet; Auswahl bleibt bei Konfigurationswechseln erhalten und ist während einer Suche gesperrt.
- Typisierte Auswahl durch ViewModel und separaten IGDB-Client bis zur Abfrage geführt. `game_type` wird mit Release-Jahr bzw. numerischer IGDB-ID vor dem Trefferlimit kombiniert; kein nachträglicher Filter auf zehn ungefilterte Treffer. Kein neues Sammlungsfeld, keine Datenbank-/Server-/Webänderung und kein Serverupdate erforderlich. Bestehenden lokalen OCR-Dokumentationsnachtrag erhalten.
- Verifiziert: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit bestehender JDK-17-/SDK-36-Toolchain und privater Release-Signierung erfolgreich (63 Tasks, 44 ausgeführt, 19 aktuell). **35 Tests**, 0 Fehler/übersprungen; darunter Request-Übertragung des DLC-Typs sowie kombinierte Typ-/Jahr-/ID-Abfragen und ungefilterter Standard. Lint **0 Befunde**, APK-v2-Signatur gültig, `aapt` bestätigt 0.8 / Code 5; `git diff --check` ohne Befunde. Gradle erforderte wegen lokaler Socket-Beschränkung Ausführung außerhalb der Sandbox. Bekannte SDK-XML-/Gradle-9-Hinweise bleiben.
- Lokale Prüf-APK: `android/app/build/outputs/apk/release/Games-Collection-0.8-release.apk`. Versionsnummer unverändert; dies ist kein neuer installierbarer Release auf GitHub/Play. Keine Installation, Veröffentlichung, Commits, Pushes oder Tags. Keine neue Geräte-/Sichtprüfung in beiden Designs; auf kleinen Displays, mit Bildschirmtastatur und nach Rotation noch am Gerät prüfen. Die veröffentlichte GitHub-APK 0.8 enthält den neuen Filter noch nicht.

## Android-Veröffentlichung 0.8 – 25.10.2026

- Expliziter Auftrag: Android auf 0.8 erhöhen, signierte APK bauen und auf GitHub veröffentlichen. VersionCode auf 5 erhöht; bestehender Release-Schlüssel unverändert. Tag `android-v0.8`, Titel `Games Collection v0.8`, Label Latest; Notes `release-notes/android-v0.8.md`, Downloadlinks in beiden READMEs aktualisiert. Google Play bleibt beim internen Test 0.7 / Code 4; kein AAB-/Play-Upload.
- Enthalten: Entdecken mit PopScore, Projekt-Icon, Posteranzahl, Material-3-Navigation, GET-Verbindungswiederholungen und HTTP-Protokollauswahl. Entdecken benötigt Server 0.8 mit `/api/discover`; persönliche Bewertung/Besitz nicht aus IGDB übernehmen.
- Verifikation: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit lokaler JDK-17-/SDK-36-Toolchain erfolgreich (63 Tasks, 17 ausgeführt / 46 aktuell). Vorhandene Unit-Testberichte: 34 Tests ohne Fehler, kein erzwungener Neulauf. Frisches Release-Lint: 0 Befunde. APK-v2-Signatur gültig, Zertifikat stimmt mit bestehendem Release-Schlüssel überein; `aapt` bestätigt 0.8 / Code 5, minSdk 26 / targetSdk 36. SDK-XML-/Gradle-9-Hinweise bleiben. Kein neuer Geräte-/Lifecycle-/Keystore-Test.
- APK: `android/app/build/outputs/apk/release/Games-Collection-0.8-release.apk`. Keine Installation/Deinstallation oder Nutzdatenänderung. Die zuvor vorbereitete Umstellung auf `server-v*` und künftige Release-Gestaltung wird mit diesem Quellstand übertragen; bestehende Server-/Android-Tags bleiben unverändert. Commit-ID mit `git log -1` ermitteln.


## Entdecken / PopScore – Umsetzung und Prüfung 24.10.2026

- Native `DiscoveryScreen` unter eigenem Bottom-Bar-Reiter **Entdecken**; die Sammlung enthält keine beliebten Titel. Beide Themes, lokale Posteranzahl, Rang, Genre, getrennte IGDB-Bewertung, Besitzmarkierung und vorausgefüllter vorhandener Editor. Die Filteraktion wechselt zur Sammlung; Seiten-Scrollzustände bleiben erhalten.
- `ApiClient.discover()` liest den neuen authentifizierten Serverendpunkt. Eigener ViewModel-Job/Zustand, kein globaler Offlinewechsel bei PopScorefehlern. Jobabbruch/Reset und Ergebnisprüfung bei Konto-/Serverwechsel; optionaler erneuter Abruf bei Fehlern, manuelle Aktualisierung, ansonsten bis zu 24 Stunden im RAM. Server-Fallback wird sichtbar gekennzeichnet. Kein persistenter Feed nach Prozessneustart, kein direkter IGDB-Fallback für alte Server.
- JDK 17 / SDK 36 aus vorhandener Toolchain: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich. **34 JVM-Tests, 0 Fehler**, einschließlich zwei neuer Parsing-/Editor-Datentrennungstests; Lint **No issues found**. APK mit `apksigner verify --verbose` erfolgreich, Scheme v2 gültig. Vorbestehende SDK-XML-/Gradle-9-Hinweise bleiben.
- APK: `android/app/build/outputs/apk/release/Games-Collection-0.7-release.apk`; Version 0.7 / Code 4 unverändert, keine Veröffentlichung oder Installation. Für neuen Play-Upload ist weiterhin ein höherer Code nötig.
- Noch offen: echte Geräteprüfung beider Designs, kleine Display-/große Schriftgrößen, Entdecken bei Offline-/Sitzungsfehlern und Konto-/Serverwechsel während Abruf. Build/JVM-Tests ersetzen keine Compose-Gerätesichtprüfung. Kein Produktionsserver geändert; neuer Endpunkt muss für Nutzung deployt sein.


## Aktueller Nachtrag: Verbindungswiederholung am 23.10.2026

- Untersucht nach Betreiber-Screenshot mit sofortiger Offline-Meldung. Bestätigter Codepfad: ein einzelner Transportfehler bei Sitzung/Sammlung beendet den Lauf, setzt `connected=false` und verlangt danach manuelle Synchronisierung. OkHttp-Retry war ausdrücklich deaktiviert; kein automatischer Netzwerkrückkehr-Trigger. Welcher Transportfehler am Gerät ursprünglich auftrat (z. B. DNS, Verbindungsabbruch, Timeout), ist ohne Gerätedaten offen. Eine vorhandene WLAN-/Internetverbindung garantiert keine erfolgreiche einzelne Serveranfrage.
- Zentral in `ApiClient.readResponse` begrenzte Wiederholung nur für GET bei `IOException`: maximal drei Versuche insgesamt, 500/1500 ms Abstand, abbrechbar. TLS-Fehler werden sofort weitergereicht; HTTP-Fehler, Redirects und JSON-Verarbeitung werden außerhalb dieser Schleife behandelt. Bestehende Timeouts gelten je Versuch, daher dauert die endgültige Fehlermeldung bei dauerhaftem Ausfall gegebenenfalls länger. Keine automatische Wiederholung von POST/PUT/DELETE, keine Änderung an Auth-/CSRF-/Idempotenzschutz oder Offline-Speicher.
- Fünf neue JVM-Regressionstests simulieren Verbindungsabbruch mit Erholung, abgeschnittenen Sammlungsbody, dreimaligen Ausfall, HTTP 503 ohne Retry und Abbruch während der Wiederholungswartezeit. Bestehender Antwortverlust-Test prüft zusätzlich ausdrücklich, dass ein Write nicht automatisch erneut gesendet wird. Erster Prüflauf erkannte den abgeschnittenen Body als `ProtocolException`; die zunächst zu breite Ausnahme wurde korrigiert, damit auch dieser Transportabbruch wiederholt wird.
- Abschließende Verifikation: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit lokalem JDK 17/SDK 36 und bestehender Signierung erfolgreich; **32 JVM-Tests**, keine Fehler oder übersprungenen Tests, Lint erfolgreich. 63 Tasks, 16 ausgeführt, 47 up-to-date. Gradle benötigte wegen des bekannten Socket-Fehlers einen Lauf außerhalb der Sandbox. SDK-XML-/Gradle-9-Hinweise bestehen fort. `git diff --check` ohne Befunde.
- Lokale Release-APK: `android/app/build/outputs/apk/release/Games-Collection-0.7-release.apk`, Version 0.7 / Code 4 unverändert; `apksigner verify --verbose` bestätigt gültige v2-Signatur. Geräteprüfung des konkreten Fehlers, WLAN-/VPN-Wechsel und Start nach Standby bleiben offen. Keine Live-Serverabfrage, Installation, Veröffentlichung oder Versionsänderung.

## Aktueller Nachtrag: Bottom-Bar am 23.10.2026

- Nach Screenshot des Betreibers in `CollectionUi.kt` auf Material-3-`NavigationBar`/`NavigationBarItem` umgestellt: durchgehende Fläche einschließlich Systemnavigationsbereich statt schwebendem Container, pillenförmiger aktiver Symbolhintergrund, 24-dp-Symbole und sichtbare Beschriftungen. Beide Designs verwenden ihre eigenen Theme-Farben. Aktionen und Hervorhebung aktiver Filter erhalten; Material-Komponenten übernehmen Auswahlsemantik und Systemabstände.
- Mit bestehendem JDK 17/SDK 36 und privater Signierung `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich: 63 Tasks, 18 ausgeführt, 45 up-to-date; **27 JVM-Tests**, keine Fehler oder übersprungenen Tests, Lint erfolgreich. Gradle lief nach dem bekannten Socket-Fehler außerhalb der Sandbox. SDK-XML-/Gradle-9-Hinweise bleiben bestehen. `git diff --check` ohne Befunde.
- Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.7-release.apk`, unverändert Version 0.7 / Code 4. Signatur mit `apksigner verify --verbose` geprüft: gültig, v2. Kein Commit, Push, Upload oder Release. Keine Geräte-/Sichtprüfung beider Designs und Schrift-/Displaygrößen; ADB konnte innerhalb der Sandbox seinen Socket nicht öffnen, im lokalen SDK kein Emulator/Systemimage gefunden. Visuelle Abnahme bleibt offen.

## Aktueller Nachtrag: Serverprotokoll am 23.10.2026

- Fehlendes Protokoll wird beim Verbinden abhängig von „HTTP für lokale Tests zulassen“ ergänzt: mit Haken `http://`, sonst `https://`. Explizites HTTPS wird nicht umgeschrieben; explizites HTTP ohne Freigabe wird weiterhin abgewiesen. Zentrale Änderung in `ServerAddress.normalize`, zusätzlicher Regressionstest in `ServerAddressTest`.
- Mit vorhandenem JDK 17/SDK 36 und bestehender privater Signierung `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich: 63 Tasks, davon 19 ausgeführt; **27 JVM-Tests bestanden**, keine Fehler/übersprungenen Tests, **Lint ohne Befunde**. Gradle musste wegen blockierter lokaler Socket-Erkennung außerhalb der Sandbox laufen. Bestehende SDK-XML-/Gradle-9-Kompatibilitätshinweise bleiben bestehen.
- Lokale Release-APK: `android/app/build/outputs/apk/release/Games-Collection-0.7-release.apk`. Version 0.7 / Code 4 unverändert, kein Upload oder Play-Release. Keine neue Geräte-/Sichtprüfung; Backend und Container unverändert. Einrichtung und Entscheidung in `android/README.md` und `PROJECT_CONTEXT.md` dokumentiert.

## Aktueller Nachtrag: Play-Test am 20.10.2026

Android 0.7 / Code 4 ist im internen Google-Play-Test aktiv. Der Release-Build mit `testReleaseUnitTest lintRelease assembleRelease bundleRelease` war erfolgreich; Test-/Analyseaufgaben wurden überwiegend aus dem aktuellen Cache wiederverwendet, vorhandene Berichte enthalten 26 bestandene Release-JVM-Tests. Keine neue Geräte-, Lifecycle-, Keystore- oder Live-IGDB-Prüfung; die verbleibenden Geräteprüfungen unten bleiben offen.

Play zeigte Warnungen zu fehlenden Testern, fehlender R8-Zuordnungsdatei und fehlenden nativen Debug-Symbolen, keine als Fehler ausgewiesenen Meldungen. Inzwischen ist die Testerliste mit drei Konten ausgewählt. R8 ist bewusst deaktiviert; die geprüfte native AndroidX-arm64-Bibliothek liegt bereits ohne vollständige Debug-Symbole vor. Diese Hinweise sind keine neuen Stabilitäts-Findings und kein Anlass für einen ungeprüften R8-Umbau. Erfolgreicher Testdownload über Google Play inzwischen vom Betreiber bestätigt; die anfängliche Meldung „Nicht gefunden“ ist behoben. Geräte-/Funktionsprüfungen bleiben offen. Ausführlicher Stand und Signaturentscheidung: [android/PLAY_STORE.md](android/PLAY_STORE.md).

## Historische Grundlage der Review

Geprüfter Quellstand: `127619d` (`Improve Android settings and document project handoff`), Android 0.6 / versionCode 3. Der Arbeitsbaum war zu Beginn sauber. Ausgeführt auf **linux-pc-mehmet**, vorbereitet zur Fortsetzung auf **linux-laptop-mehmet**. Die ursprüngliche Prüfung änderte nur Dokumentation. Anschließend hat der Benutzer die Umsetzung aller fünf Findings einschließlich Commit und Push beauftragt; deren Stand ist im nächsten Abschnitt dokumentiert. Version, Signaturkonfiguration und bestehendes GitHub-Release bleiben unverändert.

## Umsetzung nach der Review

F1–F5 wurden im anschließenden Quellstand bearbeitet. Die ursprünglichen Fundstellen unten bleiben als historische Referenz auf `127619d` erhalten.

| Finding | Umsetzung | Prüfung / Grenze |
| --- | --- | --- |
| F1 | `EditorState` mit Auswahl, Editiermodus und ausstehendem Write im ViewModel; einzelner JSON-Entwurf im `SavedStateHandle`, Wiederherstellung nur für bestätigten Server/Konto. Rotation erhält außerdem Filter/Sortierung im ViewModel. | Serialisierung und Server-/Kontotrennung getestet; tatsächliche Activity-/Prozess-Neuerstellung auf Gerät noch offen. |
| F2 | Stabile UUID und eingefrorener Payload für Create/Update/Delete. Backend-Dekorator `idempotent_game_write` und neue Tabelle `game_write_receipt`, atomarer Commit mit Mutation, Unique `(user_id, key)`, Request-Hash gegen abweichende Wiederverwendung. Unklarer Vorgang bleibt im Dialog wiederholbar. | Antwortverlust und CSRF-Retry clientseitig, echte DB-Replays, parallele Creates, Versionsprüfung, Rollback, Kontotrennung, FK-Cascade und additive Tabellenerstellung serverseitig getestet. |
| F3 | `HttpCall.readBody()` liest per OkHttp-Callback und schließt die Response; Cancellation bleibt bis zum vollständig gelesenen Body an `Call.cancel()` gekoppelt. | Verzögerte Header und Body getestet, Job beendet innerhalb einer Sekunde und der zugrunde liegende Call tatsächlich gecancelt. Server-Commit wird dadurch nicht zurückgenommen. |
| F4 | Privater API-Konstruktor, zentrale suspending `ApiClient.create()`-Factory auf IO; auch beim Kaltstart kein Cookie-/Keystore-Laden mehr im ViewModel-Konstruktor. | Persistence-Aufruf findet nachweislich außerhalb des Aufruferthreads statt. Echter Android Keystore noch nicht instrumentiert geprüft. |
| F5 | Modellumwandlung, Filter/Sortierung und Summary auf Default; abbrechbare Berechnung, Suche 120 ms entprellt, Aggregate einmal je Sammlung. Statistikgruppen bestehen aus einzelnen Lazy-Items. | Berechnung mit 10.000 Spielen und vielen Engines sowie kooperativer Abbruch getestet. Pagination und harte Antwortlimits bleiben mögliche spätere Skalierungsarbeiten; Geräte-Framezeiten nicht gemessen. |

Die API-Version bleibt 1, ergänzt um `capabilities.idempotent_game_writes`. Aktuelle Android-Builds verlangen diese Capability für Spieländerungen; ältere Clients ohne Header bleiben kompatibel. Die zusätzliche Tabelle wird durch `create_all()` angelegt, ohne bestehende Spieletabellen zu verändern. Vorgangsbelege bleiben bis zur Kontolöschung erhalten; es ist bewusst keine zeitgesteuerte Löschung ohne vereinbartes Wiederholungsfenster vorgesehen.

Nach verlorenem Response wird ein Entwurf gesperrt, bis „Vorgang erneut prüfen“ dieselbe Operation bestätigt oder eine eindeutige Ablehnung eintrifft. Dialogschließen behält einen unklaren Vorgang; + oder Spielauswahl öffnen ihn wieder. Bei Sitzungsablauf bleibt Saved-State für erneute Anmeldung am selben Konto erhalten, ausdrückliches Abmelden/Serverwechsel löschen ihn. Das ist kein dauerhafter Offline-Auftragsspeicher.

Neue Verifikation: **25 Backendtests bestanden**, inklusive paralleler idempotenter Writes und Schemaerweiterung mit Bestandsdaten. Android: **17 JVM-Tests bestanden**, **Lint ohne Befunde**, **Debug-Build erfolgreich**. Die Details stehen im aktualisierten Projektkontext. Backend-Abhängigkeiten wurden aus `requirements.txt` isoliert unter `/tmp/games-collection-review-python` installiert und über den gebündelten Python-3.12-Runtime ausgeführt. Die früher fehlende Flask-Installation blockiert diese Umsetzung nicht mehr. Keine reale Datenbank verwendet.

ADB meldete kein verbundenes Gerät; daher keine Gerätesichtprüfung, kein instrumentierter Lifecycle-/Keystore-Test und keine Heap-/Framezeitmessung. Docker ist auf dem Ausführungsrechner nicht verfügbar; kein Container neu gebaut oder ersetzt. Die verbleibenden Geräteprüfungen sind auf `linux-laptop-mehmet` nachzuholen. Der frühere Abschnitt „Durchgeführte Prüfungen“ beschreibt ausschließlich die ursprüngliche Review vor den Fixes.

## Ursprüngliches Ergebnis und Priorität

Fünf Findings der Priorität **P2** (regulär zu beheben), innerhalb dieser Stufe nach Auswirkung geordnet. Kein nachgewiesener P0-/P1-Defekt und kein reproduzierter ungefangener App-Crash. Das ist keine Zusicherung der Crashfreiheit: Geräte-, Prozessneustart-, Keystore- und Speicherdrucktests fehlen. Die Findings unterscheiden beobachtetes Verhalten von aus dem Code abgeleiteten Risiken.

Alle folgenden Quellzeilen beziehen sich auf den oben genannten Commit. Pfade unter `android/app/src/main/java/de/gamescollection/viewer/` sind unten abgekürzt.

### F1 · P2 · Spielentwürfe gehen bei Activity-Neuerstellung verloren

**Stellen:** `CollectionUi.kt:102–104` und `:548`.

`selected`, `edit`, `adding` und der bearbeitete `draft` liegen ausschließlich in `remember`. Bei einer Konfigurationsänderung, etwa Rotation, werden sie neu initialisiert. Die Activity behandelt solche Änderungen nicht selbst. Dadurch verschwindet der Spieledialog einschließlich ungespeicherter Eingaben; das ViewModel mit der Sammlung bleibt bei Rotation dagegen erhalten. Filter und Sortierung werden ebenfalls zurückgesetzt (`:100–101`).

**Fix:** Auswahl, Editiermodus und Entwurf in einem an Server und Konto gebundenen ViewModel-Zustand halten. Für Wiederherstellung nach Prozessende nur die erforderlichen primitiven Entwurfsfelder und IDs über `SavedStateHandle` oder einen passenden Saver sichern, keine komplette Sammlung im Bundle. Bei Logout/Serverwechsel ausdrücklich löschen. Passwort weiterhin nicht speichern.

**Verifikation:** Bestehendes Spiel bearbeiten und neues manuelles Spiel anlegen; jeweils Titel, Jahr, Plattformen und Bewertung ändern, dann `ActivityScenario.recreate()` auslösen. Dialog und Entwurf müssen erhalten bleiben. Prozesswiederherstellung separat prüfen. Statisch belegt, noch kein Instrumentierungstest. Grundlage: [Android-Dokumentation zur Zustandssicherung](https://developer.android.com/develop/ui/compose/state-saving).

### F2 · P2 · Verlorene Speicherantwort kann beim erneuten Speichern Duplikate erzeugen

**Stellen:** `CollectionViewModel.kt:50–60`, `:105–108`; `ApiClient.kt:69`, `:80–81`; serverseitig `files/routes/games.py:81–95`, `files/models.py:33–37`.

Wenn der Server einen manuellen Neuanlage-POST bereits gespeichert hat, die Antwort aber unterwegs verloren geht, erhält die App einen `IOException`. Der Entwurf bleibt mit `id == 0` offen und „Speichern“ wird wieder verfügbar. Erneutes Speichern sendet wieder einen Neuanlage-POST. Manuelle Spiele ohne IGDB-ID haben keine passende Duplikatsperre. Bei Updates kann dieselbe Situation stattdessen in einem 409 mit inzwischen alter Version enden.

**Nachweis:** Eine temporäre MockWebServer-Probe trennte nach Empfang des ersten Requests die Verbindung. Ein erneuter manueller Speicherversuch übermittelte einen zweiten identischen POST ohne Idempotenzschlüssel. Die Probe zeigt den Transport-/Clientpfad, keinen echten Datenbank-Commit; die mögliche doppelte Anlage ergibt sich zusätzlich aus Serverroute und Constraints.

**Fix:** Einen stabilen Vorgangsschlüssel pro Entwurf/Speicheroperation verwenden und serverseitig atomar deduplizieren; beim Wiederholen denselben Schlüssel beibehalten. Bis dahin einen unklaren Speicherstatus als solchen anzeigen und einen Sammlungsabgleich ermöglichen. Den Entwurf dabei erhalten. Ein bloßer Titelvergleich reicht nicht zur zuverlässigen Zuordnung. Keine automatische Wiederholung schreibender Requests bei allgemeinen Netzwerkfehlern ergänzen. Die vorhandene einmalige Wiederholung bei explizitem CSRF-Fehler beibehalten.

**Verifikation:** Response-Verlust nach erfolgreichem Commit simulieren, denselben Vorgang wiederholen, genau ein Spiel bzw. eine Änderung erwarten. Auch Updates und Deletes auf unbekannten Ausgang prüfen.

### F3 · P2 · ViewModel-Abbruch beendet laufende HTTP-Anfragen nicht

**Stellen:** `ApiClient.kt:74–95`, besonders `:80`; `CollectionViewModel.kt:47–49`, `:76`, `:106`.

`withContext(Dispatchers.IO)` verlagert das blockierende `Call.execute()` auf einen Hintergrundthread, koppelt es aber nicht an `Call.cancel()`. Wird das ViewModel endgültig verworfen, kann der laufende Request einschließlich Response-Verarbeitung und Cookie-Persistenz weiterlaufen. Rotation allein verwirft das ViewModel normalerweise nicht. Besonders relevant sind ausstehende Schreiboperationen beim Schließen und späteren erneuten Öffnen der App: Der Client kennt den Ausgang womöglich nicht, und alte Requests können noch dieselbe Cookie-Ablage verändern.

**Nachweis:** Bei einer um 1,8 Sekunden verzögerten Response wartete `cancelAndJoin()` in einer Coroutine um `api.session()` noch **1803 ms**. Die Job-Cancellation hat den HTTP-Aufruf nicht beendet. Das ist eine zeitweilige Ressourcenbindung, kein nachgewiesenes dauerhaftes Speicherleck. Die 40 Sekunden gelten pro Call; ein CSRF-Refresh mit Wiederholung besteht aus mehreren Calls.

**Fix:** Eine suspending HTTP-Brücke mit `enqueue`, `suspendCancellableCoroutine` und `invokeOnCancellation { call.cancel() }` einführen. Responses bei Abbruch und Callback-Rennen zuverlässig schließen und auch das Lesen des Bodys an den Abbruch koppeln. Sessionänderungen weiterhin serialisieren. Cancellation beendet clientseitige Arbeit, garantiert aber keinen Rollback eines bereits serverseitig angekommenen Schreibvorgangs; F2 bleibt zusätzlich erforderlich.

**Verifikation:** Verzögerte Header und verzögerten Body testen, Job abbrechen, zeitnahes Ende und geschlossene Response prüfen. Anschließend ViewModel-Verwerfen und erneutes Starten mit derselben Cookie-Ablage testen. Grundlage: [Kotlin-Dokumentation zu Cancellation und blockierendem Code](https://github.com/Kotlin/kotlinx.coroutines/blob/master/docs/topics/coroutines-cancellation.md).

### F4 · P2 · Cookie-Entschlüsselung und Keystore-Zugriffe laufen beim Start auf dem Hauptthread

**Stellen:** `CollectionViewModel.kt:37–40`, `:71`; `ApiClient.kt:20–22`, `:42`; `SessionStore.kt:24–39`.

Das ViewModel wird aus der Activity-Komposition erstellt. Sein Konstruktor erstellt unmittelbar einen `ApiClient`; dessen `ServerCookies` liest synchron die gespeicherten Cookies. Mit persistentem Login folgen SharedPreferences-Lesen, Android-Keystore-Zugriff und AES/GCM-Entschlüsselung auf demselben Thread. Auch die Neuerstellung in `connect()` erfolgt außerhalb des IO-Blocks. Keystore-Ausnahmen werden behandelt, Wartezeiten dagegen blockieren weiterhin die Oberfläche.

**Nachweis:** Eine temporäre Probe bestätigte, dass `CookiePersistence.read()` synchron auf dem Konstruktor-Aufruferthread läuft. Die Zuordnung zum UI-Thread ergibt sich aus dem ViewModel-Erstellungspfad. Keine ANR-Dauer auf einem Gerät gemessen; ANR ist hier ein bedingtes Risiko, kein beobachteter Crash.

**Fix:** API-/Cookie-Initialisierung einschließlich Entschlüsselung innerhalb eines suspendierenden IO-Pfads ausführen. Erst danach den fertigen Client und den Verbindungszustand im Hauptthread veröffentlichen. Initialisierung weiter gegen parallele Login-/Sessionaktionen absichern; die unverschlüsselte In-Memory-Ausweichlösung bei nicht nutzbarem Keystore erhalten.

**Verifikation:** Persistentes Login beim Kaltstart auf einem Gerät prüfen, mit StrictMode/Tracing und verzögerbarer Persistence im Test. UI muss während des Ladens reagieren; auch beschädigte Cookies und ungültiger Schlüssel sollen kontrolliert zur erneuten Anmeldung führen.

### F5 · P2 · Sammlungsumwandlung und Suche/Sortierung blockieren bei großen Sammlungen den UI-Thread

**Stellen:** `CollectionViewModel.kt:86–89`; `CollectionUi.kt:171`, `:299`, `:377–382`, `:393–401`, `:411`; `Models.kt:63–83`.

HTTP-Lesen und das Erstellen des `JSONObject` laufen bereits auf IO. Die anschließende Umwandlung sämtlicher Spiele und Plattformen läuft jedoch nach Rückkehr auf Main. Filterung und Sortierung erfolgen synchron innerhalb von `remember` in der Komposition; `remember` vermeidet Wiederholungen bei gleichen Inputs, verschiebt Arbeit aber nicht auf einen Hintergrundthread. Während der Suche werden zusätzlich alle Treffer gezählt. Statistik und Filteroptionen erzeugen weitere vollständige Zwischenlisten; `Distribution` komponiert sämtliche Gruppen innerhalb eines einzelnen LazyColumn-Items. Besonders bei vielen unterschiedlichen Engines wird dieser Bereich nicht zeilenweise virtualisiert.

Der Server liefert die gesamte Sammlung ohne Pagination (`files/routes/games.py:21–24`). `response.body.string()` hält zudem die vollständige Antwort im Speicher. Dies vergrößert den Skalierungsbedarf, beweist aber noch keinen konkreten OOM. Es wurden keine belastbaren Geräte-Grenzwerte oder Frametimes ermittelt.

**Fix:** Modellumwandlung, Filterung, Sortierung und Aggregation in `Dispatchers.Default` durchführen und fertige immutable Ergebnisse veröffentlichen. Suche bei großen Datenmengen kurz entprellen und veraltete Berechnungen verwerfen; lange CPU-Schleifen gegebenenfalls kooperativ abbrechbar gestalten. Aggregate einmal je Sammlung berechnen, Statistikzeilen als eigene Lazy-Items darstellen. Pagination/Antwortlimits als separate Vertragsänderung mit dem Backend planen, falls reale Sammlungsgrößen dies erfordern.

**Verifikation:** Synthetische Sammlungen etwa mit 1.000/10.000 Spielen und vielen Engines auf einem schwächeren Android-Gerät testen: Erstladen, Eingabe pro Zeichen, Sortieren, Statistikscrollen, Peak-Heap und Framezeiten messen. Die Finding-Basis ist der belegte Threadpfad, keine gemessene Performancegrenze.

## Durchgeführte Prüfungen

- Vollständige Lektüre aller acht Kotlin-Produktdateien und von `ServerAddress.java`, Manifest, Backupregeln, Gradle-Konfiguration sowie beiden Android-Testdateien. Passende Serverrouten, Validierung, Datenmodell und Backend-Tests als API-Vertrag geprüft.
- JDK **17.0.20.1**, vorhandenes SDK 36, Gradle 8.13. `./gradlew testDebugUnitTest lintDebug assembleDebug --offline --rerun-tasks`: **erfolgreich**, 55 Tasks ausgeführt; **9 Projekttests ohne Fehler**, Lint: **No issues found**. Bestehende Warnungen zu SDK-XML-Werkzeugversion, nicht entfernbaren nativen Debugsymbolen und Gradle-9-Inkompatibilität sind Build-/Werkzeughinweise, keine zusätzlichen App-Findings.
- Der erste Gradle-Aufruf im abgeschirmten Prozess scheiterte vor dem Build an der Ermittlung einer Wildcard-IP. Der anschließende Lauf mit erforderlichen lokalen Socket-Rechten war erfolgreich.
- Drei zusätzliche temporäre JVM-Proben: Cancellation bei verzögertem HTTP-Body, erneuter POST nach Response-Verlust und synchroner Persistence-Aufruf. **3/3 erfolgreich**. Ein anfänglich falscher Gradle-Init-Aufruf und ein lokaler IPv6-Verbindungsfehler der Probe wurden korrigiert; letzter Lauf mit explizitem IPv4-Loopback. Probequellen und -berichte liegen ausschließlich unter `/tmp/games-collection-review-*`, werden nicht mit Git übertragen und sind keine neuen Repository-Tests. Die Szenarien sind bei F2–F4 beschrieben.
- Nach den Proben wurden die ursprünglichen Projekttests erneut ohne eingebundene Zusatzquellen ausgeführt; Ergebnis siehe Projektkontext. Reguläre Berichte unter `android/app/build/reports/tests/testDebugUnitTest/` und `android/app/build/reports/lint-results-debug.html` sind lokale, ignorierte Dateien.
- `python -m unittest discover -s tests -v`: **nicht ausführbar**, Importfehler `ModuleNotFoundError: No module named 'flask'`; System-Python hat auch kein pip. Kein Backendtest hat in dieser Sitzung bestanden. Keine Systempakete nachinstalliert und keine Nutzdatenbank als Testziel verwendet.
- Lokale Debug-APK erzeugt: `android/app/build/outputs/apk/debug/app-debug.apk`. Keine Veröffentlichung, kein Upload und keine neue Signaturprüfung durch diese Review.

## Einordnung von Exceptions, Threading und Leaks

Positiv belegt: Responses werden mit `use` geschlossen; Cookie-Zugriffe sind synchronisiert; ViewModel-Aktionen über `busy` serialisiert; `CancellationException` wird weitergeworfen; erwartete Netzwerk-, API- und JSON-Exceptions werden angezeigt. Keine Activity-Referenz im ViewModel oder SessionStore gespeichert; diese verwenden die Application. Compose-Fokuseffekt ist über `LaunchedEffect` an die Komposition gebunden. Coil lädt die Cover; Lazy-Raster und Suchliste verwenden stabile IDs. Serverorigin-Grenzen, deaktivierte Redirects und Zertifikatsprüfung bleiben erhalten.

Kein zusätzlicher dauerhafter Ressourcen-Leak, Main-Thread-Netzwerkaufruf oder konkret erreichbarer ungefangener Null-/Index-Crash bei regulären API-Daten nachgewiesen. Defensive Tests für fehlerhafte JSON-Strukturen, Keystore-Ausfälle und Preferences sowie instrumentierte Lifecycle-Tests fehlen. Insbesondere decken die neun bisherigen Tests weder das ViewModel noch Compose oder Android Keystore ab. Ein grünes Lint-Ergebnis widerlegt F1–F5 daher nicht.

## Fortsetzung auf linux-laptop-mehmet

1. Mit `git pull --ff-only` den übertragenen Quellstand holen; zuvor `git status -sb` prüfen und lokale Änderungen erhalten. Die Commit-ID der Übergabe ergibt sich aus `git log -1`, nicht aus einem selbstreferenziellen Eintrag in dieser Datei.
2. JDK 17 / SDK 36 lokal einrichten; lokale `.toolchain`-/SDK-Pfade und Signaturschlüssel werden nicht mit Git übertragen. Android 0.6 / Code 3 ist unverändert; kein neues Release veröffentlicht.
3. Server nach regulärer Datensicherung aktualisieren. Er ergänzt `game_write_receipt`, bestehende Daten bleiben erhalten. Aktuelle Android-Builds brauchen `idempotent_game_writes` für Write-Operationen. Kein laufender Container wurde während dieser Umsetzung ersetzt.
4. `python -m unittest discover -s tests -v` mit installierten `requirements.txt`; `cd android && ./gradlew testDebugUnitTest lintDebug assembleDebug`. Die neuen Tests sind dauerhaft im Repository, die ursprünglichen `/tmp`-Review-Proben nicht erforderlich.
5. Smartphone/Emulator: beide Designs, Rotation mit geändertem/neuem Entwurf, Prozesswiederherstellung nach Anmeldung, erneuter Login nach 401, Dialogschließen mit unklarem Vorgang, Server-/Kontowechsel, abgebrochene HTTP-Requests, 409 und Antwortverlust prüfen. 10.000-Spiele-Testdaten nur in separater Testumgebung; Framezeiten und Heap auf schwächerem Gerät messen.
6. Saved-State ist an die vom System wiederhergestellte Aufgabe gebunden, kein dauerhafter Offline-Speicher. Für dauerhafte Aufträge über Force-Stop/Task-Löschung hinaus wäre eine gesonderte lokale Persistenz nötig. Größere Metadaten können weiterhin den Speicherbedarf von Antworten und Saved-State erhöhen; eine allgemeine Pagination wurde nicht Teil dieser Korrektur.

## Nachtrag 18.10.2026: dauerhafte Offline-Vorgänge

Die historischen Aussagen oben zum fehlenden Offline-Speicher beschreiben den Reviewstand vom 17.10.2026. Der neue Quellstand ergänzt `OfflineCollection.kt` und einen atomaren privaten Dateispeicher für Sammlung und Warteschlange. Entwürfe verwenden weiterhin Saved-State. Verhalten, Konfliktauflösung und Grenzen der Synchronisierung stehen in `android/README.md` und `PROJECT_CONTEXT.md`. Geräte-/Lifecycle-Prüfungen bleiben erforderlich.

### Veröffentlichung bestätigt – 25.10.2026

Branch `feature/popscore` und Tag `android-v0.8` erfolgreich gepusht. GitHub Release unter https://github.com/mehmet-b-90/games_collection/releases/tag/android-v0.8 veröffentlicht: Titel `Games Collection v0.8`, Label `Latest`, APK `Games-Collection-0.8-release.apk` (7,83 MB). Der auf der Release-Seite angezeigte SHA-256 `851979af53265d0812e0ae8ca27db725ab3ea68c24942b370d17f81a5d255d4f` stimmt mit der lokal gebauten und signaturgeprüften APK überein. Beide README-Downloadlinks zeigen auf dieses Asset. Release-Tag bleibt am geprüften Quellcommit; spätere Dokumentationscommits verschieben ihn nicht. Kein Play-Upload.
