# Games Collection

<img src="design/brand/github-icon-512.png" width="128" height="128" alt="Games Collection – Controller mit drei Spielcovern">

Games Collection verwaltet deine Videospielesammlung auf einem eigenen Server. Die Webanwendung und die native Android-App greifen auf dasselbe Konto und dieselbe Sammlung zu.

Du öffnest die Webanwendung im Browser. Die native Android-App bietet eine Offline-Sammlung mit späterer Synchronisierung deiner Änderungen. Beide Oberflächen stehen in **Cinematic Dark** und **Editorial Shelf** zur Verfügung.

Der Steam-Import ist in Web unter **Einstellungen → Konto → Steam** und auf Android unter **Profil → Einstellungen → Steam** verfügbar, sobald der Server dafür eingerichtet ist. Verbinde dein Steam-Konto, öffne **Bibliothek importieren** und wähle die Spiele in der Vorschau aus. Die Steam-Zeit wird als **eigene Spielzeit** gespeichert. Mehr als 0 Minuten setzen den Status auf **Gespielt**, genau 0 Minuten auf **Nicht gespielt**. Die Vorschau zeigt Änderungen an Spielzeit und Status vor dem Import. Fehlt die Steam-Zeit, bleiben die vorhandene Zeit und der Status des Titels erhalten.

Der PlayStation-Import liegt im Web unter **Einstellungen → Konto → PlayStation** und auf Android unter **Profil → Einstellungen → PlayStation**. Der Menüpunkt bleibt für reguläre Benutzerkonten sichtbar. Die Aktionen sind bei eingerichteter PlayStation-Anbindung über HTTPS oder im zugelassenen lokalen Testbetrieb verfügbar. Andernfalls steht der Grund direkt unter den Schaltflächen. Die Vorschau zeigt aktive digitale PS4-/PS5-Käufe und zuordenbare Aktivitäten für vorhandene PlayStation-Exemplare. Bestätige die Auswahl und entscheide bei abweichenden Zeiten pro Titel, ob die bisherige eigene Spielzeit ersetzt werden soll. Die PlayStation-Zeit und der Trophäenfortschritt erscheinen in den Spieldetails der eigenen Sammlung. PlayStation-Plus-Zugänge werden beim Kaufimport ausgelassen. Einzelne Trophäen werden beim ersten Öffnen online geladen.

Fehlt ein IGDB-Cover, kann der Import das von PlayStation gelieferte Bild verwenden. Lade für bereits importierte Titel die Bibliothek erneut. Wähle die mit **IGDB-Daten ergänzen** oder **Cover ergänzen** markierten Titel und bestätige die Auswahl. Der Import füllt verfügbare Daten in leere Felder am vorhandenen Titel ein und verwendet dessen digitale Exemplare weiter.

**Trophäen aktualisieren** gleicht den PSN-Trophäenstand separat mit vorhandenen PS4-/PS5-Exemplaren ab. Die Aktion erhält deine Sammlung und Spielzeiten. Bei abgelaufenem PSN-Zugang fragt der Dialog erneut nach dem Sitzungscode. Verwende dieselbe Aktion, wenn einzelne Trophäen wegen einer abgelaufenen Sitzung noch nicht geladen wurden.


Games Collection wurde mit Unterstützung von OpenAI Codex entwickelt.

## Funktionen und Möglichkeiten

- **Sammlung verwalten** · Spiele mit Status, persönlicher Bewertung und eigenen Covern erfassen. Einzelne Exemplare mit Besitzplattform, Digital-/Physisch-Format und optionaler Ausgabe verwalten.
- **Ein Spiel vorschlagen lassen** · Öffne in der Sammlung **Was soll ich spielen?** und ziehe einen Titel aus deiner Sammlung. Genre, Thema, Besitzplattform und Spielstatus sind optionale, kombinierbare Filter. Die gespeicherten IGDB-Genres und -Themen stehen nebeneinander in den Spieldaten.
- **Zwischen Titeln wechseln** · Im mobilen Web-Spieledialog nach links oder rechts wischen, auf Desktop die seitlichen Pfeile nutzen. Die Reihenfolge folgt der gefilterten und sortierten Sammlung. Vor dem Verwerfen ungespeicherter Änderungen erscheint eine Rückfrage.
- **Spiele suchen und entdecken** · Spieldaten und Cover über IGDB suchen, beliebte Titel unter **Entdecken** ansehen und Spiele auf der eigenen Wunschliste vormerken.
- **DLCs und Erweiterungen je Exemplar** · Unter „Mein Besitz“ für jedes Exemplar auswählen, welche DLCs und Erweiterungen dazugehören.
- **Bibliotheken importieren** · Spiele aus der Steam- und PlayStation-Bibliothek in Games Collection importieren. Dabei werden auch die Spielzeiten übernommen.
- **PlayStation-Trophäen ansehen** · Trophäen aus deinem PlayStation-Profil in den Spieleinträgen deiner Games-Collection-Sammlung anzeigen.
- **Spielzeiten im Blick behalten** · IGDB-Richtwerte für Hauptgeschichte, Nebeninhalte und 100 % Abschluss ansehen. Bei **Gespielt** kannst du deine eigene Spielzeit in Stunden und Minuten erfassen und zwischen Web und Android synchronisieren.
- **Sammlung durchsuchen und auswerten** · Titel filtern und sortieren sowie Statistiken zu Spielen, Bewertungen, Plattformen und Formaten ansehen. Unter dem Cover stehen Besitzplattformen und Exemplarzahl. Die Position der Spieltitel lässt sich in den Darstellungseinstellungen wählen.
- **Mit Freunden teilen** · Bestätigten Freunden Lesezugriff auf deine Sammlung geben und ihre Sammlungen ansehen.
- **Profilbild personalisieren** · Unter **Einstellungen → Konto → Profilbild** einen von sechs Gaming-Avataren oder ein eigenes JPEG-, PNG- oder WebP-Bild wählen, die Vorschau ansehen und speichern. Die Auswahl gilt auch in Android und ist für bestätigte Freunde sichtbar.
- **Vorgaben und Server verwalten** · Kontoweite Vorgaben für neue Spiele festlegen. Die Serververwaltung zeigt Kennzahlen zu den regulären Konten. Dort lassen sich Benutzer verwalten und konsistente SQLite-Backups exportieren.

Die gemeinsame Versionsnummer von Server/Web und Android steht in [files/VERSION](files/VERSION). Beide Builds übernehmen sie automatisch. Unter **Einstellungen → Info** steht die Version des laufenden Webservers.

## Server mit Docker einrichten

Du brauchst **Docker** oder **Podman**, einen Host mit **AMD64 oder ARM64**, einen freien Host-Port **7000** (Compose-Standard) und für die IGDB-Spielesuche und **Entdecken** Zugangsdaten einer Twitch-Anwendung.

### 1. Twitch-Anwendung für IGDB registrieren

Melde dich mit einem Twitch-Konto mit aktivierter Zwei-Faktor-Authentifizierung im Entwicklerportal an. Registriere eine Anwendung mit dem Client-Typ **Confidential**. Für das Pflichtfeld der OAuth-Weiterleitungsadresse genügt eine localhost-Adresse wie `http://localhost`. Öffne anschließend die Verwaltung der Anwendung, kopiere die **Client ID** und erzeuge ein **Client Secret**. Der Server verwendet beide Werte, um automatisch ein Zugriffstoken abzurufen. [Twitch Developer Portal](https://dev.twitch.tv/console/apps) · [IGDB-Anleitung](https://api-docs.igdb.com/#account-creation)

### 2. Konfiguration anlegen

```bash
git clone https://github.com/mehmet-b-90/games_collection.git
cd games_collection
cp .env.example .env
mkdir -p data
openssl rand -hex 32
```

Öffne `.env` und trage die erzeugte Zeichenfolge als `SECRET_KEY` ein. Sie dient der Anwendung zum Signieren von Sitzungen und CSRF-Tokens. Trage die Twitch-Zugangsdaten in `TWITCH_CLIENT_ID` und `TWITCH_CLIENT_SECRET` ein. Halte `.env` privat.

Optional kannst du den [Steam-Web-API-Schlüssel für deine Server-Domain](https://steamcommunity.com/dev/apikey) als `STEAM_WEB_API_KEY` hinterlegen. Hinter einem HTTPS-Reverse-Proxy setze `STEAM_PUBLIC_URL` auf die externe Adresse, zum Beispiel `https://spiele.example.org`. Rufe die Weboberfläche und die Browser-Anmeldung von Android über dieselbe Adresse auf. Nach einer Änderung der Umgebung muss der Container mit der aktualisierten Konfiguration neu erstellt werden. Games Collection übernimmt nur die Bibliotheksdaten, die Steam für den Abruf sichtbar macht. Der Betreiber informiert im Datenschutzhinweis über gespeicherte Steam-Daten und den Speicherort. [Steam-Datenschutzeinstellungen](https://help.steampowered.com/de/faqs/view/588C-C67D-0251-C276) · [Steam-Web-API-Nutzungsbedingungen](https://steamcommunity.com/dev/apiterms)

Optional kannst du den PlayStation-Import mit `PLAYSTATION_CLIENT_ID` und `PLAYSTATION_CLIENT_SECRET` auf dem Server aktivieren. Benötigt werden die Client-Daten des in der verlinkten Community-Dokumentation beschriebenen PSN-App-Tokenflusses. Beide Werte gehören in die private Serverumgebung. Bei TLS-Terminierung am Reverse-Proxy muss dieser `X-Forwarded-Proto` selbst auf `https` setzen und der einzige öffentliche Einstieg zum Container sein. Setze dort auch `SESSION_COOKIE_SECURE=true`. Der Dialog führt zur Anmeldung bei Sony und zur Abfrage des Sitzungscodes im selben Browser. Den NPSSO-Code nur im Dialog des eigenen Servers eingeben. Der Server verwirft den NPSSO-Code nach dem einmaligen Abruf. Ein kurzlebiger verschlüsselter Zugriffstoken ermöglicht bis zum Ablauf der Vorschau das erstmalige Abrufen einzelner Trophäen. Die öffentliche PSN-Schnittstelle für diesen Import wird von Sony nicht dokumentiert. [PSN-Anmeldefluss](https://psn-api.achievements.app/authentication/authenticating-manually) · [Token-Austausch der Community-Bibliothek](https://github.com/achievements-app/psn-api/blob/main/src/authenticate/exchangeAccessCodeForAuthTokens.ts)

Für lokale Serverumgebungen bleibt `SESSION_COOKIE_SECURE=false`. Für den öffentlichen Betrieb stelle HTTPS über einen Reverse-Proxy bereit und setze `SESSION_COOKIE_SECURE=true`. Die App läuft **im Container** standardmäßig mit UID/GID `1000:1000` und benötigt Schreibzugriff auf `./data`. Rootless-Podman kann auf dem Host andere IDs für diesen Benutzer verwenden. Auf SELinux-Systemen kann für den Bind-Mount `./data:/app/data:Z` nötig sein. [Datenbankzugriff bei Startfehlern prüfen](docs/SERVER_BETRIEB.md#sqlite-startfehler-beim-bind-mount).

### Compose-Beispiele

Zwei Vorlagen stehen zur Auswahl. Kopiere die passende Datei als `compose.yaml` in dein Installationsverzeichnis neben `.env`. Sichere eine dort bereits vorhandene Compose-Konfiguration vor dem Ersetzen. Die Dateien mit der Endung `.example` werden von Compose erst mit ausdrücklicher Dateiauswahl oder nach dem Umbenennen verwendet.

- [compose-standalone.yaml.example](compose-standalone.yaml.example) betreibt Games Collection hinter einem bereits vorhandenen Reverse-Proxy. Passe den externen Netzwerknamen `caddy` an dein bestehendes Docker-/Podman-Netzwerk an und verbinde den Proxy mit diesem Netzwerk. Sein Ziel ist `games_collection:5000`. Für einen Betrieb im Heimnetz ohne Proxy entferne den Netzwerkverweis am Dienst und den abschließenden `networks`-Block. Aktiviere stattdessen die auskommentierte Portfreigabe `7000:5000`.
- [compose-combi.yaml.example](compose-combi.yaml.example) startet Games Collection gemeinsam mit Caddy. Caddy veröffentlicht die Ports 80 und 443 sowie 443/UDP. Games Collection ist intern über `games_collection:5000` erreichbar. Caddys Zertifikate und Zustand bleiben in den Volumes `caddy_data` und `caddy_config` erhalten.

Für die Kombi-Variante lege außerdem `conf/Caddyfile` an. Ersetze die Beispieldomain durch deine Domain, richte deren DNS auf den Server aus und mache die Ports 80 und 443 von außen erreichbar.

```caddyfile
spiele.example.org {
    reverse_proxy games_collection:5000
}
```

Der Ordner `conf/` wird nach `/etc/caddy`, der optionale Ordner `site/` nach `/srv` eingebunden. Für HTTPS setze in `.env` `SESSION_COOKIE_SECURE=true` und bei Steam-Nutzung `STEAM_PUBLIC_URL` auf dieselbe öffentliche Adresse. Prüfe die ausgewählte Konfiguration vor dem Start mit `docker compose config --quiet`. Bei Podman verwende entsprechend `podman compose` auch für die nachfolgenden Startbefehle. Hinter Caddy öffnest du die konfigurierte HTTPS-Domain, bei direkter Portfreigabe die Serveradresse mit dem gewählten Host-Port.

### 3. Starten und Konto anlegen

```bash
docker compose pull
docker compose up -d
docker compose ps
```

Compose lädt `ghcr.io/mehmet-b-90/games_collection:latest`. Öffne [http://localhost:7000](http://localhost:7000) direkt auf dem Server oder verwende von einem anderen Gerät die erreichbare Serveradresse. Das erste registrierte Konto erhält Administratorrechte. Mit dem neuen Control Panel öffnet dieses Konto direkt die Serververwaltung. Lege für eine persönliche Sammlung ein separates Benutzerkonto an. Die SQLite-Datenbank bleibt in `./data/database.db` erhalten.

### Registrierung und Benachrichtigungen

Unter **Serververwaltung → Registrierung** kannst du neue Konten per Einladungslink, per Admin-Freigabe oder über beide Wege zulassen. Bis du einen Modus speicherst, bleibt die Registrierung offen. Für jeden Einladungslink kannst du eine Gültigkeit von 1 bis 30 Tagen wählen. Sieben Tage sind vorausgewählt. Einladungen funktionieren einmal und können widerrufen werden. Anträge bleiben bis zur Freigabe ohne Anmeldemöglichkeit. SMTP benachrichtigt dich bei neuen Anfragen und lässt sich im Control Panel mit einer Testmail prüfen. Die Einrichtung steht im [Serverbetrieb](docs/SERVER_BETRIEB.md#registrierung-und-smtp).

### Admin-Passwort

Dein Passwort änderst du unter **Serververwaltung → Sicherheit** mit dem aktuellen Passwort. Bei vergessenem Passwort kannst du im App-Container ein neues erzeugen. [Terminalbefehl und Kontenauswahl](docs/SERVER_BETRIEB.md#admin-passwort-ändern-oder-zurücksetzen)

### Updates und Backups

Synchronisiere vor einem Update ausstehende Änderungen der regulären Konten. Erstelle anschließend ein konsistentes Datenbank-Backup. Der Export liegt im Control Panel unter **Serververwaltung → Wartung → Backup herunterladen**, im bisherigen Verwaltungsdialog unter **Datenbank exportieren**. Verwende beim Update dieselbe `.env` und dasselbe `data/`-Verzeichnis weiter. Wenn die neue Version veröffentlicht ist, aktualisiere den Dienst mit `docker compose pull` und `docker compose up -d`. Prüfe danach `/health`, die Admin-Anmeldung und die Sammlung eines regulären Kontos.

Beim ersten Start mit dem Control Panel entfernt die Migration nur vorhandene Sammlungseinträge des bestehenden Kontos „Admin“, sofern es die Admin-Rolle hat. Dessen spielgebundene Datensätze folgen den SQLite-Fremdschlüsseln. Die übrigen Konten und ihre Daten bleiben erhalten.

## Android-App installieren

1. Die [signierte Android-APK 0.50](https://github.com/mehmet-b-90/games_collection/releases/download/v0.50/games-collection-v0.50.apk) herunterladen und auf einem Gerät mit Android 8.0 oder neuer installieren.
2. In der App die vom Smartphone erreichbare URL deines Games-Collection-Servers eingeben und dich mit deinem Web-Konto anmelden.

[Android-Anleitung und APK-Build](android/README.md) · [Interner Google-Play-Test](android/PLAY_STORE.md)

## Screenshots

### Webanwendung

Die Sammlung im Browser mit den Designs **Cinematic Dark** und **Editorial Shelf**:

![Desktop-Sammlung im Design Cinematic Dark](docs/screenshots/desktop-cinematic-dark.png)

![Desktop-Sammlung im Design Editorial Shelf](docs/screenshots/desktop-editorial-shelf.png)

Anmeldung, Spielverwaltung mit IGDB-Daten und Sammlungsstatistik:

| Anmeldung | Spiel hinzufügen | Statistik |
| --- | --- | --- |
| <img src="docs/screenshots/desktop-login.png" alt="Anmeldung im Browser" width="280"> | <img src="docs/screenshots/desktop-spiel-hinzufuegen.png" alt="Spiel im Browser mit IGDB-Daten hinzufügen" width="280"> | <img src="docs/screenshots/desktop-statistik.png" alt="Sammlungsstatistik im Browser" width="280"> |

### Android-App

Anmeldung, Sammlung, IGDB-Suche, Spielverwaltung und Statistik auf dem Smartphone. Die Vorschaubilder lassen sich für die vollständige Ansicht öffnen.

| Anmeldung | Sammlung | IGDB-Suche |
| --- | --- | --- |
| <a href="docs/screenshots/android-login.jpg"><img src="docs/screenshots/android-login.jpg" alt="Android-App: Anmeldung" width="240"></a> | <a href="docs/screenshots/android-sammlung.jpg"><img src="docs/screenshots/android-sammlung.jpg" alt="Android-App: Sammlung" width="240"></a> | <a href="docs/screenshots/android-igdb-suche.jpg"><img src="docs/screenshots/android-igdb-suche.jpg" alt="Android-App: IGDB-Suche" width="240"></a> |

| Spiel hinzufügen | Statistik |
| --- | --- |
| <a href="docs/screenshots/android-spiel-hinzufuegen.jpg"><img src="docs/screenshots/android-spiel-hinzufuegen.jpg" alt="Android-App: Spiel hinzufügen" width="240"></a> | <a href="docs/screenshots/android-statistik.jpg"><img src="docs/screenshots/android-statistik.jpg" alt="Android-App: Statistik" width="240"></a> |
