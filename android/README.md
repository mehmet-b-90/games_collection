# Games Collection für Android

[Direkte GitHub-APK 0.50](https://github.com/mehmet-b-90/games_collection/releases/download/v0.50/games-collection-v0.50.apk) · [Release v0.50](https://github.com/mehmet-b-90/games_collection/releases/tag/v0.50) · [Google Play](PLAY_STORE.md)

Die direkte APK vom 06.12.2026 verwendet VersionCode 12. Die Funktionsbeschreibung bezieht sich auf den aktuellen Quellstand. Die nach dem Release-Tag dokumentierten Korrekturen an den Importhinweisen und am DLC-Editor benötigen einen Build aus dem neueren Arbeitsstand. [Projektkontext](../PROJECT_CONTEXT.md)

### Bibliotheksimporte

Unter **Profil → Einstellungen** stehen **Steam** und **PlayStation** für reguläre Konten. Die App prüft beim Öffnen die Serverfreigaben. Bei Steam erscheint ein Hinweis, wenn der Server keinen Web-API-Schlüssel meldet. Bei PlayStation kann ein aktueller Server fehlende PSN-Konfiguration oder eine fehlende HTTPS-Erkennung melden. Hinter einem Reverse-Proxy muss dieser HTTPS an die Anwendung weitergeben. [Server-Konfiguration](../README.md#3-die-env-datei-einrichten).

Verknüpfe Steam im Systembrowser mit demselben Games-Collection-Konto. Kehre zur App zurück, öffne die Vorschau und wähle die zu importierenden Titel aus.

Die Sony-Anmeldung und die Seite mit dem Sitzungscode öffnen sich im Systembrowser. Der Import übernimmt bestätigte PS4-/PS5-Exemplare und zuordenbare Aktivitäten. Wähle je Titel, ob eine abweichende eigene Spielzeit übernommen werden soll. Die App synchronisiert zuerst wartende Sammlungsänderungen und lädt anschließend die bestätigte Sammlung erneut. Trophäenfortschritt und gemeldete PSN-Zeit funktionieren aus dem Offline-Bestand. Einzelne Trophäen werden beim Öffnen online geladen.

Lade die Bibliothek für bereits importierte Spiele erneut. Die aktuelle Importvorschau markiert Titel mit **IGDB-Daten ergänzen** oder **Cover ergänzen**, wenn der Server fehlende Felder nachtragen kann. Wähle diese Titel und tippe auf **Auswahl übernehmen**. Wenn die Daten bereits im Web ergänzt wurden, genügt es, die Sammlung in der App zu synchronisieren.

**Trophäen aktualisieren** gleicht dort den Trophäenstand für vorhandene PlayStation-Exemplare ab. Falls der PSN-Zugang abgelaufen ist, fragt der Dialog nach einem neuen Sitzungscode.

### DLCs und Erweiterungen

Öffne in der eigenen Sammlung die Spieldetails und tippe unter **Mein Besitz** auf den Stift neben dem Exemplar. Unter **DLCs und Erweiterungen** setzt du die Häkchen für dieses Exemplar und bestätigst **Exemplar speichern**. Innerhalb des Spieleeditors übernimmt **Übernehmen** die Auswahl in den Spielentwurf. Beim ersten Exemplar können früher am Hauptspiel gespeicherte DLCs vorausgewählt sein. Prüfe, welche davon zum Exemplar gehören.

Wurde ein Spiel manuell angelegt oder ohne IGDB-Treffer importiert, wähle im Spieleditor zuerst **IGDB-Titel zuordnen**. Für den ersten Katalogabruf ist eine Verbindung zu einem aktuellen Server nötig. Bereits geladene Optionen können offline bearbeitet und über die Warteschlange später synchronisiert werden. [Datenübernahme](../docs/EXEMPLARE.md#dlc-besitz-je-exemplar)

### Freundschaftsanfragen

Unter **Profil → Freunde und Anfragen** kannst du **Benachrichtigungen erlauben**, falls Android die Berechtigung verlangt. Bei neuen eingehenden Anfragen erscheint eine Systemmeldung. Tippe darauf, um direkt zu den Anfragen zu wechseln. Die Anzahl offener Anfragen steht auch ohne Berechtigung im Profil.

Die App prüft beim Öffnen, bei der Rückkehr zur App und alle 30 Sekunden im Vordergrund, sofern der Server erreichbar ist. Nach einer Zeit im Hintergrund werden offene Anfragen beim nächsten Öffnen erkannt.

### Wunschliste

In der IGDB-Suche oder unter **Entdecken** auf **Auf die Wunschliste** tippen und den Termin für die gewünschte Plattform und Region wählen. **Entdecken → Wunschliste** zeigt die kontoweite Liste. Änderungen benötigen eine Serververbindung. Beim Öffnen prüft die App auf neu erschienene Titel. Für zusätzliche Systemmeldungen die Android-Benachrichtigungsberechtigung erteilen.

### Exemplare

Unter **Spieldetails → Mein Besitz** einzelne Exemplare hinzufügen, bearbeiten und entfernen: Plattform, Digital/Physisch und optionale Ausgabe. Der Titel bleibt eine Karte, Status und Bewertung gelten gemeinsam. In der Detailansicht speichert „Exemplar speichern“ lokal über die Offline-Warteschlange; im Spieleditor zunächst „Übernehmen“, danach das Spiel speichern. Filter verbinden Plattform und Format je Exemplar. Details und Updateablauf: [Exemplare und Datenmigration](../docs/EXEMPLARE.md).

Zuerst ausstehende Änderungen synchronisieren, dann Server mit Datenübernahme aktualisieren und beide Clients wechseln. Neue Exemplarschreibvorgänge verlangen `game_copies`; die App verändert bereits versuchte alte Offline-Anfragen nicht. Keine Deinstallation zur Umstellung.

### Standardwerte (ab 0.10)

Unter **Profil → Einstellungen** Titeltyp der Suche, Format, Status und mehrere Besitzplattformen setzen und **Standardwerte speichern**. Gilt kontoweit auch im Web; benötigt den aktuellen Serverstand mit Capability `game_defaults`. Bei Anmeldung/Verbindung/Synchronisierung lädt die App die Vorgaben; pro Server/Konto gespeicherte Werte bleiben offline nutzbar. Neue Spiele aus Suche, manueller Anlage und Entdecken übernehmen die Werte. Vorhandene Spiele und Entwürfe bleiben unverändert.

Gradle übernimmt den Versionsnamen aus [files/VERSION](../files/VERSION). Unter **Profil → Einstellungen → Info** steht die Versionsnummer des installierten Builds.



### Entdecken (seit Version 0.8)

Seit Version 0.8 bietet die App **Entdecken → Aktuell beliebt**. Dafür muss der Server ebenfalls diesen Stand mit `/api/discover` enthalten; bei einem älteren Server erscheint ein Aktualisierungshinweis. Die native Sammlung bleibt getrennt. Hinzufügen übernimmt IGDB-Metadaten in den vorhandenen Editor, während eigene Bewertung und Besitzplattformen von dir gewählt werden. Die Rangliste wird nur im Arbeitsspeicher gehalten; ein neuer Abruf benötigt die Serververbindung.

Die Android-App besitzt eine native Oberfläche mit Kotlin, Jetpack Compose und Material 3. Im Servermodus verbindet sie sich über die JSON-API mit deiner selbst gehosteten Games Collection und nutzt dieselben Benutzerkonten und dieselbe Datenbank wie die Webanwendung. Der [eigenständige Modus](#eigenständig-starten) speichert die Sammlung auf dem Gerät.

## Funktionen

Nach Auswahl eines Titels führt „Zurück“ aus dem Editor wieder zu „Spiel hinzufügen“. Suchtext, Jahr, Titeltyp und Treffer bleiben erhalten; das gilt auch für „Spiel manuell anlegen“. Erfolgreiches Speichern beendet den Ablauf wie bisher nach dauerhafter lokaler Übernahme, gegebenenfalls mit ausstehender Synchronisierung. Die Suche selbst lässt sich weiterhin über „Zurück“ verlassen.

- Freunde und Anfragen über das Profil: gegenseitige Sammlungseinsicht nach Annahme, Titelsuche, Anfragenverwaltung und Freundschaft beenden (aktualisierter Server erforderlich)
- Unter **Profil → Profilbild ändern** einen Gaming-Avatar oder ein Bild aus der System-Fotoauswahl wählen, die Vorschau ansehen und speichern. Die Auswahl gilt auch im Web. Dafür braucht die App einen Server mit `profile_avatars` und eine Onlineverbindung.
- Native Anmeldung, Abmeldung und optional „Eingeloggt bleiben“
- Sammlung mit Cover-Raster, Titelsuche und Sortierung
- Der **Würfel links neben der Lupe** in der Sammlung öffnet **Was soll ich spielen?**. Genre, Thema, Besitzplattform und Spielstatus lassen sich bei der Ziehung kombinieren. Die App übernimmt die gespeicherten IGDB-Genres und -Themen zusammen mit der Sammlung und zeigt sie offline in den Spieldaten. In Version 0.60 stößt der erste Online-Sammlungsabruf den einmaligen Nachimport für bereits verknüpfte Spiele an. Web und Android teilen sich den Fortschritt.
- Spieldetails in der eigenen Sammlung ab 0.10 unterstützen Wischgesten. Der nächste oder vorige Titel der gefilterten und sortierten Liste gleitet schon während der Geste herein. Kurze Züge federn zurück. Unter der Karte stehen Pfeile und Listenposition. Am Listenende bleibt der aktuelle Titel geöffnet.
- Eigene Cover über **Cover wählen** aus der System-Fotoauswahl (aktualisierter Server erforderlich). Vorschau und **Standardcover** stehen im Editor bereit. Die Auswahl kann offline gespeichert und später synchronisiert werden.
- Status direkt über den Button oben auf dem Cover ändern: antippen, „Nicht gespielt“, „Gespielt“ oder „Abgebrochen“ auswählen; offline lokal gespeichert und später synchronisiert
- Filter nach Plattform, Status, Format, Engine, Altersfreigabe und Mindestbewertung
- Native Statistik mit Anzahl und Prozentwerten
- Spieldetails, Bearbeiten und Löschen mit Sicherheitsabfrage
- IGDB-Richtwerte zur Spielzeit in den Spieldetails und im Editor. Die App speichert die Richtwerte bei der Sammlungssynchronisierung für die Offline-Ansicht. Bei **Gespielt** lässt sich die eigene Zeit in Stunden und Minuten auch offline erfassen und später synchronisieren.
- Hinzufügen über IGDB mit optionalem Release-Jahr und Titeltyp oder manuell
- Offline-Sammlung mit dauerhaft gespeicherten Änderungen und späterer Synchronisierung
- Einzelne Exemplare mit Besitzplattform, Format und optionaler Ausgabe; gemeinsamer Spielstatus und Bewertung
- Cinematic Dark und Editorial Shelf als lokale App-Designs
- Einstellungen mit lokal gespeicherter Auswahl von 1–3 Postern pro Reihe (Standard: 2)
- Externe Links zu IGDB und Deku Deals im Browser

Kontoerstellung und weitergehende Kontoverwaltung erfolgen in der Webanwendung. Mit einem Server, der das Control Panel unterstützt, führt die Admin-Anmeldung zu **Verwaltung im Browser öffnen**. Melde dich dort mit dem Admin-Konto an. Mit einem regulären Benutzerkonto ist die Sammlung nach einmaligem Online-Laden auch offline verfügbar. Änderungen werden lokal gespeichert und später synchronisiert.

## Serverbetrieb vorbereiten

Im Servermodus benötigt die native App die neuen JSON-Endpunkte dieser Projektversion. Lade nach der Veröffentlichung das aktuelle Server-Image und starte den Container damit neu:

```bash
docker compose pull
docker compose up -d
```

Die Datenbank im eingebundenen Verzeichnis `data/` bleibt erhalten. Der Server legt beim Start fehlende Tabellen an und führt die vorgesehenen Datenmigrationen aus. Dazu gehören die Übernahme bisheriger Besitzdaten in einzelne Exemplare und die eng begrenzte Bereinigung der Sammlung des bestehenden Admin-Kontos. Beachte die [Update- und Backupanleitung](../docs/SERVER_BETRIEB.md#datenbank-sichern-und-wiederherstellen). Neue Zugangsdaten sind nicht erforderlich.

Der aktuelle Android-Quellstand benötigt zum Speichern und Löschen die vom Server gemeldete Capability `idempotent_game_writes`. Fehlt sie, fordert die App ein Serverupdate an. Bestehende Browser- und ältere Android-Clients ohne Vorgangskennung bleiben für verlustfrei darstellbare Spiele kompatibel; komplexe Exemplarangaben sind gegen alte Besitzschreibvorgänge geschützt. Für die automatische Datenübernahme vor diesem Update den [Migrationsweg](../docs/EXEMPLARE.md#update-für-die-beiden-aktuellen-nutzer) beachten.

Freunde und fremde Sammlungen benötigen eine Onlineverbindung. Sie werden getrennt von der eigenen Sammlung nur im Arbeitsspeicher gehalten und beim Schließen des Bereichs sowie Konto-/Serverwechsel verworfen. Einzelheiten: [Freundschaften](../docs/FRIENDS.md).

Für lokale Serveränderungen siehe [Lokal aus dem Quellcode bauen](../docs/SERVER_BETRIEB.md#lokal-aus-dem-quellcode-bauen).

## Installation und erster Start

Seit Android 0.8.1 steht unter dem Release-Jahr der IGDB-Suche das Dropdown **Titeltyp**. Standard ist **Alle Typen**; auswählbar sind Spielevollversion, DLC, Erweiterung, Bundle, eigenständige Erweiterung, Mod, Episode, Season, Remake, Remaster, erweiterte Spielversion, Portierung, Fork, Paket/Add-on und Update. Titel, Jahr und Typ werden gemeinsam bei IGDB gefiltert. Die Einordnung stammt von IGDB; beispielsweise kann auch eine Sonderedition als Spielevollversion gelten. Der Filter benötigt kein Serverupdate und speichert keinen Titeltyp am Sammlungseintrag.

Die folgenden Schritte betreffen die direkte APK-Installation. Zusätzlich läuft seit **20.10.2026** laut zuletzt bestätigtem Stand ein interner Google-Play-Test für Version **0.7 / Code 4**. Eine öffentliche Store-Veröffentlichung ist nicht bestätigt. Ausgewählte Tester treten über den [Teilnahme-Link](https://play.google.com/apps/internaltest/4701398512557136843) mit ihrem eingetragenen Google-Konto bei und öffnen danach den angebotenen Store-Link. Bei der ersten Veröffentlichung kann die Verfügbarkeit mehrere Stunden dauern. Status, Fehlerdiagnose und nächste Schritte: [PLAY_STORE.md](PLAY_STORE.md).

Play- und bisherige Release-APKs haben unterschiedliche Signaturen; vor einem Wechsel den [Hinweis unten](#google-play-und-bisherige-release-apks) lesen.

1. Die [APK für Android-Version 0.50 herunterladen](https://github.com/mehmet-b-90/games_collection/releases/download/v0.50/games-collection-v0.50.apk) und auf dem Smartphone öffnen. Bei einem aktuellen eigenen Build verwende die signierte Release-APK aus `app/build/outputs/apk/release/`. Hinweise zum Wechsel von der bisherigen Debug-Signatur stehen unten. Android fragt gegebenenfalls, ob die verwendete Browser- oder Datei-App APKs installieren darf.
2. Games Collection öffnen. Im aktuellen Quellstand der eigenständigen App bei der Ersteinrichtung **Mit Server verbinden** wählen und die Serveradresse eingeben, beispielsweise `https://games.example.org` oder für lokale Tests `http://192.168.178.20:7000`. Bei der verlinkten APK 0.50 erscheint der Serverdialog direkt.
3. Bei HTTP die Option „HTTP für lokale Tests zulassen“ aktivieren. Ohne Protokollangabe ergänzt die App beim Verbinden automatisch `http://`, wenn die Option aktiviert ist, andernfalls `https://`. Ein ausdrücklich eingegebenes Protokoll bleibt erhalten; `http://` benötigt weiterhin die Freigabe. HTTPS ist für den regulären Betrieb empfohlen.
4. Mit deinem bestehenden Games-Collection-Konto anmelden.

### Eigenes HTTPS-Zertifikat im Heimnetz

Gib im Serverdialog die `https://`-Adresse ein, die im Zertifikat eingetragen ist. Aktiviere unter „HTTP für lokale Tests zulassen“ die Checkbox **Eigenes Zertifikat zulassen**. Wähle über **Zertifikat auswählen** das öffentliche X.509-Zertifikat deines Servers oder deiner privaten CA im PEM- oder DER-Format und tippe auf **Verbinden**. Kopiere dafür die öffentliche Zertifikatsdatei aufs Gerät. Der private Schlüssel gehört auf den Server.

Die Auswahl bleibt für diesen Server nach einem App-Neustart erhalten. Kehre zum Serverdialog zurück, um das Zertifikat zu ersetzen oder die Option abzuwählen. Für Aktionen im Systembrowser gilt der Zertifikatsspeicher des Browsers bzw. von Android.

### Eigenständig starten

Im Branch `android/serverless` bietet die Ersteinrichtung **Eigenständig** und **Mit Server verbinden**. Eine vorhandene Serveradresse führt beim Update weiterhin in den Servermodus. **Eigenständig** legt eine separate Gerätesammlung an. Spiele, Exemplare, eigene Cover, Statistik, Spielvorschläge, Standardwerte und die Wunschliste stehen lokal zur Verfügung. Die App speichert Änderungen direkt auf dem Gerät. Unter **Entdecken** erscheint im eigenständigen Modus die Wunschliste. Freunde, Synchronisierung, Serverkontoverwaltung, Steam und PlayStation sind Funktionen des Servermodus.

Für die IGDB-Suche trägst du deine **Client-ID** und ein extern erzeugtes **App Access Token** ein. Dazu registrierst du im Twitch-Entwicklerportal eine vertrauliche Anwendung und erzeugst den Token über das Client-Credentials-Verfahren. Das Client-Secret bleibt beim Erzeugen des Tokens außerhalb der App. Android prüft die Client-ID und das Token, verschlüsselt den Zugang im privaten App-Speicher und zeigt die verbleibende Gültigkeit als Datum an. Über **Später einrichten** kannst du sofort Spiele manuell anlegen. Unter **Profil → Einstellungen → IGDB-Zugang** kannst du den Zugang einrichten oder ein abgelaufenes Token ersetzen. Bereits übernommene Daten bleiben offline lesbar. Neue Metadaten, Standardcover und aktuelle Erscheinungstermine benötigen Internet. [IGDB-Einrichtung](https://api-docs.igdb.com/#getting-started) · [Twitch-Token ausstellen](https://dev.twitch.tv/docs/authentication/getting-tokens-oauth/#client-credentials-grant-flow)

Unter **Profil → Einstellungen** sichern **Sammlung exportieren** und **Sammlung wiederherstellen** Spiele, eigene Cover und Wunschliste in einer JSON-Datei bis 32 MiB. Wiederherstellen ersetzt nach Bestätigung den lokalen Bestand. Android prüft die Datei vollständig, bevor es den Bestand speichert. IGDB-Zugang und App-Einstellungen verwaltest du auf dem Zielgerät separat.

Bei Caddy mit `tls internal` importierst du die `root.crt` aus dem Datenvolume der laufenden Caddy-Instanz. Im Docker-Container liegt sie standardmäßig unter `/data/caddy/pki/authorities/local/root.crt`. Gib die externe HTTPS-Adresse mit dem veröffentlichten Port ein. Der in Caddy konfigurierte Name oder die IP muss im Serverzertifikat stehen. Den Fingerabdruck der exportierten Datei kannst du mit `openssl x509 -in root.crt -noout -fingerprint -sha256` vergleichen. [Caddy-Dokumentation](https://caddyserver.com/docs/running)

Bei Zugriff über eine LAN-IP senden TLS-Clients üblicherweise keinen SNI-Servernamen. Wenn Caddy im Container lediglich ein Zertifikat für die externe LAN-IP hat und die interne Listener-IP davon abweicht, setze im globalen Caddyfile-Block `default_sni <LAN-IP>`. Dann kann Caddy das Zertifikat für die LAN-IP auch bei solchen Verbindungen auswählen. [Caddy-Option `default_sni`](https://caddyserver.com/docs/caddyfile/options#default_sni)

Unter „Profil → Einstellungen“ lassen sich Design, Posteranzahl pro Reihe und Serveradresse ändern. Das Dropdown bietet 1, 2 oder 3 Poster pro Reihe; die Postergröße passt sich an die Bildschirmbreite an. Standard sind 2 Poster pro Reihe; darauf lässt sich die Auswahl zurücksetzen. Die bisherige Slider-Einstellung wird durch diesen Standard ersetzt. Design und Posteranzahl werden lokal auf diesem Gerät gespeichert, bleiben bei Serverwechsel erhalten und ändern nicht die Darstellung im Browser.

Unter **Profil → Einstellungen → Darstellung auf diesem Gerät → Spieltitel in der Sammlung** wählst du **Unter dem Cover** (Standard) oder **Im Cover**. Die Einstellung gilt für beide Designs und bleibt nach einem Neustart oder Serverwechsel auf dem Gerät erhalten. Besitzplattformen und Exemplarzahl stehen jeweils unter dem Cover.

Beim Serverwechsel werden die bisherigen Anmelde-Cookies gelöscht; melde dich am neuen Server erneut an. Der Knopf `↻` lädt die Sammlung erneut.

Das Smartphone muss den Server erreichen können, etwa im gleichen WLAN oder über ein VPN. `localhost` verweist auf dem Smartphone auf das Smartphone selbst. Im Android-Emulator ist der Hostrechner normalerweise unter `10.0.2.2` erreichbar. Die Anwendung erwartet die Serveradresse ohne Unterpfad, da die Webanwendung absolute Routen verwendet.

## Offline arbeiten und synchronisieren

Lade die Sammlung zuerst einmal angemeldet vom Server. Danach stehen die Sammlung und die Besitzplattformen auch ohne Verbindung und nach einem App-Neustart zur Verfügung. Neue Spiele lassen sich offline manuell anlegen; die direkte IGDB-Suche und noch nicht zwischengespeicherte Cover benötigen Internet, aber mit gültigem IGDB-Zugang keine Verbindung zum Sammlungsserver.

Speichern und Löschen werden zuerst dauerhaft im privaten App-Speicher abgelegt und sofort in Sammlung, Filtern und Statistik berücksichtigt. Die Anzeige „Änderungen ausstehend“ öffnet eine Übersicht einschließlich vorgemerkter Löschungen. Noch nicht gesendete Änderungen lassen sich weiter bearbeiten oder nach Rückfrage verwerfen; ein noch nicht gesendetes neues Spiel lässt sich vollständig lokal entfernen.

Sobald der Server wieder erreichbar ist, tippe auf „Synchronisieren“ beziehungsweise den Aktualisieren-Knopf oben. Beim erfolgreichen Verbinden oder Anmelden und beim Speichern mit bestehender Verbindung synchronisiert die App ebenfalls. Es gibt keinen Hintergrunddienst: Bei geschlossener App oder bloßer Netzwerkrückkehr wird keine automatische Übertragung garantiert.

Im aktuellen lokalen Quellstand werden Leseanfragen für Sitzung und Sammlung bei kurzzeitigen Netzwerkfehlern automatisch bis zu zweimal nach 0,5 und 1,5 Sekunden wiederholt. Erst nach erfolglosen Versuchen erscheint die Offline-Meldung; bestehende Zeitlimits gelten pro Versuch. Zertifikatsfehler und HTTP-Fehlerantworten werden direkt angezeigt. Schreibvorgänge behalten die oben beschriebene sichere Warteschlange. Diese Anpassung ist noch nicht Bestandteil der verlinkten GitHub-/Play-Version.

Vor jeder Übertragung prüft die App die Sitzung und das Konto. Ein abgelaufener Login erfordert eine erneute Anmeldung. Sammlung und Warteschlange sind an die genaue Serveradresse und Benutzer-ID gebunden. Abmelden und Serverwechsel blenden sie aus, löschen aber keine ausstehenden Änderungen: Nach erneuter Anmeldung am ursprünglichen Server/Konto werden sie wieder geladen. Das Löschen der App-Daten oder die Deinstallation entfernt auch nicht synchronisierte Änderungen; Android-Backups bleiben deaktiviert.

Nach einem Sendeversuch bleibt der betreffende Titel bis zur Klärung gesperrt. Die App wiederholt exakt dieselbe Anfrage mit derselben UUID; dadurch erzeugt auch eine verlorene Antwort keine doppelte Anlage. Andere Titel können weiter bearbeitet werden. Ein Vorgang wird erst entfernt, wenn die Serverantwort und das anschließende Laden der Sammlung erfolgreich waren und der neue lokale Stand gespeichert wurde.

Versionskonflikte und eindeutige Ablehnungen bleiben mit der Servermeldung in der Übersicht erhalten. Andere vorgemerkte Titel werden weiter synchronisiert. Die App überschreibt keine veralteten Bearbeitungen automatisch. Bei einem Konflikt kannst du die lokale Änderung nach Prüfung verwerfen und den aktualisierten Serverstand neu bearbeiten. Unklare Übertragungen können nicht einfach verworfen werden; synchronisiere sie zuerst erneut.

Noch nicht gespeicherte Editorentwürfe verwenden weiterhin Android-Saved-State. Ausdrückliches Abmelden oder Serverwechsel verwirft diese Entwürfe, aber nicht die dauerhaft gespeicherte Warteschlange. Aus älteren App-Ständen wiederhergestellte unklare Einzelvorgänge werden über „Vorgang erneut prüfen“ in die dauerhafte Warteschlange übernommen.

## Funktionsweise und Sicherheit

- Unter **Profil → Einstellungen → Sicherheit** kannst du das Passwort ändern und die kontoweite Zwei-Faktor-Anmeldung mit einer Authenticator-App einrichten. Bei der Anmeldung akzeptiert die native Codeabfrage einen Authenticator- oder einen unbenutzten Wiederherstellungscode. Vor Aktivierung alle Geräte auf einen TOTP-fähigen App-Stand bringen. [Einrichtung und Wiederherstellung](../docs/SERVER_BETRIEB.md#zwei-faktor-anmeldung-mit-authenticator-app)
- Die App benötigt Android 8.0 oder neuer.
- Der Docker-Container bleibt der Server. Android speichert Sammlung und Warteschlange gemeinsam in einer atomar ersetzten JSON-Datei pro Server/Konto im privaten App-Verzeichnis; Zugangsdaten gehören nicht in diese Dateien.
- Twitch-Client-Secret und Flask-`SECRET_KEY` bleiben ausschließlich auf dem Server. Nur Client-ID und befristetes IGDB-Zugriffstoken werden zur Laufzeit verschlüsselt auf dem Gerät gespeichert; sie sind nicht in die APK eingebaut.
- Die API verwendet die bestehenden Flask-Sitzungs-Cookies und den vorhandenen CSRF-Schutz. Bei einer abgelaufenen Sitzung fordert die App eine erneute Anmeldung an. Ein abgelaufenes CSRF-Token wird einmal erneuert und die abgewiesene Anfrage wiederholt.
- Sitzungscookies und CSRF-Token bleiben im Arbeitsspeicher. Nur dauerhafte Cookies für „Eingeloggt bleiben“ werden verschlüsselt im privaten App-Speicher abgelegt; der Schlüssel liegt im Android Keystore. Passwörter werden nicht gespeichert. Ohne nutzbaren Keystore bleibt die Sitzung auf den laufenden App-Prozess begrenzt. Android-Backups sind deaktiviert.
- Die API überträgt Anmelde-Cookies nur an den eingestellten Server einschließlich Protokoll und Port. HTTP-Weiterleitungen werden nicht automatisch verfolgt. Gib daher direkt die endgültige Serveradresse an, etwa die HTTPS-Adresse statt ihrer HTTP-Weiterleitung. IGDB-Cover werden separat über HTTPS geladen. Synchronisierte eigene Cover werden angemeldet vom Sammlungsserver geladen. Ohne Verbindung zeigt die App das IGDB-Cover, falls es verfügbar ist, oder einen Platzhalter. Noch ausstehende eigene Cover werden lokal aus der Warteschlange angezeigt.
- Standardmäßig gilt der Android-Zertifikatsspeicher. Bei „Eigenes Zertifikat zulassen“ verwendet die App das ausgewählte Zertifikat als Vertrauensanker für die konfigurierte HTTPS-Adresse einschließlich Port. Sie prüft weiterhin Servernamen, Ablaufdatum und Zertifikatskette.
- HTTP ist technisch für lokale Testinstallationen vorgesehen und muss im Verbindungsdialog ausdrücklich aktiviert werden. Dabei werden auch Anmeldedaten unverschlüsselt übertragen. Für HTTP muss auf dem Server `SESSION_COOKIE_SECURE=false` gelten; für HTTPS empfiehlt sich `true`.

## Selbst bauen

Benötigt werden ein JDK 17, das Android SDK mit Plattform 36 und Build-Tools 35.0.0. Am einfachsten öffnest du den Ordner `android/` in Android Studio und installierst die vom Projekt angeforderten SDK-Komponenten. Wähle JDK 17 als Gradle-JDK. Alternativ installiere die offiziellen [Android Command-Line-Tools](https://developer.android.com/studio#command-line-tools-only).

Für die reguläre Weitergabe wird die **Release-Variante** verwendet. R8 optimiert, verkleinert und verschleiert den Code. Gradle entfernt außerdem ungenutzte Ressourcen. Debug bleibt für Entwicklung und Fehlersuche verfügbar. Die zum Release gehörende `android/app/build/outputs/mapping/release/mapping.txt` zusammen mit dem gebauten Artefakt aufbewahren, um verschleierte Stacktraces zuordnen zu können. [R8-App-Optimierung](https://developer.android.com/topic/performance/app-optimization/enable-app-optimization/)

### Hinweise für den ersten Start nach einem Update

Lege vor dem Android-Build eine UTF-8-Datei unter `app/src/main/assets/whats-new/<Version>.md` an. Der Dateiname entspricht exakt `files/VERSION`, zum Beispiel [0.60.md](app/src/main/assets/whats-new/0.60.md). Die App setzt die Hauptüberschrift „Neu in Version 0.60“ selbst. In der Datei kannst du Absätze, Zwischenüberschriften, Aufzählungen, nummerierte Listen, Fettdruck, Kursivschrift und Weblinks verwenden.

```markdown
## Sammlung

- **DLCs** sind jetzt einzelnen Exemplaren zugeordnet.
- *Genre* und *Thema* stehen in den Spieldaten.
```

Die Datei wird in die App eingebaut. Änderungen am Text erfordern einen neuen Build. Beim ersten Start nach einem Update zeigt Android die Hinweise auch offline an. Nach dem Schließen ist die Version für diese Installation bestätigt. Bei einer Neuinstallation sowie bei fehlender oder leerer Datei erscheint kein Dialog.

### Signierung einmalig einrichten

Mit JDK 17 auf dem Pfad bzw. in `JAVA_HOME`:

```bash
cd android
python3 create-release-key.py
```

Nur bei der **erstmaligen** Einrichtung ausführen. Das Skript erzeugt einen separaten RSA-3072-/PKCS12-Schlüssel mit 30 Jahren Laufzeit und zufälligem Passwort. Es überschreibt keine bestehende Signierung. Private Dateien:

- `android/keystores/games-collection-release.p12`
- `android/signing.properties`

Beide Dateien bleiben lokal und sind von Git ausgeschlossen. Sichere sie dauerhaft in einer geschützten Sicherung, bevor du APKs mit diesem Schlüssel verteilst. Für Updates und Builds auf einem anderen Rechner **dieselben Dateien sicher übertragen**, dort keinen neuen Schlüssel erzeugen. Ohne den privaten Schlüssel sind später keine kompatiblen Updates möglich.

Ein bereits vorhandener eigener Schlüssel kann stattdessen über eine lokale `signing.properties` eingebunden werden; Vorlage: `signing.properties.example`. `storeFile` ist relativ zum Ordner `android/` oder ein absoluter lokaler Pfad. Echte Passwörter gehören ausschließlich in die ignorierte Datei. Die Release-Paketierung bricht bei fehlender Signierung verständlich ab; es gibt keinen automatischen Debug-Schlüssel-Fallback und keine still erzeugte unsignierte Release-APK.

### Release bauen

Mit vorhandenem SDK und akzeptierten SDK-Lizenzen:

```bash
cd android
export ANDROID_HOME=/pfad/zum/Android/Sdk
export JAVA_HOME=/pfad/zum/jdk-17
./gradlew testReleaseUnitTest lintRelease assembleRelease
```

Alternativ kann der SDK-Pfad in der lokal ignorierten Datei `android/local.properties` als `sdk.dir=/pfad/zum/Android/Sdk` eingetragen werden. Der Gradle-Wrapper und Abhängigkeiten werden bei Bedarf heruntergeladen. Lokales `.toolchain/env.sh` nur verwenden, wenn die dazugehörigen Werkzeuge vorhanden sind.

Gradle schreibt die APK in `android/app/build/outputs/apk/release/`. Der Name folgt automatisch dem Muster `Games-Collection-<Version>-release.apk` mit der Version aus [files/VERSION](../files/VERSION). Den separaten VersionCode in `android/app/build.gradle` für neue installierbare Releases erhöhen.

### App Bundle für Google Play bauen

Mit derselben lokalen Release-Signierung und JDK-/SDK-Konfiguration:

```bash
./gradlew testReleaseUnitTest lintRelease assembleRelease bundleRelease
```

Ausführen im Ordner `android/`. Das Bundle liegt ausgehend vom Repository-Hauptverzeichnis unter `android/app/build/outputs/bundle/release/app-release.aab`. Der Dateiname enthält keine Versionsnummer. Die Metadaten und den passenden R8-Bericht vor einem Upload prüfen. Die Play Console führt laut Betreiber-Screenshot bereits ein Bundle mit VersionCode **14**. Das signierte Bundle **0.56 / VersionCode 15** ist lokal für den nächsten Upload vorbereitet. [Play-Stand](PLAY_STORE.md#signiertes-app-bundle-056--11122026)

Der lokale Keystore signiert den Upload. Die an Nutzer ausgelieferten Play-APKs signiert Google mit dem eingerichteten Google-App-Signaturschlüssel. Lokalen Keystore und `signing.properties` weiterhin sicher sichern und auf andere Build-Rechner übertragen, nicht neu erzeugen. Weitere Angaben und offene Store-Aufgaben stehen in [PLAY_STORE.md](PLAY_STORE.md).

### Google Play und bisherige Release-APKs

Am 20.10.2026 hat der Betreiber die Verwendung eines Google-App-Signaturschlüssels gewählt und die fehlende direkte Updatekompatibilität zu bisherigen Release-APKs akzeptiert. Der Import des lokalen privaten Schlüssels wurde abgebrochen; es wurde kein privater Schlüssel an Google übertragen. Lokale/GitHub-APKs behalten ihre bisherige Signatur. Beide Vertriebswege verwenden dieselbe App-ID und lassen sich daher nicht parallel installieren.

Vor einem bewussten Wechsel zur Play-Version sämtliche ausstehenden Offline-Änderungen synchronisieren und benötigte Daten sichern. Eine Deinstallation löscht lokale Sammlung, Warteschlange und Zugangsdaten; keine automatische Deinstallation vornehmen. Öffentliche Zertifikat-Fingerabdrücke und der aktuelle Teststand stehen in [PLAY_STORE.md](PLAY_STORE.md).

### Wechsel von den bisherigen APKs

Die bisherigen Debug-APKs und der am 18.10.2026 neu angelegte Release-Schlüssel haben unterschiedliche Signaturen. Android akzeptiert deshalb kein direktes Update darüber. Es wurde keine vorhandene App deinstalliert oder überschrieben. Vor einem bewussten Wechsel **alle lokalen Offline-Änderungen synchronisieren** und nötige Daten sichern; eine Deinstallation löscht private App-Daten einschließlich nicht synchronisierter Änderungen. Auch die lokalen Cookie-/Keystore-Daten gehen dabei verloren. Danach lässt sich die Release-APK neu installieren.

Künftige Updates mit demselben Release-Schlüssel und passender Versionsnummer können mit angeschlossenem Gerät installiert werden:

```bash
cd android
adb install -r "app/build/outputs/apk/release/Games-Collection-$(cat ../files/VERSION)-release.apk"
```

Für reine Entwicklungsprüfungen bleibt `./gradlew testDebugUnitTest lintDebug assembleDebug` verfügbar; dessen Ergebnis heißt weiterhin `app/build/outputs/apk/debug/app-debug.apk`. Debug und Release haben dieselbe App-ID und können deshalb nicht als zwei getrennte Apps parallel installiert werden.

Grundlage: [Android-Dokumentation zur App-Signierung](https://developer.android.com/studio/publish/app-signing). Ein lokaler Release-Build ist noch keine Veröffentlichung bei GitHub oder Google Play.

## Prüfungen

`testDebugUnitTest` prüft Serveradressen, Filter, Versionsnummern beim Speichern, die Begrenzung der Cookies auf den gewählten Server, Cookie-Persistenz, CSRF-Erneuerung, Weiterleitungen und Konflikte. Hinzu kommen Entwurfs-/Vorgangswiederherstellung und Kontotrennung, IO-Initialisierung, tatsächliches HTTP-Cancel bei verzögerten Headern und Body, stabile Vorgangskennungen nach Antwortverlust und CSRF-Erneuerung sowie Berechnungen für 10.000 Spiele. Zusätzliche Offline-Tests prüfen dauerhafte Serialisierung, stabile UUIDs und Versionen, lokale IDs, Bearbeiten/Löschen ungesendeter Neuanlagen, Löschprojektion und das Sperren bereits versuchter Anfragen. Dies sind JVM-Tests; eine echte Activity-/Prozess-Neuerstellung und Android Keystore sind damit nicht instrumentiert getestet. `testReleaseUnitTest` führt diese JVM-Tests gegen die Release-Variante aus. `lintRelease` analysiert die Release-Variante; `assembleRelease` kompiliert und signiert die APK mit der privaten Release-Konfiguration. Für Debug gelten entsprechend `lintDebug` und `assembleDebug`.

Serverseitig prüfen `python -m unittest discover -s tests -v` unter anderem JSON-Anmeldung und Abmeldung mit aktivem CSRF-Schutz, die Trennung der Sammlungen und die bestehenden Validierungsregeln.

## JSON-Schnittstelle

- `GET /api/session`: API-Version, Sitzungsstatus, öffentliche Benutzerdaten und CSRF-Token; auch vor der Anmeldung erreichbar
- `POST /api/session`: Anmeldung mit JSON-Feldern `username`, `password`, optional `remember` (Boolean)
- `DELETE /api/session`: Abmeldung
- `GET /api/games`: eigene Spiele einschließlich Versionsnummern und verfügbare Besitzplattformen
- `GET /api/games` enthält gespeicherte IGDB-Durchschnittswerte als `igdb_playtime` in Sekunden. Für ungeprüfte Titel kann `GET /api/igdb/playtime/<igdb_id>` die verfügbaren Werte abrufen. Die eigene Spielzeit wird über die Sammlung als `playtime_minutes` in ganzen Minuten übertragen. Der Server meldet die Unterstützung für die eigene Spielzeit über `game_playtime`.
- `POST /api/search`, `POST /api/games`, `PUT /api/games/<id>`, `DELETE /api/games/<id>`: bestehende Spielesuche und Verwaltung

Ändernde Anfragen senden das CSRF-Token als `X-CSRFToken`, das zugehörige Sitzungs-Cookie und die konfigurierte Serveradresse als `Referer`. Damit bleibt auch die strenge HTTPS-Referrer-Prüfung von Flask-WTF aktiv. Nicht angemeldete Zugriffe auf geschützte API-Routen liefern JSON mit HTTP 401. Sitzung und Sammlung werden mit `Cache-Control: no-store` ausgeliefert. Es gibt keine CSRF-Ausnahme für die native App.

Vor einer Veröffentlichung sollten auf einem echten Smartphone Anmeldung und Abmeldung, „Eingeloggt bleiben“, beide Designs, Filter, Spielbearbeitung, externe Links, Serverwechsel und Verbindungsfehler geprüft werden.

Spieländerungen aus aktuellen Builds senden zusätzlich `Idempotency-Key` als kanonische UUID. Der Server speichert einen benutzergebundenen Beleg mit Request-Hash und Erfolgsantwort in derselben Transaktion wie die Änderung. Dieselbe Kennung mit anderer Methode, Route oder anderem Payload liefert HTTP 409. Die API-Version bleibt 1; `/api/session` meldet die additive Capability. Belege bleiben bis zur Kontolöschung erhalten und gehören in die reguläre Datenbanksicherung. Ohne definiertes Wiederholungsfenster dürfen sie nicht pauschal bereinigt werden.

## Direkte IGDB-Suche mit verschlüsseltem Zugang (19.10.2026)

Zuerst den Server auf diesen Quellstand aktualisieren und die App einmal erfolgreich verbinden/synchronisieren. Der neue, angemeldete und CSRF-geschützte Endpunkt `POST /api/igdb-token` liefert Client-ID, App-Access-Token und die tatsächliche Restlaufzeit. Der Server benötigt weiterhin seine Twitch-Konfiguration. Das Client-Secret bleibt ausschließlich auf dem Server; die Antwort wird mit `Cache-Control: no-store` ausgeliefert. HTTPS verwenden; ausdrücklich erlaubter lokaler HTTP-Testbetrieb verschlüsselt die Übertragung nicht.

Android speichert diese Zugangsdaten zusammen mit Server/Konto und Ablaufzeit AES-GCM-verschlüsselt im privaten App-Speicher. Der Schlüssel liegt im Android Keystore. Ohne erfolgreiche verschlüsselte Speicherung wird kein neuer Zugang übernommen; es gibt keinen Klartext-Fallback. Token landen weder im Sammlungscache noch im Saved-State. Abmelden und Server-/Kontowechsel entfernen den lokalen IGDB-Zugang. App-Backups bleiben deaktiviert.

„Spiel hinzufügen“ sucht anschließend direkt über HTTPS bei IGDB, ohne Sammlungs-Cookies oder CSRF-Token dorthin zu senden. Titel, optionales Jahr, numerische IGDB-ID und USK-vor-PEGI bleiben erhalten. Gefundene Spiele können in die lokale Warteschlange aufgenommen werden. Das Suchfenster zeigt die tatsächliche Ablaufzeit an; eine feste Anzahl Tage wird nicht angenommen.

Bei erfolgreicher Synchronisierung beschafft die App den Zugang, wenn er fehlt oder weniger als einen Tag Restlaufzeit hat. Der Server kann dabei denselben noch gültigen Token liefern; er ersetzt abgelaufene bzw. bei der Ausgabe als widerrufen erkannte Tokens. Bei einem IGDB-401 verwirft Android den Token, ohne den Sammlungs-Login abzumelden. Erneut suchen oder synchronisieren, sobald der Server erreichbar ist. Ohne gültigen Token und ohne Serververbindung bleibt manuelles Anlegen möglich.

Diese Schritte gelten für die Token-Bereitstellung im Servermodus. Im [eigenständigen Modus](#eigenständig-starten) hinterlegst du deinen eigenen IGDB-Zugang in Android.
