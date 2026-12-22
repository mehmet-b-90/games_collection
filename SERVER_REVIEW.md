# Server- und Web-Prüfprotokoll

## Server/Web 0.70 – 22.12.2026

134 Backendtests mit temporären Datenbanken bestanden. Das lokale Podman-Prüfimage `localhost/games-collection:0.70-version-check` zeigte „Web-Version 0.70“ in Web-App und Serververwaltung. Gunicorn lieferte HTTP 200 für `/health`. Die Sammlungs-API bestätigte, dass der auf 0.60 begrenzte Bestandsnachimport in 0.70 inaktiv ist. Die historischen Nachimporttests setzen die Version 0.60 ausdrücklich in ihrer Testkonfiguration.

Die Einträge sind datierte Prüfnachweise. Der [Projektkontext](PROJECT_CONTEXT.md) führt den verifizierten Registry-Stand und die zuletzt beobachteten Laufzeitstände. Registrierung und VPS-Importe sind in den jüngsten Prüfungen unten dokumentiert.

## Zwei-Faktor-Anmeldung mit TOTP – 21.12.2026

Die Startmigration ergänzt `account_security` und `totp_challenge` additiv. PyOTP prüft Codes in 30-Sekunden-Schritten mit Toleranz von einem Schritt. Der zuletzt verbrauchte Zeitschritt, Einmalcodes und das Ende einer Anmelde-Challenge werden gemeinsam mit dem Ergebnis in SQLite geschrieben. Der vorhandene Drosselungsmechanismus verwendet eigene Zähler für den zweiten Faktor. Der Setup-Schlüssel wird als lokal erzeugter QR-Code oder zum Kopieren übergeben. Er ist in SQLite mit Fernet und einem aus `SECRET_KEY` abgeleiteten Schlüssel verschlüsselt. Wiederherstellungscodes stammen aus je 128 Zufallsbits und werden gehasht gespeichert. Neue Sitzungskennungen widerrufen bei Aktivierung und Deaktivierung vorhandene Sitzungen und dauerhafte Cookies. Der aktuelle Client erhält eine erneuerte Sitzung mit CSRF-Token. [Serverbetrieb](docs/SERVER_BETRIEB.md#zwei-faktor-anmeldung-mit-authenticator-app) · [RFC 6238](https://www.rfc-editor.org/rfc/rfc6238.html)

134 Backendtests bestanden. Zu den neuen Fällen gehören CSRF und Sitzungen vor und nach der Codeprüfung, Wiederverwendung des App-Codes, neu erzeugte und bereits verbrauchte Wiederherstellungscodes, parallele Einlösung, Ablauf und gemeinsame Drosselung. Die additive Migration wurde mit bestehendem Konto und erhaltener Sammlung geprüft. JavaScript-Syntax und `git diff --check` waren sauber. Firefox mit isoliertem Gunicorn und temporärer SQLite-Datenbank bestätigte bei 320, 390 und 1.366 px in Cinematic Dark und Editorial Shelf den neuen Reiter ohne horizontalen Überlauf, QR-Anzeige, Aktivierung, Wiederherstellungscodes, Passwortänderung und erneute Anmeldung. Die Admin-Einrichtung wurde geöffnet und geprüft. Podman war wegen des schreibgeschützten Laufzeitverzeichnisses nicht startbar. Die laufende VPS-Instanz wurde nicht aktualisiert.

## IGDB-Themen und kombinierte Spielvorschläge – 20.12.2026

`game.themes` speichert die IGDB-Themen. Die Startmigration entfernt beim Ergänzen der Spalte das früher künstlich hinzugefügte „Action“ aus `game.genres`. Der bestehende versionierte Nachimport lädt beide Kategorien in derselben IGDB-Abfrage, ergänzt nur offene Listen und setzt einen eigenen Themenabschluss je Konto. Der Migrations- und Nachimporttest bestätigt das Verhalten für eine Sammlung mit bereits abgeschlossenem Genreabruf. Er prüft auch den Erhalt weiterer Spieldaten und Versionen sowie den wiederholten Start.

129 Backendtests bestanden. Firefox prüfte bei 320, 390 und 1.366 px in beiden Designs die benachbarten Felder mit gleicher Gestaltung, den automatischen Themenabruf und die kombinierte Filterung einschließlich einer Kombination ohne Treffer. Der Test im isolierten Server-Image prüfte die Anzeige von 0.60, den Themenfilter und die einmalige Übernahme bei abgeschlossenem Genre-Nachimport. Die IGDB-API-Antworten im Test waren nachgebildet. Die produktive Bereitstellung steht aus.

## Entfernung der Web-PWA – 20.12.2026

Die bisherige Service-Worker-Route und die PWA-Ressourcen liefern HTTP 404. Eine gemeinsame Vorlage bereinigt beim Laden von Anmeldung, Sammlung und Serververwaltung die frühere Registrierung anhand von Geltungsbereich und Skriptadresse. Sie löscht die versionierten Games-Collection-Caches.

128 Backendtests, JavaScript-Syntaxprüfung, `git diff --check` und der Gunicorn-Healthcheck mit temporärer SQLite-Datenbank bestanden. Firefox lud nach einem simulierten Update mit dem bisherigen aktiven Service Worker die Sammlung online neu, meldete den Worker ab und entfernte die vorbereiteten alten Cache-Versionen. Anmeldung, lokale Titelposition und ein fremder Browsercache blieben erhalten. Ein frisches Profil erhielt keine Registrierung. Bei 320, 390 und 1.366 px funktionierten in beiden Designs die vier Einstellungsreiter, die Tastaturnavigation und die Versionsanzeige unter Info. Ein Export in ein temporäres Verzeichnis erzeugte die beiden verwendeten Web-Icons sowie die vorgesehenen Android-, Play- und GitHub-Bilder. Die Produktivbereitstellung steht aus.

## Gespeicherte Genres und Bestandsnachimport 0.60 – 20.12.2026

Die Startmigration ergänzt `game.genres` und den Marker für noch offene reguläre Genreabrufe. Die Prüfung mit einer temporären Bestandsdatenbank erhielt 10 Titel und 23 Exemplare über zwei Starts. `POST /api/games/genres/refresh` verarbeitet höchstens 200 eigene verknüpfte Spiele je Aufruf. Eine zeitlich begrenzte Sperre je Konto koordiniert parallele Clients und Serverprozesse. SQLite hält während der externen Abfrage keine Schreibsperre. Gespeichert wird nur für die weiterhin passende IGDB-Zuordnung. Die Abschlussmarke für den Bestandsnachimport gilt für 0.60. Der bisherige Genre-Cache wird nicht mehr befüllt. Der alte `GET /api/games/genres` liefert zur Kompatibilität nur gespeicherte Spielgenres. PWA-Cache v53 enthält das neue Webmodul.

128 Backendtests bestanden. Geprüft wurden mehrere Stapel, IGDB-Timeout und Fortsetzung im zweiten Client, gleichzeitige Clientaufrufe, eine nebenläufig geänderte IGDB-Zuordnung, Benutzereigentum, leere Listen, die Versionsgrenze sowie reguläres Speichern und Importieren. Firefox bestätigte automatischen Abruf nach Anmeldung, Anzeige und farbliche Einordnung im Spieledialog sowie den Genrefilter bei 320, 390 und 1.366 px in beiden Designs. Das neu gebaute Server-Image 0.60 bestand einen isolierten Test von Versionsanzeige, CSRF, einmaligem Nachimport und Kontoabgrenzung. Die IGDB-Antworten waren in den Tests nachgebildet. Die produktive Bereitstellung steht aus.

## Versionsanzeige 0.60 – 20.12.2026

127 Backendtests bestanden. Das lokale Podman-Prüfimage wurde neu im Docker-Format gebaut. Ein netzisolierter Container mit temporärer SQLite-Datenbank bestätigte `/health` und „Web-Version 0.60“ nach der Anmeldung unter **Info** in Cinematic Dark, Editorial Shelf und der Serververwaltung. Die produktive Bereitstellung steht aus.

## Spielvorschläge aus der Sammlung – 20.12.2026

`GET /api/games/genres` lädt bei Bedarf IGDB-Genres für verknüpfte Titel der eigenen Sammlung in Stapeln. Die additive SQLite-Tabelle `igdb_genres` speichert die Angaben einschließlich bestätigter Leerlisten. Das Thema „Action“ ergänzt die Genreauswahl. Ein IGDB-Ausfall lässt bereits gespeicherte Genres verfügbar, und der nächste Abruf versucht fehlende Daten erneut. Die Ziehung läuft im Browser und berücksichtigt jeden passenden Titel einmal. PWA-Cache v52 bindet das neue Webmodul ein. [IGDB-Dokumentation](https://api-docs.igdb.com/#expander)

127 Backendtests bestanden. Die neue Testabdeckung prüft unter anderem die Kontoabgrenzung, den Cache für fehlende Genres und eine erfolgreiche Wiederholung nach IGDB-Timeout. Die Genre-Abfrage wurde mit nachgebildeten IGDB-Antworten geprüft. Eine isolierte SQLite-Bestandsdatenbank behielt ihren gewerteten Titel samt Exemplar nach der Schemaergänzung und meldete `integrity_check=ok`. Firefox prüfte den Dialog gegen einen lokalen Gunicorn-Server in beiden Designs bei 320, 390 und 1.366 px. Geprüft wurden kombinierte Filter, Neuziehung ohne direkte Wiederholung, leere Trefferlisten, eingeschränkte Genreangaben, Cover und der Wechsel zum Spieldialog. Die produktive Bereitstellung steht aus.

## DLC-Besitz je Exemplar – 20.12.2026

Die Startmigration `2026_12_game_copy_addons` legt `game_copy_addon` in derselben SQLite-Transaktion wie die Übernahme an. Sie verteilt die bisherigen DLCs auf alle vorhandenen Exemplare, speichert den Migrationsbeleg und belässt Auswahlen ohne Exemplar in `game_addon`. `resolve_unassigned_addons` bestätigt die Übernahme oder Abwahl. Das Entfernen des letzten Exemplars mit DLCs erfordert eine Bestätigung im neuen Schreibformat. Ältere Payloads werden bei einem mehrdeutigen Eingriff abgewiesen. Die API prüft IGDB-Zugehörigkeit, eindeutige IDs je Exemplar, Eigentum und Versionskonflikte. Freunde erhalten keine DLC-Felder. Der Web-Service-Worker nutzt Cache v51.

125 Backendtests bestanden. Geprüft wurden die Übernahme bei identischen Exemplaren und ohne Exemplar, wiederholte Migration und SQLite-Fremdschlüssel, Abbruch und Wiederholung von Schreibvorgängen, Konflikte, Freundessicht und bestehender DLC-Besitz bei einem Steam-Import. Ein isolierter Gunicorn-Server mit temporären Daten und lokal vorhandenen IGDB-Katalogen diente für die echte Firefox-Bedienprüfung in Cinematic Dark und Editorial Shelf bei 320, 390 und 1.366 px. Geprüft wurden Bearbeiten, Abbrechen, Speichern, vorausgewählte DLCs beim ersten Exemplar und eine leere Auswahl beim folgenden Exemplar. JavaScript-Syntaxprüfung und `git diff --check` bestanden. Die produktive Bereitstellung steht aus.

## Gemeinsame Anmeldedrosselung – 18.12.2026

`POST /login` und `POST /api/session` verwenden dieselbe Passwortprüfung und dieselben SQLite-Zähler. HTTP 429 mit `Retry-After` liefert die verbleibende Wartezeit. Die Passwortprüfung läuft außerhalb der SQLite-Schreibtransaktion. Vor Abschluss des Versuchs werden die Wartezeit und Zähler unter der Schreibsperre erneut geprüft. Erfolg setzt nur den Namenszähler zurück. Die vorhandene transaktionale Schemaergänzung legt die Tabelle samt Ablaufindex an. Die dokumentierte Proxy-Liste ist auf die IP-Ermittlung dieser Drosselung begrenzt. [Serverbetrieb](docs/SERVER_BETRIEB.md#anmeldedrosselung-und-reverse-proxy) · [HTTP 429](https://www.rfc-editor.org/rfc/rfc6585#section-4)

123 Backendtests bestanden. Die neuen Tests decken unter anderem den Wechsel zwischen Web und Android, normalisierte Benutzernamen, Wartezeiten, die IP-Ermittlung mit und ohne Reverse-Proxy sowie gleichzeitige Fehlversuche ab. Zwei isolierte Gunicorn-Instanzen mit derselben temporären Bestandsdatenbank bestätigten die Schemaergänzung, gemeinsame Zähler zwischen den Prozessen, HTTP 429 im Web und in der API, den Erhalt der Wartezeit nach Neustart und eine erfolgreiche Anmeldung nach Ablauf. Das vorhandene Konto und sein Spiel waren erhalten. SQLite meldete `integrity_check=ok`. Podman war in der lokalen Sandbox wegen des schreibgeschützten Laufzeitverzeichnisses nicht startbar. Die produktive Proxy-Konfiguration und der Live-Anmeldetest stehen aus.

## Anmeldeschutz – Quellcodeprüfung am 18.12.2026

Geprüft wurden `POST /login` für Web, `POST /api/session` für Android, die App-Konfiguration und die Betriebsdokumentation. Beide Anmeldewege prüfen Passwort-Hashes, verwenden CSRF-Schutz und zeigen dieselbe Fehlermeldung für einen unbekannten Benutzernamen und ein falsches Passwort. In der Anwendung wurden für diese Endpunkte weder eine Begrenzung der Anmeldeversuche noch ein zweiter Faktor gefunden. Der vorhandene Einladungsmodus kontrolliert das Anlegen neuer Konten. Der aktive Registrierungsmodus sowie HTTPS, Proxy-Regeln und Zugriffsgrenzen auf dem VPS wurden nicht geprüft.

Für öffentlichen Zugang sind HTTPS am Reverse-Proxy, ein gegen Direktzugriffe abgeschirmter Anwendungsport und der Einladungsmodus vorgeschlagen. Die gemeinsame Drosselung soll Fehlversuche beider Anmeldewege je normalisiertem Benutzer und zusätzlich nach Quell-IP begrenzen. Vorgeschlagen sind kurze Wartezeiten, ein gemeinsamer Zustand für Gunicorn-Prozesse und eine vertrauenswürdige IP-Ermittlung am Proxy. Als weiterer Schritt kommen TOTP mit Wiederherstellungscodes oder phishingresistente Passkeys infrage. Web und Android müssen den zweiten Faktor bei der Anmeldung gleichermaßen durchsetzen. Als private Betriebsoption kommt ein VPN für den zugelassenen Nutzerkreis infrage. Es wurden nur Quellcode und Dokumentation geprüft. [OWASP zur Anmeldung](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) · [OWASP zu MFA](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html)

## IGDB-Daten im PlayStation-Import – 18.12.2026

Die alte exakte IGDB-Abfrage lieferte für `BATMAN: ARKHAM KNIGHT` live keinen Treffer. Die korrigierte Abfrage findet den Titel unabhängig von der Groß- und Kleinschreibung. Auch die PlayStation-Store-Kennung `200472` lieferte live IGDB-ID `5503`. Beide Wege prüfen die Plattform und benötigen einen eindeutigen Treffer. Wenn ein IGDB-Teilabruf scheitert, zeigt die Vorschau einen Hinweis und behält bisher geladene Treffer. [IGDB-Dokumentation](https://api-docs.igdb.com/#external-game)

Mit simulierter Kaufbibliothek, Live-IGDB und temporärer SQLite-Datenbank den Batman-Eintrag zuerst ohne IGDB-Daten importiert und danach erneut bestätigt. Der zweite Import ergänzte IGDB-ID, Releasejahr, Entwickler, Publisher, Engine, verfügbare Plattformen und USK am selben Eintrag. Das Exemplar blieb erhalten. 120 Backendtests bestanden, darunter Erhalt vorhandener Feldwerte, übergreifende PS4-/PS5-Zuordnung und Konflikt bei zwischenzeitlich belegter IGDB-ID. Gunicorn lieferte isoliert HTTP 200 für `/health`. Podman wurde durch fehlende Rechte für den Benutzer-Namespace blockiert.

JavaScript-Syntax und drei Varianten der Vorschau-Beschriftung per Node geprüft. Firefox bestätigte mit isolierter Vorschau in Cinematic Dark und Editorial Shelf bei 320, 390 und 1.366 px die sichtbare Beschriftung ohne horizontalen Überlauf. Der erneute Live-Import mit persönlichem PSN-Konto steht aus. Die Korrektur ist lokal.

## Typografie der Web-Spieldaten – 11.12.2026

Die lokale Android-Variante wurde nach der Sichtung zurückgenommen. Chromium bestätigte im geöffneten Spieledialog in beiden Designs bei 320, 390 und 1366 px die ursprüngliche Schriftgröße von 0,68 rem, Großschreibung und gedämpfte Textfarbe für alle sechs Beschriftungen. Das Raster passte jeweils in die verfügbare Breite. Stylesheet und Service Worker entsprechen wieder dem vorherigen Quellstand. JavaScript-Syntaxprüfung des Service Workers und `git diff --check` bestanden.

## Admin-Passwort und Benutzerzählung – 11.12.2026

Der eigene Passwortwechsel nutzt unter **Sicherheit** die bestehende CSRF-geschützte Kontoschnittstelle, prüft das aktuelle Passwort und hält Eingaben bei Fehlern. Eine gleichzeitig laufende Änderung mit dem alten Passwort kann einen bereits gespeicherten Terminal-Reset nicht überschreiben. Der Modulbefehl `python -m files.reset_admin_password` öffnet die vorhandene SQLite-Datei ohne Startmigration, wählt ein bestehendes Admin-Konto und gibt erst nach Commit das Zufallspasswort auf stdout aus. Bei mehreren Admin-Konten ist ein Benutzername erforderlich. Übersicht und Benutzerliste filtern bereits im Server nach regulären Konten. PWA-Cache v48.

113 Backendtests mit temporären Datenbanken bestanden, darunter Kontenauswahl, Fehler ohne Passwortausgabe, konkurrierender Passwortwechsel, CSRF, Benutzerzählung und Erhalt der Sammlung. Ein neu gebautes lokales Podman-Prüfimage bestätigte den Modulaufruf im isolierten Container mit Gunicorn, die Anmeldung mit dem erzeugten Passwort und SQLite-Integrität. Chromium prüfte Passwortwechsel, Fehlermeldungen, Kennzahl und Benutzerliste in beiden Designs bei 320, 390, 731, 992 und 1.366 px. JavaScript-Syntaxprüfung und `git diff --check` bestanden. Die Bereitstellung steht aus. [Terminalbefehl](docs/SERVER_BETRIEB.md#admin-passwort-ändern-oder-zurücksetzen)

## Server/Web 0.56 – 10.12.2026

Das Dockerfile wurde mit Podman lokal neu gebaut. Im isolierten Prüfcontainer mit temporärer SQLite-Datenbank lieferte Gunicorn HTTP 200 für `/health`. Nach Anmeldung mit Testkonten zeigten `/` und `/admin` jeweils „Web-Version 0.56“. Der Prüfcontainer hatte keinen veröffentlichten Port und wurde anschließend entfernt.

## Breite der Web-Registrierung – 10.12.2026

Firefox maß bei geöffneter Datenschutzerklärung 358 px bei 390 px Ansichtsbreite, 400 px bei 991 px und 500 px ab 992 px. Die Anmeldebox maß bei 390 und 1366 px Ansichtsbreite weiterhin 358 beziehungsweise 400 px. Alle geprüften Ansichten passten horizontal in das Browserfenster. Der Desktop-Screenshot bei 1366 px wurde visuell geprüft. Alle zehn Registrierungstests bestanden.

## PlayStation-Bibliothekscover – 11.12.2026

Der Import übernimmt HTTPS-Bildadressen von zugelassenen Sony-Bildservern aus dem Bibliotheksfeld `image.url`. Bei der Neuanlage hat IGDB den Vorrang. Beim erneuten bestätigten Import werden fehlende Standardcover über denselben Spiel- und Exemplarabgleich ergänzt. Die normale Spielbearbeitung akzeptiert die gespeicherten Sony-Adressen. Der Web-Cache steht für die Vorschauanzeige auf v49. [Datenmodell der PSN-Kaufbibliothek](https://psn-api.achievements.app/api-docs/data-models/purchased-game).

90 Backendtests bestanden, darunter Bildquellen, Nachtragen am vorhandenen Titel sowie Erhalt eigener Cover, vorhandener Exemplare und der persönlichen Spielzeit. Chromium prüfte den Ablauf in beiden Designs bei 390 und 1.366 px. Das öffentliche Sony-Testbild wurde erfolgreich geladen, der Import verwendete isolierte Bibliotheksdaten.

Für den Merge nach `main` bestanden alle 112 Backendtests. Chromium bestätigte Vorschau und Bildanzeige in beiden Designs bei 390 und 1.366 px erneut. Beide JavaScript-Syntaxprüfungen und `git diff --check` bestanden.

## Server/Web 0.55 – 09.12.2026

110 Backendtests mit temporären Datenbanken bestanden. Das lokale Podman-Image `localhost/games-collection:0.55-version-check` wurde gebaut. Darin lieferten der Flask-Healthcheck HTTP 200 und die gerenderten Ansichten `/` und `/admin` jeweils „Web-Version 0.55“. Der isolierte Test verwendete eine temporäre Datenbank.

## Erneuter SQLite-Startfehler mit Rootless-Podman – 08.12.2026

Der neu erstellte Container `a05cb3c4f212` meldete `unable to open database file`, Gunicorn-Exitcode 3 und mindestens 90 Neustarts. Der tatsächliche Mount verwendete das zum Container passende private SELinux-Label. Der leere Hostordner `data` hatte Modus 755 ohne zusätzliche ACL. In der Standardzuordnung war der Host-Eigentümer im Container UID 0, während die App mit UID/GID 1000 lief. Die am 07.12. am damaligen Ordner gesetzte ACL war am aktuellen Ordner nicht vorhanden.

Dasselbe Image konnte mit `--userns=keep-id` und `:Z` in einem frischen Testverzeichnis schreiben und den SQLite-WAL-Modus verwenden. Für den lokalen App-Dienst wurde `userns_mode: "keep-id"` in der ignorierten `compose.yaml` ergänzt. Nur der App-Container wurde neu erstellt, ohne Build oder Pull. Image und Bind-Mount wurden vor und nach der Umstellung abgeglichen. Der Ordner war unmittelbar vorher leer.

Am neuen Container `c8128409f5a6` mit Version 0.51 wurden App- und Mount-UID/GID `1000:1000`, das private SELinux-Label, HTTP 200 für `/health` und `/login`, SQLite `quick_check=ok` und WAL geprüft. `database.db` gehört dem lokalen Host-Benutzer. Der Neustartzähler blieb bei 0. [Rootless-Podman und Bind-Mounts](docs/SERVER_BETRIEB.md#sqlite-startfehler-beim-bind-mount)

## Kartenwechsel im Web-Spieledialog – 08.12.2026

Neue Navigation im bestehenden Spieleeditor, mobil als ziehbare Karte mit Nachbarvorschau und ab 992 px mit Pfeilen neben dem Dialog. Filter- und Sortierreihenfolge bleiben maßgeblich. Eine Rückfrage schützt ungespeicherte Eingaben. Asynchrone IGDB-Suchen werden beim Titelwechsel abgebrochen, Zusatzabschnitte nach dem Einrasten geladen. PWA-Cache v45.

Chromium-Durchlauf mit temporärer SQLite-Datenbank erfolgreich. Beide Designs bei 1384/390 px und emulierte Touch-Eingabe bei 320 px geprüft. Pfeile, beide Listenenden, Filter, Abbruch/Bestätigung bei Entwurf, hereinziehende Karte, Zurückfedern kurzer Gesten und Speichern des gewechselten Titels bestätigt. Dabei einen Touch-Abbruch durch den Wechsel von impliziter zu expliziter Pointer-Erfassung korrigiert und erneut geprüft. Screenshots von Desktop und mobiler Bewegung in beiden Designs sowie der 320-px-Ansicht visuell geprüft. Keine JS-Browserfehler. JS-Syntaxprüfung aller drei bearbeiteten Module und `git diff --check` erfolgreich. Keine erneute Backendtestsuite für diese Webänderung. Echter Smartphone-Test steht aus.

## Statussymbol nach dem Hinzufügen im Web – 08.12.2026

Der Server speicherte „Nicht gespielt“ und lieferte diesen Wert an der Sammlungskarte aus. Die bisherige Initialisierung las das Symbol aus dem aktuellen Auswahlfeld, dessen Wert durch den Browser wiederhergestellt werden konnte. Mit einem vor der Initialisierung simulierten Feldwert „Abgebrochen“ zeigte Chromium im bisherigen Quellstand das Verbotssymbol bei gespeichertem „Nicht gespielt“. Der gemeldete Ablauf erzeugte ohne diese Simulation in den lokalen Browserläufen keinen abweichenden Feldwert.

Die Initialisierung setzt Auswahl und Symbol aus dem von Flask gelieferten Kartenstatus. Derselbe Status stellt die Auswahl bei einem fehlgeschlagenen Wechsel wieder her. `autocomplete="off"` kennzeichnet die Auswahlfelder auf den Covern. Chromium bestätigte das Kreuz auch mit simuliertem Altwert und aktivem PWA-Cache v44. Chromium und Firefox prüften das Hinzufügen, den Wechsel über die Statusauswahl am Cover und normales Neuladen in Cinematic Dark bei 1366 px und Editorial Shelf bei 390 px. Die Tests liefen lokal mit temporären Datenbanken. Alle 107 Backendtests, beide JavaScript-Syntaxprüfungen und `git diff --check` bestanden. Die Bereitstellung steht aus.

## Lokale Neustartschleife bei SQLite-Start – 07.12.2026

Container `93dc72aae3b4` brach beim Gunicorn-Workerstart mit `sqlite3.OperationalError: unable to open database file` und Exitcode 3 ab. Der beschreibbar eingehängte Hostordner `data` war leer und hatte Modus 755. Rootless-Podman zeigte dessen Host-Eigentümer im Container als UID 0. Die App läuft als UID 1000 und konnte dort nicht schreiben. SELinux war `Enforcing` und der Ordner mit `user_home_t` gelabelt.

Dasselbe Image konnte SQLite auf einem temporären Verzeichnis auch nach einer Unix-Zugriffsfreigabe erst mit privatem SELinux-Label öffnen. Ein frischer temporärer Ordner war mit Rootless-Podman `--userns=keep-id` und `:Z` ebenfalls beschreibbar. Für den bestehenden Container bekam ausschließlich die auf den App-Benutzer gemappte Host-UID Schreibzugriff auf `data`. Das Verzeichnis erhielt das private Label des bestehenden Containers. In der ignorierten lokalen Compose-Datei wurde nur `:Z` am Datenmount ergänzt.

Podman startete denselben Container über seine vorhandene Restart-Policy erfolgreich. Die neue Datenbank einschließlich WAL- und SHM-Dateien liegt im Bind-Mount. Die Version im laufenden Container ist 0.51, `/health` auf Hostport 7000 lieferte HTTP 200 und SQLite meldete `quick_check=ok`. Startzeit und Neustartzähler blieben bei den Folgeabfragen gleich. Das gestartete Image hat keinen eingetragenen Podman-Healthcheck. Die Laufzeitprüfung erfolgte deshalb direkt über HTTP. [Datenbankzugriff prüfen](docs/SERVER_BETRIEB.md#sqlite-startfehler-beim-bind-mount)

## Lokaler Versionsstand 0.51 – 07.12.2026

Das neu gebaute Podman-Image `localhost/games-collection:0.51-version-check` erreichte im isolierten Container einen erfolgreichen Gunicorn-Healthcheck. Die gerenderten Ansichten `/admin` und `/` zeigten mit getrennten Testkonten jeweils „Web-Version 0.51“. Alle 107 Backendtests bestanden im Prüfimage mit temporären Datenbanken. Der laufende Server wurde bei der Prüfung nicht ersetzt.

## Quellcodeprüfung von Server, Web und Build – 07.12.2026

- Sitzung und Benutzerabfragen laden die Sammlung erst bei Bedarf. Der Cover-Endpunkt liest die Bilddaten nach der Zugriffsprüfung, ohne Exemplare, DLC-Katalog und PlayStation-Daten abzurufen. Die vorhandenen Tests für Eigentümer, offene und bestätigte Anfragen sowie Änderungen und Löschung des Covers prüfen weiterhin dessen Lebenszyklus. Der erweiterte Test zeichnet SQL-Anweisungen für Sitzung und Coverabruf auf. Ein zusätzlicher Test deckt die Web-Anmeldung mit einem gültigen Namen ab, dessen normalisierter Schlüssel länger als 150 Zeichen ist.
- Der Editor öffnet neue Einträge erst nach dem Laden des Webmoduls. Pro Sammlungskarte steht der Spielinhalt einmal im HTML. Die Karte reagiert weiterhin auf Maus und Tastatur. IGDB-Suchtreffer verfallen bei Änderungen und beim Verlassen der Trefferliste. Chromium prüfte Cinematic Dark und Editorial Shelf bei 320 und 1366 px mit simuliertem IGDB-Abruf, UTC-Jahreswechsel, Speicherung, wiederholtem Öffnen des Editors per Tastatur und aktivem PWA-Cache v43.
- Das Dockerfile wurde im Docker-Format als `localhost/games-collection:review-2026-12-07` gebaut. Alle 107 Backendtests bestanden im isolierten Image mit temporären Datenbanken. Gunicorn und der Container-Healthcheck waren erfolgreich, die Version im Container war 0.50. Beide Compose-Beispiele wurden mit einer separaten Testkonfiguration aufgelöst. Python-Syntax, JavaScript-Syntax, lokale Modulimporte, PWA-Dateipfade und `git diff --check` wurden geprüft. Pyflakes meldete vier vorhandene Re-Exporte, die von Tests oder Routen verwendet werden.
- Die GitHub-Actions-Datei wurde als YAML geprüft, alle Shellblöcke mit `bash -n`. Acht lokale Fälle prüfen die Release-Auswahl, fünf Fälle die Veröffentlichungsbedingung. Die Release-Notizen beziehen ihren Checkout vom getesteten Image-Commit. Ein Wiederholungsbuild vom ausgewählten Branch veröffentlicht das Image für den vorhandenen Server-Tag. Ein echter Workflow-Lauf sowie persönliche Steam-/PlayStation-Importe stehen aus. Der laufende Server wurde bei der Prüfung nicht ersetzt.

## Wählbare Gültigkeit für Einladungslinks – lokale Prüfung am 07.12.2026

Das Control Panel übergibt die gewählte Dauer von 1 bis 30 ganzen Tagen beim Erstellen des Links. Sieben Tage sind im Formular und für Aufrufe ohne Dauer der Standard. Bestehende Ablaufzeitpunkte sind weiterhin maßgeblich. PWA-Cache v42. 106 Backendtests bestanden, darunter Ablaufzeitpunkte für 1, 7 und 30 Tage sowie Ablehnung ungültiger Werte. Im isolierten Chromium-Durchlauf waren sieben Tage vorausgewählt, 31 Tage wurden im Formular blockiert und ein für 30 Tage erzeugter Link ließ sich einlösen. Beide Designs wurden bei 320, 390 und 1366 px auf horizontalen Überlauf geprüft. Die VPS-Bereitstellung steht aus.

## Registrierungsmodi und SMTP – lokale Prüfung am 07.12.2026

Der Admin speichert den Modus global. Das bisherige offene Verhalten gilt bis zur ersten Auswahl. Öffentliche POST-Anfragen unterliegen der aktuellen Regel, auch wenn sie vor einer Modusänderung begannen. Einladungen werden serverseitig als SHA-256-Digest gespeichert. Der zufällige Code wird im URL-Fragment an den Browser übergeben und erst im POST-Formular gesendet. Ablauf, Widerruf, erfolgreiche Einlösung und parallele Einlöseversuche wurden geprüft. Für ein bestehendes SQLite-Schema ergänzt der Server drei Tabellen. Die Migrationsprüfung erhielt die vorhandenen Konten und deren Anmeldung. PWA-Cache v41.

Ein Konto aus einer Anfrage entsteht erst mit der Admin-Freigabe. Bis dahin schlagen Web- und API-Anmeldung fehl. CSRF und Adminprüfung schützen Moduswechsel, Einladungen und Anfragen. Es gelten serverweit maximal fünf neue Anfragen je zehn Minuten und maximal 50 offene Anfragen. SMTP-Fehler lassen die gespeicherte Anfrage bearbeitbar. SMTP unterstützt STARTTLS und implizites TLS mit Zertifikatsprüfung und festem Admin-Empfänger. Die SMTP-Zugangsdaten liegen in der Serverumgebung. Die Testmail prüft die tatsächliche Konfiguration.

**105 Backendtests bestanden** mit temporären Datenbanken. Der isolierte Gunicorn-Lauf lieferte HTTP 200 für `/health`. Chromium bestätigte die Ersteinrichtung, Moduswechsel, Testmail, Freigabe mit anschließender Anmeldung und eine Registrierung per Einladung. Für Cinematic Dark und Editorial Shelf wurde bei 320, 390 und 1366 px auf horizontalen Überlauf geprüft. Desktop- und Mobil-Screenshots wurden gesichtet. Ein lokaler SMTP-Testserver nahm Testmail und Benachrichtigung per STARTTLS mit Anmeldung entgegen. Die implizite TLS-Variante ist über einen automatisierten Test der Transportaufrufe geprüft. Podman war wegen der schreibgeschützten Laufzeitumgebung lokal nicht nutzbar. Einrichtung, Containeraktualisierung und Mailtest auf dem VPS stehen aus.

## Historische Bestandsaufnahme vor den Registrierungsmodi – 07.12.2026

`files/routes/auth.py` legt nach Prüfung von Benutzername, Passwortlänge (8 bis 4096 Zeichen) und Passwortbestätigung sofort ein nutzbares Konto mit Passwort-Hash an. Ein CSRF-Token ist erforderlich. Das erste Konto einer leeren Datenbank erhält die Admin-Rolle. Der lokale Quellstand enthält bei der Registrierung weder Einladungsprüfung noch E-Mail-Bestätigung oder ausdrückliche Versuchslimits für Registrierung und Anmeldung. Android öffnet `/register` im Browser und meldet sich nativ über `POST /api/session` an.

Für eine private Instanz sind widerrufbare Einladungen aus der Serververwaltung mit Ablauf und einmaliger Nutzung vorgeschlagen. Einlösung und Kontoeinrichtung sollen in derselben SQLite-Transaktion erfolgen. Bei einer frischen öffentlichen Installation soll die erste Admin-Einrichtung eigens abgesichert werden. Für öffentliche Selbstregistrierung ist die Freischaltung per E-Mail mit einmalig nutzbarem, befristetem Link und Versandlimit eine Option. Fehlversuche sollten bei Web- und Android-Anmeldung begrenzt werden. Neue und geänderte Passwörter sollen bei Anmeldung allein per Passwort mindestens 15 Zeichen haben und gegen eine Sperrliste häufiger oder kompromittierter Passwörter geprüft werden. Bestehende Konten und Sammlungen bleiben bei einer Einführung erhalten. [NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html#passwordver) · [OWASP zur Anmeldung](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html#login-throttling) · [OWASP zur E-Mail-Bestätigung](https://cheatsheetseries.owasp.org/cheatsheets/Email_Validation_and_Verification_Cheat_Sheet.html#email-ownership-verification).

Geprüft wurden der lokale Authentifizierungscode, das Kontomodell, das Webformular und die Android-Einstiegspunkte sowie die genannten Leitlinien. Produktcode, Datenbank und Serverkonfiguration wurden im Rahmen dieser Beratung nicht geändert. Laufzeitprüfungen und Prüfung möglicher zusätzlicher Regeln am VPS standen nicht im Auftrag. Die Entscheidung über den Registrierungsmodus steht aus.

## Lesende VPS-Diagnose der Importe – 06.12.2026

Über die vom Betreiber geöffnete SSH-Verbindung wurden Projektdateien, aufgelöste Compose-Konfiguration, laufende Container-Konfiguration und aktive Caddy-Route verglichen. In `/srv/games_collection/.env` und in `docker compose config` ist `STEAM_WEB_API_KEY` gesetzt. In der Umgebung des laufenden `games_collection`-Containers fehlt er. Der Container war vor dem Änderungszeitpunkt der `.env` erstellt und danach wieder gestartet worden. Bei einem Neustart übernimmt Compose keine geänderten Umgebungsvariablen. [Docker-Dokumentation](https://docs.docker.com/reference/cli/docker/compose/restart/).

`STEAM_PUBLIC_URL`, `PLAYSTATION_CLIENT_ID` und `PLAYSTATION_CLIENT_SECRET` fehlen sowohl in der aufgelösten Compose-Konfiguration als auch im Container. `SESSION_COOKIE_SECURE` ist inaktiv. Die aktive Caddy-Route für `gc.liholab.de` verwendet `games_collection:5000` im gemeinsamen Docker-Netz und hat keine explizite Änderung für `X-Forwarded-Proto`. Dieser Header gehört zum Caddy-Standard. Der App-Port ist auf dem Host nicht veröffentlicht. Der vorhandene Daten-Bind-Mount und die Übereinstimmung von lokalem Image-Tag und laufendem Image wurden geprüft. [Caddy-Dokumentation](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy#defaults).

Die öffentliche API meldet `steam_import=false` und `playstation_import=false`. Auf dem VPS wurde keine Konfiguration geändert und kein Container neu gestartet oder ersetzt. Nach Ergänzung von öffentlicher Steam-URL, sicheren Sitzungscookies und den PSN-Zugangsdaten ist die Neuerstellung nur des App-Containers sowie die Prüfung der Freigaben offen. Authentifizierte Importe wurden nicht ausgelöst.

## Importfreigaben und DLC-Abruf für Android – 06.12.2026

Die lesende Abfrage der öffentlichen Sitzung auf dem Produktionsserver lieferte HTTP 200 über HTTPS und meldete Steam und PlayStation als deaktiviert. `game_addons` war aktiv. Der Betreiber bestätigte danach, dass der Steam-Web-API-Schlüssel und die PlayStation-Zugangsdaten auf dem VPS noch fehlen. Sobald sie eingetragen sind, stehen die erneute Prüfung der Freigaben über HTTPS und persönliche Testimporte aus.

`/api/session` liefert im lokalen Quellstand `playstation_import_blocker` mit `configuration` oder `connection`, wenn der Import gesperrt ist. Import-Routen und Sitzung verwenden dieselbe Prüfung. Direkte HTTPS-Verbindungen, Weiterleitung mit sicheren Cookies, externe HTTP-Anfragen und die lokale Portfreigabe sind in den Tests abgedeckt. 97 Backendtests bestanden. Über die lokale Flask-API wurde mit temporärer Datenbank, Testkonto und Live-IGDB ein manuell erfasster Titel verknüpft und der Besitz von „Phantom Liberty“ gespeichert und wieder entfernt. Der Spieleintrag und das vorhandene Exemplar blieben erhalten. Die Konfiguration und ein persönlicher Import auf dem VPS stehen aus.

## Gemeinsame Versionsnummer – 06.12.2026

Flask liest `APP_VERSION` aus `files/VERSION`. 96 Backendtests bestanden. Renderprüfung mit temporärer Datenbank bestätigte „Web-Version 0.50“ an der regulären Oberfläche und unter `/admin`. Das lokal gebaute Podman-Image wurde isoliert auf Versionswert und aktuelle PlayStation-Vorlage geprüft. Eine Aktualisierung des laufenden Compose-Dienstes steht aus.

## Lokaler Serverstand 0.50 – 06.12.2026

Die befristete Nachimport-Aktion für IGDB-Spielzeiten wurde mit dem Versionssprung aus der Serververwaltung, dem Webmodul und der API entfernt. Gespeicherte Zeitwerte, bestätigte leere Ergebnisse und der bisherige Migrationsbeleg bleiben in SQLite. Die bestehende Abfrage je Titel bleibt verfügbar. PWA-Cache v40.

96 Backendtests in temporärer Python-Umgebung bestanden. Der angepasste Regressionstest prüft die entfernte Admin-Aktion und die Auslieferung vorhandener Daten. Flask rendert „Web-Version 0.50“ unter Info. Syntaxprüfung beider geänderter JavaScript-Dateien und `git diff --check` erfolgreich.

## PlayStation-Eintrag dauerhaft sichtbar – 06.12.2026

96 Backendtests bestanden. Renderprüfung für freigegebene, unkonfigurierte und per externem HTTP aufgerufene Ansicht. Die API weist fehlende Konfiguration und unzulässigen Klartextzugriff weiterhin ab. Service-Worker-Syntax und `git diff --check` geprüft. PWA-Cache v39. Eine Browser-Sichtprüfung steht aus.

## Admin-Control-Panel – lokal umgesetzt am 06.12.2026

Nach Freigabe des Entwurfs führt die Admin-Anmeldung zu `/admin`. Die getrennte Oberfläche bietet Übersicht, Benutzerverwaltung und Wartung in Cinematic Dark und Editorial Shelf. `GET /api/admin/overview` zählt registrierte Konten einschließlich Admins sowie Spiele, Exemplare und Wunschlisteneinträge regulärer Konten. Ein Spiel zählt je Sammlung, auch bei mehreren Exemplaren. Die Benutzerliste zeigt die Spielanzahl je regulärem Konto. Wartung bindet das SQLite-Backup und den bis zum Versionssprung befristeten IGDB-Spielzeitnachtrag ein. PWA-Cache v38.

Admin-Konten sind auch bei direkten HTML- und API-Aufrufen auf Verwaltungs- und Kontoaktionen beschränkt. Reguläre Benutzer können Admin-Konten weder als Freund hinzufügen noch über alte Freigaben abrufen. Verwaltungsrouten schützen Admin-Konten vor Löschungen aus der Benutzerliste. Bei der Selbstlöschung prüft SQLite den Erhalt mindestens eines Admin-Kontos im selben Statement. Die frühere automatische Beförderung des nächsten Benutzers entfällt.

Der Betreiber hat den Verlust der Sammlung des bestehenden Kontos „Admin“ freigegeben. Die SQLite-Startmigration `2026_12_admin_collection` prüft den normalisierten Namen `admin` und die Admin-Rolle zusammen. Sie entfernt dieses Konto betreffende Spielzeilen und deren abhängige Exemplare, Plattformzeilen, DLCs, Cover und Spielzuordnungen zu Steam oder PlayStation per Fremdschlüsselkaskade. Kontodatensätze, andere Sammlungen, Wunschlisten, Freundschaftszeilen, gemeinsame IGDB-Daten und idempotente Schreibbelege bleiben gespeichert. Die Migration und ihr Beleg werden gemeinsam bestätigt oder zurückgesetzt. Alte Server dürfen während der Aktualisierung nicht weiter in diese Datenbank schreiben.

96 Backendtests mit temporären Datenbanken bestanden. Der Migrationstest vergleicht sämtliche Tabellen mit einem Bestand aus vier Konten, prüft den Abbruch mit Rollback und wiederholt den Start. `PRAGMA integrity_check` und `foreign_key_check` waren erfolgreich. Chromium prüfte beide Designs am laufenden Gunicorn bei 320, 390, 736, 992 und 1.366 px. Geprüft wurden die Rollen, Navigation, Änderung und Löschung von Testkonten, direkter Backup-Download samt SQLite-Integrität sowie der Erhalt der beiden anderen Sammlungen. JavaScript-Syntaxprüfung und `git diff --check` erfolgreich. Die lokale Podman-Prüfung war durch das schreibgeschützte Runtime-Verzeichnis blockiert. Produktivbereitstellung steht aus.

## Profilbilder in Web und API – 06.12.2026

Der Server ergänzt `user_avatar` über die vorhandene transaktionale SQLite-Startmigration. Ein Konto speichert entweder eine Vorlagen-ID oder ein quadratisches JPEG mit 256 × 256 Pixeln und ohne Bildmetadaten. Das Standardbild verwendet die Initiale. Konto-Löschung kaskadiert auf den gespeicherten Avatar. `PUT /api/account/avatar` erfordert eine Anmeldung und CSRF-Token. Die Session liefert die aktuelle Auswahl sowie den gemeinsamen Vorlagenkatalog. Eigene Bilddaten werden nur an das Konto und bestätigte Freunde mit `Cache-Control: no-store` ausgeliefert. Ersetzen, Zurücksetzen und Ende der Freundschaft entziehen entsprechend den Zugriff.

93 Backendtests mit temporären Datenbanken bestanden, darunter Vorlagen und Upload, CSRF, Größen- und Typvalidierung, die additive Migration mit bestehenden Spielen sowie Freundschaftszugriff und Konto-Löschung. Chromium prüfte die Einstellungsansicht in beiden Designs bei 320, 390 und 1.366 px einschließlich eines simulierten Speicherfehlers. Freundesliste und freigegebene Sammlung wurden in beiden Designs bei 390 px geprüft. JavaScript-Syntaxprüfung und isolierter Gunicorn-Healthcheck waren erfolgreich. Podman war durch die lokale Namespace-Beschränkung blockiert. Die Prüfung lief mit einem separaten Gunicorn-Prozess und temporären Testkonten.

## Merge der Importfunktionen – 06.12.2026

88 Backendtests auf dem Merge-Commit und 91 im kombinierten Arbeitsbaum mit den lokalen DLC-Änderungen bestanden. Ausgeführt in einer temporären Python-Umgebung mit Projektabhängigkeiten und temporären Testdatenbanken. Podman war wegen einer lokalen Namespace-Beschränkung nicht nutzbar.

## PlayStation-Abschnitt im Web-Spieleditor – 05.12.2026

Freigegebene Gestaltung mit einem Pokal in der Akzentfarbe und zwei horizontalen Linien, die nur mit dem sichtbaren Abschnitt gerendert werden. Firefox prüfte beide Designs mit temporärer SQLite-Datenbank bei 320, 390 und 1.366 px. Die 88 Backendtests im Image, die JavaScript-Syntaxprüfung des Service Workers und `git diff --check` bestanden. Der lokale Compose-Dienst liefert mit Image `a9c222e1fddb` die aktualisierte Gestaltung und Cache v35 aus. Healthcheck erfolgreich.

## Trophäen getrennt vom Bibliotheksimport aktualisieren – 05.12.2026

`POST /api/playstation/trophies/refresh` ruft nur die PSN-Trophäen ab und aktualisiert passende Spiele mit vorhandenen PS4-/PS5-Exemplaren im eigenen Konto. Der Abgleich verwendet zunächst bereits zugeordnete PSN-Trophäenkennungen. Für neue Zuordnungen verlangt er eine eindeutige Titel- und Plattformübereinstimmung. Dubletten oder Zuordnungen zu einem anderen PSN-Konto bekommen keine neuen Trophäendaten. Fehlende oder später bearbeitete Titel werden übersprungen. Die Spielversion bleibt unverändert. Importvorschauen prüfen den Trophäenstand zusätzlich zur Version, damit sie neuere Trophäen nicht überschreiben.

Der Endpoint verwendet den noch gültigen PSN-Zugang einer Vorschau oder einer vorherigen Trophäenaktualisierung. HTTP 428 signalisiert, dass ein Sitzungscode benötigt wird. Die additive Tabelle `play_station_trophy_access` speichert nur den verschlüsselten kurzlebigen Zugriffstoken und seine Gültigkeit. Einzeltrophäen werden bei Änderung des zugehörigen Satzes neu geladen. NPSSO-Codes, Refresh-Tokens und unverschlüsselte Zugriffstoken werden nicht gespeichert.

88 Backendtests im Image `2943038f4719` bestanden. Im Browser wurden Sitzungscode-Anforderung, erneuter Abgleich ohne neuen Code, unveränderte Spieldaten und ausbleibende Importanfragen in beiden Designs bei drei Bildschirmbreiten geprüft. Lokalen Compose-Dienst nach überprüftem SQLite-Snapshot aktualisiert. Der tatsächliche Aufruf für das persönliche PSN-Konto steht aus.

## PSN-Kaufbibliothek und HTTP-400-Fehler – 05.12.2026

Sonys Apollo-GraphQL-Endpunkt verlangt bei der Kaufbibliothek den Header `Apollo-Require-Preflight` für GET-Anfragen ohne Body. Ein funktionaler Vergleich mit einem ungültigen Test-Token reproduzierte HTTP 400 mit einem CSRF-Fehler ohne Header. Mit dem Header antwortete Sonys Authentifizierung erwartungsgemäß mit HTTP 403. Der optionale Profilabruf verwendet nun die im Trophäenprofil bestätigte Konto-ID statt `me`. Logs zeigen den fehlgeschlagenen Abrufschritt ohne Sitzungsdaten. [Community-Implementierung der Kaufbibliothek](https://github.com/tmrp/psn-mcp/blob/main/src/psn/api.ts).

86 Backendtests bestanden, darunter ein Test für Header und Profilpfad. Image `3a61d1683c4d` im lokalen Compose-Dienst gestartet, Healthcheck erfolgreich, die korrigierte Anfrage mit dem ungültigen Test-Token direkt aus dem neuen Container bestätigt. Der anschließende persönliche PSN-Abruf lieferte HTTP 200 und 57 Vorschau-Einträge. Die Anzahl wurde ohne Abruf von Titeln, Kontodaten oder Zugangsdaten in der lokalen Datenbank bestätigt.

## Lokaler PlayStation-Zugang hinter Podman – 05.12.2026

Bei HTTP-Portweiterleitung erschien der Hostzugriff bei Gunicorn mit der Bridge-Adresse. Der ursprüngliche Port bleibt erreichbar und der PlayStation-Import ist über einen zusätzlichen, am Rechner ausschließlich auf Loopback veröffentlichten Listener verfügbar. Die Prüfung verwendet den echten WSGI-Listener-Port. Ein frei gesetzter Host-Header am normalen Port schaltet die Funktion nicht frei. HTTPS bleibt der Zugangsweg für andere Geräte. Im isolierten Podman-Container verifiziert wurden die beiden Ports, der manipulierte Host-Header, der authentifizierte Menüpunkt und der Healthcheck. Die PSN-Clientwerte sind ausschließlich in der privaten lokalen Serverumgebung gesetzt.

## Lokaler Containerstart nach dem PlayStation-Import – 05.12.2026

Der Container `games_collection` im lokalen Podman-Compose-Projekt startete mit Image `fe96fcc452a4` wiederholt neu. Der Absturz war mit einer separaten Container-Datenbank reproduzierbar. Die Anwendung importierte `cryptography.fernet`, während im Image sowohl der Eintrag in `/app/requirements.txt` als auch das installierte Python-Paket fehlten. Im Compose-Buildordner war die Abhängigkeitsliste älter als der auf denselben Inhalt wie im Feature-Worktree aktualisierte Ordner `files/`.

Der Dockerfile importiert die Server-Blueprints jetzt beim Build unter dem späteren Containerbenutzer. Das korrigierte Image `e3dbf415cff9` auf AMD64 enthält `cryptography 51.0.1` und bestand 84 Backendtests im Container. Der separate Gunicorn-Test bestätigte den Healthcheck, die PlayStation-Capability mit Testkonfiguration und SQLite-Integrität. Der lokale Compose-Buildordner erhält dieselben Build-Dateien und einen auf die Anwendung begrenzten Buildkontext über `.dockerignore`.

Vor der Wiederherstellung wurde ein konsistenter SQLite-Snapshot im lokalen Compose-Ordner unter `backups/` angelegt und per Integritätsprüfung bestätigt. Der vorherige lokale Image-Stand bleibt unter `localhost/mehmet-b-90/games_collection:before-ps-import-fix` verfügbar. Der Dienst am Port 7000 wurde mit dem korrigierten lokalen `latest`-Tag wiederhergestellt. Die bestehende Datenbank blieb erhalten und erhielt die additiven PSN-Tabellen. Healthcheck und Anmeldeseite lieferten HTTP 200. Der Container meldete null Neustarts. Diese Compose-Umgebung enthält keine PSN-Clientwerte, daher bleibt der PlayStation-Import dort deaktiviert. Ein Live-Import mit persönlichem PSN-Konto steht aus.

## PlayStation-Import – 05.12.2026

Der Server fragt Kaufbibliothek, Spielhistorie und Trophäen über feste Sony-Endpunkte ab. Nur aktive Kaufberechtigungen ohne Plus-Mitgliedschaft gelten beim Import als digitale Exemplare. IGDB-Abgleich über eindeutige Titel und Plattformen. Vorhandene Zuordnungen zu PSN-Titel-IDs haben Vorrang. Trophäen und gemeldete PSN-Zeit erscheinen ausschließlich in der eigenen Sammlung bei passendem Exemplar. HTTPS ist außerhalb des Loopback-Testbetriebs Voraussetzung. Der NPSSO-Code und der Refresh-Token werden nicht gespeichert. Der kurzfristige Zugriffstoken für einzelne Trophäen liegt verschlüsselt in der kontogebundenen Vorschau und verfällt spätestens nach 30 Minuten.

Die Tabellen `play_station_game` und `play_station_import_preview` werden additiv beim Start angelegt. Übernahme, Spielversion und der Wiederholungsbeleg werden atomar gespeichert. Versionskonflikte machen die gesamte Auswahl rückgängig. Wiederholungen mit identischer Auswahl und denselben Überschreibentscheidungen liefern das frühere Ergebnis innerhalb der Vorschaufrist. Trophäen benötigen eine passende Plattform auch beim späteren Detailabruf.

84 Backendtests mit temporären Datenbanken einschließlich Steam-Regressionstests bestanden. PlayStation-Tests prüften den Tokenfluss mit simulierten Antworten, Ausschluss von Plus-Zugängen, einmalige Übernahme, Zeitkonflikte, CSRF, Benutzertrennung und Trophäenschutz. Firefox prüfte den Web-Import in beiden Designs bei 320, 390 und 1.366 px. IGDB ordnete Horizon Forbidden West (PS5), Ghost of Tsushima (PS4) und Ratchet & Clank: Rift Apart (PS5) live zu. Lokaler Gunicorn-Start, Healthcheck und SQLite-Integrität erfolgreich. Podman konnte auf diesem Host den für den rootless Build nötigen Benutzernamensraum nicht einrichten. Ein Live-Import mit persönlichem PSN-Konto und die Bereitstellung stehen aus.

## Steam-Verknüpfung und Bibliotheksimport – 05.12.2026

Der Server prüft Steam OpenID am festgelegten HTTPS-Endpunkt. Ein serverseitig gespeicherter Einmalwert bindet die Rückkehr an die angemeldete Sitzung, den Benutzer und die signierte Rückkehradresse. Die Android-Browser-Übergabe verlangt zusätzlich dieselbe Anmeldung in Games Collection. Der Gunicorn-Zugriffslog des Docker-Images protokolliert Pfade ohne Query-Parameter. Der Steam-Schlüssel wird nur als Header an Steam gesendet.

`GetOwnedGames` liefert die sichtbare Bibliothek. IGDB gleicht die Steam-App-ID über `external_games` ab. Pro Benutzer ist eine Vorschau für 30 Minuten gültig. Eine neuere Vorschau ersetzt die vorherige. Beim Anlegen werden auch abgelaufene Vorschauen bereinigt, beim Trennen die Vorschau des Kontos. Nach erfolgreicher Übernahme bleiben für die Wiederholungsfrist nur die ausgewählten App-IDs im Beleg. Exemplar, bestehendes Spielzeitfeld, Steam-Zuordnung und Beleg werden gemeinsam gespeichert. Eine seit der Vorschau geänderte Spielversion führt zu HTTP 409 und lässt die gesamte Auswahl unverändert.

Die neuen Backend-Prüfungen decken OpenID-Bindung und Wiederholung, Konto- und CSRF-Trennung, additive SQLite-Tabellen, exakte Wiederholung des Imports, Rollback bei Änderung, fehlende Steam-Spielzeit sowie erneutes Verbinden ab. Live geprüft sind die Schlüsselakzeptanz mit einem synthetischen Profilnamen und die Zuordnung für zwei Steam-App-IDs. Ein authentifizierter Bibliotheksabruf mit einem persönlichen Konto steht aus.

76 Backendtests bestanden. Der lokale Podman-Start bestätigte Gunicorn, Healthcheck, API-Capability, SQLite-Integrität und den Zugriffspfad ohne Query-Parameter im Log. Firefox prüfte Cinematic Dark und Editorial Shelf bei 320, 390 und 1.366 px mit temporärer Datenbank und simulierten Bibliotheksdaten. Geprüft wurden Einzelauswahl, Sammelaktionen, Abbruch, Übernahme von Exemplaren und Spielzeit sowie Trennen der Verbindung. JavaScript-Syntax geprüft. Produktivbereitstellung steht aus.

Beim Folgeauftrag zur Statusregel bestanden 77 Backendtests, darunter neue und bestehende Titel mit positiven, null und fehlenden Minuten. Der Prüffall enthält einen vorhandenen Titel, bei dem sich allein der Status ändert und damit die Spielversion erhöht. Firefox bestätigte bei simulierten Steam-Daten die neue Statusanzeige und Speicherung für beide Designs bei 320, 390 und 1.366 px. JavaScript-Syntax und `git diff --check` erfolgreich.

## Statistik in der Webnavigation – 05.12.2026

Die Textschaltfläche „Statistik“ steht ab 992 px in der horizontalen Leiste beider Designs. Die frühere Aktion in der Cinematic-Seitenleiste entfällt. Der obere Abstand der angehefteten Filterspalte bezieht die Höhe der Navigationsleiste ein. Der vorhandene Bootstrap-Dialog ist auf Mobilgeräten über die untere Navigation erreichbar. PWA-Cache v30.

Firefox mit Gunicorn und temporärer SQLite-Datenbank prüfte beide Designs bei 320, 390, 991, 992 und 1.366 px. Geprüft wurden genau eine sichtbare Statistikaktion, Reihenfolge und Ausrichtung in der Desktop-Leiste, Klick auf die Aktion, Laden der Kennzahlen und des Plattformdiagramms, Tab-Reihenfolge, Schließen per Escape, Fokusrückgabe und Aufruf aus Entdecken und Freunde. In Cinematic Dark blieb die Filterspalte beim Scrollen unter der Navigation. Screenshots der Desktop- und Mobilansicht wurden gesichtet. Die Tastaturaktivierung per Enter blieb im Headless-Test offen. Dieselbe Eingabesimulation löste auch bei einer separaten nativen Testschaltfläche keinen Klick aus. Der Service Worker legte v30 an. Alle 72 Backendtests, `node --check files/static/service-worker.js` und `git diff --check` waren erfolgreich.

## Einheitliche Spielinformationen im mobilen Web – 05.12.2026

Unter 992 px stehen Spieldaten, IGDB-Spielzeit und „Mein Besitz“ direkt untereinander. Status, eigene Spielzeit und Bewertung kommen nach Besitz und gegebenenfalls DLCs. Im Desktoplayout stehen diese Formularfelder weiterhin links. Die Formularabschnitte wechseln gemeinsam mit dem Layout ihre Reihenfolge im Dokument, damit die Tab-Reihenfolge der Ansicht folgt. PWA-Cache v29.

Chromium prüfte beide Designs bei 320, 390, 680, 768, 991, 992 und 1.366 px mit einer temporären SQLite-Datenbank. Geprüft wurden Abschnittsposition und Tab-Reihenfolge, der Erhalt von Wert und Fokus beim Wechsel der Fensterbreite, gespeicherte und bestätigte leere IGDB-Richtwerte, ein Titel ohne IGDB-Zuordnung und der Einstieg über einen simulierten IGDB-Suchtreffer. Desktop- und Mobilansicht in beiden Designs gesichtet. Alle 72 Backendtests, JavaScript-Syntaxprüfung und `git diff --check` erfolgreich.

## DLC-Katalog und Besitz im Web – 05.12.2026

`GET /api/igdb/addons/<igdb_id>` lädt nach Anmeldung die verknüpften DLCs und Erweiterungen. Der Server speichert bestätigte Listen einschließlich leerer Listen und erneuert sie bei Bedarf nach 24 Stunden. Bei vorübergehender IGDB-Störung verwendet er einen vorhandenen Katalog. Frühere bestätigte Verknüpfungen bleiben gespeichert, damit bereits ausgewählte DLCs bearbeitbar bleiben und wartende Offline-Änderungen anwendbar sind.

Die transaktionale SQLite-Startmigration legt zwei zusätzliche Tabellen an. `owned_addon_ids` nimmt nur eindeutige positive IGDB-IDs an, die der Server für das Hauptspiel kennt. Ein fehlendes Feld behält den Bestand, eine leere Liste entfernt die Häkchen. Titelwechsel mit gespeichertem Besitz erfordert eine explizite neue Auswahl. Versionsprüfung, Idempotenz, Kontentrennung und Löschkaskade gelten auch für DLC-Änderungen. Die Freunde-API gibt den DLC-Besitz nicht aus.

72 Backendtests bestanden. Geprüft wurden additive und wiederholte Migration, SQLite-Integrität, IGDB-Katalog mit Ausfall und bestätigter Leermeldung, verzögerte Änderungen, Validierung, Versionskonflikt, erfolgreiche Wiederholung, Rollback und Kontentrennung. Gunicorn mit einer temporären Datenbank lieferte einen erfolgreichen Healthcheck und für „The Witcher 3: Wild Hunt“ alle acht live gelieferten IGDB-Einträge. Chromium prüfte beide Designs bei 320, 390, 768, 992 und 1.366 px einschließlich Zeilenklick, Tastatur, Speichern, Abbrechen, Wiederöffnen, Entfernen, leerer Liste und Fehlerwiederholung. Mobiles Hinzufügen über die Live-IGDB-Suche und bestätigter Wechsel des IGDB-Titels funktionierten. Nach einem HTTP-409-Konflikt blieb der Editor mit Auswahl offen. Im Browser ersetzte PWA-Cache v28 seinen Vorgänger und speicherte das DLC-Modul. Die produktive Bereitstellung steht aus.

## Anordnung der IGDB-Spielzeiten im Web – 21.11.2026

Die IGDB-Spielzeitbox folgt im Template und im CSS-Raster direkt auf die Metadatenbox. Chromium bestätigte die Reihenfolge in beiden Designs bei 320, 390 und 1366 px. Bei gespeicherten Werten und beim Hinweis auf fehlende IGDB-Zeiten stehen beide Boxen sauber untereinander. Der Einstieg über die IGDB-Suche funktioniert weiterhin. PWA-Cache v27. 69 Backendtests, Syntaxprüfung des Service Workers und `git diff --check` erfolgreich.

## Befristeter IGDB-Spielzeitimport – 21.11.2026

Die vorhandene Startmigration legt die zusätzliche Tabelle `igdb_playtime` an. Sie ergänzt die Sammlung per IGDB-ID um gespeicherte Sekundenwerte, einschließlich bestätigter leerer Antworten. Der Import verarbeitet ausschließlich noch ungeprüfte IDs in Gruppen von höchstens 50. Erfolgreiche Gruppen werden sofort gespeichert. Nach der letzten Gruppe verhindert ein dauerhafter Migrationsbeleg weitere Importläufe. Login, Admin-Rechte und CSRF sind erforderlich. Die Serverversion 0.12 begrenzt UI und API des Imports.

69 Backendtests bestanden. Geprüft wurden ein Start mit älterer SQLite-Datenbank, mehrere Konten mit gleicher IGDB-ID, fortsetzbare Teilimporte, fehlende Richtwerte, unveränderte Spielversionen und eigene Zeiten sowie der Wegfall des Imports bei Versionswechsel. Der Live-Import von zwei Titeln mit vorhandenen IGDB-Daten funktionierte in einer separaten temporären Datenbank. Lokales Podman-Testimage gebaut und isoliert mit Gunicorn, `/health` und neuer SQLite-Tabelle geprüft.

Chromium prüfte beide Designs bei 320 und 1366 px sowie Editorial Shelf bei 390 px. Die Prüfung umfasste den Admin-Import im Browser, Anzeige aus gespeicherten Daten ohne neuen Abruf, leere IGDB-Spielzeiten, manuelle Titel und neue Suchtreffer. PWA-Cache v26. JavaScript-Syntax und `git diff --check` geprüft.

## Lokale Version 0.12 – 21.11.2026

Flask rendert im Info-Reiter „Web-Version 0.12“. Alle 67 Backendtests bestanden im vorhandenen Podman-Image mit aktuellem Quellcode, temporären Datenbanken und deaktiviertem Netzwerk.

## Spielzeit in Web und API – 21.11.2026

Historischer Stand vor dem dauerhaft gespeicherten IGDB-Abruf.

`GET /api/igdb/playtime/<igdb_id>` liest nach Anmeldung die drei verfügbaren Durchschnittswerte von `game_time_to_beats`. Der Server cached Treffer und fehlende Werte bis zu 24 Stunden. Der Aufruf erfolgt beim Öffnen des Editors und nach Auswahl eines IGDB-Titels. Die Spielverwaltung kann auch bei einem Fehler von IGDB gespeichert werden.

Die Startmigration ergänzt `game.playtime_minutes` transaktional in SQLite. API-Prüfungen decken zulässige Werte, Statuswechsel, Löschen einer Zeitangabe, Optimistic Locking, idempotente Wiederholung und die Trennung von der Freundeansicht ab. 67 Backendtests mit temporären Datenbanken bestanden, einschließlich wiederholter Migration und SQLite-Integritätsprüfung. Live-Abruf von „The Witcher 3: Wild Hunt“ über die lokale API erfolgreich. Das lokale Podman-Testimage lieferte unter Gunicorn einen erfolgreichen Healthcheck und meldete `game_playtime` in der Sitzung.

Chromium prüfte mit Testdaten beide Designs bei 320 und 1366 px. Die Prüfung umfasste vorhandene und neu ausgewählte IGDB-Titel, teilweise oder vollständig fehlende Richtwerte, Minutengrenze, Speicherung, Leeren der eigenen Zeit und Erhalt nach Statuswechsel. PWA-Cache v22, JavaScript-Syntax und `git diff --check` geprüft. Produktivmigration steht aus.

## Web-Quellcode und PWA-Cache – 21.11.2026

Chromium prüfte mit temporärer Datenbank bei 320 und 1366 px beide Designs, Titelpositionen, Besitzplattformen als Text, Exemplarzahlen, Textfilter und das Öffnen des Spieleeditors per Tastatur. In einem separaten Browserkontext installierte der Service Worker Cache v19, löschte den vorbereiteten v15-Cache samt Plattformbild und lieferte die Offline-Hinweisseite aus. Das App-Icon lag im neuen Cache. Alle sieben früheren Logo-URLs lieferten HTTP 404. Alle 64 Backendtests bestanden. Die JavaScript-Syntaxprüfung und `git diff --check` waren erfolgreich. Kein Container- oder Android-Build für diese Web-Bereinigung.

## Lokale Web-Version 0.11 – 10.11.2026

Der Info-Reiter rendert im angemeldeten Flask-Testclient „Web-Version 0.11“ aus `APP_VERSION`. Alle 63 Backendtests mit temporären Datenbanken bestanden.

## Info-Reiter in den Web-Einstellungen – 10.11.2026

Der fünfte Reiter liest die Web-Version aus `APP_VERSION` und zeigt die Projektangaben ohne zusätzlichen API-Aufruf. Firefox am lokalen Gunicorn-Testserver mit temporärer Datenbank geprüft. Beide Designs bei 320 und 1200 px visuell geprüft, einschließlich zweizeiliger Reiter bei schmaler Breite. Tastaturwechsel, Linkziele, ausgeblendete Speicheraktionen und Erhalt des Kontodatenentwurfs erfolgreich geprüft. PWA-Cache v15. 63 Backendtests bestanden.

## Exemplare und datenerhaltende Migration – 10.11.2026

- Atomare SQLite-Startmigration mit Schreibsperre: fehlende additive Tabellen anlegen, aus jeder alten Plattformzuordnung ein Exemplar mit altem Format/leerem Ausgabefeld erzeugen, Marker gemeinsam committen. Kein Umbau/Löschen bestehender Tabellen. Wiederholte Starts übernehmen nichts doppelt; Fehler rollen Schemaanlage und Backfill zurück. API validiert höchstens 100 Exemplare, erlaubte Plattformen/Formate, Ausgabe bis 80 Zeichen sowie exakte Felder. Spielversion und Idempotenzbeleg schützen die gemeinsame Mutation.
- Bisherige Besitzfelder bleiben abgeleitete Projektion. Neue Anfragen senden ausschließlich `copies`; alte Besitzschreibvorgänge werden bei nicht verlustfrei darstellbaren Exemplaren mit 409 zurückgewiesen. Reine Statusänderungen bleiben möglich. Session-Capability `game_copies`; Freundezugriff weiterhin nur nach Annahme. Keine produktive Datenbank angefasst.
- **63 Backendtests bestanden**, isoliert im lokalen Container mit temporären Datenbanken. Vollständiger Vergleich vorhandener Tabellen inklusive Cover, Freunde, Defaults und Vorgangsbelege vor/nach Migration; Wiederholung, parallele Starts, erzwungener Rollback, Datenintegrität, Versionierung, Validierung, Kontentrennung, Löschkaskade und idempotente Wiederholung geprüft.
- Lokales Image `localhost/games_collection:copies-test` gebaut. Testdatenbank mit altem lokalen 0.10-Image erzeugt, zweimal mit neuem Image geöffnet: alte Tabellen unverändert, erwartete Exemplare, ein Marker, Integritäts-/Fremdschlüsselprüfung erfolgreich. Separater Gunicorn-Testserver mit aktuellen Quelldateien und rein lokalen Testkonten für echte Firefox-Speicherung/Neuladen, kombinierte Filter und 409-Erhalt des Editors. Sichtprüfung beider Designs bei Desktop/Mobil bis 320 px; ES-Module syntaktisch geprüft.
- Zusätzlicher Gunicorn-Start des fertigen Testimages mit migrierter Testdatenbank erfolgreich, `/health` und Session-Capability `game_copies` geprüft. Die vorübergehende Blockade durch das Nutzungslimit der automatischen Freigabeprüfung war beim erneuten genehmigten Lauf behoben. Lastprüfung mit großer Datenbank und produktive Migration nicht durchgeführt. Kein Commit/Push/Deployment. Update- und Rollbackweg: [Exemplare](docs/EXEMPLARE.md).


## Standardwerte – Prüfung 06.11.2026

Kontoweite Defaults in zusätzlicher Tabelle `user_game_defaults`; vollständige validierte Ersetzung über Login-/CSRF-geschütztes PUT, GET/Session nur eigene Werte und `no-store`. Bestehende Spieledaten bleiben unverändert. Beim Start ergänzt `create_all()` ausschließlich die fehlende Tabelle; keine Spaltenmigration erforderlich. Expliziter Updateweg in README.

58 Backendtests mit aktuellem Quellcode im vorhandenen Podman-Testimage bestanden, Netzwerk deaktiviert und nur temporäre DBs. Neue Tests prüfen fehlende Tabelle mit bestehenden Benutzern/Spielen, identische Spielantwort nach Anlage/Speicherung, Kontentrennung, CSRF/Authentifizierung, ungültige Typen/Werte/Felder, Rollback und Löschkaskade. JS-Syntax geprüft. Browser-/Lastprüfung und neues Image stehen aus; kein Produktivdeployment.

## Serververwaltung und Datenbank-Backup – 06.11.2026

- Betreiber bestätigt produktiven VPS-Betrieb mit registrierten Konten und gepflegten Sammlungen. Datenbankkompatibilität und datenerhaltende künftige Migrationen sind jetzt ausdrücklich verbindlich in `AGENTS.md` festgehalten. Kein Zugriff auf den VPS oder dessen Datenbank erfolgt.
- Web-Zugang „Serververwaltung“ bündelt Datenbank-Backup und bestehende Benutzerverwaltung in erweiterbaren Abschnitten. Benutzerliste lädt unabhängig vom Backup; Fehler bleiben im Dialog sichtbar. Eingaben umbrechen auf kleinen Displays, Beschriftungen für assistive Technik ergänzt, Modalinstanz wird wiederverwendet. PWA-Cache v8.
- Neuer `POST /api/admin/backup`: Login, Adminprüfung und bestehender CSRF-Schutz; SQLite-Online-Backup über separate Verbindung, einschließlich committeter WAL-Daten. Download als datierte eigenständige `.db` mit UTC-Zeit und `no-store`; temporäre Dateien werden geschlossen/entfernt. Zeitlimit für die Snapshot-Erstellung 20 Sekunden. Alle Tabellen einschließlich Cover und Vorgangsbelegen werden gesichert; Serverkonfiguration/Secrets außerhalb der DB sind nicht enthalten. Kein Schemaumbau oder Versionswechsel.
- Verifiziert: 55 Backendtests im vorhandenen lokalen Podman-Testimage mit aktuellem Quellcode, ohne Netzwerk und ausschließlich temporären Testdatenbanken bestanden. Neue Prüfungen: Login/Admin/CSRF, verborgene Adminansicht für normale Benutzer, eigenständig geöffneter Snapshot mit vollständigem SQL-Dump-Vergleich, Integritäts-/Fremdschlüsselprüfung, weitere Schreibbarkeit und verständlicher Fehler bei fehlgeschlagener temporärer Dateiablage. `git diff --check` ohne Befunde.
- Offen: Browser-Sichtprüfung beider Designs und Größen, Download mit realem Browser, Lastprüfung großer produktiver Datenbanken. Lokale Python-Umgebung hatte kein Flask; deshalb Containerprüfung. JavaScript-Syntaxprüfung per `node` nicht möglich, da nicht im PATH. Kein Commit/Push, Release oder Produktivdeployment. Wiederherstellungsablauf siehe [Serverbetrieb](docs/SERVER_BETRIEB.md#datenbank-sichern-und-wiederherstellen).

## Podman-Startprüfung für Server/Web 0.10 – 06.11.2026

- Auf die Betreibermeldung zum fehlenden Modul `PIL` folgte ein frischer Podman-Build im Docker-Format als `localhost/games-collection:0.10-pillow-check` (AMD64). Im daraus gestarteten Container ließ sich Pillow 12.3.0 importieren. Gunicorn startete und `/health` lieferte HTTP 200 mit `{"status":"ok"}`. Alle 52 Backendtests bestanden im Image mit temporären Testdatenbanken.
- Der Testcontainer lief ohne externes Netzwerk oder Host-Datenmount und wurde danach entfernt. Die Compose-Neuerstellung des Betreibercontainers wurde nicht ausgeführt. Das veröffentlichte Image wurde nicht geändert.

## Lokale Server-/Web-Version 0.10 – 06.11.2026

- `APP_VERSION` im lokalen Arbeitsstand auf 0.10 erhöht. Flask-Konfiguration mit temporärer Datenbank geprüft, 52 Backendtests bestanden. Das aktualisierte Docker-Image und Deployment stehen separat aus.

## Eigene Cover – 06.11.2026

- `game_cover` ergänzt das Schema ohne Spaltenumbau. In Sammlung und Freigaben enthält JSON nur die Bildadresse. Der JPEG-Abruf prüft Eigentum oder bestätigte Freundschaft und setzt `no-store`. PNG/JPEG/WebP aus dem Web werden im Browser verkleinert. Der Server validiert JPEG-Daten mit Pillow (maximal 800 Pixel Kantenlänge, 384 KiB Eingabedaten) und kodiert sie ohne Metadaten neu. POST/PUT für Spiele erlauben 600 KiB JSON einschließlich Cover. Die übrigen Routen behalten das Standardlimit von 64 KiB.
- 52 Backendtests mit temporären Datenbanken bestanden. Die neuen Prüfungen decken CSRF, Idempotenz, Kompatibilität mit bisherigen Änderungen, Versionskonflikt, Ersatz/Entfernung und Zugriffsende ab. Firefox prüfte Upload und Standardcover am lokalen Gunicorn mit beiden Designs bei 360 und 1240 px. Der Test blendete externe Bootstrap-/Chart-Ressourcen aus und öffnete den Dialog im Testskript. Kein neues Docker-Image gebaut.

## Server/Web 0.9 veröffentlicht – 02.11.2026

- Abschluss verifiziert: [Games Collection v0.9](https://github.com/mehmet-b-90/games_collection/releases/tag/server-v0.9) veröffentlicht, kein Draft/Prerelease, Label Latest. Betreiberbeschreibung und Screenshots erhalten; H1/Abschnitt „Neue Funktion“, technische Voraussetzungen/Prüfungen und bestätigten Image-Digest ergänzt. Tag `server-v0.9` unverändert am Produktcommit `941f3b0e36b72c63f63b49b2d117d87433ce0f46`.
- [main-Workflow 41491242668](https://github.com/mehmet-b-90/games_collection/actions/runs/41491242668) erfolgreich. Im [versionierten Wiederholungslauf 41491601310](https://github.com/mehmet-b-90/games_collection/actions/runs/41491601310) ist der Buildjob erfolgreich: Backendtests, Containerstart/Healthcheck, AMD64-/ARM64-Veröffentlichung. Der nachgeschaltete Notes-Schritt bestätigte laut Log um 17:31:26 UTC den Erhalt des vorhandenen Releases und beendete sein Skript erfolgreich; nach der Runner-Bereinigung blieb der Jobstatus hängen und wurde um 17:36:35 UTC als `cancelled` abgeschlossen. Der Gesamtlauf ist deshalb nicht als vollständig erfolgreich bezeichnet; veröffentlichte Images und gespeicherte Notes direkt verifiziert. Ursache des Runner-Abschlussproblems nicht bestätigt. Neuer Wiederholungsweg im Workflow-Commit `9630b82e78b4e918ffd6646ef7cf4deead94d35d`; der ursprüngliche fehlgeschlagene Taglauf bleibt als Historie erhalten.
- GHCR direkt verifiziert: Image **`:0.9`** mit Digest **`sha256:313a44b02938f4cccfe1c69480e5963f0635861503178df0f2e537bbd925b42c`**; **`:latest`** mit Digest **`sha256:a61120ffe561fe228e8ce3c2f64158a0dbf285f6c314756d360147a9e9cb8840`**. Beide Manifeste enthalten `linux/amd64` und `linux/arm64`. Die Digests unterscheiden sich: 0.9 baut den unveränderten Tag, latest den Workflow-/Dokumentationscommit. `git diff` für `files/`, Dockerfile, requirements.txt und .dockerignore zwischen beiden Quellcommits ist leer; Produktcode identisch.
- Kein laufender Produktivcontainer ersetzt und kein Play-/APK-Upload. Android weiterhin lokaler Quellstand 0.9 / Code 8, veröffentlichte APK 0.8.1 / Code 6; Android-Releasetitel 0.9 und leeres Beschreibungsfeld für den Betreiber offen gehalten. Geräte-/Lifecycle-Prüfung bleibt ausstehend. Abschlussdokumentation separat nach `main` übertragen, keine vorhandenen Versionstags verschoben.

## Server v0.9 finalisieren – 02.11.2026

- Betreiber hat Release `server-v0.9` bereits mit eigener Beschreibung und Screenshots veröffentlicht und beauftragt die restliche Serverfinalisierung; anschließend soll die Android-Beschreibung offen bleiben. Bestehender Server-Tag bleibt unverändert am Quellcommit `941f3b0e36b72c63f63b49b2d117d87433ce0f46`. GitHub-Release als Latest bestätigt. Betreibertext gespeichert und unter `release-notes/server-0.9.md` mit H1/Abschnitt „Neue Funktion“ und technischen Voraussetzungen/Prüfungen gesichert.
- Tag-Workflow `41490390499` scheiterte vor dem Build, weil die Notes-Datei im bereits getaggten Stand fehlt. Erfolgreicher main-Lauf `41486800335` enthält bereits denselben Produktstand. Neuer optionaler Workflow-Dispatch-Parameter `release_version` baut ausdrücklich den bestehenden unveränderten Server-Tag; versioniertes Image erhält die tatsächliche Quellcommit-ID, `latest` bleibt dem normalen main-Lauf vorbehalten. Bereits veröffentlichte Notes werden vom Wiederholungslauf nicht überschrieben. Keine Tagverschiebung und kein Produktivdeployment.
- Workflowprüfung: YAML erfolgreich geparst, alle Shellblöcke mit `bash -n` geprüft; sechs isolierte Auswahlfälle (bestehender/fehlender/falscher Tag, ungültige Version, normaler main- und Taglauf) bestanden. `git diff --check` ohne Befunde. Imageveröffentlichung und Digest noch zu bestätigen. Android 0.9 / Code 8 bleibt bisher unveröffentlicht; APK-/Play-Veröffentlichung noch nicht Teil dieses Serverabschlusses.

## Versionsbezeichnung auf 0.9 korrigiert – 02.11.2026

- Verifiziert: Server-Import meldet `APP_VERSION = 0.9` im vorhandenen Container ohne Netzwerk. Android-Release-Prüfung erfolgreich (63 Tasks, 17 ausgeführt / 46 aktuell); Unit-Tests UP-TO-DATE, vorhandene Berichte mit 39 erfolgreichen Tests, Lint 0 Befunde. APK-v2-Signatur gültig; `aapt` bestätigt **0.9 / Code 8**. Bekannte SDK-XML-/Gradle-9-Hinweise bleiben. Beide offenen Releaseformulartitel auf 0.9 korrigiert, leere Beschreibungen erhalten. Korrektur wird im bestehenden Commit-/Push-Auftrag nach `main` übertragen; keine neue Geräte-/Sichtprüfung oder Releaseveröffentlichung.
- Betreiberkorrektur: Server/Web und Android heißen **0.9**, nicht 9.0. `APP_VERSION` und `versionName` sowie aktuelle READMEs, AGENTS.md und Freundschaftsdokumentation abgeglichen. Android-`versionCode` bleibt **8**, da dieser Stand noch nicht als installierbares Release veröffentlicht wurde.
- Frühere datierte Angaben zu 9.0 darunter dokumentieren den damaligen Prüf-/Übertragungsstand und sind als aktuelle Versionsbezeichnung überholt. Neue lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.9-release.apk`. Vorgesehene Tags: `server-v0.9` und `android-v0.9`; keine Tags/Veröffentlichungen durch diese Korrektur. Beschreibungen bleiben dem Betreiber vorbehalten.

## Kennzahlen im Web-Statistikdialog – 02.11.2026

- Folgeauftrag umgesetzt: drei kompakte Karten „Spiele“, „Ø Bewertung“, „Plattformen“ direkt unter dem Statistikdialogkopf und oberhalb der Diagramme, entsprechend der Pfeilmarkierung und Android-Vorlage. In beiden Designs mobil nebeneinander, ebenfalls im Desktopdialog vorhanden. Die mobile Sammlung bleibt ohne Kennzahlen.
- Vorhandene serverseitige `summary` wiederverwendet: gesamte eigene Sammlung unabhängig von Filtern, Durchschnitt ausschließlich persönlicher vorhandener Bewertungen (0 zählt mit), eindeutige Besitzplattformen. Ohne Bewertungen „–“. Bestehende Neuladung nach Speichern/Löschen aktualisiert auch diese Werte; keine neue Datenberechnung oder API. Separate `.stats-summary` verhindert die bisherige Editorial-Ausblendung von `.summary-grid`; gemeinsame Kartenstile weiterverwendet. PWA-Cache v6.
- Verifiziert: isolierte Browservorschau mit aktuellem CSS/Statistik-Templateausschnitt und künstlichen Werten 3 / – / 1; Diagramm durch statischen Platzhalter ersetzt. Beide Designs bei 360 px sowie Cinematic bei 390 px visuell geprüft; DOM bestätigt Karten vor Diagrammen auch bei 320/768/1024 px. Cinematic bei 320 px: drei Karten auf derselben Zeile, kein Kartenüberlauf; Editorial-Kennzahlen sichtbar. `git diff --check` ohne Befunde. Kein vollständiger Flask-/Chart.js-End-to-End-Test oder echtes Smartphone; Backend-/Androidcode unverändert, keine neuen Tests/Builds. Vorhandene lokale Änderungen erhalten, kein Commit/Push/Release/Deployment.


## Mobile Sammlungsansicht – 02.11.2026

Mobile Webansicht in beiden Designs an die kompakte Android-Sammlung angeglichen: unter 992 px kein großer Sammlungskopf mit Spielanzahl/Kennzahlen und keine Schnellfilter; Beginn mit Spieleübersicht und Sortierung. Statistik-/Filterzugänge bleiben bestehen, Desktop unverändert. CSS-Anpassung und PWA-Cache v5; kein Serververtrag oder Datenbankschema geändert.

Isolierte Layoutvorschau aus aktuellem CSS und Templateausschnitt: beide Designs bei 390 px visuell geprüft; Zugänglichkeitsbaum bei 390/768 und 992/1440 px auf mobile Ausblendung bzw. erhaltene Desktopbereiche geprüft. Kein vollständiger App-Funktionstest oder echtes Smartphone; Backend-/Androidtests für diese CSS-Änderung nicht erneut ausgeführt. `git diff --check` ohne Befunde. Keine Veröffentlichung.


## Server/Web-Version 9.0 vorbereitet – 02.11.2026

- Expliziter gemeinsamer Versionsauftrag: zentrale `APP_VERSION` von 0.8.1 auf **9.0** gesetzt. Keine weitere Schema-/API-Vertragsänderung durch diesen Versionsschritt; API-Version weiterhin 1. Die lokalen Freundschaftsänderungen bleiben enthalten.
- Aktuellen Quellcode im vorhandenen lokalen Image `localhost/gamescollection_games_collection:latest` ohne Netzwerk und mit temporärer Datenbank gestartet. App-Konfiguration 9.0, Sessionantwort HTTP 200 und API-Version 1 bestätigt. Das ältere lokale Testimage 0.8.1 fehlt inzwischen; nach fehlgeschlagenem Erstversuch vorhandenes Image explizit ohne Pull verwendet.
- Keine erneute vollständige Backendtestsuite für die reine Versionsänderung, letzter vollständiger Freundschaftslauf vom 01.11.: 51 Tests erfolgreich. Kein neues Image, Release, Commit/Push oder Produktivdeployment. Veröffentlichter Server weiterhin 0.8.1; aktuelle Dokumentation und Versionsangaben unterscheiden lokalen und veröffentlichten Stand.

## Freundschaften: lokaler Prüfstand – 01.11.2026

- Gegenseitiger Lesezugriff auf Sammlungen über bestätigte Freundschaften umgesetzt; ausschließlich genaue Benutzernamen, keine Kontoliste für Nicht-Admins. `friendship` wird additiv angelegt; kanonisches eindeutiges Paar, Status-/Absender-Constraints, Indizes und Konto-Löschkaskaden. Bedingte Mutation verhindert Wiederbeleben zwischenzeitlich entfernter/ersetzter Anfragen. Login-/CSRF-/Eigentumsprüfungen bleiben erhalten.
- **51 Backendtests bestanden**, mit aktuellem Quellcode im vorhandenen lokalen Image 0.8.1, ohne Netzwerk und nur temporären Datenbanken. Neue Tests decken Zustimmung, Anfrage-/Freundschaftsentfernung, Rechteentzug, Fremdzugriff und fremde Schreibversuche, CSRF, Eingabeprüfung, gleichzeitige Gegenanfragen, additive Tabelle und Kontolöschung ab. Keine echte Datenbank verändert.
- Browserprüfung beider Designs, Desktop und 390 px; Sammlung, Suche, Annahme, verständliche Fehler und mobiler Profilzugang. Gunicorn-Vorschau mit künstlichen Konten gestartet und Healthcheck erfolgreich; Details zu Read-only-Steuerverzeichnis und korrigierten gemeinsamen SELinux-Mountlabels im aktuellen `PROJECT_CONTEXT.md`. Kein neues Image gebaut, kein Produktivcontainer ersetzt.
- Vertrag/Betrieb/Grenzen: `docs/FRIENDS.md`. Kein Release, Versionswechsel, Commit oder Push. Offen: reale Geräte/Nutzer, Last, große Sammlungen, Pagination, Anfragelimits und Blockierfunktion. Bereits angezeigte Daten sind nicht zurückrufbar; keine Echtzeitaktualisierung.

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

## IGDB-Titeltypfilter im Web – Dokumentationsabgleich 31.10.2026

- Umsetzung vom 30.10.2026: `POST /api/search` akzeptiert optional `game_type` als Ganzzahl 0–14 oder `null`; alle anderen Typen werden vor dem IGDB-Aufruf mit HTTP 400 abgewiesen. Fehlendes Feld bleibt für bestehende Clients kompatibel. Gemeinsame Typzuordnung in `files/igdb.py` für Template und Validierung; keine Datenbankänderung.
- Titeltyp wird mit Release-Jahr bzw. numerischer IGDB-ID vor dem Trefferlimit kombiniert. ES-Modul löst bei Auswahlwechsel die vorhandene verzögerte, abbrechbare Suche aus. UI unter dem Release-Jahr, beide Designs; reiner Suchfilter, kein gespeichertes Spielmerkmal.
- Bereits ausgeführte Prüfungen: 46 Backendtests bestanden; JavaScript-Syntax und Node-Verhaltenscheck erfolgreich; lokale Browser-Vorschau in beiden Designs auf Desktop und bei 390 × 844 geprüft. Keine zusätzliche Prüfung durch diesen Dokumentationsabgleich, kein Dockerbuild und kein Produktivdeployment. Details zu Grenzen und Live-IGDB-Abgleich: `PROJECT_CONTEXT.md`, Abschnitte vom 30.10.2026.

## Versionsstand 0.8.1 vorbereitet – 31.10.2026

- Expliziter Auftrag: Versionszahlen für Android und Web/Server auf **0.8.1** setzen. Android `versionName '0.8.1'`, `versionCode 6` (zuvor 0.8 / Code 5). Für Web/Server erstmals zentrale Produktversionskonstante `APP_VERSION = '0.8.1'` in `files/config.py` ergänzt und in die Flask-Konfiguration übernommen. API-Protokollversion 1 unverändert; die neue Konstante ersetzt keine Release-Tags oder Image-Tags.
- READMEs und AGENTS.md unterscheiden den lokalen Quellstand von veröffentlichten Artefakten. Lokale Build-/Installationspfade auf 0.8.1 aktualisiert; bestehende GitHub-Downloadlinks, Tags und Image-Beispiele bleiben bei der tatsächlich veröffentlichten 0.8. Play bleibt separat bei 0.7 / Code 4. Keine neuen Release-Notes-Dateien angelegt, da nur die Versionsanpassung beauftragt ist; eine neue Server-Notes-Datei würde beim späteren Main-Push eine Veröffentlichung anfordern.
- Verifiziert: 46 Backendtests erneut erfolgreich in isolierter Python-3.12-Umgebung mit temporärer Testdatenbank; Flask-Konfiguration zeigt 0.8.1. Android `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich (63 Tasks, 17 ausgeführt, 46 aktuell); Unit-Test-Task UP-TO-DATE, kein erzwungener Neulauf der zuvor 35 erfolgreichen Tests. Lint 0 Befunde. APK-v2-Signatur gültig; `aapt` bestätigt 0.8.1 / Code 6. Bekannte SDK-XML-/Gradle-9-/Flask-Login-Hinweise bleiben. `git diff --check` ohne Befunde.
- Lokale signierte Prüf-APK: `android/app/build/outputs/apk/release/Games-Collection-0.8.1-release.apk`. Keine neue Geräteprüfung, Installation, Containerprüfung oder Veröffentlichung; kein Commit, Push, Tag, GitHub-Upload oder Play-Upload. Bestehende lokale Titeltypfilter- und Dokumentationsänderungen erhalten.

## PopScore-Erweiterung – Prüfung 24.10.2026

- `files/popscore.py` und `GET /api/discover`: Anmeldung erforderlich; keine Konto-/Sammlungsdaten im geteilten Feed. Unbekannte Queryparameter abgewiesen, HTTP-Antworten `no-store`. Daten ausschließlich von festen IGDB-Endpunkten, keine übergebenen Suchstrings/URLs. 100 Popularitäts-IDs nach IGDB Visits, Detailreihenfolge danach wiederhergestellt; doppelte IDs entfernt. Alterseinstufung USK vor PEGI. IGDB-Bewertung getrennt von persönlicher Bewertung.
- Cache pro Flask-App/Gunicorn-Worker mit Lock: 24 Stunden, bei Upstreamfehlern gekennzeichnete Fallbackdaten höchstens sieben Tage, Wiederholungsbremse 60 Sekunden. Twitch-Konfigurationswechsel invalidiert den Cache. Cache ist nicht persistent; erster Abruf nach Prozessneustart braucht IGDB. Multiworker würden jeweils einen eigenen Cache besitzen (bestehender Container: ein Worker).
- **44 Backendtests erfolgreich** im vorhandenen Image `:0.7` unter Podman, ohne Netzwerk, mit aktuellem `files/` und `tests/` lesend eingebunden und temporärer Testdatenbank. Neue Tests decken Authentifizierung, keine Sammlungsmutation, Reihenfolge, Cachekopien, parallele Abrufe, leere Antworten, Fehler-Backoff, abgelaufenen Fallback, Konfigurationswechsel und ungültige IDs ab.
- Separater Gunicorn-Vorschaucontainer mit temporärer SQLite-Datenbank und localhost-Port: Start und Live-IGDB-Abruf (100 Titel) erfolgreich. Zugangswerte aus lokaler ignorierter `.env`, nicht ausgegeben/dokumentiert. Vorübergehender Fehler beim erneuten Anlegen desselben Vorschaukontos im Testskript behoben; keine Produktdaten betroffen. Kein neues Image gebaut, kein laufendes Deployment ersetzt.
- Browser: Cinematic Dark und Editorial Shelf auf Desktop und 390-px-Webansicht geprüft; Editor korrekt vorausgefüllt, Besitzplattform bewusst ausgewählt, Speichern und Besitzmarkierung bestätigt. Persönliche Bewertung leer; Sammlungssuche bleibt nach Reiterwechsel erhalten und beeinflusst Entdecken nicht. JavaScript-Syntaxprüfung und `git diff --check` ohne Befunde. Screenshots in `design/popscore/`.


## Nachtrag 23.10.2026: Groß-/Kleinschreibung bei der Anmeldung

Der aktuelle Quellstand erfüllt den neuen Auftrag bereits: Weblogin und native Sitzungs-API vergleichen den mit `strip().casefold()` normalisierten Benutzernamen mit `username_key`. Die ursprüngliche Schreibweise wird weiter angezeigt; Passwörter bleiben von Groß-/Kleinschreibung abhängig. Keine Änderung der Authentifizierungslogik oder Datenbank vorgenommen.

Neuer Regressionstest `test_login_ignores_username_case_for_web_and_native_clients` prüft beide Loginwege mit verschiedenen Schreibweisen, Umlauten, ß/SS und Leerzeichen sowie die Ablehnung eines Passworts mit falscher Groß-/Kleinschreibung. `python -m unittest discover -s tests -v`: **37 Tests bestanden**. Ausgeführt im vorhandenen lokalen Image `ghcr.io/mehmet-b-90/games_collection:0.7` mit aktuellem `files/` und `tests/` lesend eingebunden, Netzwerk deaktiviert, schreibgeschütztem Container und temporärer Testdatenbank unter `/tmp`. Wegen SELinux-Mountzugriff nur für diesen Testcontainer `--security-opt label=disable` verwendet; Host-SELinux unverändert. Bestehende Flask-Login-DeprecationWarning bleibt bestehen.

Live-Anmeldung und tatsächlich eingesetzte Serverversion nicht geprüft. Bei abweichendem Verhalten Deploymentstand prüfen. Keine Nutzdaten oder laufenden Produktivcontainer verändert, kein Release veröffentlicht. Die nachstehenden Abschnitte beschreiben die historische Serverprüfung.

Geprüft wurde der lokale Arbeitsstand einschließlich bereits vorhandener Änderungen. Umfang: App-Factory und Konfiguration, Modelle und SQLite-Einstellungen, Spiel-/Konto-/Sitzungs-/Authentifizierungsrouten, Validierung, Idempotenz, IGDB/Twitch sowie die Fehlerverarbeitung der vorhandenen Webclients. Dies ist eine gezielte Stabilitäts- und Integritätsprüfung, keine vollständige Sicherheits- oder Lastprüfung.

## Behobene Befunde

| Priorität | Befund | Korrektur und Nachweis |
| --- | --- | --- |
| P1 | Reine Besitzplattformänderungen änderten nur die Beziehungstabelle. SQLAlchemy erhöhte die Spielversion dadurch nicht; konkurrierende Bearbeitungen konnten sich überschreiben. | Jede akzeptierte Spielbearbeitung erhöht die Elternversion. Tests mit zwei parallelen Plattformänderungen bestätigen einmal HTTP 200 und einmal 409; Wiederholung mit derselben Vorgangskennung erhöht nur einmal. |
| P1 | Zwei parallele Erstregistrierungen konnten beide eine leere Benutzertabelle sehen und Administratorrechte erhalten. | Die Entscheidung fällt atomar im INSERT anhand der zu diesem Zeitpunkt bestehenden Benutzer. Ein paralleler Registrierungstest bestätigt zwei Konten mit genau einem Administrator. |
| P2 | Datenbank-Lesefehler und unerwartete Exceptions hatten keine einheitliche benutzerverständliche Antwort. | Zentrale Rollbacks, JSON für APIs und eine deutsche HTML-Fehlerseite. Datenbankfehler liefern 503, unerwartete Fehler 500. Antwort und Betreiber-Traceback enthalten dieselbe zufällige Fehler-ID. |
| P2 | Listen/Objekte in Format, Status oder Theme lösten TypeError aus. Unicode-Ziffern und zu große Ganzzahlen konnten Konvertierungs-/SQLite-Fehler erzeugen. Falsch typisierte leere Kontofelder wurden teilweise still ignoriert. | Typprüfung vor Set-Zugriff, gemeinsame begrenzte Ganzzahlvalidierung, Bereichsprüfung für Ressourcen-IDs und strengere Kontofelder. Ungültige Eingaben werden mit 400 bzw. nicht existierende Ressourcen mit 404 abgewiesen. Numerische Textwerte bestehender Webclients bleiben zulässig. |
| P2 | IGDB-Antworten mit ungültigen Listeneinträgen oder verschachtelten Altersfreigaben konnten Exceptions auslösen. Netzwerk-/OAuth-Fehler waren im Betreiber-Log nicht erkennbar. | Prüfung der Antwortstruktur, robuste USK-/PEGI-Auswahl und Warnlogs mit Fehler-ID, Exception-Typ und verfügbarem HTTP-Status. Requests-Exceptiontexte und externe Antwortkörper werden nicht geloggt, da sie Tokens enthalten können. |
| P2 | SQLAlchemy-Tracebacks konnten gebundene Parameter einschließlich Kontodaten enthalten. | Engine mit `hide_parameters=True`; ein absichtlich fehlschlagender SQL-Aufruf bestätigt, dass ein vertraulicher Parameter nicht in der Fehlermeldung auftaucht. |
| P2 | Fehlerantworten waren nicht durchgehend gegen Caching geschützt; die JSON-Umwandlung von HTTP-Fehlern verlor Protokollheader. | `no-store` für APIs, Fehler und persönliche HTML-Seiten; `Allow` bleibt bei 405 erhalten. HTTP 413 nennt die Größenbegrenzung. |
| P2 | Ein relativer `DATABASE_PATH` ohne Verzeichnis scheiterte bereits beim Anlegen des Verzeichnisses. | Pfad vor Verzeichniserstellung und Engine-Konfiguration absolut auflösen; relative Angaben beziehen sich auf das Arbeitsverzeichnis. Der Containerstandard bleibt `/app/data/database.db`. |

Zusätzlich: neue Passwörter sind bei Registrierung und Kontobearbeitung wie beim nativen Login auf höchstens 4096 Zeichen begrenzt. Vorhandene längere Passwörter bleiben über den bisherigen Weblogin nutzbar. Ungültige Benutzerkennungen im Sitzungscookie werden als fehlende Anmeldung behandelt. Der Healthcheck protokolliert Datenbankausfälle mit Fehler-ID.

## Betreiberdiagnose

Bei HTTP 5xx erscheint eine Fehler-ID direkt in der Benutzermeldung. APIs liefern sie außerdem als `request_id`; alle Antworten tragen `X-Request-ID`. Die ID wird vom Server erzeugt und nicht aus einem Clientheader übernommen. Mit dieser ID lässt sich der zugehörige Eintrag in den Containerlogs finden:

```bash
docker compose logs --since=30m games_collection
```

Datenbank- und unerwartete Fehler enthalten einen Traceback und die Routenvorlage, keine absichtlich mitprotokollierten Request-Bodies, Cookies oder Querystrings. Erwartete Validierungs-/Versionskonflikte benötigen keinen Fehler-Traceback. Zugriff auf Betreiberlogs weiterhin beschränken.

Eine 503 bedeutet einen derzeit fehlgeschlagenen Datenbankzugriff, nicht zwingend beschädigte Daten. Mount-/Schreibrechte, freien Speicher und das konkrete Log prüfen. Ein Verbindungsabbruch kann weiterhin einen unklaren Schreibausgang bedeuten: Spieländerungen mit derselben Idempotenzkennung und demselben Payload wiederholen, keine neue Kennung erzeugen.

## Verifikation und Grenzen

- `python -m unittest discover -s tests -v`: **36 Tests bestanden**, mit den festgelegten Paketen aus `requirements.txt`, Python 3.14 und ausschließlich temporärer Datenbank. Enthält echte parallele SQLite-Schreibtests, Rollback-/Idempotenzprüfungen, fehlerhafte JSON-Werte, Ausfallantworten, Größenlimit und SQL-Parameterabschirmung.
- Gunicorn-Smoke-Test mit einem Worker/vier Threads, Loopback-Port und temporärer Datenbank: Start, Health, Registrierung, CSRF, ungültiges Theme, Spielanlage und Plattformversionierung geprüft.
- `git diff --check`: ohne Befunde.
- Flask-Login meldet unter Python 3.14 eine bestehende DeprecationWarning zu `datetime.utcnow()`; die Tests bestehen. Keine Fremdpakete oder Pins geändert.
- Während der ursprünglichen Prüfung kein Docker verfügbar. Für die anschließende Server-Veröffentlichung 0.7 wurde das Image mit Podman gebaut: 36 Backend-Tests im Container bestanden und Healthcheck erfolgreich. Kein Produktivdeployment, Live-Twitch-/IGDB-Test, Last-/Dauertest oder visuelle Prüfung beider Designs durchgeführt. Kein laufender Produktivserver und keine Nutzdaten verändert.
- Die vorher vorhandene Entfernung von `files/schema.py` bleibt erhalten. Keine Migration ergänzt: `create_all()` migriert bestehende Tabellen nicht. Alte Datenbanken ohne benötigte Spalten müssen vor einem produktiven Update gesondert migriert werden. `/health` prüft die DB-Verbindung, nicht die Vollständigkeit des Schemas.
- DELETE bleibt gemäß bestehendem API-Vertrag ohne Versionsprüfung; Kontobearbeitungen besitzen ebenfalls keine optimistische Versionierung. Die hier ergänzte Versionsabsicherung gilt für Spiel-Updates.
- Vorbestehende Änderungen an Android, Compose, `.env.example` und Projektkontext wurden erhalten. Die anschließende Veröffentlichung des geprüften Serverstands als Version 0.7 ist separat beauftragt; lokale Android-Änderungen und Zugangswerte bleiben davon ausgenommen.


## Übergabe und Server-Release 0.8 – 24.10.2026

- Expliziter Auftrag: aktuellen Stand auf `feature/popscore` committen/pushen und Docker-Server 0.8 veröffentlichen. `origin` auf `https://github.com/mehmet-b-90/games_collection.git` geprüft und frisch gefetcht; Remote-Branch und Tag `docker-v0.8` existierten vor der Übergabe nicht.
- Geprüfter gemeinsamer Stand umfasst PopScore, vorhandene Branding-/Icon-/UI-/Android-Verbindungskorrekturen und Dokumentation. Keine Secrets, privaten Schlüssel, Datenbanken oder Buildausgaben werden übertragen. Android bleibt 0.7 / Code 4; kein APK-/Play-Upload.
- Release Notes: `release-notes/server-0.8.md`. Tag-Push startet den vorhandenen Docker-Workflow für `:0.8` (AMD64/ARM64) und anschließend GitHub Release Notes. `latest` bleibt an `main` gebunden; kein Merge nach main und kein laufender Produktivcontainer ersetzt. Compose für diesen Stand ausdrücklich auf `:0.8` setzen.
- Neu verifiziert: lokales 0.8-Image im Docker-Format mit Podman gebaut, 44 Backendtests bestanden, isolierter Gunicorn-Container mit HTTP 200 / `status: ok`. Erster Testmount scheiterte am SELinux-Kontext; lesender Mount mit `:z` erfolgreich.
- Android-Release-Prüfung mit vorhandener `.toolchain/env.sh` erfolgreich: 63 Tasks, 2 ausgeführt / 61 aktuell; kein erzwungener Testneulauf. Vorhandene Berichte: 34 Tests ohne Fehler, Lint ohne Befunde. Ein erster Lauf ohne lokalen Gradle-Cache scheiterte offline an fehlenden Plugins; korrekt konfigurierte Wiederholung erfolgreich. SDK-XML-/Gradle-9-Hinweise bleiben.
- Gerätesichtprüfung und erneuter Live-IGDB-/Web-Sichttest wurden bei der Übergabe nicht durchgeführt; frühere Featureprüfungen siehe unten. Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.7-release.apk`. Veröffentlichungsstatus über GitHub Actions prüfen; Commit-ID mit `git log -1` ermitteln.

## Ergebnis des Push-Versuchs am 24.10.2026

Der lokale Commit für PopScore/Server 0.8 wurde erstellt (aktuelle ID mit `git log` ermitteln). `git push -u origin feature/popscore` scheiterte an GitHub-HTTPS-Authentifizierung: „Invalid username or token“. Anschließendes `git ls-remote` bestätigte, dass der Remote-Feature-Branch weiterhin fehlt. Kein Tag angelegt/gepusht, kein GitHub Release und kein GHCR-0.8-Upload gestartet. Lokales geprüftes Image: `localhost/games-collection:0.8`. Git-Anmeldung erneuern, danach Feature-Branch pushen und `docker-v0.8` am Feature-Release-Commit anlegen/pushen; CI-Erfolg bestätigen. `.env.example` bleibt als unabhängige lokale Kommentaränderung uncommittet. Die vorläufige automatische Freigabeablehnung wegen vermuteten unvollständigen Stagings wurde durch Prüfung aller 59 Dateien geklärt; anschließend wurde der Commit freigegeben.


## Web-Einstellungen: freigegebener Reiterentwurf – 06.11.2026

Vier Reiter im vorhandenen Kontodialog umgesetzt (Darstellung, Spielvorgaben, Konto, App), mit bereichsbezogenen Speicherbuttons, Erhalt der Eingaben beim Wechsel und Tastaturbedienung. Bestehende APIs/CSRF-Prüfungen unverändert, Serververwaltung weiterhin separat mit Adminbedingung. PWA-Cache v10.

Prüfungen: 58 Backendtests im isolierten lokalen Podman-Container erfolgreich (temporäre Datenbanken, kein Netzwerk); JavaScript-Syntax und isolierte Tab-/Tastaturprüfung erfolgreich. Firefox-Sichtprüfung des gerenderten Dialogs in Cinematic bei 390 px und Editorial bei 1100/320 px; mobile Reiterbreiten korrigiert. Kein vollständiger Browser-End-to-End-Test von Speicherung/Installation/Freunde-Wechsel, kein reales Smartphone und kein Deployment. Details im aktuellen PROJECT_CONTEXT.md.
