# Games Collection

## Inhaltsverzeichnis

1. [Über Games Collection](#über-games-collection)
2. [Wesentliche Funktionen](#wesentliche-funktionen)
3. [Selbst hosten mit Docker oder Podman](#selbst-hosten-mit-docker-oder-podman)
4. [Administrator-Passwort zurücksetzen](#administrator-passwort-zurücksetzen)
5. [Screenshots](#screenshots)

## Über Games Collection

<img src="design/brand/github-icon-512.png" width="96" height="96" alt="Games Collection">

Games Collection bringt deine Videospiele an einem Ort zusammen. Du nutzt deine Sammlung auf einem selbst gehosteten Server im Browser und mit der nativen Android-App oder eigenständig direkt auf deinem Android-Gerät. Web und Android bieten die Designs **Cinematic Dark** und **Editorial Shelf**.

Der Server speichert die Daten in einer **SQLite-Datenbank**. Die Datei `database.db` liegt im persistenten Datenverzeichnis.

Die native Android-App benötigt Android 8.0 oder neuer und bietet zwei Betriebsarten. Mit **„Eigenständig“** verwaltest du Spiele, Exemplare, eigene Cover und deine Wunschliste direkt auf dem Gerät. Deine Sammlung kannst du als Datei sichern und wiederherstellen. Für die optionale IGDB-Suche hinterlegst du eine eigene Client-ID und ein App Access Token. Mit **„Mit Server verbinden“** nutzt du dein Serverkonto und synchronisierst deine Sammlung zwischen Web und Android. Lade die APK aus den [GitHub-Releases](https://github.com/mehmet-b-90/games_collection/releases) herunter. Weitere Hinweise stehen in der [Android-Anleitung](android/README.md).

Entwickelt mit Unterstützung von OpenAI Codex.

## Wesentliche Funktionen

- **Sammlung** · Spiele mit Status, Bewertung, eigener Spielzeit und Covern verwalten. Pro Titel mehrere digitale oder physische Exemplare mit Plattform, Ausgabe und zugehörigen DLCs erfassen.
- **IGDB** · Spieldaten und Cover suchen, Genres, Themen und Spielzeit-Richtwerte ansehen, beliebte Titel entdecken und eine Wunschliste führen.
- **Importe** · Steam- und PlayStation-Bibliotheken nach Vorschau importieren, Spielzeiten übernehmen und PlayStation-Trophäen in der eigenen Sammlung anzeigen und aktualisieren.
- **Überblick** · Filtern, sortieren und Statistiken ansehen. Mit **Was soll ich spielen?** passende Vorschläge aus der eigenen Sammlung ziehen.
- **Gemeinsam nutzen** · Eigene Benutzerkonten mit optionaler Zwei-Faktor-Anmeldung, Profilbilder, kontoweite Spielvorgaben und gegenseitiger Lesezugriff für bestätigte Freunde.
- **Serververwaltung** · Benutzer, Registrierungswege, Datenschutz und Impressum verwalten sowie konsistente Datenbank-Backups herunterladen.

## Selbst hosten mit Docker oder Podman

### 1. Einrichtung vorbereiten

Du brauchst einen Linux-Server mit **AMD64 oder ARM64**, **Git** und entweder **Docker mit Compose** oder **Podman mit einem Compose-Provider**, beispielsweise `podman-compose`. Für öffentlichen Zugriff brauchst du eine Domain und HTTPS über einen Reverse-Proxy.

Hole die Konfigurationsvorlagen und lege das Datenverzeichnis an. Bei einer bestehenden Installation verwende deren Konfiguration und Daten weiter.

```bash
git clone https://github.com/mehmet-b-90/games_collection.git
cd games_collection
mkdir -p data
```

Das fertige Image `ghcr.io/mehmet-b-90/games_collection:latest` wird beim Start heruntergeladen. Die SQLite-Datenbank liegt dauerhaft unter `./data/database.db`. Der Containerbenutzer mit UID/GID `1000:1000` benötigt Schreibzugriff auf `data/`. Bei Rootless-Podman die Benutzerzuordnung beachten, bei SELinux gegebenenfalls den Mount auf `./data:/app/data:Z` setzen. [Hilfe zu Schreibrechten und Benutzerzuordnung](docs/SERVER_BETRIEB.md#sqlite-startfehler-beim-bind-mount)

### 2. Compose-Vorlage wählen

| Vorlage | Einsatz | Anpassung |
| --- | --- | --- |
| [compose-standalone.yaml.example](compose-standalone.yaml.example) | Games Collection mit vorhandenem Reverse-Proxy | Externes Netzwerk `caddy` an das Netzwerk des Proxys anpassen. Proxy-Ziel ist `games_collection:5000`. |
| [compose-combi.yaml.example](compose-combi.yaml.example) | Games Collection und Caddy gemeinsam | Domain in `conf/Caddyfile` eintragen. Ports 80 und 443 müssen erreichbar sein, 443/UDP wird ebenfalls veröffentlicht. |

Kopiere **eine** Vorlage als `compose.yaml`. Für die Kombination mit Caddy beispielsweise so, sofern noch keine eigene `compose.yaml` vorhanden ist.

```bash
cp compose-combi.yaml.example compose.yaml
mkdir -p conf site
```

Lege anschließend `conf/Caddyfile` an und ersetze die Beispieldomain. Ihr DNS-Eintrag muss auf deinen Server zeigen.

```caddyfile
spiele.example.org {
    reverse_proxy games_collection:5000
}
```

Caddy speichert Zertifikate und Zustand in den Volumes `caddy_data` und `caddy_config`.

Für **Heimnetzbetrieb ohne Proxy** nimm die Standalone-Vorlage. Entferne den `networks`-Eintrag am Dienst und den abschließenden `networks`-Block. Aktiviere am Dienst stattdessen die auskommentierte Portfreigabe.

```yaml
    ports:
      - "7000:5000"
```

Deine lokale `compose.yaml` bleibt von Git ignoriert. Im Repository werden nur die Vorlagen weitergegeben.

### 3. Die .env-Datei einrichten

Kopiere bei einer Neuinstallation die Vorlage und erzeuge einen zufälligen Anwendungsschlüssel.

```bash
cp .env.example .env
openssl rand -hex 32
```

Öffne `.env`, trage die Ausgabe als `SECRET_KEY` ein und ergänze die Zugangsdaten. Bewahre die Datei privat auf.

| Variable | Zweck |
| --- | --- |
| `SECRET_KEY` | Eigener zufälliger Schlüssel für die Anwendung. Bei Updates beibehalten. |
| `TWITCH_CLIENT_ID`, `TWITCH_CLIENT_SECRET` | Zugang zur IGDB-Spielesuche und zu Entdecken. |
| `SESSION_COOKIE_SECURE` | `true` bei HTTPS, `false` für lokalen HTTP-Betrieb. |
| `LOGIN_TRUSTED_PROXIES` | Hinter einem Proxy dessen vertrauenswürdige IP-Adressen bzw. Netze für die Anmeldedrosselung. Ohne Proxy leer lassen. |
| `STEAM_WEB_API_KEY`, `STEAM_PUBLIC_URL` | Optionaler Steam-Import. Als öffentliche URL die von Browser und Android verwendete HTTPS-Adresse eintragen. |
| `PLAYSTATION_CLIENT_ID`, `PLAYSTATION_CLIENT_SECRET` | Optionale PlayStation-Anbindung. |
| `SMTP_*` | Optionale E-Mail-Benachrichtigungen an den Admin bei Registrierungsanfragen. |

Für **IGDB** registrierst du im Twitch Developer Portal mit einem Twitch-Konto und aktivierter Zwei-Faktor-Authentifizierung eine Anwendung vom Typ **Confidential**. Als Weiterleitungsadresse dient `http://localhost`. Übernimm die Client-ID und ein dort erzeugtes Client-Secret in `.env`. [Twitch Developer Portal](https://dev.twitch.tv/console/apps) · [IGDB-Anleitung](https://api-docs.igdb.com/#account-creation)

Den optionalen Steam-Schlüssel erhältst du über die [Steam-Web-API-Registrierung](https://steamcommunity.com/dev/apikey). Die experimentelle PlayStation-Anbindung verwendet die Client-Daten des [Community-Tokenflusses](https://psn-api.achievements.app/authentication/authenticating-manually). Hinter dem HTTPS-Proxy muss `X-Forwarded-Proto` korrekt gesetzt sein und der App-Port intern bleiben. Den persönlichen Sony-Sitzungscode gibst du später im PlayStation-Dialog deines Servers ein.

Details zu [Proxy-Adressen](docs/SERVER_BETRIEB.md#anmeldedrosselung-und-reverse-proxy) und [SMTP](docs/SERVER_BETRIEB.md#registrierung-und-smtp) stehen in der Betriebsanleitung.

### 4. Starten und anmelden

Führe die Befehle im Verzeichnis mit `compose.yaml` und `.env` aus.

| Docker | Podman |
| --- | --- |
| `docker compose config --quiet` | `podman compose config --quiet` |
| `docker compose pull` | `podman compose pull` |
| `docker compose up -d` | `podman compose up -d` |
| `docker compose ps` | `podman compose ps` |

Öffne deine HTTPS-Domain oder bei direkter Portfreigabe `http://SERVER-IP:7000`. Das zuerst registrierte Konto erhält Administratorrechte und öffnet die Serververwaltung. Lege für die eigene Sammlung ein separates reguläres Konto an. Unter **Serververwaltung → Registrierung** kannst du anschließend Einladungen oder Admin-Freigaben einrichten. Bis zur Auswahl eines geschützten Modus bleibt die Registrierung offen.

**Updates** · Synchronisiere ausstehende Android-Änderungen und lade unter **Serververwaltung → Wartung** ein Datenbank-Backup herunter. Aktualisiere anschließend mit `compose pull` und `compose up -d` deiner Container-Engine. Verwende dieselbe `.env` und dasselbe Datenverzeichnis weiter. Nach Änderungen an `.env` erstelle den App-Container mit `docker compose up -d --force-recreate games_collection` beziehungsweise `podman compose up -d --force-recreate games_collection` neu. [Betrieb, Migrationen und Wiederherstellung](docs/SERVER_BETRIEB.md)

## Administrator-Passwort zurücksetzen

Für ein optionales zweites Anmeldemerkmal verwende **Serververwaltung → Sicherheit** beziehungsweise bei regulären Konten **Einstellungen → Sicherheit**. Die Einstellung gilt im Web und in Android. [Authenticator-App einrichten und Wiederherstellungscodes sichern](docs/SERVER_BETRIEB.md#zwei-faktor-anmeldung-mit-authenticator-app)

Bei vergessenem Passwort führe auf dem Server **einen** der folgenden Befehle im Compose-Verzeichnis aus. Der App-Container muss laufen.

```bash
# Docker
docker compose exec -T games_collection python -m files.reset_admin_password

# Podman
podman compose exec -T games_collection python -m files.reset_admin_password
```

Bei mehreren Admin-Konten hänge den Benutzernamen an, beispielsweise `python -m files.reset_admin_password "Admin"`. Der Befehl erzeugt ein zufälliges Passwort und gibt es nach erfolgreichem Speichern einmal im Terminal aus. Melde dich damit an und ändere es unter **Serververwaltung → Sicherheit**. Halte die Terminalausgabe vertraulich.

## Screenshots

### Web

**Cinematic Dark**

![Sammlung in Cinematic Dark](docs/screenshots/2026-12-20/web-sammlung-cinematic.png)

**Editorial Shelf**

![Sammlung in Editorial Shelf](docs/screenshots/2026-12-20/web-sammlung-editorial.png)

<details>
<summary>Entdecken, Freunde, DLCs, Statistik und Einstellungen</summary>

| Entdecken | Freunde |
| --- | --- |
| ![Beliebte Spiele entdecken](docs/screenshots/2026-12-20/web-entdecken.png) | ![Freunde und Anfragen](docs/screenshots/2026-12-20/web-freunde.png) |

| DLCs je Exemplar | Statistik | Einstellungen |
| --- | --- | --- |
| ![DLC-Auswahl im Exemplardialog](docs/screenshots/2026-12-20/web-dlcs.png) | ![Sammlungsstatistik](docs/screenshots/2026-12-20/web-statistik.png) | ![Profilbild und Konto](docs/screenshots/2026-12-20/web-einstellungen.png) |

</details>

### Android

Die Bilder lassen sich für die vollständige Ansicht öffnen.

| Sammlung | Entdecken | Filter |
| --- | --- | --- |
| <a href="docs/screenshots/2026-12-20/android-sammlung.jpg"><img src="docs/screenshots/2026-12-20/android-sammlung.jpg" width="240" alt="Android-Sammlung"></a> | <a href="docs/screenshots/2026-12-20/android-entdecken.jpg"><img src="docs/screenshots/2026-12-20/android-entdecken.jpg" width="240" alt="Android-Entdecken"></a> | <a href="docs/screenshots/2026-12-20/android-filter.jpg"><img src="docs/screenshots/2026-12-20/android-filter.jpg" width="240" alt="Android-Filter"></a> |

| Statistik | Profil |
| --- | --- |
| <a href="docs/screenshots/2026-12-20/android-statistik.jpg"><img src="docs/screenshots/2026-12-20/android-statistik.jpg" width="240" alt="Android-Statistik"></a> | <a href="docs/screenshots/2026-12-20/android-profil.jpg"><img src="docs/screenshots/2026-12-20/android-profil.jpg" width="240" alt="Android-Profil"></a> |
