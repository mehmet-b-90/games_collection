# Serverbetrieb

Die Ersteinrichtung steht in der [Projekt-README](../README.md#selbst-hosten-mit-docker-oder-podman).

## Exemplare: Update vom bisherigen Besitzmodell

Der Server ergänzt beim ersten Start mit Exemplarfunktion eine transaktionale Datenmigration zu einzelnen Exemplaren. Vor dem Update synchronisieren, konsistent sichern, alte Serverinstanzen stoppen und den neuen Server mit demselben Datenverzeichnis starten. [Übernahme, Clientwechsel und Rollbackgrenzen](EXEMPLARE.md).

## Festes Server-Image verwenden

Für eine feste veröffentlichte Version im Compose-Eintrag `image:` einen vorhandenen Tag wie `ghcr.io/mehmet-b-90/games_collection:0.9` setzen. Für 0.50 ist der geprüfte Image-Digest im [Projektkontext](../PROJECT_CONTEXT.md) dokumentiert. Er kann im Compose-Eintrag als `ghcr.io/mehmet-b-90/games_collection@sha256:…` fixiert werden.

## Lokal aus dem Quellcode bauen

Für eigene Änderungen zuerst den Eintrag `image:` in `compose.yaml` auf `games-collection:local` setzen und anschließend das lokale Image bauen und starten:

```bash
docker build -t games-collection:local .
docker compose up -d --pull never
```

Der Docker-Buildkontext enthält ausschließlich Dockerfile, `requirements.txt` und die Anwendung unter `files/`. Lokale Konfiguration, Datenbank, Git-Verlauf und Android-Werkzeuge werden nicht an den Builder übertragen.

Mit Podman den lokalen Build als `localhost/games-collection:local` markieren und diesen Namen im Compose-Eintrag `image:` verwenden:

```bash
podman build --format docker -t localhost/games-collection:local .
podman compose up -d --pull never --force-recreate games_collection
```

Bei `ModuleNotFoundError: No module named 'PIL'` enthält der gestartete Container die neue Cover-Abhängigkeit nicht. Pillow steht in `requirements.txt` und wird beim Image-Build installiert. Wenn der lokale Quellcode in ein vorhandenes Image eingebunden wird, den Mount für `/app/files` beim Test mit dem frisch gebauten Image weglassen. Ein Neustart des alten Containers übernimmt die neue Abhängigkeit nicht.

Bei `ModuleNotFoundError: No module named 'cryptography'` die Build-Dateien prüfen. Der PlayStation-Code benötigt den Eintrag in `requirements.txt`. Bei einem separaten Compose-Ordner `files/`, `requirements.txt`, `Dockerfile` und `.dockerignore` aus demselben Quellstand verwenden. Der Build-Import der Server-Blueprints prüft, ob der Python-Code seine Laufzeitabhängigkeiten findet. Nach dem Build den Dienst mit dem neuen Image neu erstellen.

## Fehlerdiagnose im Serverbetrieb

Bei Datenbank- oder unerwarteten Serverfehlern zeigt die Anwendung eine deutsche Meldung mit Fehler-ID. Dieselbe ID steht im Betreiber-Log; API-Antworten enthalten zusätzlich `request_id` und den Header `X-Request-ID`.

```bash
docker compose logs --since=30m games_collection
```

Im Log nach der gemeldeten ID suchen. Datenbankfehler liefern HTTP 503; Schreibkonflikte liefern 409 und erfordern einen erneuten Abruf des Datensatzes. SQL-Parameter werden in Datenbank-Tracebacks ausgeblendet. Die Ergebnisse und Grenzen der aktuellen Prüfung stehen in [SERVER_REVIEW.md](../SERVER_REVIEW.md).

### SQLite-Startfehler beim Bind-Mount

Bricht Gunicorn beim Start mit `unable to open database file` ab, prüfe zuerst, welches Hostverzeichnis nach `/app/data` eingebunden ist und ob es die erwartete `database.db` enthält. Der App-Benutzer braucht Schreibzugriff auf die Datenbank und ihren Ordner, weil SQLite auch WAL- und SHM-Dateien anlegt. Bei Rootless-Podman zeigt `podman unshare ls -ldn ./data` die Eigentümer-IDs in der Standardzuordnung. Ein Hostordner kann dort UID 0 gehören, obwohl die App als UID 1000 läuft. Wenn Host-Benutzer und App dieselbe UID und GID haben und der Host-Benutzer den Datenordner besitzt, setze im App-Dienst der lokalen `compose.yaml` `userns_mode: "keep-id"`. Die Einstellung greift bei der Neuerstellung des Containers. Bei bestehenden Daten zuerst die Benutzerzuordnung und Schreibrechte der vorhandenen Datenbank prüfen.

Bei aktivem SELinux zusätzlich `ls -ldZ ./data` prüfen. Für einen Datenordner, der ausschließlich zu diesem Container gehört, lässt `./data:/app/data:Z` Podman das private SELinux-Label beim Erstellen des Containers setzen. Die Unix-Schreibrechte müssen ebenfalls passen. Ob Gunicorn nach dem Start bereit ist, zeigt `/health`.

## Datenschutz und Impressum

Unter **Serververwaltung → Datenschutz & Impressum** kann der Admin die instanzbezogene Erklärung als Markdown eingeben oder eine UTF-8-Datei ins Textfeld laden. Der Schalter „Datenschutzerklärung veröffentlichen“ ist anfangs aus. „Speichern“ übernimmt Text und Schalter gemeinsam. Mit eingeschaltetem Schalter ist `/datenschutz` ohne Anmeldung erreichbar und wird unter Anmeldung und Registrierung sowie in Android unter Einstellungen → Info verlinkt. Beim Ausschalten bleibt der gespeicherte Text für die spätere Bearbeitung erhalten.

Bei einer veröffentlichten Erklärung zeigt das Registrierungsformular den aktuellen Text zum Aufklappen. Neue Nutzer müssen die Kenntnisnahme bestätigen. Das gilt für offene Registrierung, Einladungen und Freigabeanfragen. Ändert sich der Text während der Eingabe, fordert der Server zur erneuten Bestätigung auf. Bei deaktivierter Erklärung entfällt die Abfrage. Android öffnet für die Registrierung dasselbe Formular im Browser.

Die Erklärung wird in SQLite gespeichert und ist Teil der Serverbackups. Eine früher über `PRIVACY_POLICY_FILE` bereitgestellte Datei kann über den Reiter übernommen werden. Die [optionale Markdown-Vorlage](DATENSCHUTZ_VORLAGE.md) dient als Ausgangspunkt für Betreiber, die sie für ihre Instanz verwenden möchten.

Im Abschnitt **Impressum** kann der Admin Vorname, Nachname, Adresse, E-Mail-Adresse und Telefonnummer verwalten. Zum Veröffentlichen sind beide Namensfelder, die Adresse und mindestens ein Kontaktweg erforderlich. Der Schalter wirkt nach „Impressum speichern“ und ist standardmäßig aus. Ausgeschaltete Entwürfe bleiben im Server-Backup enthalten. Ein veröffentlichtes Impressum ist unter `/impressum` ohne Anmeldung erreichbar. Web zeigt seinen Link rechts neben der Datenschutzerklärung und Android bietet den Button darunter unter Einstellungen → Info. Beide Veröffentlichungen sind unabhängig schaltbar.

## Registrierung und SMTP

Melde dich als Admin an und speichere unter **Serververwaltung → Registrierung** den gewünschten Modus. Die offene Registrierung ist der bisherige Standard und bleibt auswählbar. Bestehende Konten können sich in jedem Modus anmelden. Android öffnet die Registrierungsseite weiterhin im Systembrowser.

- **Einladung.** Wähle eine Gültigkeit zwischen 1 und 30 Tagen. Sieben Tage sind vorausgewählt. Erstelle den Link und kopiere ihn, solange er angezeigt wird. Er kann innerhalb der gewählten Frist einmal eingelöst werden. Unter „Einladungen“ siehst du die Ablaufzeit und kannst ungenutzte Links widerrufen. Erstelle den Link über die Serveradresse, die der Empfänger tatsächlich erreichen kann.
- **Admin-Freigabe.** Interessenten tragen Benutzername und Passwort ein. In „Offene Anfragen“ kannst du die Registrierung freigeben oder ablehnen. Erst die Freigabe legt das reguläre Konto an. Konfiguriertes SMTP sendet eine Nachricht an den Admin. Nach einem Versandfehler bleibt die Anfrage in der Liste, von wo aus du die Nachricht erneut versuchen kannst.

Trage für Benachrichtigungen in der privaten `.env` `SMTP_HOST`, `SMTP_FROM` (Absender) und `SMTP_ADMIN_TO` (Admin-Empfänger) ein. Für einen SMTP-Login setze `SMTP_USERNAME` und `SMTP_PASSWORD` gemäß den Vorgaben des Mailanbieters. `SMTP_SECURITY=starttls` nutzt standardmäßig Port 587, `SMTP_SECURITY=ssl` standardmäßig Port 465. `SMTP_PORT` überschreibt den Standardport. Der Server prüft das TLS-Zertifikat. Ein vom Anbieter vorgesehenes App-Passwort gehört in `SMTP_PASSWORD`.

Erstelle nach einer Änderung der `.env` den App-Container neu (`docker compose up -d --force-recreate games_collection`) und klicke in der Serververwaltung auf **Testmail senden**. Kontrolliere den Eingang im Admin-Postfach. Die SQLite-Sicherung enthält auch offene Anfragen mit ihren Passwort-Hashes und Hashes der Einladungen. Die SMTP-Zugangsdaten liegen in der Serverumgebung.

## Anmeldedrosselung und Reverse-Proxy

Der Server zählt fehlgeschlagene Passwortprüfungen für Web (`POST /login`) und Android (`POST /api/session`) gemeinsam. Der fünfte Fehlversuch für denselben normalisierten Benutzernamen oder der zwölfte für dieselbe IP startet eine Wartezeit von fünf Sekunden. Weitere Fehlversuche nach Ablauf erhöhen die Wartezeit auf 10, 20 und höchstens 30 Sekunden. Während der Wartezeit antwortet der Server mit HTTP 429 und `Retry-After`. Abgewiesene Anfragen verlängern die Wartezeit nicht. Nach fünf Minuten ohne gezählten Fehlversuch verfällt der jeweilige Zähler. Eine erfolgreiche Anmeldung setzt den Zähler des Namens zurück. Der IP-Zähler läuft davon unabhängig weiter.

Die Startmigration ergänzt `login_throttle` mit kurzlebigen, per HMAC abgeleiteten Schlüsseln. Die Zähler werden gemeinsam in SQLite geführt und überstehen einen Neustart. Abgelaufene Einträge werden bei der nächsten gezählten Fehlanmeldung entfernt.

- **Ohne Reverse-Proxy** bleibt `LOGIN_TRUSTED_PROXIES` leer. Die Anwendung verwendet die IP der direkten Verbindung.
- **Hinter Caddy oder einem anderen Reverse-Proxy** trage in der privaten `.env` die vertrauenswürdigen Proxy-IP-Adressen wie `LOGIN_TRUSTED_PROXIES=172.30.0.2` ein. Bei mehreren Proxys trenne die Adressen durch Kommas. Ein CIDR-Netz eignet sich nur für ein Netz, in dem alle erfassten Absender vertrauenswürdige Proxys sind. Verwende die Adressen, unter denen der App-Container seine Proxy-Verbindungen tatsächlich empfängt. Der öffentliche Proxy muss eingehende `X-Forwarded-For`-Werte bereinigen oder die tatsächliche Absender-IP korrekt anhängen. Der Server liest die Kette vom unmittelbaren Proxy rückwärts bis zur ersten nicht vertrauenswürdigen Adresse. Halte den App-Port von außen unerreichbar. Ohne passende Proxy-Konfiguration teilen sich Zugriffe über denselben Proxy dessen IP-Zähler.

Erstelle den App-Container nach der Änderung der `.env` neu (`docker compose up -d --force-recreate games_collection`). Prüfe bei öffentlichem Betrieb über die HTTPS-Adresse mit `SESSION_COOKIE_SECURE=true` sowohl die Web- als auch die Android-Anmeldung. Die Drosselung greift nur bei Anmeldeversuchen und ändert den Registrierungsmodus nicht.

## Zwei-Faktor-Anmeldung mit Authenticator-App

Im Web steht die Funktion unter **Einstellungen → Sicherheit**, in der Android-App unter **Profil → Einstellungen → Sicherheit**. Admins finden sie auch in **Serververwaltung → Sicherheit**. Sie ist pro Konto freiwillig und gilt für beide Clients. Für die öffentliche Instanz HTTPS und `SESSION_COOKIE_SECURE=true` verwenden. Vor der Aktivierung den Server und alle verwendeten Android-Installationen auf einen Stand mit TOTP-Unterstützung bringen. Ältere Android-Builds zeigen für geschützte Konten einen Update-Hinweis.

1. **Einrichten** wählen, das aktuelle Passwort bestätigen und den QR-Code mit der Authenticator-App scannen. Auf demselben Gerät kann der Einrichtungsschlüssel kopiert und manuell eingetragen werden.
2. Einen gültigen sechsstelligen Code bestätigen. Danach die zehn Wiederherstellungscodes an einem sicheren Ort getrennt vom Handy aufbewahren. Die Liste wird einmal angezeigt.
3. Nach der Passwortprüfung den aktuellen Authenticator-Code oder einen noch unbenutzten Wiederherstellungscode eingeben. Die Codeabfrage läuft nach fünf Minuten ab. Die bestehende Drosselung nutzt für Codeversuche eigene Zähler pro Konto und Quell-IP, die Web und Android gemeinsam verwenden.

Zum Erneuern der Wiederherstellungscodes sind das aktuelle Passwort und ein gültiger Code erforderlich. Die bisherigen Codes verfallen. Beim Verlust des Geräts kann man sich mit einem Wiederherstellungscode anmelden. Innerhalb von fünf Minuten reicht dann das aktuelle Passwort, um TOTP zu deaktivieren und anschließend eine neue Authenticator-App einzurichten. Das funktioniert auch mit dem letzten Wiederherstellungscode. Aktivieren und Deaktivieren lassen die aktuelle Sitzung bestehen und widerrufen alle anderen bestehenden Sitzungen einschließlich dauerhafter Anmeldungen. Ein Admin-Passwort-Reset ändert den zweiten Faktor nicht.

Beim Start erstellt der Server die zusätzlichen SQLite-Tabellen `account_security` und `totp_challenge` transaktional. Bestehende Konten und Sammlungen bleiben erhalten. Die Datenbank enthält verschlüsselte Einrichtungsschlüssel und Hashes der Wiederherstellungscodes. Der Schlüssel für die Verschlüsselung wird getrennt nach Zweck aus `SECRET_KEY` abgeleitet. Sichere deshalb die private Serverumgebung zusammen mit dem Datenbankstand. Vor einer geplanten Änderung von `SECRET_KEY` TOTP deaktivieren und nach der Umstellung erneut einrichten. Falls der bisherige Schlüssel unwiederbringlich verloren ist, bleibt der Weg über einen gültigen Wiederherstellungscode verfügbar. Die Serveruhr muss korrekt synchronisiert sein. Einen älteren Server mit demselben Bestand nicht parallel betreiben, da er die TOTP-Einstellung nicht durchsetzt.

## Admin-Passwort ändern oder zurücksetzen

Unter **Serververwaltung → Sicherheit** gibst du das aktuelle Passwort und zweimal das neue ein. Dort kannst du auch deinen eigenen Benutzernamen ändern.

Bei vergessenem Passwort führst du im App-Container diesen Befehl aus:

```bash
python -m files.reset_admin_password
```

Vom Host aus kannst du denselben Befehl mit Compose starten:

```bash
docker compose exec -T games_collection python -m files.reset_admin_password
```

Bei mehreren Admin-Konten gibst du den Benutzernamen als Argument an, zum Beispiel `python -m files.reset_admin_password "Admin"`. Der Befehl verwendet die vorhandene SQLite-Datenbank aus `DATABASE_PATH` und speichert den Hash für das gewählte Admin-Konto. Sobald der Hash gespeichert ist, erscheint das neue Passwort als einzelne Zeile auf stdout. Melde dich damit an und ändere es anschließend unter **Sicherheit**. Behandle die Terminalausgabe wie ein Passwort.

## Datenbank sichern und wiederherstellen

Administratoren öffnen im Web **Serververwaltung → Wartung → Backup herunterladen**. In älteren Versionen heißt die Aktion **Datenbank exportieren**. Der Export erstellt im laufenden Betrieb einen konsistenten SQLite-Snapshot und lädt `Games-Collection-Backup-<Datum>_<Zeit>_UTC.db` herunter. Prüfe nach dem Download, dass die Datei tatsächlich gespeichert wurde.

Das Backup enthält sämtliche Konten (einschließlich Passwort-Hashes), Sammlungen, Besitzplattformen, Exemplare, Migrationsbelege, Freundschaften, eigene Cover und Vorgangsbelege. Geschützt und getrennt vom VPS aufbewahren. `.env`, Server-/Proxykonfiguration und sonstige Dateien außerhalb der Datenbank müssen separat gesichert werden. Der Download ist nicht verschlüsselt; für produktiven Fernzugriff HTTPS verwenden.

Eine Wiederherstellung erfolgt bewusst außerhalb der Weboberfläche: alle auf die Datenbank zugreifenden Serverinstanzen stoppen, den aktuellen Datenbestand einschließlich eventuell vorhandener `database.db-wal` und `database.db-shm` separat sichern und die Backup-Datei im Datenverzeichnis als `database.db` bereitstellen. Alte WAL-/SHM-Dateien dürfen nicht mit der wiederhergestellten Datei kombiniert werden. Dateieigentümer und Berechtigungen passend zum Container erhalten. Zunächst mit einer Kopie und zur Sicherung passender Serverversion prüfen, danach Konten und Sammlungen kontrollieren. Bei Compose liegt die Datenbank standardmäßig unter `./data/database.db`. Eine Wiederherstellung setzt alle Daten auf den Sicherungszeitpunkt zurück; neuere Änderungen sind darin nicht enthalten.

Der produktive Datenbestand muss bei Updates erhalten bleiben. Diese Verwaltungsfunktion verändert das Schema nicht. `create_all()` ersetzt keine Migration bestehender Tabellen; künftige Schemaänderungen benötigen einen datenerhaltenden, geprüften Upgradeweg.
