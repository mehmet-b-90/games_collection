# Games Collection – Projektkontext

## Zusammenführung von 0.70 auf main – 22.12.2026

Auf Betreiberauftrag wird `android/serverless` in `main` zusammengeführt. Der Stand enthält den eigenständigen Android-Modus, TOTP, den Würfel für Spielvorschläge und die aktualisierten Android-Update-Hinweise. Der Branch-Abgleich vor dem Merge bestätigte GitHub `main` auf `e9015ce` und GitHub `android/serverless` auf `4b34189`. Android und Server/Web führen Version 0.70, Android mit VersionCode 17.

## Würfel für Spielvorschläge in Android – 22.12.2026

Nach Freigabe des Entwurfs sitzt „Was soll ich spielen?“ im eigenständigen Modus und im Servermodus als Würfel direkt links neben der Lupe in der oberen Sammlungsleiste. Die Schaltfläche öffnet den vorhandenen Vorschlagsdialog und trägt für die Sprachausgabe dessen Namen. Unterhalb der Sortierung beginnt die Sammlung direkt mit den Spielen, sofern kein Statushinweis angezeigt wird.

76 Release-JVM-Tests und Release-Lint bestanden. Die lokale APK 0.70 mit VersionCode 17 wurde gebaut und auf v2-Signatur, Würfelgrafik und zugänglichen Namen geprüft. Die Sichtprüfung auf einem Android-Gerät steht aus. [Android-Prüfung](ANDROID_REVIEW.md#würfel-für-spielvorschläge--22122026)

## Branch-Übergabe und Server-Image 0.70 – 22.12.2026

Auf Betreiberauftrag wird der Stand 0.70 auf `android/serverless` nach GitHub übertragen. Der erste Push des neuen Branches stößt die einmalige Veröffentlichung des Server-Images als `:latest` und mit Commit-SHA an. Die Pipeline prüft Backend und Containerstart auf AMD64 und veröffentlicht für AMD64 und ARM64. Reguläre `:latest`-Builds laufen weiterhin über `main`. Die Versionshinweise im Branch sind Teil des Quellstands.

Push und Abgleich per `git ls-remote` bestätigt: `android/serverless` steht auf `4b341898e990b0093d3a479528298ecd313e2f7d`, `main` auf `e9015ce`. Lokal bestanden 134 Backendtests. Der [GitHub-Actions-Lauf](https://github.com/mehmet-b-90/games_collection/actions/runs/51110273392) war erfolgreich. GHCR lieferte für `:latest` und den Commit-Tag denselben Index-Digest `sha256:3c7b6c83387d0505166062de1e6f4ad6b4395a71da8b52c0bd55855ace008fd2`. Die Image-Konfigurationen für Linux/AMD64 und Linux/ARM64 tragen beide die Revision `4b34189`. Laufende Instanzen wurden bei diesem Schritt nicht geprüft.

## Android-Betriebsarten in der README

Den vom Betreiber vorab freigegebenen Android-Absatz unverändert übernommen. Die Einleitung beschreibt nun die Nutzung mit eigenem Server oder eigenständig auf Android. Der bestehende SQLite-Hinweis bezieht sich weiterhin auf den Server. README-Diff und `git diff --check` geprüft.

## SQLite-Hinweis in der README

Auf Betreiberauftrag in der Projektvorstellung ergänzt, dass der Server seine Daten in einer SQLite-Datenbank speichert und `database.db` im persistenten Datenverzeichnis liegt. README-Diff und `git diff --check` geprüft.

## Statusfilter der Web-Sammlung – 22.12.2026

Die Standardoption unter „Filtern“ → „Status“ heißt auf Betreiberwunsch „Alle“. Im gemeinsamen Web-Template und in der Filterlogik geprüft, dass der leere Optionswert weiterhin für alle Status gilt.

## Gemeinsame Version 0.70 – 22.12.2026

Auf Betreiberauftrag führen Android und Server/Web im Arbeitsbaum auf `android/serverless` die Version 0.70 aus `files/VERSION`. Android verwendet VersionCode 17. Der Build enthält den eigenständigen Android-Modus und basiert auf dem lokalen Commit `8a0d7ed` mit TOTP. Der lesende GitHub-Abgleich zeigte `main` auf `e9015ce` mit Version 0.60.

134 Backendtests und 76 Android-Release-JVM-Tests bestanden. Das lokale Podman-Prüfimage lieferte HTTP 200 für `/health` und zeigte „Web-Version 0.70“ in Web-App und Serververwaltung. Der auf 0.60 begrenzte Bestandsnachimport ist in 0.70 inaktiv. Release-Lint meldete keine Befunde. APK und App-Bundle sind signiert, tragen 0.70 / Code 17 und verwenden R8. Versionsanzeige im APK-Code sowie das eingebettete Bundle-Mapping wurden verifiziert. Die Geräteprüfung steht aus. [Serverprüfung](SERVER_REVIEW.md#serverweb-070--22122026) · [Android-Prüfung](ANDROID_REVIEW.md#android-070--22122026) · [Play-Bundle](android/PLAY_STORE.md#signiertes-app-bundle-070--22122026)

## Eigenständiger Android-Modus umgesetzt – 22.12.2026

Nach Freigabe von Plan und Mockup den bisherigen Projektstand auf `main` als `8a0d7ed` gesichert und `android/serverless` davon angelegt. Die Android-Ersteinrichtung bietet „Eigenständig“ und „Mit Server verbinden“. Eine gespeicherte Serveradresse führt weiterhin in den bisherigen Anmelde- und Synchronisierungsablauf. Der separate Gerätespeicher des eigenständigen Modus hält Spiele, Exemplare, eigene Cover und Wunschliste ohne Synchronisierungswarteschlange. Freunde, Serverkonto, Synchronisierung und die servergebundenen Importfunktionen sind in diesem Modus ausgeblendet.

Für den optionalen IGDB-Zugang prüft Android Client-ID und App Access Token über Twitch und IGDB. Der Zugang wird getrennt vom Serverzugang mit Android Keystore geschützt und ist in den Einstellungen ersetzbar. Titelsuche, DLC-Katalog, IGDB-Spielzeiten und Erscheinungstermine werden bei Bedarf direkt abgerufen. Export und bestätigte Wiederherstellung verwenden ein versioniertes JSON-Format mit eigenen Covern und Wunschliste. Zugangsdaten sind davon ausgeschlossen.

`testReleaseUnitTest lintRelease assembleRelease --offline` bestand mit JDK 17. 76 Release-JVM-Tests liefen erfolgreich, Release-Lint meldete keine Befunde. Die lokale APK (0.60, Code 16) wurde gebaut und ihre v2-Signatur geprüft. ADB meldete kein angeschlossenes Gerät. Native Sichtprüfung beider Designs, Geräte-Update und Abruf mit einem echten persönlichen IGDB-Token stehen aus. Die Android-Änderungen liegen lokal auf dem angeforderten Branch. [Android-Prüfprotokoll](ANDROID_REVIEW.md#eigenständiger-android-modus--22122026) · [Android-Anleitung](android/README.md#eigenständig-starten)

## Entwurf für eigenständigen Android-Betrieb – 22.12.2026

Der Betreiber beauftragt einen eigenständigen Android-Modus neben dem bisherigen Serverbetrieb und möchte Plan und Mockup vor der Umsetzung sehen. Bei der Ersteinrichtung soll die App zwischen „Eigenständig“ und „Mit Server verbinden“ wählen lassen. Bestehende Serverinstallationen sollen ihre Einrichtung beim Update behalten.

Der Entwurf sieht eine getrennte, dauerhaft auf dem Gerät gespeicherte Sammlung mit eigenen Covern, lokaler Wunschliste, Export und Wiederherstellung vor. Im Lokalmodus entfallen die servergebundenen Aktionen für Freunde, Synchronisierung, Kontoverwaltung, Steam und PlayStation. Die IGDB-Suche ist optional und verwendet eine eigene Client-ID und ein extern erzeugtes App Access Token. Der Zugang soll getrennt vom Serverzugang geschützt gespeichert werden und sich in den Einstellungen ersetzen lassen. Manuelles Erfassen bleibt offline möglich.

Geprüft wurden der damalige Android-Einstieg, die bestehende Offline-Ablage und der direkte IGDB-Suchpfad. Das klickbare Mockup wurde im Browser in beiden Designs bei 320 und 736 Pixel Breite auf beide Einrichtungswege geprüft. Der Betreiber hat Plan und Mockup anschließend freigegeben.

## Lizenzoptionen MIT und AGPL geprüft – 21.12.2026

Für den eigenen Code von Web, Server und Android ist MIT die Empfehlung bei möglichst einfacher Weitergabe. Wenn Änderungen an fremd betriebenen Servern deren Nutzern zugänglich sein sollen, erfüllt AGPL-3.0-only dieses Ziel. Die Prüfung des lokalen 0.60-Arbeitsbaums, der Paketmetadaten, der lokalen Android-Release-Artefakte und des lokalen Debian-basierten Serverimages ergab kein Hindernis in den geprüften Anwendungsbibliotheken. Beim Weitergeben des Images gelten insbesondere die Quellcodepflichten der Debian-Komponenten. In APK und AAB fehlt der Lizenztext von CommonMark. Die Betreiberentscheidung steht aus. Paketgenaue Prüfung der tatsächlich veröffentlichten Artefakte und Rechteprüfung für fremde Medien sind offen. [Lizenzprüfung](docs/LIZENZPRUEFUNG.md)

## Zwei-Faktor-Anmeldung mit TOTP umgesetzt – 21.12.2026

Nach Freigabe des Entwurfs enthält der Web-Einstellungsdialog den Reiter „Sicherheit“ zwischen „Konto“ und „Info“. Dort lassen sich das Passwort getrennt ändern und die kontoweite Zwei-Faktor-Anmeldung einrichten. Die Serververwaltung bietet TOTP im vorhandenen Reiter „Sicherheit“. Android bietet eine native Einrichtung im Profil und fragt den Code direkt nach der Passwortprüfung ab. Die optionale Einrichtung nutzt einen QR-Code oder kopierbaren Schlüssel und gibt nach Bestätigung zehn Wiederherstellungscodes einmalig aus. Für den Verlust der App erlaubt eine gerade per Wiederherstellungscode abgeschlossene Anmeldung innerhalb von fünf Minuten die Deaktivierung mit aktuellem Passwort. TOTP-Schlüssel sind verschlüsselt, Wiederherstellungscodes gehasht. Aktivierung und Deaktivierung widerrufen alle anderen serverseitigen Sitzungen einschließlich dauerhafter Anmeldungen.

Die Änderung ist im lokalen Quellstand 0.60 / Android-Code 16 umgesetzt. 134 Backendtests, 70 Android-Release-JVM-Tests und Release-Lint bestanden. Firefox prüfte mit Gunicorn beide Webdesigns bei 320, 390 und 1.366 px. Es gibt eine signierte lokale Release-APK mit R8-Mapping. Offen bleiben die Bereitstellung auf dem VPS, Veröffentlichung und die Prüfung auf einem physischen Android-Gerät. [Serverprüfung](SERVER_REVIEW.md#zwei-faktor-anmeldung-mit-totp--21122026) · [Android-Prüfung](ANDROID_REVIEW.md#native-zwei-faktor-anmeldung--21122026) · [Serverbetrieb](docs/SERVER_BETRIEB.md#zwei-faktor-anmeldung-mit-authenticator-app)

## Entwurf für Zwei-Faktor-Anmeldung mit TOTP – 21.12.2026

Der Betreiber möchte eine optionale Zwei-Faktor-Anmeldung je Konto und vor der Umsetzung einen Plan mit Mockup sehen. Im Entwurf erhält der Web-Einstellungsdialog den Reiter „Sicherheit“ zwischen „Konto“ und „Info“. Dorthin wandern die Passwortänderung und die Verwaltung des zweiten Faktors. Der Benutzername und seine Bestätigung, Profilbild, Importe, Abmelden und Kontolöschung bleiben bei „Konto“. Das Mockup zeigt Einrichtung, Bestätigung und Wiederherstellung in Cinematic Dark und Editorial Shelf.

Der anschließend freigegebene Entwurf umfasste kontoweite Aktivierung nach Passwortbestätigung und gültigem App-Code, einmalig sichtbare Wiederherstellungscodes, eine native Codeabfrage sowie Sicherheitseinstellungen für Android und Administratorkonten. Geprüft wurden der damalige Quellstand der Einstellungen und Anmeldewege sowie die Vorgaben für Codes und Wiederherstellung. [OWASP zu MFA](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html) · [NIST zu Authenticator-Codes](https://pages.nist.gov/800-63-4/sp800-63b/authenticators/)

## README neu aufgebaut – 20.12.2026

Übergabe abgeschlossen. Commit `e9015ce` mit README, zwölf Screenshots und zugehörigen Dokumentationsänderungen erfolgreich nach `origin/main` gepusht. `git ls-remote` bestätigt denselben vollständigen Commit wie der lokale HEAD. Die unabhängigen lokalen Android-/Play-Notizen und übrigen Kontextänderungen bleiben erhalten.

Auf Betreiberauftrag die README vollständig neu gegliedert. Auf das Inhaltsverzeichnis folgen Vorstellung von Web/Server und Android, wesentliche Funktionen, schrittweise Selbsthosting-Anleitung für Docker und Podman, Administrator-Passwort-Reset und Screenshots. Die Anleitung erläutert die beiden Compose-Beispiele, `.env`, IGDB-Zugang, optionale Importe, Proxybetrieb und den persistenten Datenordner. Die ausführliche Betriebsanleitung bleibt verlinkt. Fachliche Rückverweise aus Android-README und Serverbetrieb wurden auf die neuen Ziele angepasst.

Zwölf unterschiedliche angehängte Screenshots wurden unverändert unter `docs/screenshots/2026-12-20/` übernommen. Der zusätzliche Zwischenablage-Anhang ist bytegleich mit dem Web-Statistikbild und wird einmal dargestellt. Die README zeigt beide Webdesigns, weitere Webansichten aufklappbar und alle fünf Androidansichten als anklickbare Vorschauen. Ältere Screenshotdateien bleiben erhalten.

Geprüft: lokale Dateiziele und Sprungmarken der README, Rückverweise, Bash-Syntax der Befehlsblöcke, YAML-Struktur und Netzwerkverweise der vorhandenen Compose-Vorlagen. Alle zwölf Bilddateien sind lesbar und per SHA-256 identisch mit den bereitgestellten Originalen. `git diff --check` ohne Befunde. README von rund 1.834 auf 1.148 Wörter verkürzt. Keine erneute Laufzeitprüfung der Container oder des Passwort-Resets und keine GitHub-Renderingprüfung. Anschließend Commit und Push der README samt zwölf Screenshots und zugehörigen Dokumentationsverweisen beauftragt. Die unabhängigen Android-/Play-Prüfnotizen und übrigen lokalen Kontextänderungen bleiben außerhalb dieses Commits.

## Play-Vorschau für Android 0.60

Der Betreiber-Screenshot zeigt VersionCode 16 in der Vorschau des geschlossenen Tests mit einer Warnung zu nativen Debugsymbolen. Die lokale Prüfung verglich alle vier Bibliotheksdateien mit AndroidX Graphics Path 1.0.1 und bestätigte das eingebettete R8-Mapping. Die genaue Einordnung und der von Google dokumentierte Rollout-Status bei Warnungen stehen im [Play-Prüfprotokoll](android/PLAY_STORE.md#play-warnung-zu-nativen-debugsymbolen). Der Start des Rollouts ist offen.

## Quellcodeübergabe 0.60 – 20.12.2026

GitHub `main` wurde auf Commit `e12442d` abgeglichen. Der Stand umfasst Server/Web und Android 0.60 (Android-Code 16), Genres und Themen mit einmaligem Bestandsnachimport, Spielvorschläge, DLCs je Exemplar, die Entfernung der Web-PWA und Android-Update-Hinweise. Vor dem Commit bestanden 129 Backendtests mit temporären Datenbanken sowie `git diff --check`. Aus dem gepushten Commit wurden die signierte APK und das signierte App-Bundle gebaut. 69 Android-Release-Tests bestanden und Release-Lint meldete keine Befunde. Versionsmetadaten, Signaturen, Update-Hinweise und das zum Bundle gehörende R8-Mapping wurden verifiziert. Die Geräteprüfung und Veröffentlichung stehen aus. [Android-Prüfung](ANDROID_REVIEW.md#android-release-aus-dem-github-stand-060--20122026) · [Play-Bundle](android/PLAY_STORE.md#signiertes-app-bundle-060--20122026)

## Android-Update-Hinweise – 20.12.2026

Nach Freigabe des Betreibers zeigt Android beim ersten Start nach einem Update den scrollbaren Dialog „Neu in Version x.xx“. Der Betreiber pflegt die Inhalte in der zur Version passenden Markdown-Datei. Der Android-Build liefert sie mit, damit der Dialog auch offline und vor der Anmeldung funktioniert. Die vier vorhandenen Android-Stichpunkte wurden unverändert für 0.60 übernommen. Die App merkt sich das Schließen lokal je Version. Bei Neuinstallationen und fehlenden oder leeren Hinweisen bleibt der Dialog aus.

69 Release-JVM-Tests bestanden. Release-Lint und der signierte Build 0.60 / Code 16 waren erfolgreich. Markdown-Datei, Überschrift, Versionsmetadaten und v2-Signatur wurden in der APK geprüft. Die Sichtprüfung in Cinematic Dark und Editorial Shelf auf einem Android-Gerät steht aus. [Markdown-Datei](android/app/src/main/assets/whats-new/0.60.md) · [Android-Prüfung](ANDROID_REVIEW.md#android-update-hinweise--20122026)

## IGDB-Themen und kombinierte Spielvorschläge in 0.60 – 20.12.2026

Nach Prüfung und Auftrag des Betreibers werden IGDB-Genres und IGDB-Themen getrennt im Spiel gespeichert. „Action“ wird als Thema geführt. Web und Android zeigen in der letzten Zeile der Spieldaten links „Genre“ und rechts „Thema“ mit der Gestaltung der übrigen Felder. Beide Filter lassen sich in „Was soll ich spielen?“ mit Besitzplattform und Spielstatus kombinieren. Android übernimmt die Themen mit der Sammlung für die Offline-Ansicht und Offline-Vorschläge. Neue IGDB-Zuordnungen und persönliche Importe erfassen beide Listen. [Doom II bei IGDB](https://www.igdb.com/games/doom-ii)

Der automatische **Bestandsnachimport von Genre und Thema** läuft je Konto einmalig und ausschließlich in **Version 0.60**. Web und Android teilen sich den serverseitigen Fortschritt. Der Themen-Nachimport hat einen eigenen Abschlussstatus, damit Konten mit abgeschlossenem Genre-Nachimport ihre noch offenen Themen erhalten. Eine additive Migration entfernt die frühere Ergänzung „Action“ aus den gespeicherten Genres. Der Abruf speichert auch bestätigte Leerlisten und lässt bereits gespeicherte Listen, Spielversionen und Android-Schreibpayloads bestehen.

129 Backendtests, 63 Android-Release-JVM-Tests und Release-Lint bestanden. Firefox prüfte den Nachimport, beide Datenfelder und kombinierte Filter in Cinematic Dark und Editorial Shelf bei 320, 390 und 1.366 px. Das lokale Server-Image und die v2-signierte APK 0.60 / Code 16 wurden geprüft. Android-Sichtprüfung auf einem Gerät und produktive Bereitstellung stehen aus. [Server- und Webprüfung](SERVER_REVIEW.md#igdb-themen-und-kombinierte-spielvorschläge--20122026) · [Android-Prüfung](ANDROID_REVIEW.md#igdb-themen-und-kombinierte-spielvorschläge--20122026)

## Web-PWA entfernt – 20.12.2026

Auf Auftrag des Betreibers entfallen Manifest, Installationsfunktion, Offline-Seite, Service Worker und die ausschließlich dafür exportierten Web-Icons. Die Web-Einstellungen zeigen Darstellung, Spielvorgaben, Konto und Info. Favicon und sichtbares Projektlogo werden weiterverwendet.

Beim Online-Aufruf von Anmeldung, Sammlung oder Serververwaltung meldet die Seite eine vorhandene Games-Collection-Registrierung ab und löscht die zugehörigen versionierten Browsercaches. Damit ist der Wechsel auch bei einem Browser möglich, der seine frühere Registrierung nicht von selbst aktualisiert. Ein vom Betriebssystem verwaltetes Startsymbol kann bestehen bleiben. Die Änderung liegt im lokalen Quellstand 0.60. Die Bereitstellung steht aus. [Server- und Webprüfung](SERVER_REVIEW.md#entfernung-der-web-pwa--20122026)

## Gespeicherte Genres und Bestandsnachimport 0.60 – 20.12.2026

Dieser Abschnitt dokumentiert die frühere Genre-Umsetzung in 0.60. Der Eintrag zu IGDB-Themen oben beschreibt die aktuelle Einordnung von „Action“ und die neue Anordnung der Spieldaten.

Der Betreiber hat die Genrezeile für Web und Android am Ende der Spieldaten in derselben Gestaltung wie die restlichen Felder freigegeben. IGDB-Genres einschließlich des Themas „Action“ werden als Liste je Spiel gespeichert. Die Genreauswahl im Vorschlagsdialog verwendet diese Liste. Android synchronisiert sie im regulären Offline-Bestand. Neue IGDB-Zuordnungen sowie Steam- und PlayStation-Importe speichern die Genres serverseitig. Spiele ohne IGDB-Zuordnung zeigen einen Strich und sind ohne Genrefilter weiter auswählbar.

Der Bestandsnachimport ist auf 0.60 begrenzt. Er startet nach der Web-Anmeldung auf der Sammlung oder beim Android-Sammlungsabruf mit Serververbindung. Web und Android verwenden einen gemeinsamen Fortsetzungsstand je Konto. Bestätigte Genrelisten einschließlich leerer Listen werden stapelweise gespeichert. Nach einem Ausfall bleiben nur die offenen Spiele für einen erneuten Abruf übrig. Die Anreicherung erhält Spielversionen, persönliche Felder und die bereits versuchten Android-Payloads. Das bisherige Genre-Verzeichnis ist für Vorschläge und Offline-Anzeige durch die Spieldatensätze ersetzt.

128 Backendtests, 63 Android-Release-JVM-Tests und Release-Lint bestanden. Die Startmigration erhielt in einer temporären Bestandsdatenbank 10 Titel und 23 Exemplare. Firefox prüfte den Ablauf und die farbliche Einordnung bei 320, 390 und 1.366 px in beiden Designs. Die v2-signierte Android-APK verwendet 0.60 / Code 16. Die Android-Sichtprüfung auf einem Gerät und die Bereitstellung stehen aus. [Server- und Webprüfung](SERVER_REVIEW.md#gespeicherte-genres-und-bestandsnachimport-060--20122026) · [Android-Prüfung](ANDROID_REVIEW.md#genres-in-den-spieldaten--20122026)

## Gemeinsame Version 0.60 – 20.12.2026

Auf Auftrag des Betreibers verwenden Server/Web und Android lokal **0.60** aus `files/VERSION`. Android verwendet **VersionCode 16**. Dieser Eintrag hält die Versionsanhebung vor der Genre-Freigabe fest. Der Umsetzungsstand der freigegebenen Genrezeile steht im Eintrag darüber.

127 Backendtests, 63 Android-Release-JVM-Tests und Release-Lint bestanden. Das neu gebaute lokale Server-Image lieferte „Web-Version 0.60“ über Gunicorn in beiden Designs sowie in der Serververwaltung aus. Die signierte APK meldet 0.60 / Code 16 und enthält „Android-Version 0.60“ im kompilierten Code. Die Geräteprüfung und die Bereitstellung stehen aus. [Serverprüfung](SERVER_REVIEW.md#versionsanzeige-060--20122026) · [Android-Prüfung](ANDROID_REVIEW.md#versionsanzeige-060--20122026)

## Spielvorschläge aus der Sammlung – lokal umgesetzt am 20.12.2026

„Was soll ich spielen?“ öffnet in der eigenen Sammlung einen Dialog in Web und Android. Der Dialog zieht einen Titel aus der gesamten eigenen Sammlung. Genre, Besitzplattform und Spielstatus lassen sich unabhängig von den Sammlungsfiltern kombinieren. Jedes Spiel zählt einmal. Bei einer erneuten Ziehung bleibt der aktuelle Vorschlag aus dem Lostopf. „Spiel öffnen“ führt zum vorhandenen Spieldialog.

Historischer Stand vor 0.60. Der damalige Genre-Cache wurde beim Öffnen des Vorschlagsdialogs gefüllt. Seit der Umstellung auf dauerhaft gespeicherte Genres verwendet der Dialog die Spiel­datensätze. Titel ohne Genreangaben bleiben bei „Alle Genres“ auswählbar. Die Vorschlagsfilter verändern keine Sammlungseinträge.

127 Backendtests, 63 Android-Release-JVM-Tests und Release-Lint bestanden. Eine temporäre SQLite-Bestandsdatenbank behielt Titel und Exemplar nach der Schemaergänzung. Die Firefox-Prüfung deckte beide Designs bei 320, 390 und 1.366 px ab. Die lokale APK verwendet 0.56 / Code 15. Android-Sichtprüfung auf einem Gerät und produktive Bereitstellung stehen aus. [Server- und Webprüfung](SERVER_REVIEW.md#spielvorschläge-aus-der-sammlung--20122026) · [Android-Prüfung](ANDROID_REVIEW.md#spielvorschläge-aus-der-sammlung--20122026)

## DLC-Besitz je Exemplar – lokal umgesetzt am 20.12.2026

Der Betreiber hat den klickbaren Entwurf für Web und Android freigegeben. Der Exemplardialog ergänzt „DLCs und Erweiterungen“ unter der Ausgabe. „Mein Besitz“ zeigt die ausgewählten Namen unter dem jeweiligen Exemplar. Im Web übernimmt der Dialog die Auswahl in den Spielentwurf. Android speichert aus den Spieldetails über die vorhandene Offline-Warteschlange und übernimmt die Auswahl im Spieleeditor zunächst in den Entwurf. Bestätigte Freunde sehen Plattform, Format und Ausgabe. Der gemeinsame IGDB-Katalog bleibt dem Hauptspiel zugeordnet.

Beim Upgrade erhält jedes vorhandene Exemplar die bisherige DLC-Auswahl des Titels, einschließlich identischer Exemplare. Ohne Exemplar bleibt die frühere Auswahl bis zur Bestätigung erhalten. Beim Anlegen des ersten Exemplars bietet der Dialog die vorausgewählten Häkchen an. Ein Import kann das erste Exemplar ohne Dialog erstellen. In diesem Fall erscheint das Angebot bei dessen Bearbeitung. Weitere Exemplare beginnen ohne Auswahl.

125 Backendtests und 61 Android-Release-JVM-Tests bestanden. Firefox prüfte die lokal laufende Webanwendung mit temporärer Datenbank bei 320, 390 und 1.366 px in beiden Designs. Release-Lint meldete 0 Befunde. Die lokale APK 0.56 / Code 15 ist mit v2-Signatur geprüft. PWA-Cache v51. Produktivbereitstellung und Android-Sichtprüfung auf einem Gerät stehen aus. [Exemplare](docs/EXEMPLARE.md#dlc-besitz-je-exemplar) · [Serverprüfung](SERVER_REVIEW.md#dlc-besitz-je-exemplar--20122026) · [Android-Prüfung](ANDROID_REVIEW.md#dlc-besitz-je-exemplar--20122026)

## Gemeinsame Anmeldedrosselung – lokal umgesetzt am 18.12.2026

Der Betreiber hat den öffentlichen Zugang bestätigt und die gemeinsame Drosselung für Web und Android beauftragt. Die Anwendung wartet ab dem fünften Fehlversuch je normalisiertem Benutzernamen oder dem zwölften je IP zunächst fünf Sekunden. Weitere Fehlversuche erhöhen die Wartezeit bis auf 30 Sekunden. SQLite speichert beide Zähler mit kurzer Laufzeit prozessübergreifend. Beide Clients zeigen die verbleibende Wartezeit aus der Serverantwort an. Der vorhandene Android-Client verarbeitet die Antwort bereits. Hinter einem Reverse-Proxy muss der Betreiber `LOGIN_TRUSTED_PROXIES` passend setzen, damit die Besucher-IP statt der Proxy-IP gezählt wird.

123 Backendtests, 59 Android-Release-JVM-Tests und Release-Lint bestanden. Die neue SQLite-Tabelle wurde mit vorhandenen Konto- und Sammlungsdaten geprüft. Die Implementierung liegt im lokalen Arbeitsbaum. Offen bleiben die Bereitstellung, die Proxy-Konfiguration und ein Anmeldetest auf dem VPS. [Serverprüfung](SERVER_REVIEW.md#gemeinsame-anmeldedrosselung--18122026) · [Serverbetrieb](docs/SERVER_BETRIEB.md#anmeldedrosselung-und-reverse-proxy)

## Beratung vor der Anmeldedrosselung – 18.12.2026

Für die Instanz im Freundeskreis wurden ein privater VPN-Zugang und ein öffentlicher Betrieb per HTTPS mit Einladungsmodus verglichen. Als erste Erweiterung der Anwendung wurde eine gemeinsame, zeitlich begrenzte Drosselung für Web- und Android-Anmeldungen vorgeschlagen. Ein zweiter Faktor mindestens für Admin-Konten bleibt eine spätere Option. Die Beratung beruht auf einer lokalen Quellcodeprüfung und dem Abgleich mit OWASP. [Serverprüfung](SERVER_REVIEW.md#anmeldeschutz--quellcodeprüfung-am-18122026)

## Fehlende IGDB-Spieldaten nach PlayStation-Import – 18.12.2026

Die bisherige IGDB-Suche verfehlte den vollständig großgeschriebenen PlayStation-Titel im gemeldeten Batman-Beispiel. Ein späterer Treffer konnte die Spieldaten eines vorhandenen Eintrags bisher ebenfalls nicht ergänzen. Der Server gleicht Käufe über die PlayStation-Store-Kennung oder über den vollständigen Titel ohne Beachtung der Groß- und Kleinschreibung ab. Die IGDB-Zuordnung muss auf der jeweiligen Plattform eindeutig sein.

Web und Android zeigen in der Vorschau „IGDB-Daten ergänzen“. Der bestätigte Reimport trägt verfügbare Werte in leere Felder am vorhandenen Sammlungseintrag ein. Bestehende Werte, Cover und Exemplare werden weiterverwendet. Bereits anderweitig verknüpfte IGDB-IDs führen zu keiner Zusammenlegung. Es ist keine Datenbankmigration nötig. Der Web-Cache steht auf v50.

120 Backendtests, 58 Android-Release-JVM-Tests, Release-Lint und der isolierte Gunicorn-Healthcheck bestanden. Ein Test mit simulierter PSN-Bibliothek und Live-IGDB ergänzte beim ursprünglichen Eintrag von „Batman: Arkham Knight“ alle sechs Felder aus dem Screenshot. Die Korrektur liegt lokal vor. Bereitstellung, persönlicher PSN-Abruf und Geräte-Sichtprüfung stehen aus. [Serverprüfung](SERVER_REVIEW.md#igdb-daten-im-playstation-import--18122026) · [Android-Prüfung](ANDROID_REVIEW.md#igdb-daten-im-playstation-import--18122026)

## Quellcodeübergabe 0.56 – 12.12.2026

Der Stand für GitHub `main` umfasst Server/Web und Android 0.56 (Android-Code 15), die Coverkorrekturen beim PlayStation-Import, eigene HTTPS-Zertifikate in Android, das Zurücksetzen des Admin-Passworts und den optimierten Android-Release-Build. Vor der Übergabe bestanden 115 Backendtests mit temporären Datenbanken. Gradle bestätigte 58 bestandene Android-Release-JVM-Tests und Release-Lint ohne Befunde. `git diff --check` war erfolgreich. Der Auftrag umfasst den Quellcode samt Projektdokumentation. APK, Play-Bundle und Laufzeitstände sind in den jeweiligen Einträgen dokumentiert.

## Google-Play-Bundle aus aktuellem Arbeitsbaum – 11.12.2026

Das signierte App-Bundle **0.56 / Code 15** wurde aus dem aktuellen Android-Arbeitsbaum neu erstellt. Darin enthalten sind die Änderungen an eigenen HTTPS-Zertifikaten, der PlayStation-Importvorschau und den Spieldaten-Beschriftungen. R8 lief im Full Mode. Der unkomprimierte DEX-Code umfasst 2.879.720 Byte und die zugehörige Zuordnungsdatei liegt im Bundle. `bundletool`, die Signaturprüfung mit Abgleich des bisherigen Uploadzertifikats, alle 58 Release-JVM-Tests und Release-Lint waren erfolgreich. Upload und Bewertung in Play Console stehen aus. [App-Bundle und Prüfsumme](android/PLAY_STORE.md#signiertes-app-bundle-056--11122026) · [Android-Prüfung](ANDROID_REVIEW.md#android-release-bundle-056--11122026)

## Frühere Typografie der Web-Spieldaten wiederhergestellt – 11.12.2026

Nach Sichtung hat der Betreiber die lokale Übernahme der Android-Typografie für das Web zurückgenommen. Die sechs Feldbeschriftungen im Web verwenden wieder 0,68 rem, Großbuchstaben und die gedämpfte Textfarbe des jeweiligen Designs. Auch der PWA-Cache steht wieder auf v49. Die freigegebene Android-Typografie gilt weiterhin für die App. [Web-Prüfung](SERVER_REVIEW.md#typografie-der-web-spieldaten--11122026)

## Android-Spieldaten: freigegebene Beschriftungen umgesetzt – 11.12.2026

Nach ausdrücklicher Freigabe des Akzentfarben-Mockups erscheinen alle sechs Feldbeschriftungen unter „Spieldaten“ fett, mit 12 sp und `colorScheme.primary`: helles Violett in Cinematic Dark, Terrakotta in Editorial Shelf. `GameMetadata` aktiviert die Hervorhebung am gemeinsamen `Metadata`-Baustein. Andere Metadaten etwa unter Info und die Werte behalten ihre Darstellung. Bestehende Anordnung und Abstände bleiben erhalten. Die nachfolgenden Mockup-Einträge dokumentieren die vorherige Entwurfsphase; die dort ausstehende Freigabe ist damit erteilt.

Prüfstand im [Android-Prüfprotokoll](ANDROID_REVIEW.md). Version 0.56 / Code 15 unverändert. Kein Commit, Push, Upload oder Release; vorbestehende lokale Änderungen erhalten.

## Android-Spieldaten: Schriftgewicht als Mockup – 11.12.2026

Der Betreiber wünscht fette Feldbeschriftungen, damit etwa Release, Entwickler und Publisher von ihren Werten unterscheidbar sind, und verlangt ausdrücklich vor der Änderung ein Mockup. Der aktuelle Bereich `GameMetadata` zeigt sechs Felder in zwei Spalten. Der vorgeschlagene Entwurf zeigt alle sechs Beschriftungen fett bei normal gesetzten Werten, mit bisherigen Abständen, Farben und Anordnung in beiden Designs. Ausschließlich Vorschau erstellt; App-Code unverändert, kein Build oder Veröffentlichung. Freigabe zur Umsetzung steht aus.

Folgewunsch: Schriftgröße um eine Stufe erhöhen und erneut zuerst als Mockup zeigen. In der Vorschau die fetten Feldbeschriftungen von 11 auf 12 angehoben (geplante Android-Größe: 12 sp); Werte weiterhin 14, Anordnung und Farben erhalten. Noch keine Freigabe oder Änderung am App-Code.

Weitere Vorschau auf Betreiberwunsch: alle sechs Beschriftungen weiterhin fett und 12 sp, jetzt in der jeweiligen Akzentfarbe (Cinematic Dark: helles Violett `#AA9BFF`, Editorial Shelf: Terrakotta `#A63E29`). Beide Designs im Mockup umschaltbar, Werte weiterhin normal gesetzt. App-Code unverändert; Umsetzung erst nach Freigabe.

## PlayStation-Cover in Android – 11.12.2026

Die Android-Vorschau kennzeichnet vorhandene Titel mit „Cover ergänzen“, wenn der Server beim erneuten Import ein fehlendes Standardcover nachtragen kann. Die App lädt danach die eigene Sammlung und übernimmt die Cover-Adresse in den lokalen Sammlungsstand. Bereits im Web ergänzte Cover erscheinen in Android nach der Synchronisierung desselben Kontos. Für das Nachtragen wird der Serverstand mit der PlayStation-Cover-Korrektur benötigt. [Importablauf](android/README.md#bibliotheksimporte) · [Android-Prüfung](ANDROID_REVIEW.md#playstation-cover-in-android--11122026)

## Eigene HTTPS-Zertifikate in Android – 11.12.2026

Im Serverdialog steht unter „HTTP für lokale Tests zulassen“ die Checkbox „Eigenes Zertifikat zulassen“. Sie zeigt die Aktion zur Auswahl eines öffentlichen X.509-Zertifikats im PEM- oder DER-Format an. Die App speichert die Auswahl mit der konfigurierten HTTPS-Adresse einschließlich Port. Sie prüft weiterhin Servernamen, Gültigkeit und Vertrauenskette. Die App akzeptiert ein selbst signiertes Serverzertifikat oder eine eigene CA. Browserfunktionen verwenden den Zertifikatsspeicher des Systems. Die Einrichtung ist im [Android-README](android/README.md#eigenes-https-zertifikat-im-heimnetz) beschrieben.

56 Release-JVM-Tests bestanden und Release-Lint meldete 0 Befunde. Neue Tests bestätigen die Ablehnung eines nicht ausgewählten oder abgelaufenen Zertifikats sowie eines abweichenden Hostnamens. Der zusätzliche lokale TLS-Test bestätigte eine von eigener CA signierte Serverkette und die Adressbindung. Die signierte APK 0.56 / Code 15 wurde lokal gebaut und verifiziert. Die Geräteprüfung im Heimnetz steht aus. [Android-Prüfung](ANDROID_REVIEW.md#eigene-https-zertifikate--11122026)

Nach der Fehlermeldung im Heimnetz wurde die laufende Caddy-Instanz lesend geprüft. `root.crt` aus deren Datenvolume validiert die Live-Kette und den IP-SAN für den veröffentlichten HTTPS-Port 7000. OpenSSL bestätigte TLS 1.2 und 1.3 ohne SNI. Der App-TLS-Code erreichte `/api/session` mit HTTP 200 über SunJSSE und Conscrypt auf der JVM. In einer isolierten Caddy-Instanz ließ sich bei unterschiedlicher Listener- und Zertifikats-IP ein TLS-Abbruch ohne SNI reproduzieren. `default_sni` behebt diesen Fall und ist im laufenden Caddy bereits konfiguriert. Ob dies auch den früheren Gerätefehler erklärt, ist offen. Der Serverdialog gibt nun unterschiedliche Hinweise für eine fehlgeschlagene TLS-Aushandlung, einen abweichenden Hostnamen, die Gültigkeitsdauer und die Vertrauenskette aus. [Android-Prüfung](ANDROID_REVIEW.md#caddy-mit-lokalem-tls-geprüft--11122026)

Der Betreiber bestätigte am 11.12.2026, dass die Android-Verbindung zur Caddy-Instanz im Heimnetz funktioniert. Zuvor wurde der Pfad des öffentlichen Stammzertifikats im Container abgeglichen.

## Admin-Passwort und Benutzerzählung – 11.12.2026

Der Reiter **Sicherheit** bündelt die Änderung der eigenen Admin-Zugangsdaten mit Prüfung des aktuellen Passworts. Für ausgesperrte Admins erzeugt der neue Terminalbefehl im App-Container ein Zufallspasswort und gibt es nach erfolgreicher Speicherung des Hashes auf stdout aus. Bei mehreren Admin-Konten ist der Benutzername erforderlich. Die Kennzahl „Registrierte Konten“ und der Reiter „Benutzer“ berücksichtigen ausschließlich reguläre Konten. Der PWA-Cache steht auf v48. Die Bereitstellung steht aus. [Serverbetrieb](docs/SERVER_BETRIEB.md#admin-passwort-ändern-oder-zurücksetzen) · [Prüfprotokoll](SERVER_REVIEW.md#admin-passwort-und-benutzerzählung--11122026)

## Version 0.56 und Play-Bundle – 10.12.2026

Die gemeinsame Version in `files/VERSION` steht auf **0.56**, der Android-VersionCode auf **15**. Das signierte lokale App-Bundle enthält die R8- und Anzeigeänderungen. Paket, Version, Uploadzertifikat und eingebettete R8-Zuordnungsdatei wurden geprüft. 54 Android-Release-Tests bestanden und Lint meldete 0 Befunde. Die APK enthält „Android-Version 0.56“. Ein neu gebautes lokales Podman-Image lieferte mit Gunicorn HTTP 200 für `/health` und zeigte „Web-Version 0.56“ in Web-App und Serververwaltung. Der Play-Upload und die erneute Console-Bewertung stehen aus. [Play-Bundle](android/PLAY_STORE.md#signiertes-app-bundle-056--10122026) · [Android-Prüfung](ANDROID_REVIEW.md#android-056--10122026) · [Serverprüfung](SERVER_REVIEW.md#serverweb-056--10122026)

## Android-Play-Hinweise zu R8 und randloser Anzeige – 10.12.2026

Auf Betreiberauftrag R8 für Android-Release-Builds aktiviert. Die vorhandene randlose Activity wurde um Insets für Displayausschnitte, Systemleisten und Tastatur in den eigenen Vollbilddialogen, der Navigation und der Suche ergänzt. Suchformular und Treffer scrollen gemeinsam. Der optimierte Vergleichsbuild bleibt bei 0.55 / Code 14. Die gemessene DEX-Größe sank von 22,37 auf 2,87 MB. Bundle-Struktur, Mapping und vorhandene Signierung sind geprüft. Die APK lief im Android-15-Emulator in beiden Designs. In Editorial Shelf funktionierte „Spiel hinzufügen“ im Querformat mit seitlicher Drei-Tasten-Navigation und ein Spiel ließ sich über den Editor speichern. Play listet den bisherigen Code 14 laut Betreiber-Screenshot. Die Korrektur liegt lokal vor. [Android-Prüfung](ANDROID_REVIEW.md#r8-und-randlose-anzeige--10122026) · [Play-Hinweise](android/PLAY_STORE.md#play-hinweise-zu-dex-und-randloser-anzeige--10122026)

## KI-Kennzeichnung für Play-Store-Assets geprüft – 10.12.2026

Googles Hilfe sieht die Selbsterklärung je Asset vor und nennt keine Ausnahme für teilweise KI-generierte Bilder. Für die mit ImageGen erstellte Vorstellungsgrafik ist das KI-Label empfohlen. Rahmen, Hintergrund und Verpixelung der echten App-Aufnahmen wurden ohne generative KI erstellt. Der Betreiber bestätigte am 10.12.2026 den Upload der Vorstellungsgrafik mit KI-Label und der vier Smartphone-Screenshots ohne KI-Label. Die öffentliche Darstellung und Googles Prüfung wurden noch nicht verifiziert. [Einordnung](android/PLAY_STORE.md#ki-kennzeichnung-der-store-assets--10122026)

## Fehlende Cover beim PlayStation-Import – behoben am 11.12.2026

Der Kaufimport speichert das PlayStation-Bild als Standardcover, wenn kein IGDB-Cover verfügbar ist. Bisher wurde das Bild aus der Kaufbibliothek verworfen. Ein bestätigter erneuter Import kann fehlende Standardcover bei bereits erfassten Titeln ergänzen. Die Web-Vorschau markiert diese Fälle mit „Cover ergänzen“. Gespeicherte Standardcover und eigene Cover bleiben erhalten. Die Korrektur nutzt das vorhandene Coverfeld und erfordert keine SQLite-Migration.

Alle 90 Backendtests bestanden. Chromium prüfte Neuimport und Ergänzung in Cinematic Dark und Editorial Shelf bei 390 und 1.366 px mit temporärer SQLite-Datenbank. Die Bibliotheksantwort war simuliert, das PlayStation-Testbild wurde über Sonys Bildserver geladen. Die Prüfung mit der persönlichen Sammlung und die Bereitstellung stehen aus. [Serverprüfung](SERVER_REVIEW.md).

Der Merge in den neueren Stand von `main` wurde mit 112 Backendtests und einer Wiederholung der Browserprüfung bestätigt. Die Web-Vorschau verwendet Cache v49.

## Google-Play-Smartphone-Screenshots erstellt – 10.12.2026

Sammlung, Entdecken, Filter und Profil aus Betreiberaufnahmen jeweils vollständig in einen Smartphone-Rahmen mit Außenabstand gesetzt. Vier RGB-PNGs mit 1.080 × 1.920 Pixeln geprüft, unter 8 MB je Datei und visuell kontrolliert. Die Serveradresse im Profil ist für den separaten Prüfzugang vorgesehen und im Store-Asset verpixelt. Der Upload ohne KI-Label wurde vom Betreiber bestätigt. [Dateien und Prüfstand](android/PLAY_STORE.md#smartphone-screenshots--10122026)

## Google-Play-Vorstellungsgrafik erstellt – 10.12.2026

PNG mit drei fiktiven Spielcovern in der Cinematic-Dark-Farbwelt erstellt. Ausgabe mit 1024 × 500 Pixeln, 24 Bit ohne Alphakanal und 720.711 Byte geprüft und visuell kontrolliert. Der Upload mit KI-Label wurde vom Betreiber bestätigt. [Datei und Prüfstand](android/PLAY_STORE.md#vorstellungsgrafik--10122026)

## Google-Play-Beschreibungen dokumentiert – 10.12.2026

Die kurze Beschreibung beginnt mit „Client“ und wurde laut Betreiber in Play Console übernommen. Die vollständige Vorlage nennt die erforderliche Games-Collection-Instanz am Anfang und verweist auf Server-Software und Installationsanleitung bei GitHub. Googles Metadatenrichtlinie und die Zeichenlimits beider Felder wurden geprüft. Der Betreiber hat am 10.12.2026 bestätigt, dass er die vollständige Fassung einschließlich GitHub-Link in Play Console übernommen hat. Die öffentliche Darstellung und Googles Prüfung wurden noch nicht verifiziert. [Store-Texte](android/PLAY_STORE.md#store-texte)

## VPS-Testinstanz für die Play-Prüfung beschlossen

Der Betreiber richtet auf seinem VPS eine separate Games-Collection-Testinstanz als Prüfzugang für Android 0.55 ein. Der vorhandene Android-Build kann die Instanz über seine frei konfigurierbare Serveradresse verwenden. Bereitstellung und Erreichbarkeit sind noch nicht bestätigt. [Play-Prüfzugang](android/PLAY_STORE.md#prüfzugang-über-eine-separate-vps-instanz)

## Play-Datensicherheit bei Selfhosting eingeordnet – 10.12.2026

Die Verarbeitung auf einer frei gewählten Instanz von den Datenflüssen der Android-App abgegrenzt. Googles veröffentlichte Definition der Datenerhebung, die aufgeführten Ausnahmen, der Store-Eintrag von Paperless Mobile und der Android-Suchpfad zu IGDB wurden geprüft. Für 0.55 bleibt „Ja“ die aus den dokumentierten Datenflüssen abgeleitete Formularantwort. Googles Einstufung für unabhängig betriebene Instanzen wurde nicht individuell bestätigt. [Play-Dokumentation](android/PLAY_STORE.md#abgrenzung-für-selbst-gehostete-instanzen--10122026)

## Datenschutzvorlage auf privaten Selfhosting-Betrieb ausgerichtet – 10.12.2026

Die [Markdown-Vorlage](docs/DATENSCHUTZ_VORLAGE.md) übernimmt die Abgrenzung aus dem Chat „Commit, Push und Verwaltung“. Anmeldung und Synchronisierung laufen über die gewählte Instanz. Die Android-Titelsuche nutzt eine direkte IGDB-Verbindung mit Suchbegriff oder ID und gegebenenfalls Jahr und Typ. Freiwillige Importe, Bildabrufe und die externen Web-Ressourcen bleiben gesondert beschrieben. Die Haushaltsausnahme wird auf den tatsächlichen rein persönlichen oder familiären Betrieb bezogen. Für Instanzen außerhalb dieser Ausnahme bleiben konkrete Angaben des Betreibers erforderlich. Abgeglichen mit Android-Suchclient, Webvorlagen und DSGVO. Die Änderung betrifft die Vorlage im Repository. Eine bereits veröffentlichte Betreiberfassung wird separat in der Serververwaltung aktualisiert.

## Quellcodeübergabe 0.55 – 10.12.2026

Der auf GitHub gepushte Stand `e94e1c1` auf `main` umfasst Server/Web und Android 0.55 (Android-Code 14), die seit 0.51 umgesetzten Änderungen und die Hilfeseite zur Kontolöschung. Vor der Übergabe bestanden 110 Backendtests mit temporären Datenbanken und `git diff --check`. Die Android-Buildprüfung vom 09.12.2026 steht im [Android-Prüfprotokoll](ANDROID_REVIEW.md). GitHub-Branch und öffentliche Löschanleitung wurden per HTTPS abgeglichen. Der Auftrag umfasst den Quellcode samt Dokumentation. Veröffentlichungsstand der APK und von Google Play siehe die separaten Einträge.

## Breitere Web-Registrierung auf dem Desktop – 10.12.2026

Die Registrierungsbox ist ab dem Desktop-Breakpoint von 992 px 500 statt 400 px breit. Die zusätzliche Breite gibt der eingebetteten Datenschutzerklärung mehr Platz. Der Stand ist lokal. [Web-Prüfung](SERVER_REVIEW.md#breite-der-web-registrierung--10122026)

## Öffentliche Anleitung zur Kontolöschung vorbereitet – 10.12.2026

Die [Hilfeseite zur Kontolöschung](docs/KONTO_LOESCHEN.md) erklärt die Selbstlöschung im Browser, den Weg über den Instanzbetreiber bei fehlendem Zugang und den Umfang der Löschung. Menütexte und Bestätigung mit Android- und Webquellcode abgeglichen. Die [GitHub-Seite](https://github.com/mehmet-b-90/games_collection/blob/main/docs/KONTO_LOESCHEN.md) lieferte ohne Anmeldung HTTP 200 und den vorgesehenen Inhalt. Die Angabe der URL in Play Console übernimmt der Betreiber.

## Play-Datensicherheit für Android 0.55 – 09.12.2026

App- und Serverquellcode mit Googles Formular abgeglichen. Der Play-Build unterstützt nach ausdrücklicher Auswahl weiterhin HTTP. Für die endgültige Offenlegung sind Weitergaben an Drittanbieter und selbst gewählte Instanzen, die tatsächlichen Serverprotokolle sowie der öffentlich verlinkbare Löschweg zu bestätigen. Angaben wurden nicht eingereicht. [Prüfung und Ausfüllhilfe](android/PLAY_STORE.md#datensicherheit-für-android-055--prüfung-am-09122026)

## Play-App-Bundle 0.55 vorbereitet – 09.12.2026

Für den geschlossenen Test wurde lokal ein signiertes App-Bundle mit Paket `de.gamescollection.viewer`, Version 0.55 und Code 14 gebaut. Struktur, Manifest und Übereinstimmung mit dem dokumentierten Uploadzertifikat geprüft. Der Betreiber übernimmt den Upload in Play Console. [Play-Dokumentation](android/PLAY_STORE.md#app-bundle-055-für-den-geschlossenen-test--09122026)

## Gemeinsame Version 0.55 – 09.12.2026

Auf Betreiberauftrag führen Server/Web und Android die Version **0.55** aus `files/VERSION`. Der Android-VersionCode wurde von 13 auf 14 erhöht. Die vorhandenen Änderungen im Arbeitsbaum bleiben erhalten.

110 Backendtests bestanden. Das lokale Podman-Prüfimage lieferte HTTP 200 für den Healthcheck und zeigte „Web-Version 0.55“ in der Web-App und der Serververwaltung. Android meldete 54 bestandene JVM-Tests und Release-Lint ohne Befunde. Die APK `android/app/build/outputs/apk/release/Games-Collection-0.55-release.apk` enthält den Info-Text „Android-Version 0.55“, meldet VersionCode 14 und hat eine gültige v2-Signatur. Geräteprüfung und Veröffentlichung stehen aus. Der laufende Dienst wurde nicht aktualisiert.

## Impressum in Serververwaltung, Web und Android – 09.12.2026

Der Reiter „Datenschutz & Impressum“ enthält unter der Datenschutzerklärung ein eigenes Impressumsformular. Für die Veröffentlichung erforderlich sind Vorname, Nachname, Adresse und mindestens E-Mail-Adresse oder Telefonnummer. Der Schalter ist standardmäßig aus und wird mit den Angaben gespeichert. Die additive SQLite-Tabelle `imprint` enthält den Entwurf auch im ausgeschalteten Zustand. Der Kontaktblock wurde aus der optionalen Markdown-Datenschutzvorlage entfernt.

Im Web erscheint „Impressum“ rechts von „Datenschutzerklärung“ unter der Anmeldebox. Android zeigt das veröffentlichte Impressum unter Einstellungen → Info unterhalb des Datenschutzeintrags und öffnet `/impressum` im Browser. Beide Einträge richten sich unabhängig nach der Veröffentlichung auf der Instanz. [Serverbetrieb](docs/SERVER_BETRIEB.md#datenschutz-und-impressum)

110 Backendtests bestanden. Die neue Tabelle wurde mit einer temporären Bestandsdatenbank geprüft. Konto und Datenschutzerklärung blieben erhalten. Firefox prüfte Pflichtfelder, Telefon als einzigen Kontaktweg, Veröffentlichung, Linkreihenfolge und Deaktivierung mit erhaltenem Entwurf. Geprüft wurden Cinematic Dark auf Desktop und Editorial Shelf bei 600 und 390 px. Android meldete 54 bestandene Release-JVM-Tests und keine Lint-Befunde. Der Aufruf auf einem Android-Gerät steht aus.

## Bestätigung der Datenschutzerklärung bei der Registrierung – 09.12.2026

Bei veröffentlichter Erklärung enthält das gemeinsame Registrierungsformular von Web und Android-Browser den aktuellen Markdown-Text zum Aufklappen und eine Pflichtbestätigung der Kenntnisnahme. Der Server prüft Bestätigung und Textfassung unter der bestehenden Schreibtransaktion, bevor er ein Konto oder eine Freigabeanfrage anlegt oder die Einladung verbraucht. Bei geänderter Fassung wird eine erneute Bestätigung verlangt. Die Bestätigung dient der Registrierung und wird nicht als separater Beleg gespeichert.

109 Backendtests bestanden. Für offene Registrierung, Einladung und Freigabe wurden fehlende und veraltete Bestätigungen sowie die erfolgreiche Registrierung mit der aktuellen Fassung geprüft. Firefox bei 390 px prüfte Aufklappen, Pflichtfeld und erfolgreiches Absenden. Die Android-App verwendet weiterhin das gemeinsame Browserformular.

## Datenschutzerklärung im Control Panel – 09.12.2026

Der Reiter „Datenschutz“ speichert Veröffentlichungsschalter und Markdown gemeinsam in der SQLite-Tabelle `privacy_policy`, die der bestehende additive Schemastart anlegt. Die Erklärung ist standardmäßig ausgeschaltet. Admins können den Text bearbeiten oder eine UTF-8-Datei in das Textfeld laden. Änderungen gelten nach „Speichern“. Bei Veröffentlichung erscheinen die Links unter Anmeldung und Registrierung und Android zeigt den Button unter Einstellungen → Info anhand des Server-Sitzungsstatus. Im ausgeschalteten Zustand liefert `/datenschutz` HTTP 404. Der Entwurf bleibt in der Datenbank und in SQLite-Backups erhalten.

Die frühere Datei im Container und `PRIVACY_POLICY_FILE` wurden durch die Einstellungen in der Serververwaltung abgelöst. Die bisherige Erklärung bleibt als [optionale Vorlage](docs/DATENSCHUTZ_VORLAGE.md) im Repository. Eine außerhalb der Datenbank gepflegte Fassung kann der Betreiber im Reiter laden und speichern. [Serverbetrieb](docs/SERVER_BETRIEB.md#datenschutz-und-impressum)

Geprüft mit 108 Backendtests, darunter Veröffentlichung, Adminrechte, CSRF, Validierung und Erhalt des Entwurfs. Die additive Schemaerweiterung wurde an einer temporären Bestandsdatenbank mit erhaltenem Konto geprüft. Firefox prüfte den Ablauf mit Dateiauswahl, Veröffentlichung, Anmeldelink und Deaktivierung in Cinematic Dark auf Desktop und Editorial Shelf bei 390 px. Android meldete 54 bestandene Release-JVM-Tests und keine Lint-Befunde. Der Browseraufruf auf einem Android-Gerät steht aus.

### DSGVO-Pflichtangaben geprüft – 09.12.2026

Die frühere Standarderklärung wurde mit Art. 13 und 14 DSGVO sowie den Hinweisen der Datenschutzkonferenz zu den Kontaktdaten abgeglichen. Die Standardfassung beschreibt die Software, nennt aber keinen konkreten Verantwortlichen mit Anschrift und Datenschutzkontakt. Für die Betreiberfassung außerdem Zwecke und Rechtsgrundlagen pro Verarbeitung, Empfänger oder Empfängerkategorien, tatsächliche Drittlandtransfers und ihre Grundlage, Speicherfristen oder Kriterien sowie Pflichtangaben und Folgen der Nichtbereitstellung konkretisieren. Bei Daten aus aktivierten Importdiensten auch Art. 14 und die jeweilige Datenquelle prüfen. Betriebsangaben wurden nicht erhoben und die Erklärung selbst wurde bei dieser Prüfung nicht geändert. [DSGVO](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX%3A32016R0679) · [DSK-Orientierungshilfe, Abschnitt 1.4](https://www.datenschutzkonferenz-online.de/media/oh/OH-Werbung_Februar_2022_final.pdf#page=8)

Die optionale Vorlage enthält jetzt Platzhalter für die Identität und Kontaktdaten des konkreten Instanzbetreibers sowie gegebenenfalls für die Kontaktdaten eines Datenschutzbeauftragten. Die übrigen instanzbezogenen Angaben sind weiterhin vor der Veröffentlichung zu prüfen. Der Kontaktblock wurde im Markdown geprüft.

## Android-Benachrichtigungen für Freundschaftsanfragen – 09.12.2026

Reguläre Konten sehen die Anzahl eingegangener offener Anfragen im Profil. Bei erteilter Android-Berechtigung meldet der eigene Systemkanal neue Anfragen. Ein Tipp auf die Meldung öffnet den Bereich „Freunde und Anfragen“ für das zugehörige Konto. Die Berechtigung kann dort ausdrücklich erteilt werden.

Die Android-App fragt die bestehende Freundschafts-API beim Öffnen, bei der Rückkehr zur App und alle 30 Sekunden im Vordergrund ab. Kennungen bereits gemeldeter offener Anfragen werden lokal pro Server und Konto gespeichert. Ein bestätigter Wegfall entfernt sie aus diesem Speicher. Konto- und Serverwechsel blenden Meldungen aus. War die App im Hintergrund, werden noch offene Anfragen beim nächsten Öffnen erkannt. Der lokale Stand ist weiterhin 0.51 mit Android-Code 13.

54 Android-JVM-Tests, Release-Lint und signierter APK-Build erfolgreich. Die Prüfung der Meldung und ihres Links auf einem Android-Gerät steht aus. [Android-Review](ANDROID_REVIEW.md#systemmeldungen-für-freundschaftsanfragen--09122026)

## Rootless-Podman-Konfiguration nach erneutem Startfehler korrigiert – 08.12.2026

Container `a05cb3c4f212` scheiterte erneut beim SQLite-Start. `:Z` hatte das richtige SELinux-Label gesetzt. Der beim Aufruf vorgefundene leere Datenordner hatte jedoch keine Unix-Schreibfreigabe für den App-Benutzer in der Rootless-Standardzuordnung. Die ignorierte lokale `compose.yaml` enthält jetzt zusätzlich `userns_mode: "keep-id"`, sodass die App und der Host-Eigentümer des Ordners beide UID/GID 1000 verwenden. Der App-Container wurde mit dem vorhandenen Image und Bind-Mount neu erstellt.

Container `c8128409f5a6` läuft als 0.51 auf Port 7000. Health-Endpunkt und Anmeldeseite liefern HTTP 200. SQLite führt WAL und meldet `quick_check=ok`, der Neustartzähler steht nach der Nachprüfung bei 0. [Serverprüfung](SERVER_REVIEW.md#erneuter-sqlite-startfehler-mit-rootless-podman--08122026)

## Kartenwechsel im Web-Spieledialog – 08.12.2026

Mobil folgt der Spieledialog der horizontalen Geste und die Nachbarkarte gleitet gleichzeitig herein. Ab 992 px stehen runde Pfeile links und rechts außerhalb des Dialogs gemäß Betreiber-Screenshot, mit Farben des jeweiligen Designs. Die sichtbare DOM-Reihenfolge der Sammlung bestimmt Filterung, Sortierung und Listenenden. Ungespeicherte Eingaben werden erst nach Rückfrage verworfen. Offene Exemplarbearbeitung, Speichern und Coververarbeitung verhindern einen Wechsel.

Die inaktive Nachbarkarte verwendet eine Vorschau mit Titel, Cover, Spieldaten und Besitz. Asynchrone Zusatzabschnitte werden nach dem Einrasten über den bestehenden Öffnungspfad geladen. Die Vorschau hat keine aktiven Eingabefelder oder doppelten IDs. Laufende IGDB-Suchen werden beim Titelwechsel verworfen. PWA-Cache v45.

Chromium mit isolierter temporärer Datenbank prüfte beide Designs bei 1384 und 390 px sowie emulierte Touch-Eingaben bei 320 px. Geprüft wurden Pfeile, Listenenden, gefilterte Reihenfolge, hereinziehende Nachbarkarte, Zurückfedern, Entwurf verwerfen/erhalten und Speichern nach Titelwechsel. Keine Browserfehler, JS-Syntaxprüfungen und Diffprüfung erfolgreich. Screenshots von Desktop, Bewegung und schmaler Touch-Ansicht geprüft. Eine Prüfung auf einem echten Smartphone steht aus. Die Änderung liegt lokal vor.

## Statussymbol auf Web-Covern – lokal korrigiert am 08.12.2026

Die Statusauswahl und das Symbol jeder Sammlungskarte werden beim Laden aus dem gespeicherten Spielstatus gesetzt. Zuvor bestimmte der aktuelle Wert des Browser-Auswahlfelds das Symbol. Ein abweichender Feldwert konnte deshalb beispielsweise „Abgebrochen“ anzeigen, obwohl „Nicht gespielt“ gespeichert war. Für diese Felder ist die automatische Wiederherstellung deaktiviert. Der PWA-Cache steht auf v44.

Mit einem simulierten Altwert ließ sich das falsche Symbol in Chromium vor der Korrektur reproduzieren. Nach der Korrektur zeigten Feld und Symbol sofort „Nicht gespielt“. Das Hinzufügen und der direkte Statuswechsel wurden in Firefox und Chromium in beiden Webdesigns geprüft. 107 Backendtests bestanden. Die Korrektur liegt lokal vor. [Web-Prüfung](SERVER_REVIEW.md#statussymbol-nach-dem-hinzufügen-im-web--08122026)

## Lokale Neustartschleife behoben – 07.12.2026

Der neu gestartete Container `93dc72aae3b4` mit Version 0.51 konnte SQLite im leeren lokalen Datenordner nicht anlegen. Unter Rootless-Podman fehlten dem App-Benutzer die Unix-Schreibrechte und SELinux blockierte den Bind-Mount zusätzlich. Der vorhandene Ordner erhielt eine gezielte Freigabe für den gemappten App-Benutzer und das private SELinux-Label des Containers. Die ignorierte lokale Compose-Datei setzt bei einer späteren Neuerstellung das Label mit `:Z`.

Der ursprüngliche Container läuft auf Port 7000. `/health` liefert HTTP 200, SQLite meldet `quick_check=ok` und der Neustartzähler blieb nach der Korrektur unverändert. Die Anwendung hat die neue Datenbank selbst im vorher leeren Ordner angelegt. [Serverprüfung](SERVER_REVIEW.md#lokale-neustartschleife-bei-sqlite-start--07122026)

## Gemeinsame Version 0.51 – 07.12.2026

Auf Betreiberauftrag führen Server/Web und Android die Version **0.51** aus `files/VERSION`. Android verwendet für installierbare Updates VersionCode **13**. Der Arbeitsbaum enthält die zuvor geprüften Korrekturen und die Registrierungsmodi. [Serverprüfung](SERVER_REVIEW.md#lokaler-versionsstand-051--07122026) · [Android-Prüfung](ANDROID_REVIEW.md#lokaler-versionsstand-051--07122026)

Das lokale Prüfimage meldet 0.51 in der Serververwaltung und im Info-Reiter eines regulären Kontos. Gunicorn-Healthcheck und 107 Backendtests bestanden. Für die signierte lokale APK 0.51 / Code 13 bestanden 54 JVM-Tests und Release-Lint. Die Geräteprüfung steht aus. Die Versionsänderung liegt lokal vor.

## Quellcodeprüfung – 07.12.2026

Backend, Web/PWA, Android sowie die Build- und Veröffentlichungskonfiguration wurden im aktuellen Arbeitsbaum geprüft. Sitzung und Coverabruf laden keine unnötigen Sammlungsdaten mehr. Die Web-Anmeldung akzeptiert auch gültige Benutzernamen, deren normalisierte Form durch Unicode-Groß-/Kleinschreibung länger wird. Im Web sind die Aktionen zum Öffnen des Editors an seine Initialisierung gebunden. Die IGDB-Suche verwirft veraltete Treffer und verwendet beim Release-Jahr dieselbe UTC-Grundlage wie Server und Android. Der PWA-Cache steht auf v43.

Android bewahrt ungespeicherte Spielzeit beim Verknüpfen eines IGDB-Titels. Die Spieldetails übernehmen lokal gespeicherte Exemplare sofort und bei der Synchronisierung den neuen Sammlungsstand. Die Docker-Pipeline verwendet für Image und Release-Notizen denselben Commit. Manuelle Wiederholungsbuilds für vorhandene Server-Tags erreichen die Image-Veröffentlichung auch bei Auswahl eines anderen Workflow-Branches.

107 Backendtests im lokalen Prüfimage, Gunicorn-Healthcheck, 54 Android-JVM-Tests, Release-Lint und lokale APK-Signatur erfolgreich. Die Prüfung umfasst die Webbedienung in beiden Designs sowie die lokale Auswertung von Workflow und Compose-Beispielen. Die Korrekturen liegen im Arbeitsbaum. Offen bleiben die Android-Geräteprüfung, persönliche Live-Importe und ein ausgeführter GitHub-Actions-Lauf. [Serverprüfung](SERVER_REVIEW.md#quellcodeprüfung-von-server-web-und-build--07122026) · [Android-Prüfung](ANDROID_REVIEW.md#quellcodeprüfung-und-release-build--07122026)

## Lokale Compose-Konfiguration aus Git entfernen – 07.12.2026

Auf Betreiberauftrag wird `/compose.yaml` in `.gitignore` aufgenommen und ausschließlich aus dem Git-Index entfernt. Die lokale Datei bleibt erhalten. Für die Weitergabe dienen `compose-standalone.yaml.example` und die vom Betreiber korrigierte `compose-combi.yaml.example`. Der Auftrag umfasst die Entfernung der aktiven Konfiguration auf GitHub. Dafür werden nur Ignore-Regel, Index-Löschung und die beiden geprüften Vorlagen übertragen. Andere laufende Änderungen bleiben lokal.

Die Kombi-Vorlage definiert inzwischen `gc_caddy` passend zu ihren Dienstverweisen. Der vorherige README-Korrekturhinweis wurde vom Betreiber entfernt. Übertragen mit `2da104f` (Ignore-Regel und Beispiele) sowie `de7b2a0` (Index-Löschung). Der erste Commit mit expliziter Pfadauswahl hatte die vorgemerkte Löschung nicht übernommen, deshalb wurde sie separat nachgeholt. Push nach `origin/main` erfolgreich. Geprüft: lokale Datei per SHA-256 unverändert, `compose.yaml` ignoriert und nicht mehr versioniert, beide Beispiele versioniert und nicht ignoriert, HEAD entspricht `origin/main`, Diff ohne Formatfehler. Keine Container gestartet.

## Compose-Beispiele in der README – 07.12.2026

Auf Betreiberauftrag ausschließlich einen zusätzlichen README-Abschnitt für `compose-standalone.yaml.example` und `compose-combi.yaml.example` eingefügt. Er beschreibt die Nutzung mit vorhandenem Proxy, den direkten Heimnetzbetrieb und Caddy im gemeinsamen Stack einschließlich Caddyfile, Netzwerken, Ports und HTTPS-Umgebung. Die Kombi-Vorlage verweist an den Diensten auf `gc_caddy`, definiert jedoch `caddy`. Die README nennt die nötige Anpassung in der kopierten Konfiguration. Die Beispieldateien selbst wurden unverändert belassen.

Geprüft: README-Inhalt vor und nach Entfernen des neuen Abschnitts identisch, beide Vorlagenlinks vorhanden und `git diff --check` sauber. Keine Container gestartet und keine Laufzeitprüfung der Vorlagen ausgeführt.

## Aktueller Stand – abgeglichen am 07.12.2026

| Bereich | Verifizierter oder zuletzt dokumentierter Stand |
| --- | --- |
| Lokaler Quellstand | Arbeitsbaum auf `android/serverless` mit Server/Web und Android **0.70**, Android-Code 17. Der lokale Branch basiert auf `8a0d7ed`. |
| GitHub-Quellstand | Abgleich vom 22.12.2026 bestätigt `android/serverless` auf `4b34189` mit Version 0.70 und `main` auf `e9015ce` mit Version 0.60. |
| Direkte Android-APK | [GitHub-Release v0.50](https://github.com/mehmet-b-90/games_collection/releases/tag/v0.50) seit 06.12.2026 veröffentlicht. Tag auf `6003b1e0138243a1fd34f674fd07b7b13bfd0417`. Der damals abgeglichene SHA-256 des Assets `games-collection-v0.50.apk` lautet `d1ba2a8d2b4257021a92f6322b5a594d384661292f406d9a0b2aeee1e9b40f4d`. |
| Server-Image | GHCR `:latest` wurde am 22.12.2026 für AMD64 und ARM64 auf Revision `4b34189` (0.70) verifiziert. Index-Digest `sha256:3c7b6c83387d0505166062de1e6f4ad6b4395a71da8b52c0bd55855ace008fd2`. |
| Laufende Dienste | Lokaler Compose-Dienst aus dem Projektordner am 08.12.2026 als 0.51 auf Port 7000 mit `keep-id` und `:Z` verifiziert. Auf dem VPS waren beide persönlichen Importe laut Prüfung vom 06.12.2026 gesperrt. Registry-Abgleich und Bereitstellung auf einem laufenden Dienst sind getrennte Schritte. |
| Google Play | Der interne Test 0.7 / Code 4 wurde im Oktober bestätigt. Der jüngste belegte Vorschau-Stand für den geschlossenen Test ist 0.60 / Code 16 laut Betreiber-Screenshot. Das aktuelle lokale Bundle ist 0.70 / Code 17. Details in [Google Play](android/PLAY_STORE.md). |

Offen bleiben die Entscheidung zur Registrierung, die VPS-Konfiguration und persönliche Testimporte sowie die Geräteprüfung in beiden Android-Designs. Die datierten Abschnitte darunter dokumentieren den jeweiligen Arbeits- und Prüfstand. Für diesen Abgleich wurden GitHub-Release, Tag und Branch, GHCR-Manifest und Plattform-Revisionen, der lokale APK-Hash, Quell- und Konfigurationsdateien sowie geänderte Dokumentationslinks und der Diff geprüft. Die funktionalen Prüfergebnisse darunter stammen aus den jeweiligen Sitzungen.

## GitHub-README lokal übernommen – 07.12.2026

Auf Betreiberauftrag `git fetch origin` ausgeführt und `main` per Fast-forward von `6003b1e` auf `b63c7c4` aktualisiert. Der Remote-Commit ändert ausschließlich die README. Die beiden vorbestehenden lokalen README-Anpassungen (Steam-Formulierung und APK-Downloadlink 0.50) wurden mit dem GitHub-Stand konfliktfrei zusammengeführt. Weitere lokale Änderungen erhalten. HEAD und `origin/main` abgeglichen, verbleibenden README-Diff und `git diff --check` geprüft.

## Registrierungsmodi und SMTP – lokal umgesetzt am 07.12.2026

Unter **Serververwaltung → Registrierung** kann der Admin zwischen offener Registrierung, Einladung, Admin-Freigabe und beiden geschützten Wegen gemeinsam wählen. Der Bestand startet weiterhin mit dem offenen Modus, bis der Admin seine Wahl speichert. Beim Erstellen eines Einladungslinks kann der Admin die Gültigkeitsdauer auf 1 bis 30 Tage setzen. Sieben Tage sind vorausgewählt. Einladungen werden zusammen mit der Kontoeinrichtung einmalig eingelöst. Die Admin-Freigabe legt das Konto erst bei Zustimmung an. Android verwendet dieselbe Browserseite.

Die SMTP-Konfiguration liegt in der privaten `.env`. Der Server meldet neue Anfragen an den fest konfigurierten Admin-Empfänger. Die Anfrage wird vor dem Versand gespeichert und bleibt bei Fehlern zur Freigabe oder Wiederholung sichtbar. 105 Backendtests bestanden mit temporären Datenbanken. Der isolierte Gunicorn- und Chromium-Durchlauf bestätigte beide Registrierungswege, die SMTP-Testmail und die Benachrichtigung per STARTTLS mit Anmeldung sowie beide Designs bei 320, 390 und 1366 px. Einrichtung auf dem VPS und Test mit seinem Mailanbieter stehen aus. [Serverbetrieb](docs/SERVER_BETRIEB.md#registrierung-und-smtp) · [Serverprüfung](SERVER_REVIEW.md).

Nachtrag vom 07.12.2026 zur wählbaren Einladungsdauer. Der Server verwendet weiterhin die gespeicherten Ablaufzeitpunkte. Für ältere Admin-Aufrufe ohne Dauer gelten sieben Tage. 106 Backendtests bestanden. Chromium bestätigte den Standardwert, blockierte 31 Tage im Formular und erstellte und nutzte einen Link mit 30 Tagen Gültigkeit. Die Änderung liegt lokal vor.

## Beratung vor der Umsetzung der Registrierungsmodi – 07.12.2026

Die offene Registrierung wurde im lokalen Quellstand geprüft. Für eine private Instanz sind einmalige, befristete Einladungen über die Serververwaltung vorgeschlagen. Für eine öffentlich nutzbare Instanz kommt die Aktivierung per E-Mail infrage. Die Wahl des Registrierungsmodus ist offen. Bestehende Konten und Sammlungen sollen bei einer Umstellung erhalten bleiben. Android öffnet die Registrierung bereits im Browser. Befund, empfohlene Schutzmaßnahmen und Prüfumfang stehen in der [Serverprüfung](SERVER_REVIEW.md).

Der Betreiber bestätigt, dass seine Instanz nur für Freunde und Bekannte gedacht ist. Einladungslinks und Admin-Freigaben kommen für ihn infrage. Bei manuellen Freigaben möchte er längere Wartezeiten vermeiden. Vorschlag für seine Instanz ist ein Einladungslink, der die Freigabe vorwegnimmt. Eine spätere Anfragefunktion könnte den Betreiber aktiv benachrichtigen. Eine Umsetzungsentscheidung steht aus.

## VPS-Importe per SSH geprüft – 06.12.2026

Steam ist inzwischen in `/srv/games_collection/.env` eingetragen. Docker Compose liest den Schlüssel, der laufende Container hat ihn jedoch nicht in seiner Umgebung. Die Datei wurde nach der Erstellung des Containers geändert. Der jüngere Start des bestehenden Containers hat die neuen Variablen nicht übernommen. `STEAM_PUBLIC_URL` fehlt. Für PlayStation fehlen beide PSN-Clientwerte auch in der aufgelösten Compose-Umgebung. `SESSION_COOKIE_SECURE` ist deaktiviert.

Die aktive Caddy-Konfiguration leitet die öffentliche Domain an `games_collection:5000` weiter. Der App-Port ist nur im Docker-Netz erreichbar und `/app/data` bindet das persistente Datenverzeichnis des Projekts ein. Die öffentliche Sitzungs-API meldete beide Importe deaktiviert. Die Prüfung per SSH war lesend. Nach der Ergänzung der Import-Konfiguration muss der App-Container neu erstellt und die öffentliche Freigabe erneut geprüft werden. Details stehen in der [Serverprüfung](SERVER_REVIEW.md).

## Android-Importe und DLC-Bearbeitung – 06.12.2026

Der Produktionsserver aus dem gemeldeten Android-Screenshot antwortete über HTTPS. Die anonyme Sitzung meldete `steam_import=false`, `playstation_import=false` und `game_addons=true`. Steam fehlte in Android durch die bisherige Ausblendung ohne Freigabe. Der Betreiber bestätigte anschließend, dass die Zugangsdaten für Steam und PlayStation auf dem VPS noch fehlen. Damit steht für beide Importe fest, welche Konfiguration zuerst ergänzt werden muss.

Android zeigt beide Importe mit Statushinweisen an und liest die Freigabe beim Öffnen der Einstellungen neu. Der Server meldet für PlayStation jetzt denselben Sperrgrund, den die Import-Routen verwenden. Im DLC-Abschnitt der eigenen Spieldetails gibt es einen direkten Einstieg in den Editor. Bei fehlender IGDB-Zuordnung lässt sich ein Hauptspiel über die vorhandene Suche zuordnen. Die App speichert Zuordnung und Auswahl mit dem Spiel über die bestehende Offline-Warteschlange.

97 Backendtests und 54 Android-JVM-Tests bestanden. Release-Lint meldete 0 Befunde. Die APK **0.50 / Code 12** wurde gebaut und ihre v2-Signatur geprüft. Ein isolierter API-Durchlauf mit temporärer Datenbank hat `Phantom Liberty` live bei IGDB geladen und einem vorher unverknüpften Sammlungstitel zugeordnet sowie die DLC-Auswahl wieder entfernt. Das Exemplar blieb erhalten. Sichtprüfung auf einem Android-Gerät und persönliche Live-Importe stehen aus. Die aktuelle Korrektur liegt lokal vor. Auf dem Produktionsserver müssen die Freigaben für Steam und PlayStation noch eingerichtet bzw. geprüft werden. Siehe [Android-Prüfung](ANDROID_REVIEW.md) und [Serverprüfung](SERVER_REVIEW.md).

## Gemeinsame Versionsnummer – 06.12.2026

Der aktuelle lokale Quellcode liegt in `/home/mehmet/Dokumente/ChatGPT/Games Collection` auf `main`. Flask und Gradle lesen die gemeinsame Version **0.50** aus `files/VERSION`. Die Datei gehört zum Quellstand, damit Serverimage und APK beim Build aus demselben Checkout denselben Versionsnamen erhalten. Androids numerischer VersionCode bleibt separat. Für einen Versionswechsel beide Artefakte neu bauen und Info-Anzeige, Admin-Info und APK-Metadaten prüfen.

96 Backendtests mit temporären Datenbanken bestanden. Flask lieferte in Konto- und Admin-Ansicht „Web-Version 0.50“. Das lokal gebaute Podman-Image `localhost/games-collection:0.50-version-check` lieferte beim isolierten Start 0.50 und enthält die aktuelle PlayStation-Vorlage. Android-Release-Tests, Lint und Build erfolgreich. Die APK meldet 0.50 / Code 12 und ihre v2-Signatur wurde verifiziert. Eine Geräte-Sichtprüfung steht aus. Der laufende Dienst aus `/home/mehmet/Container/Games Collection` verwendet auf 7000 und 7001 weiterhin das bisherige Image 0.12. Der Betreiber übernimmt die GitHub-Release-Einträge für 0.50 selbst. Der Quellcode-Push auf `main` kann die reguläre Veröffentlichung der Image-Tags `latest` und `sha-…` auslösen.

## Lokalen PlayStation-Menüpunkt geprüft – 06.12.2026

Der laufende lokale Podman-Container aus dem separaten Compose-Ordner meldet noch **0.12**. Seine Vorlage enthält den dauerhaft sichtbaren Eintrag aus 0.50 noch nicht. Die PSN-Serverkonfiguration ist vorhanden. `/api/session` meldete für `http://127.0.0.1:7000` keine PlayStation-Freigabe und für `http://127.0.0.1:7001` eine Freigabe. Beide Healthchecks waren erfolgreich. Für die dauerhafte Anzeige benötigt der lokale Compose-Dienst ein aus dem aktuellen Projektstand gebautes Image. Die Prüfung war lesend. Der laufende Container wurde nicht ersetzt.

## Lokaler Stand 0.50 – 06.12.2026

Server/Web und Android auf Betreiberauftrag auf 0.50 angehoben. Der lokale Abschlusscommit umfasst auch den dauerhaft sichtbaren PlayStation-Eintrag. Der auf 0.12 begrenzte IGDB-Nachimport wurde aus UI und API entfernt. Gespeicherte Spielzeiten und der Abruf je Titel sind weiterhin verfügbar. 96 Backendtests bestanden. Die Web-Version wurde im gerenderten Info-Reiter geprüft. PWA-Cache v40.

Android 0.50 verwendet VersionCode 12. Release-Build und Lint erfolgreich, 53 JVM-Tests bestanden. Metadaten, Info-Text im APK-Code und v2-Signatur geprüft. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.50-release.apk`. Geräte-Sichtprüfung steht aus. Die Kate-Auslagerungsdatei bleibt außerhalb des Commits.

## PlayStation-Eintrag dauerhaft sichtbar – 06.12.2026

Auf Betreiberwunsch bleibt PlayStation für reguläre Konten in den Einstellungen sichtbar. Web nennt die fehlende Serverkonfiguration oder den erforderlichen HTTPS-Zugriff. Android erklärt die fehlende Verbindung oder Serverfreigabe. Die Aktionen sind nur bei erfüllten Voraussetzungen bedienbar.

96 Backendtests bestanden. Renderprüfung für freigegebene, unkonfigurierte und per externem HTTP aufgerufene Ansicht. Die API weist fehlende Konfiguration und unzulässigen Klartextzugriff weiterhin ab. Service-Worker-Syntax und `git diff --check` geprüft. PWA-Cache v39. Eine Browser-Sichtprüfung steht aus.

53 JVM-Tests bestanden. Release-Lint ohne Befunde und signierter Release-Build erfolgreich. Die APK-Signatur wurde erneut verifiziert. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk`. Geräte-Sichtprüfung steht aus.

## PlayStation-Import und aktueller Projektstand – 06.12.2026

Der PlayStation-Import ist seit Merge `e4f07f8` in lokalem `main` enthalten. Die lesende Abfrage von GitHub meldete für `main` noch `a6df819`, vor dem Merge. Der Versionsstand im lokalen Quellcode ist weiterhin 0.12. Der Betreiber beauftragte einen lokalen Commit der aktuellen Änderungen an Profilbildern, Serververwaltung und Dokumentation.

Mit temporärer Datenbank, Testkonten und Platzhalterwerten für die Serverkonfiguration geprüft: Für das reguläre Konto erscheinen das Web-Menü und die Session-Capability über HTTPS und über den lokalen Loopback-Zugang. Ohne vollständige PSN-Clientkonfiguration fehlen beide. Das Administratorkonto landet unter `/admin` und erhält beim persönlichen Import HTTP 403. Android verwendet dieselbe Server-Capability und blendet den Import im Verwaltungsmodus aus. Die Konfiguration des VPS und ein neuer Live-Abruf bei Sony wurden nicht geprüft.

96 Backendtests in temporärer Python-Umgebung bestanden. Android-Release-Prüfung erfolgreich, 53 erfolgreiche JVM-Tests laut vorhandenen Berichten, Lint ohne Befunde und APK-v2-Signatur gültig. APK lokal unter `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk`. Geräteprüfung steht aus. Die lokale Kate-Auslagerungsdatei wurde beim Commit ausgelassen.

## Admin-Control-Panel – lokal umgesetzt am 06.12.2026

Der Betreiber hat den klickbaren Entwurf freigegeben. Die Rolle `is_admin` öffnet im Web `/admin` mit Übersicht, Benutzerverwaltung und Wartung. Gespeicherte Spiele zählen je Sammlungseintrag, Exemplare separat. Die Benutzerliste zeigt Sammlungsgrößen. Sammlung, Wunschliste, Freundesfunktionen und persönliche Importe sind regulären Benutzerkonten vorbehalten. Android führt bei bestätigter Serverunterstützung in die Verwaltung im Systembrowser.

Der Betreiber hat das Entfernen der Sammlung des Kontos „Admin“ freigegeben. Die Startmigration verbindet den normalisierten Kontonamen mit der bestehenden Admin-Rolle und löscht ausschließlich dessen Sammlung mitsamt spielgebundenen Datensätzen. Der transaktionale Test vergleicht sämtliche Tabellen vor und nach dem Upgrade und bestätigt den Erhalt der übrigen Datensätze. Der PWA-Cache steht auf v38.

96 Backendtests, beide Webdesigns in Chromium bei 320 bis 1.366 px, 53 Android-JVM-Tests, Release-Lint und der v2-signierte lokale Android-Release-Build waren erfolgreich. Die Produktivbereitstellung und der Android-Gerätetest stehen aus. [Serverprüfung](SERVER_REVIEW.md#admin-control-panel--lokal-umgesetzt-am-06122026) · [Android-Prüfung](ANDROID_REVIEW.md#admin-anmeldung--06122026).

## Profilbilder – lokal umgesetzt am 06.12.2026

Der Betreiber hat die Vorschau mit allen sechs Motiven freigegeben. Die Avatare wurden mit dem integrierten ImageGen anhand eines gemeinsamen Entwurfsbriefings erstellt. Zentrale Porträts im 32-Bit-Retro-Pixelstil, klare Silhouetten, dunkler Hintergrund und ein großzügiger Ausschnitt für runde Profilbilder. Zur Auswahl stehen Neon-Pilotin, Pixel-Schleim, Runenmagierin, Arcade-Roboter, Dungeon-Fuchs und Mondritter. Die 256 × 256 Pixel großen WebP-Dateien liegen unter `files/static/avatars/`.

Web bietet die Auswahl unter Einstellungen → Konto → Profilbild. Android öffnet den nativen Editor über Profil → Profilbild ändern. Beide unterstützen Vorschau, Auswahl eines eigenen Bildes und Rückkehr zur Initiale. Die Auswahl erfolgt online und ist kontoweit. Bestätigte Freunde sehen das Profilbild in der Freundesliste und in der freigegebenen Sammlung. Hochgeladene Bilder werden quadratisch und ohne Bildmetadaten in der neuen, additiven SQLite-Tabelle `user_avatar` gespeichert. Der PWA-Cache steht auf v37.

93 Backendtests und 53 Android-JVM-Tests bestanden. Release-Lint meldete keine Befunde. Der lokale Release-Build 0.12 / Code 11 ist v2-signiert. Chromium prüfte Auswahl, Upload, Fehlermeldung, erneutes Laden und Zurücksetzen in beiden Designs bei 320, 390 und 1.366 px. Gunicorn-Healthcheck auf einer temporären Datenbank erfolgreich. Die Prüfung der Android-Oberfläche und der System-Fotoauswahl auf einem Gerät sowie die Bereitstellung stehen aus. [Serverprüfung](SERVER_REVIEW.md) · [Android-Prüfung](ANDROID_REVIEW.md).

## Vollständigen Arbeitsstand lokal sichern – 06.12.2026

Auf Betreiberauftrag werden nach dem Import-Merge auch die übrigen Änderungen auf `main` committet. Dazu gehören die DLC-Funktion, die zusammengeführten Web- und Android-Ansichten und die bereits im Arbeitsbaum gelöschten Release-Notes-Dateien. Die Android-Anleitung verlinkt auf die vorhandenen GitHub-Release-Notes von 0.9. Die Vorgabe für künftige Server-Release-Notes steht in `AGENTS.md`.

Die Produktprüfungen stehen im unmittelbar folgenden Merge-Protokoll. Für diese Übergabe wurden die vorgemerkten Dateien und `git diff --cached --check` geprüft. Der Commit ist lokal.

## Steam- und PlayStation-Import in main – 06.12.2026

Im kombinierten Arbeitsbaum mit den lokalen DLC-Änderungen waren Release-Build und Lint erfolgreich. 53 JVM-Tests bestanden. Die v2-Signatur der lokalen APK `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk` wurde verifiziert. Sichtprüfung auf einem Android-Gerät steht aus.

Der Betreiber bestätigt, dass die Importfunktionen funktionieren. Der noch offene PlayStation-Stand wurde auf `feature/ps-import` als `0622d9b` committet und zusammen mit dem Steam-Import lokal in `main` gemergt (`e4f07f8`). Die älteren Machbarkeitsnotizen darunter beschreiben den Stand vor der Implementierung. GitHub und der Produktionsbetrieb sind in diesem Auftrag nicht Teil des Merges.

Die offenen Änderungen aus `main` wurden vorab per Stash gesichert und anschließend wieder als lokale Änderungen eingespielt. Überschneidungen zwischen Import, DLC-Besitz und Dokumentation sind zusammengeführt. Der kombinierte Arbeitsbaum nutzt PWA-Cache v36. Die vorbestehenden Löschungen unter `release-notes/` sind weiterhin lokale Änderungen. Der Stash bleibt als Sicherung erhalten.

In einer temporären Python-Umgebung bestanden 88 Backendtests auf dem Merge-Commit und 91 auf dem Arbeitsstand einschließlich DLCs. Die Tests verwendeten temporäre Datenbanken. Podman war wegen der lokalen Namespace-Beschränkung nicht nutzbar. Es gab keinen erneuten Live-Test mit einem Steam- oder PSN-Konto.

## Abgrenzung des PlayStation-Abschnitts im Web – umgesetzt am 05.12.2026

Nach Freigabe des Mockups markiert der Spieleditor den PlayStation-Abschnitt oberhalb und unterhalb mit je einer feinen Trennlinie. Ein Pokalsymbol in der Akzentfarbe des jeweiligen Designs steht links neben „PlayStation“. Bei Spielen ohne sichtbare PlayStation-Daten erscheinen Abschnitt und Trennlinien gemeinsam nicht. Der PWA-Cache steht auf v35.

Firefox prüfte Cinematic Dark und Editorial Shelf bei 320, 390 und 1.366 px im tatsächlichen Spieleditor mit Testdaten. Die Desktopansicht in Cinematic Dark und die Mobilansicht in Editorial Shelf wurden visuell geprüft. Alle 88 Backendtests im lokalen Image bestanden. Auf Port 7001 läuft Image `a9c222e1fddb` mit erfolgreichem Healthcheck. [Serverprüfung](SERVER_REVIEW.md).

## Separate Aktualisierung der PlayStation-Trophäen – lokal umgesetzt am 05.12.2026

Auf Wunsch des Betreibers gibt es neben dem Bibliotheksimport eine eigene Aktion „Trophäen aktualisieren“. Sie gleicht PSN-Trophäensätze mit vorhandenen PS4- und PS5-Exemplaren ab, einschließlich physischer Exemplare. Bereits zugeordnete Trophäensätze werden über die PSN-Kennung aktualisiert, neue Sätze nur bei eindeutiger Übereinstimmung von Titel und Plattform. Eine Zuordnung zu einem anderen PSN-Konto wird bewahrt. Persönliche Spielzeit, PSN-Spielzeit, Besitz, Status und Spielversion werden durch die Trophäenaktion nicht geändert. Geänderte Trophäensätze erhalten bei Bedarf neu geladene Einzeltrophäen.

Web und native Android-App verwenden einen separaten, CSRF-geschützten API-Aufruf. Die Aktion verwendet einen kurzlebigen PSN-Zugang weiter und fragt bei dessen Ablauf den Sitzungscode an. Dafür kommt eine additive Tabelle für den verschlüsselten Zugang hinzu. Der erneute Abgleich überspringt Titel, die sich während des Abrufs geändert haben. Eine ältere Importvorschau kann einen neueren Trophäenstand nicht überschreiben.

88 Backendtests im neuen Image, Web-Prüfungen mit simulierten PSN-Daten in beiden Designs bei 320, 390 und 1.366 px, 51 Android-JVM-Tests, Release-Lint und v2-Signatur erfolgreich. Die lokale Compose-Aktualisierung verwendet Image `2943038f4719`. Die vorhandene SQLite-Datenbank wurde vorher konsistent gesichert und nach dem Start geprüft. Ein Live-Abgleich durch den Betreiber und die Android-Sichtprüfung auf einem Gerät stehen aus. [Serverprüfung](SERVER_REVIEW.md) · [Android-Prüfung](ANDROID_REVIEW.md).

## Live-Abruf der PlayStation-Kaufbibliothek – HTTP-400-Korrektur vom 05.12.2026

Der erste Live-Import erreichte nach dem Anmeldevorgang den PlayStation-Abruf. Die Provider-Fehler-ID wurde mit HTTP 400 im lokalen Container-Log korreliert. Ein Vergleich mit einem synthetischen Token bestätigte, dass der GraphQL-Endpunkt die Kaufbibliotheksanfrage ohne erforderlichen Preflight-Header bereits vor der Autorisierung ablehnte. Mit dem Header erreichte sie die Authentifizierung und wurde wegen des ungültigen Test-Tokens erwartungsgemäß mit HTTP 403 abgewiesen.

Der Client setzt den Header für die Kaufbibliothek, verwendet beim optionalen Profilabruf die bestätigte numerische Konto-ID und nennt bei technischen Fehlern künftig den betroffenen Abrufschritt. Alle 86 Backendtests bestanden. Das Image `3a61d1683c4d` läuft im lokalen Compose-Dienst mit erfolgreichem Healthcheck und freigegebenem Import auf Port 7001. Der erneute persönliche PSN-Abruf lieferte HTTP 200 und 57 Einträge in der Vorschau. Die Übernahme in die Sammlung erfolgt erst nach Auswahl und Bestätigung. [Serverprüfung](SERVER_REVIEW.md).

## Lokaler PlayStation-Menüpunkt – eingerichtet am 05.12.2026

Im lokalen Compose-Dienst fehlten nach der Wiederherstellung die beiden PSN-Clientwerte. Sie wurden aus der geprüften Community-Implementierung ausschließlich in der privaten Serverumgebung hinterlegt. Der Dienst verwendet einen zusätzlichen Gunicorn-Listener auf Containerport 5001, veröffentlicht nur als `127.0.0.1:7001`. Podman ersetzt die Quelladresse des Hostzugriffs durch eine Bridge-Adresse. Für den lokalen Import prüft der Server daher den tatsächlichen Listener-Port und den Loopback-Hostnamen. Port 7000 bleibt regulär erreichbar.

Der isolierte Browser-HTTP-Test mit einem angemeldeten Testkonto bestätigte den Menüpunkt auf dem zusätzlichen Listener. Ein abweichender Host-Header am normalen Port gab den Import nicht frei. Das zur Einrichtung eingesetzte Image `0c926b80f113` meldete einen erfolgreichen Healthcheck und gab den Import auf Port 7001 frei. Alle 85 Backendtests bestanden. Der erste persönliche PSN-Abruf erfolgte nach der Einrichtung und führte zur oben dokumentierten HTTP-400-Korrektur. [Lokale Konfiguration](README.md#2-konfiguration-anlegen).

## Neustartschleife des lokalen PlayStation-Containers – behoben am 05.12.2026

Im lokalen Compose-Ordner war der Inhalt von `files/` mit dem PlayStation-Worktree identisch, aber die kopierte `requirements.txt` enthielt kein `cryptography`. Das fehlerhafte Image `fe96fcc452a4` brach beim Import des PlayStation-Blueprints mit `ModuleNotFoundError` ab. Der Dockerfile prüft jetzt bereits während des Builds den Import der Server-Blueprints.

Der lokale Buildordner erhielt die aktuelle Abhängigkeitsliste, den aktualisierten Dockerfile und `.dockerignore`. Vor dem Neustart wurde die bestehende Datenbank per SQLite-Backup-API gesichert und die Sicherung geprüft. Compose läuft lokal mit Image `e3dbf415cff9` am bisherigen Port 7000. Im neuen Image bestanden 84 Backendtests. Healthcheck, Anmeldeseite und SQLite-Integrität wurden am wiederhergestellten Dienst bestätigt. Die Bestandszahlen blieben bei einem Konto, zehn Spielen und zwölf Exemplaren. Die PlayStation-Funktion ist in dieser Containerkonfiguration ohne die beiden PSN-Clientwerte deaktiviert. Details in der [Serverprüfung](SERVER_REVIEW.md).

## PlayStation-Import – lokal umgesetzt am 05.12.2026

`feature/ps-import` zweigt im eigenen Worktree vom committeten Steam-Import ab. Der gemeinsame Stand ermöglicht später Prüfungen beider Importe am selben Sammlungstitel. Vor dem Steam-Commit bestanden erneut 77 Backendtests mit temporären Datenbanken, die JavaScript-Syntaxprüfung und `git diff --cached --check`. Der auf `main` vorhandene lokale Arbeitsstand ist separat.

Der klickbare Entwurf zeigt die Auswahl der digitalen Bibliothek, das Ergänzen eines PS5-Exemplars bei einem vorhandenen Steam-Titel und die Aktualisierung von Trophäen für ein vorhandenes physisches PS4-Exemplar. Unterschiedliche vorhandene und importierte Spielzeiten stehen nebeneinander. „Vorhandene Zeit behalten“ ist vorausgewählt, Überschreiben erfordert die Auswahl pro Titel. Eine fehlende PSN-Zeit wird als fehlend angezeigt. Firefox prüfte Auswahl, Abbruch, Behalten und Überschreiben sowie die plattformabhängige Trophäenanzeige in beiden Designs bei 320, 390 und 736 px mit Beispieldaten.

Der Betreiber hat den Entwurf und Trophäenfortschritt als Fortschrittsanzeige freigegeben. Web und Android nutzen dieselbe API. Der bestätigte Import fügt digitale PS4-/PS5-Exemplare aus aktiven Store-Berechtigungen hinzu und kann Trophäen zu physischen Exemplaren ergänzen. Ein bereits vorhandener IGDB-Titel wird beim eindeutigen Abgleich verwendet, auch bei einem vorhandenen Steam-Exemplar. Fehlende Zuordnungen sind in der Vorschau sichtbar. Spielzeiten eindeutig zugeordneter PSN-Versionen werden je Titel zusammengezählt und beim Import zusätzlich je Plattform aufgeführt. Eine abweichende eigene Spielzeit bleibt ohne ausdrückliche Auswahl erhalten. Ein festgestellter Spielstart kann „Nicht gespielt“ auf „Gespielt“ setzen. „Abgebrochen“ bleibt erhalten.

PlayStation-Trophäen, Fortschritt und Plattform-Spielzeit gehören zur eigenen Sammlung. Der Server gleicht Trophäensätze über eindeutigen Titel und Plattform ab. Einzelne Trophäen werden beim ersten Öffnen abgerufen und danach gespeichert. Bei fehlender eindeutiger Zuordnung bleibt der Satz aus. SQLite ergänzt zwei Tabellen im bestehenden transaktionalen Startpfad. Konfiguration und PSN-Anmeldung stehen im [README](README.md). [PSN-Spielhistorie](https://psn-api.achievements.app/api-docs/users#getuserplayedgames), [PSN-Trophäenfortschritt](https://psn-api.achievements.app/api-docs/data-models/trophy-title).

84 Backendtests bestanden. Firefox prüfte den Import in beiden Designs bei 320, 390 und 1.366 px mit simuliertem PSN. IGDB ordnete drei öffentliche Beispieltitel live zu. Gunicorn-Start, Healthcheck und SQLite-Integrität wurden lokal bestätigt. Der Live-Abruf mit einem eigenen PSN-Konto, eine Android-Sichtprüfung auf dem Gerät und die Bereitstellung stehen aus. Details in [Serverprüfung](SERVER_REVIEW.md) und [Android-Prüfung](ANDROID_REVIEW.md).

## Steam-Kontoverknüpfung und Import – 05.12.2026

Der Betreiber hat den klickbaren Entwurf für Web und Android freigegeben und ausdrücklich die Übernahme in die vorhandene eigene Spielzeit festgelegt. `feature/steam-import` basiert auf dem eingecheckten Stand von `main` und liegt in einem eigenen Arbeitsbaum. Der bereits vorhandene lokale Arbeitsstand auf `main` ist davon unabhängig.

Web startet in Einstellungen → Konto → Steam, Android in Profil → Einstellungen → Steam. Steam OpenID bindet die bestätigte SteamID64 an das eigene Konto. Android verwendet für die Verknüpfung den Systembrowser mit demselben Games-Collection-Konto und danach die native Vorschau. Der gemeinsame Serverschnittstellen-Schlüssel bleibt in der Serverumgebung. Die Vorschau startet ohne Auswahl und zeigt ersetzte Zeiten vor der Übernahme. Der bestätigte Import ergänzt bei Bedarf ein digitales Steam-Exemplar und speichert verfügbare Zeiten in `game.playtime_minutes`. Ein eindeutiger IGDB-Treffer liefert Metadaten und verbindet vorhandene IGDB-Titel. Ein Titel ohne eindeutigen Treffer kann mit seinen Steam-Daten übernommen werden.

SQLite ergänzt `steam_account`, `steam_link_attempt`, `steam_import_preview` und `steam_game` beim Start additiv. Import und Wiederholungsbeleg sind atomar, Spielversionen schützen vor Änderungen seit der Vorschau. Trennen entfernt die Verknüpfung und ihre Vorschau. Importierte Spiele bleiben in der Sammlung. Oberfläche und API sind online verfügbar. Projektversion 0.12 / Android-Code 11.

Valve hat den bereitgestellten Schlüssel bei einer synthetischen Namensabfrage akzeptiert. Zwei öffentliche App-IDs wurden live via IGDB zugeordnet. 76 Backendtests mit temporären Datenbanken, lokaler Gunicorn-Containerstart, beide Webdesigns in Firefox bei 320, 390 und 1.366 px, 50 Android-JVM-Tests, Release-Lint und lokale APK-Signatur erfolgreich geprüft. OpenID-Rückkehr und Bibliotheksdaten wurden mit simulierten Antworten geprüft. Eine Live-Verknüpfung mit einem persönlichen Steam-Konto, eine Android-Sichtprüfung auf dem Gerät und die Bereitstellung stehen aus. Details in [Serverprüfung](SERVER_REVIEW.md) und [Android-Prüfung](ANDROID_REVIEW.md).

### Statusregel nach Folgeauftrag vom 05.12.2026

Bei ausgewählten neuen und vorhandenen Titeln setzt der Server den Status bei positiver Steam-Zeit auf „Gespielt“ und bei 0 Minuten auf „Nicht gespielt“. Damit gilt die Statusregel jetzt auch für vorhandene Titel. Fehlt die Steam-Zeit, bleiben die Werte eines vorhandenen Titels erhalten. Neue Titel ohne Zeit beginnen als „Nicht gespielt“. Die Vorschau zeigt den neuen Status, Web verwendet PWA-Cache v32. Auch wenn sich nur der Status ändert, steigt die Spielversion.

77 Backendtests bestanden. Firefox prüfte die Vorschau und Übernahme in beiden Designs bei 320, 390 und 1.366 px mit simulierten Steam-Daten. 50 Android-JVM-Tests, Release-Lint und der erneute, v2-signierte lokale APK-Build waren erfolgreich. Die Prüfung am Android-Gerät und die Live-Steam-Anmeldung stehen aus.

## README-Funktionsübersicht – 05.12.2026

Die README bündelt die Möglichkeiten jetzt im Abschnitt „Funktionen und Möglichkeiten“, einschließlich DLC-Auswahl, Bibliotheksimport mit Spielzeiten aus Steam und PlayStation sowie PlayStation-Trophäen an Sammlungseinträgen. Einrichtung und alle elf Bildreferenzen bleiben enthalten. Die Einleitung wurde gestrafft und vorhandene Funktionen wie Exemplare, Wunschliste, Spielzeiten, Freunde und Verwaltung in die Übersicht aufgenommen.

Historischer Zwischenstand vor dem Import-Merge vom 06.12.2026. Die Aussagen zum Steam-/PlayStation-Import und zur Trophäenanzeige wurden auf ausdrücklichen Beschreibungsauftrag des Betreibers aufgenommen. Im hier vorliegenden Quellbaum wurde keine entsprechende Implementierung gefunden. Die nachfolgenden Machbarkeitsnotizen beschreiben die bisherige lokale Prüfung. Ein funktionaler Nachweis und die Zuordnung zu einer veröffentlichten Version bleiben offen. Geprüft wurden die unveränderten Bildreferenzen, relative Dateiziele und `git diff --check`. Reine Dokumentationsänderung, kein neuer Funktions- oder Buildtest.

## PlayStation-Import – Machbarkeit geprüft am 05.12.2026

Sony zeigt die PlayStation-Store-Käufe in der Spielebibliothek auf PS5, PS4, im Web und in der PlayStation App. Für den Kontobibliotheksabruf durch Drittanbieter wurde in der öffentlichen Sony-Dokumentation kein Gegenstück zu Steams `GetOwnedGames` gefunden. Sony beschreibt den Zugang zur Entwicklerdokumentation nach Freigabe als PlayStation-Partner. [PlayStation-Spielebibliothek](https://www.playstation.com/de-de/support/games/find-download-games-ps-store/), [Entwicklerzugang bei Sony](https://sonyinteractive.com/en/news/blog/showing-your-game-to-playstation/).

Die inoffizielle Bibliothek `psn-api` dokumentiert `getPurchasedGames` für die PS4-/PS5-Bibliothek des angemeldeten Kontos. Die Antwort enthält Plattform, Titel- und Lizenz-IDs sowie ein Feld zur Mitgliedschaft. `getUserPlayedGames` liefert separat gespielte Titel und Spielzeit. Die Playnite-Erweiterung für PSN zeigt eine weitere inoffizielle Anbindung. Dokumentation und Quellcode wurden geprüft. Ein angemeldeter Testabruf und eine Implementierung stehen aus. Vor einem direkten Import sind die Abdeckung nie gestarteter Käufe und die Unterscheidung zwischen Store-Kauf und Plus-Zugriff mit einem autorisierten Konto zu prüfen. Die inoffizielle Anmeldung beruht auf einer sensiblen PSN-Sitzungskennung. [Kaufbibliothek](https://psn-api.achievements.app/api-docs/users#getpurchasedgames), [Antwortfelder](https://psn-api.achievements.app/api-docs/data-models/purchased-game), [Spielhistorie](https://psn-api.achievements.app/api-docs/users#getuserplayedgames), [Playnite-Erweiterung](https://github.com/XenorPLxx/playnite-library-psn).

Für Games Collection kommt ein einmaliger Listenimport mit IGDB-Zuordnung und Vorschau infrage. Das vorhandene Exemplarmodell unterstützt PS4 und PS5 sowie digitale und physische Exemplare. Bei vorhandenen Titeln kann ein bestätigtes Exemplar ergänzt werden. Eine Spielhistorie allein belegt kein Exemplar. PlayStation-Plus-Zugriff und gekaufte Lizenzen müssen bei der Zuordnung unterscheidbar bleiben. Sony bietet einen Excel-Export persönlicher Kontodaten an. Vor der Nutzung als Importquelle sind Inhalt, Abdeckung und Erkennbarkeit der Lizenzart anhand einer bereinigten Beispieldatei zu prüfen. [Datenzugriffsanfrage](https://www.playstation.com/de-de/support/account/data-request/), [PlayStation Plus](https://www.playstation.com/de-de/support/subscriptions/subscribe-ps-plus-download-monthly-games/).

### Trophäenabruf

Laut `psn-api` liefert `getUserTitles` den synchronisierten Trophäenfortschritt und die Anzahl nach Rang je Trophäensatz. `getUserTrophiesEarnedForTitle` liefert persönliche Freischaltungen, `getTitleTrophies` die Namen und Beschreibungen. Der Zugriff auf ein anderes Profil hängt von dessen Sichtbarkeit für das authentifizierte PSN-Konto ab. Für Games Collection wäre eine Trophäenanzeige pro Sammlungstitel denkbar. Dabei können PS4 und PS5 eigene Trophäensätze haben. Trophäen belegen keinen Kauf, auch Zusatzgruppen keinen DLC-Besitz. Die Dokumentation wurde geprüft. Ein Live-Abruf und eine Implementierung stehen aus. [Persönliche Trophäen](https://psn-api.achievements.app/api-docs/user-trophies), [Trophäendaten je Spiel](https://psn-api.achievements.app/api-docs/title-trophies), [PlayStation-Privatsphäre](https://www.playstation.com/de-de/support/account/safety-players-guide/).

## Steam-Import – Machbarkeit geprüft am 05.12.2026

Valve dokumentiert `IPlayerService/GetOwnedGames` für die sichtbare Spielebibliothek eines Kontos. Für einen ersten Import bietet sich ein vom Betreiber registrierter Steam-Web-API-Schlüssel an, den nur der Server verwendet. Pro Benutzer ist die SteamID64 nötig. Steam OpenID kann sie für eine Kontoverknüpfung bestätigen. Der Abruf mit dem Betreiberschlüssel hängt von der Sichtbarkeit der Spieldetails und Spielzeit ab. Valve verlangt, dass der registrierte Schlüssel vertraulich bleibt und der Abruf auf Wunsch des betroffenen Benutzers erfolgt. Quellen: [IPlayerService](https://partner.steamgames.com/doc/webapi/IPlayerService?l=english), [API-Schlüssel](https://partner.steamgames.com/doc/webapi_overview/auth), [Steam OpenID](https://partner.steamgames.com/doc/features/auth?l=english), [API-Nutzungsbedingungen](https://steamcommunity.com/dev/apiterms).

Vorschlag für eine erste Umsetzung: Importvorschau auf Benutzeraktion, Steam-App-ID über [IGDB External Games](https://api-docs.igdb.com/#external-game) vorhandenen Titeln zuordnen und bei Bedarf ein digitales Steam-Exemplar ergänzen. Steam-Spielzeit als eigenen Wert pro Konto und Titel führen, damit manuell erfasste Spielzeit und IGDB-Richtwerte ihre Bedeutung behalten. Vor Umsetzung Spielzeitfeld und Sichtbarkeit mit einem autorisierten API-Abruf prüfen, insbesondere bei ausgeblendeter Spielzeit, privaten Titeln und Zugriff mit dem Schlüssel des Betreibers auf ein weiteres Konto. Bislang wurden der Quellstand und die Dokumentation geprüft. Ein authentifizierter Testabruf und eine Umsetzung stehen aus.

## Statistik in der Webnavigation – lokal umgesetzt am 05.12.2026

Nach Freigabe des Mockups steht „Statistik“ ab 992 px in Cinematic Dark und Editorial Shelf als Textschaltfläche ohne Symbol hinter „Freunde“. Sie öffnet den Statistikdialog aus Sammlung, Entdecken und Freunde. Die Seitenleiste von Cinematic Dark beginnt mit „Filtern“ und bleibt beim Scrollen unterhalb der angehefteten Navigation. Auf Mobilgeräten ist der Dialog über die untere Navigation erreichbar. Der PWA-Cache steht auf v30.

Firefox prüfte beide Designs mit temporärer SQLite-Datenbank bei 320, 390, 991, 992 und 1.366 px. Alle 72 Backendtests, die Syntaxprüfung des Service Workers und `git diff --check` waren erfolgreich. Die Bereitstellung steht aus. Details in [Serverprüfung](SERVER_REVIEW.md).

## Einheitliche Reihenfolge der Spielinformationen – lokal umgesetzt am 05.12.2026

Nach Freigabe des zweiten Mockups folgen im mobilen Webeditor und in Android auf Titel und Cover die Spieldaten, die IGDB-Spielzeit und der Besitz mit den Exemplaren. Die Reihenfolge stellt die allgemeinen Spieldaten vor die Richtwerte und den persönlichen Besitz. Android bündelt die sechs Spieldaten sowohl im Editor als auch in den Spieldetails zweispaltig. Die gegebenenfalls vorhandene eigene Spielzeit steht in den Android-Details nach den IGDB-Richtwerten.

Webansichten unter 992 px zeigen die Abschnitte in voller Breite. Die Felder für Status, eigene Spielzeit und Bewertung folgen den Exemplaren und gegebenenfalls den DLCs. Die Desktop-Anordnung mit Formularfeldern links neben „Mein Besitz“ bleibt erhalten. Beim Breitenwechsel folgt die Tastaturreihenfolge dem Layout, Eingaben und Fokus bleiben erhalten. PWA-Cache v29.

In Chromium wurden Cinematic Dark und Editorial Shelf bei 320, 390, 680, 768, 991, 992 und 1.366 px mit temporärer Datenbank geprüft. Die 72 Backendtests, Android-Release-Build und Release-Lint sowie 52 Android-JVM-Tests waren erfolgreich. Die lokale APK 0.12 / Code 11 hat eine bestätigte v2-Signatur. Eine Android-Sichtprüfung auf dem Gerät und die Bereitstellung stehen aus. Details in [Serverprüfung](SERVER_REVIEW.md) und [Android-Prüfung](ANDROID_REVIEW.md).

## DLC-Besitz am Hauptspiel – lokal umgesetzt am 05.12.2026

Historischer Stand. Die exemplarbezogene Speicherung und Bedienung lösten ihn am 20.12.2026 im lokalen Quellstand ab.

Der Betreiber hat den Desktop- und Mobilentwurf mit Checkboxen freigegeben und die Umsetzung für Web und Android beauftragt. Die Liste „DLCs und Erweiterungen“ steht auf breiten Webansichten neben „Mein Besitz“, auf schmalen Ansichten und im Android-Spieleditor darunter. Die ganze Zeile lässt sich auswählen. „Speichern“ übernimmt die Häkchen für den Sammlungstitel. In Android zeigen die Spieldetails die erfassten DLCs und Erweiterungen. Bei einem bestätigten leeren IGDB-Katalog entfällt der Editorabschnitt.

Die [IGDB-API](https://api-docs.igdb.com/#game) führt dafür `dlcs` und `expansions`. Für [The Witcher 3: Wild Hunt](https://www.igdb.com/games/the-witcher-3-wild-hunt) (ID 1942) bestätigten die ursprüngliche Live-Abfrage und der neue lokale Server fünf DLCs und drei Erweiterungen. Der Katalog wird pro Hauptspiel in SQLite abgelegt und bei Bedarf nach 24 Stunden erneuert. Besitz wird pro Sammlungstitel gespeichert und über das gemeinsame Konto in beide Clients geladen. Die Freunde-Ansicht enthält diese persönliche Auswahl nicht. Android verwendet die bestehende Offline-Warteschlange und bereits geladene Kataloge.

Die transaktionale Startmigration ergänzt `igdb_addon_catalog` und `game_addon`. 72 Backendtests, Gunicorn mit temporärer SQLite-Datenbank sowie Chromium in Cinematic Dark und Editorial Shelf bei 320, 390, 768, 992 und 1.366 px erfolgreich geprüft. PWA-Cache v28. Android-Release-Build mit 52 JVM-Tests, Release-Lint ohne Befunde und verifizierter APK-v2-Signatur erfolgreich. Android bleibt lokal auf 0.12 / Code 11. Die Geräteprüfung und produktive Bereitstellung stehen aus. Details in [Serverprüfung](SERVER_REVIEW.md) und [Android-Prüfung](ANDROID_REVIEW.md).

## Reihenfolge der Spielinformationen im Web – 21.11.2026

Nach Screenshot-Korrektur steht „Spielzeit laut IGDB“ im Web-Spieleditor direkt unter der Box mit Release, Entwickler und den übrigen Metadaten. Die visuelle Reihenfolge und die Reihenfolge im HTML stimmen auf Desktop und Mobil überein. PWA-Cache v27.

Chromium prüfte Cinematic Dark und Editorial Shelf bei 320, 390 und 1366 px mit temporärer Datenbank. Geprüft wurden gespeicherte Spielzeiten, der Hinweis bei fehlenden Werten und der Einstieg über die IGDB-Suche. Desktop- und Mobil-Screenshots gesichtet. Alle 69 Backendtests, die Syntaxprüfung des Service Workers und `git diff --check` waren erfolgreich.

## IGDB-Spielzeiten für vorhandene Sammlungen – 21.11.2026

Der bisherige Detailabruf hielt IGDB-Spielzeiten nur im Arbeitsspeicher des Servers. Die neue SQLite-Tabelle `igdb_playtime` speichert die drei Richtwerte je IGDB-ID für alle Konten gemeinsam. Der Sammlungsabruf liefert die gespeicherten Werte an Web und Android. Android speichert sie bei der Synchronisierung auch offline. Ein erfolgreich geprüfter Titel ohne IGDB-Werte wird mit einer leeren Antwort gespeichert. Für bislang ungeprüfte Titel greift der Detailabruf weiterhin bei Bedarf.

Unter **Serververwaltung → IGDB-Spielzeiten nachtragen → Spielzeiten abrufen** steht in 0.12 ein einmaliger Admin-Import für die vorhandenen Titel mit IGDB-ID bereit. Er verarbeitet bis zu 50 unterschiedliche IDs je Anfrage und kann nach einer Unterbrechung fortgesetzt werden. Server- und App-Starts lösen den Import nicht aus. Nach Abschluss verschwindet die Aktion. Der nächste Versionssprung blendet sie unabhängig vom Fortschritt aus und sperrt den Endpunkt. Beim Versionssprung die befristete Bedienung und Route aus dem Quellcode entfernen. Importierte Daten und die reguläre Anzeige bleiben erhalten.

Android zeigt die Werte in einer Karte nahe am Titel. Die ursprüngliche Webanordnung aus PWA-Cache v26 wurde durch die Layoutkorrektur ersetzt. Live-Import von zwei Titeln in einer temporären Datenbank bestätigt. 69 Backendtests und 50 Android-JVM-Tests bestanden. Chromium prüfte Cinematic Dark und Editorial Shelf bei 320 und 1366 px sowie Editorial Shelf bei 390 px. Der signierte lokale Android-Build 0.12 / Code 11 ist verfügbar. Die Produktivbereitstellung, der Import auf dem VPS und die Android-Sichtprüfung auf einem Gerät stehen aus.

## Lokale Version 0.12 – 21.11.2026

Auf Betreiberauftrag stehen Server/Web und Android lokal auf **0.12**. Android verwendet **VersionCode 11**. Aktuelle Versionshinweise und lokale APK-Pfade sind abgeglichen.

Flask rendert im Info-Reiter „Web-Version 0.12“. Alle 67 Backendtests bestanden im vorhandenen Podman-Image mit aktuellem Quellcode, temporären Datenbanken und deaktiviertem Netzwerk.

Der signierte Release-Build mit `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` war erfolgreich. 49 JVM-Tests bestanden, Lint meldete keine Befunde. APK-Signatur v2, Metadaten 0.12 / Code 11 und Info-Text im kompilierten APK-Code geprüft. Die Sichtprüfung auf einem Android-Gerät steht aus. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.12-release.apk`. Die Änderung ist lokal.

## Dialog „Spiel hinzufügen“ im Web – 21.11.2026

Der Spieleeditor nutzt auf breiten Bildschirmen bis zu 1.000 px und behält einen seitlichen Fensterabstand. Auf Desktop passen Links und Aktionen gemeinsam in eine Fußzeile. Auf schmalen Mobilansichten bis 380 px erhält die Hauptaktion bei sichtbarer Wunschlistenaktion eine eigene Zeile, damit Beschriftungen lesbar bleiben. Die eigene Spielzeit erscheint bei „Gespielt“ zwischen Status und Bewertung, auch in der Tab-Reihenfolge. PWA-Cache v24.

Chromium prüfte beide Designs mit temporärer Datenbank und simulierten IGDB-Antworten bei 320, 390, 700, 991, 992 und 1.569 px. Geprüft wurden der Einstieg über die Suche und über Entdecken, die Fußzeile ohne Überlauf, die einzeilige Desktop-Fußzeile, Tastaturreihenfolge und Sichtbarkeit bei allen drei Statuswerten. Speichern und Wiederöffnen der eigenen Spielzeit und der Bewertung in beiden Designs bestätigt. Desktop- und Mobil-Screenshots gesichtet. Alle 67 Backendtests, Syntaxprüfung des Service Workers und `git diff --check` erfolgreich.

Screenshot-Folgekorrektur: Die Cover-Spalte beansprucht oberhalb von 680 px ein Viertel der Inhaltsbreite, begrenzt auf 145 bis 240 px. Dadurch nehmen Titelsuche, Release-Jahr, Titeltyp und Metadaten auf breiten Bildschirmen weniger Platz ein. Bis 680 px misst die Vorschau 92 px. Das Coverformat bleibt 3:4. PWA-Cache v25.

Chromium prüfte beide Designs bei 320, 390, 680, 681, 768, 992 und 1.569 px. Platzhalter und geladenes Cover nutzen dieselben Maße. Felder und Vorschau passen ohne Überlappung in den Dialog. Suche, Entdecken und Speicherung erneut geprüft, Desktop- und Mobil-Screenshots gesichtet. 67 Backendtests, Syntaxprüfung des Service Workers und `git diff --check` erfolgreich.

## Web-Freundesansicht – 21.11.2026

„Freunde und Anfragen“ aus Einstellungen → Konto entfernt. Auf Desktop führt der vorhandene Reiter „Freunde“ zum Bereich. Auf Mobilgeräten übernimmt ein direkter Eintrag in der unteren Navigation den bisherigen Zugang über Konto. Zwei dezente Linien in der Designfarbe für Rahmen trennen die drei Abschnitte auch bei leeren Listen. PWA-Cache v23.

Chromium prüfte beide Designs bei 320 und 1366 px mit temporärer Testdatenbank. Kontoreiter ohne Freundeszeile, aktiver Freundesreiter, zwei Trennlinien und Navigation ohne horizontalen Überlauf bestätigt. Screenshots gesichtet. JavaScript-Syntax und `git diff --check` geprüft.

## Spielzeit – 21.11.2026

Historischer Stand vor dem dauerhaft gespeicherten IGDB-Abruf und dem Nachimport.

Web und Android zeigen beim Öffnen eines IGDB-Titels verfügbare Durchschnittswerte für Hauptgeschichte, Spielen mit Nebeninhalten und 100 % Abschluss. Der gemeinsame Server-Endpunkt ruft die Sekundenwerte bei Bedarf ab, auch für bereits gespeicherte Titel. Die Clients zeigen sie in Stunden und Minuten an. Ein Live-Abruf über die lokale API bestätigte alle drei Werte für „The Witcher 3: Wild Hunt“. [IGDB-Dokumentation](https://api-docs.igdb.com/#game-time-to-beat)

Bei „Gespielt“ kann der Benutzer seine eigene Spielzeit in Stunden und Minuten erfassen oder leeren. Der Server ergänzt beim Start die optionale SQLite-Spalte `game.playtime_minutes`. Die Angabe bleibt bei Statuswechseln im Konto gespeichert und steht nach der Synchronisierung in beiden Clients zur Verfügung. Die Freigabe an Freunde enthält dieses Feld nicht. Die Android-App kann die eigene Zeit offline bearbeiten und verlangt für die Übertragung einen Server mit `game_playtime`-Capability. PWA-Cache v22.

67 Backendtests und 49 Android-JVM-Tests bestanden. Chromium prüfte beide Designs bei 320 und 1366 px. Das lokale Podman-Testimage startete erfolgreich mit Gunicorn. Release-Lint ohne Befunde und APK-Signatur v2 gültig. Details stehen in den Reviews. Sichtprüfung auf einem Android-Gerät und Produktivupdate sind offen. Der lokale Versionsstand bleibt 0.11 mit Android-Code 10.

## Entdecken – 21.11.2026

Der Sammlungsbutton unter „Aktuell beliebt“ heißt im Web und auf Android „Zur Sammlung hinzufügen“. PWA-Cache v21. Die Beschriftung wurde im Quelltext beider Clients geprüft.

## Einheitliche Kontofelder – 21.11.2026

Screenshotkorrektur im Web-Reiter Konto: Die Labels im gemeinsamen Einstellungsraster richten ihren Inhalt mit `align-content: start` oben aus. Dadurch streckt der Hilfetext des aktuellen Passworts das benachbarte Benutzername-Feld nicht mehr. PWA-Cache v20. Chromium hat mit echtem Templateausschnitt und Projekt-/Bootstrap-CSS beide Designs bei 320 und 1366 px geprüft: alle vier Eingabefelder jeweils 42 px hoch, Desktop-Feldpaare auf gleicher Höhe, kein horizontaler Überlauf. Screenshot gesichtet; `git diff --check` erfolgreich. Reine CSS-Korrektur, kein erneuter Backendtest oder vollständiger Browser-Speichertest.

## Web-Quellcode bereinigt – 21.11.2026

Nach der Umstellung auf Besitzplattformen als Text sind die sieben ungenutzten PNGs aus `files/static/logos` entfernt. Die Webanwendung enthält keine Verweise mehr auf das Verzeichnis, die früheren externen Plattformbilder oder die zugehörigen Kartenstile. CSS-Reste der früheren Plattform-Mehrfachauswahl im Editor entfallen. Filter und Sortierung verwenden ihre Funktionen nun ausschließlich innerhalb von `ui.js`. Der PWA-Cache steht auf v19, damit der Service Worker ältere Cache-Generationen samt gespeicherten Plattformbildern verwirft.

64 Backendtests mit temporären Datenbanken bestanden. JavaScript-Syntax und `git diff --check` geprüft. Chromium prüfte Sammlung, Filter und Spiel-Editor in beiden Designs bei 320 und 1366 px sowie den Cachewechsel und die Offline-Hinweisseite. Details stehen im [Server-Review](SERVER_REVIEW.md#web-quellcode-und-pwa-cache--21112026). Die Bereinigung liegt im lokalen Arbeitsbaum.

## Sammlungskarten und Titelposition – 21.11.2026

Die eigene Web-Sammlung folgt auf Desktop und Mobil dem Kartenaufbau der Android-App. Statt Plattformlogos zeigen beide Clients unter dem Cover die eindeutigen Besitzplattformen als Text sowie die Anzahl aller Exemplare in einer separaten Zeile. So bleibt die Anzahl auch bei langen Plattformlisten sichtbar. Persönliche Bewertungen erscheinen bei vorhandener Bewertung auf dem Cover.

„Spieltitel in der Sammlung“ bietet in den Darstellungseinstellungen „Unter dem Cover“ und „Im Cover“. Die Voreinstellung unter dem Cover entspricht der bisherigen Android-Darstellung und gilt nun auch im Web. Eine Auswahl wird sofort übernommen und gilt über Designwechsel hinweg lokal im Browser beziehungsweise auf dem Android-Gerät. PWA-Cache v18.

Chromium-Prüfung an einer temporären SQLite-Datenbank bei 320 und 1366 px mit beiden Designs und Titelpositionen. Geprüft wurden Wechsel zwischen den Designs, Neuladen, Karten mit null, einem und mehreren Exemplaren einschließlich doppelter Besitzplattform, lange Bezeichnungen, Filter und Öffnen des Spiel-Editors per Tastatur. 64 Backendtests bestanden. Android: 48 JVM-Tests bestanden, Release-Lint ohne Befunde, lokale APK 0.11 / Code 10 mit gültiger v2-Signatur erstellt. Die Sichtprüfung der Android-App auf einem Gerät steht aus.

## Web-Spieleeditor – Korrektur vom 21.11.2026

Die Desktop-Trefferliste nutzt bis zu 54 % der Fensterhöhe (maximal 540 px). Jede Zeile wählt einen Titel aus. Nach Auswahl stehen rechts unten „Abbrechen“, „Auf die Wunschliste“ und „Zur Sammlung hinzufügen“. Die Wunschlistenaktion öffnet die Plattform-/Regionsauswahl. Erfolgreiches Vormerken schließt den Editor. Bei Bestandsänderungen bleibt die Aktion „Speichern“. Die Korrektur betrifft den Webclient.

Chromium-Prüfung mit Testdaten in beiden Designs bei 1366 und 390 px: Treffer auswählen, Fußzeilenreihenfolge prüfen, vormerken, zur Sammlung hinzufügen und gespeichertes Spiel wieder öffnen. Bei 1366 × 800 px öffnete die Liste mit elf Testtreffern auf über 400 px Höhe. Alle 64 Backendtests erfolgreich.

## Wunschliste – lokaler Stand vom 21.11.2026

Der lokale Commit `b7e2fb8` sichert den Stand vor der Umsetzung einschließlich der damaligen README-Ergänzung. Der Betreiber hat das Mockup für beide Clients freigegeben und die Bücher-/Pflanzenillustration im Desktop-Kopf ausgeschlossen.

Unter Entdecken liegt die kontobezogene Wunschliste. Spielsuche und Entdecken bieten die Auswahl eines IGDB-Termins nach Plattform und Region. Entfernen und Übernahme in den vorhandenen Spieleditor sind möglich. Die zusätzliche SQLite-Tabelle `wish` ist pro Nutzer und Titel eindeutig. Beide Clients prüfen beim Online-Öffnen die aktuellen IGDB-Daten. Nur ein taggenauer regulärer Release löst eine Meldung aus. Verglichen wird mit dem Kalendertag in Europe/Berlin. Die Lesebestätigung gilt separat für Web und Android, damit eine Bestätigung im Browser die Systemmeldung auf Android erhält.

Prüfungen mit temporären Datenbanken: Upgrade vom Rückkehrpunkt und wiederholter Start erhalten sämtliche bestehenden Tabelleninhalte. 64 Backendtests bestanden. Die vollständige IGDB-Abfrage für „The Witcher 3: Wild Hunt“ lieferte plattformbezogene Termine. Chromium-Bedienprüfung mit Testdaten für Editorial Shelf und Cinematic Dark bei 390 und 1366 px: Vormerken über Suche und Entdecken, Entfernen, Übergabe an den vorausgefüllten Editor und Erscheinungshinweis mit persistenter Lesebestätigung. 48 Android-JVM-Tests, Release-Lint und signierter Build erfolgreich. APK-v2-Signatur verifiziert. Das Dockerfile mit Podman gebaut und den Health-Endpunkt sowie die Kalenderberechnung im isolierten Testcontainer geprüft. APK unter `android/app/build/outputs/apk/release/Games-Collection-0.11-release.apk`. Physischer Gerätetest der Berechtigungsabfrage und Systemmeldung offen. Lokaler Entwicklungsstand ohne Veröffentlichung.

## Versionsanzeige und lokaler Stand 0.11 – 10.11.2026

- Auf Betreiberauftrag Web/Server und Android auf 0.11 gesetzt. Android-Code von 9 auf 10 erhöht, damit der signierte Build als neuerer Stand erkannt wird. „Info“ zeigt dauerhaft die Version aus der zentralen Konfiguration an. Die Vorgabe steht in `AGENTS.md`.
- Der Info-Reiter rendert im angemeldeten Flask-Testclient „Web-Version 0.11“. Alle 63 Backendtests mit temporären Datenbanken bestanden. Android-Release-Prüfung mit 48 JVM-Tests und Lint ohne Befunde erfolgreich. APK-Metadaten (0.11 / Code 10), der Info-Text im kompilierten Code und APK-v2-Signatur verifiziert.
- Signierte lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.11-release.apk`. Geräteprüfung steht aus. 0.11 ist der lokale Stand.

## Projektinformationen in den Einstellungen – 10.11.2026

- Web ergänzt den Reiter „Info“, Android den Eintrag „Info“ unter Profil → Einstellungen. Beide zeigen das Projektlogo, Mehmet Bennavi (mehmet-b-90) als Entwickler, den GitHub-Link, IGDB als Quelle der Spieldaten und Standardcover sowie die Version aus der jeweiligen Konfiguration. Web verwendet `APP_VERSION`, Android `BuildConfig.VERSION_NAME`.
- Im lokalen Projekt und auf GitHub ist keine Projektlizenz angegeben. GitHub meldete für das Repository `license: null` und für den Lizenz-Endpunkt HTTP 404. Beide Ansichten zeigen diesen Stand an. Eine konkrete Lizenz setzt eine Entscheidung des Betreibers voraus.
- Firefox am lokalen Gunicorn-Testserver mit temporärer Datenbank geprüft. Sichtprüfung in Cinematic Dark und Editorial Shelf bei 320 und 1200 px. Tastaturwechsel, Linkziele, ausgeblendete Speicheraktionen und Erhalt eines Kontodatenentwurfs geprüft. PWA-Cache v15.
- 63 Backendtests mit temporären Datenbanken bestanden. Android-Release-Prüfung mit 48 JVM-Tests und Lint ohne Befunde erfolgreich, APK-v2-Signatur verifiziert. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk` (0.10 / Code 9). Android-Sichtprüfung auf einem Gerät steht aus. Die Änderungen liegen lokal vor.

## Formatsymbole bei Exemplaren – 10.11.2026

- Auf Screenshotwunsch die Kontursymbole aus dem Entwurf ergänzt: Download für Digital, Disc für Physisch, jeweils links neben Plattform/Format/Ausgabe in „Mein Besitz“. Web-SVG und native Android-Vektoren mit gleicher Geometrie, 20 px/dp und Theme-Farbe; keine zusätzliche Iconbibliothek. Texte bleiben erhalten, Symbole sind für Screenreader dekorativ. Web fasst Symbol und Text zusammen, damit sie bei umgebrochenen Aktionsbuttons zusammenbleiben. PWA-Cache v14.
- Verifiziert: Web-JS-Syntax und `git diff --check` erfolgreich; Firefox-Sichtprüfung der isoliert mit echtem Exemplarmodul gerenderten Liste bei Cinematic/390 px und Editorial/320 px. Android `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich, 48 JVM-Tests bestanden, Lint 0 Befunde, APK-v2-Signatur gültig. Kein erneuter Backendtest für diese reine Anzeigeänderung.
- Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`, Version 0.10 / Code 9 unverändert. Keine echte Android-Gerätesichtprüfung, kein vollständiger erneuter Web-End-to-End-Test. Markdown-Vorgaben und Exemplardokumentation ergänzt. Kein Commit/Push/Release, keine Datenbankänderung.


## Lokaler Projektcommit – 10.11.2026

- Gemeinsamer Commit auf `main` für den vollständigen geprüften Arbeitsstand: Exemplare und datenerhaltende SQLite-Migration, Statusauswahl auf Covern, Android- und Web-Änderungen sowie README und Betriebsdokumentation. Server/Web bleibt 0.10, Android 0.10 / Code 9. Der Auftrag umfasst den lokalen Commit.
- Vor dem Commit 63 Backendtests im vorhandenen isolierten Podman-Testimage mit aktuellem Quellcode und temporären Datenbanken erneut bestanden. Android-Release-Prüfung erfolgreich (2 von 63 Gradle-Tasks ausgeführt). Vorhandene Berichte bestätigen 48 erfolgreiche JVM-Tests und Lint ohne Befunde. APK-v2-Signatur erneut geprüft. `git diff --check` ohne Befunde. Geräteprüfung und Produktivmigration stehen aus.

## Exemplare in Web und Android – 10.11.2026

- Betreiber hat die flexible Variante mit einzelnen Exemplaren und das Android-Mockup freigegeben. Umgesetzt: ein Spieleintrag mit 0–100 Exemplaren (Besitzplattform, Digital/Physisch, optionale Ausgabe bis 80 Zeichen), identische Exemplare möglich. Status, Bewertung und Cover bleiben gemeinsam. Hinzufügen/Bearbeiten/Entfernen in beiden Clients und Designs; Freunde sehen die Angaben nur lesend. Web übernimmt in den Spielentwurf und speichert gemeinsam; Android kann Exemplare direkt aus den Details über die Offline-Warteschlange speichern, innerhalb des Spieleditors zunächst als Entwurf. Entfernen des letzten Exemplars löscht den Titel nicht.
- Filter verbinden Plattform und Format am selben Exemplar. Spiele/Ø Bewertung zählen Titel, Plattform-/Formatdiagramme Exemplare. Standardwerte legen pro Vorgabeplattform ein Exemplar an; vorhandene Entwürfe bleiben erhalten. PWA-Cache v13.
- `files/migrations.py`: explizite SQLite-Transaktion mit `BEGIN IMMEDIATE`, Schemaanlage und Backfill gemeinsam. Neue Tabellen `game_copy` und `schema_migration`; je alter Plattform ein Exemplar mit bisherigem Format und leerer Ausgabe. Alle bestehenden Tabellen/IDs/Spielversionen bleiben beim Upgrade unverändert. Marker `2026_11_game_copies` verhindert Doppelübernahme; Fehler rollen zurück und verhindern Start. Keine Produktivdaten angefasst. Details und Updateweg: [Exemplare](docs/EXEMPLARE.md).
- Betreiber bestätigt zwei aktive Nutzer (er und sein Schwager), beide aktualisieren die Clients. Kein dauerhafter Mischbetrieb geplant. Empfohlener Ablauf: beide Offline-Warteschlangen synchronisieren, konsistentes Backup, alte Serverinstanzen stoppen, Serverupgrade mit gleichem Datenverzeichnis, beide Apps aktualisieren/Web neu laden. Kleine Absicherung bleibt: alte Besitzfelder sind nur Projektion; verlustbehaftete Altclient-Schreibvorgänge werden abgewiesen. Bereits versuchte Offline-Anfragen behalten Payload und UUID. Neue Exemplarschreibvorgänge benötigen `game_copies`.
- Verifiziert: **63 Backendtests bestanden**, einschließlich vollständigem Alttabellenvergleich mit Konten, Spielen, Covern, Freundschaften, Einstellungen und Vorgangsbelegen; Migration bei Wiederholung/Parallelstart/Fehler, Validierung, atomare Spieländerungen, Versionierung, Kontentrennung und Idempotenz. Neues lokales Image `localhost/games_collection:copies-test` gebaut. Mit altem Image erzeugte Testdatenbank zweimal mit neuem Image geöffnet: alte Tabellen identisch, erwartete Exemplare und Marker, SQLite-Integrität/Fremdschlüssel OK.
- Web: Firefox gegen separaten lokalen Gunicorn-Testserver, echte Speicherung/Neuladen, Bearbeiten/Abbrechen, kombinierte Filter und HTTP-409-Erhalt des Editors geprüft. Sichtprüfung Cinematic 1200/390 px, Editorial 390/320 px. Alle Web-ES-Module syntaktisch geprüft. Android: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich; **48 JVM-Tests, 0 Fehler**, **Lint 0 Befunde**, APK-v2-Signatur gültig; Version 0.10 / Code 9 unverändert. Lokale APK `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`.
- Grenzen: kein echter Android-Geräte-/Lifecycle-Test, keine Produktivmigration oder Lastprüfung großer Datenbanken. Zusätzlicher Gunicorn-Smoke-Test des fertigen Testimages mit migrierter Testdatenbank erfolgreich (`/health`, `game_copies`); die zunächst durch ein Nutzungslimit der Freigabeprüfung verursachte Blockade wurde nach wieder funktionierender Prüfung überwunden. Vorhandene SDK-/Gradle-Hinweise bleiben. Vorbestehende lokale Änderungen erhalten; kein Commit/Push, keine Installation, kein Upload, keine Veröffentlichung.


## Statusauswahl auf Covern umgesetzt – 10.11.2026

- Betreiber hat den Entwurf freigegeben. Web (PC/Mobil) und Android zeigen in beiden Designs kompakte weiße Symbole auf dunklem Hintergrund: Haken für Gespielt, Kreuz für Nicht gespielt, Verbotssymbol für Abgebrochen. Die geöffneten Auswahlen enthalten zusätzlich verständliche Statusnamen.
- Neuer Schalter „Statusauswahl auf Covern“ unter Darstellung, standardmäßig aktiv. Implementierungsentscheidung: lokal im Browser beziehungsweise auf dem Android-Gerät gespeichert, analog zur Covergröße; keine Kontosynchronisierung und keine Datenbankmigration. Ausblenden verändert keine Spielstatus. Android erhält die Präferenz beim Serverwechsel.
- Web ersetzt das bisherige Badge durch eine native, tastaturbedienbare Auswahl mit 44-px-Trefffläche und 32-px-Symbolfläche. PUT über bestehende CSRF-/Versionsprüfung, Neuladen nach Erfolg; bei Fehler Wert zurücksetzen und Meldung anzeigen. Android: 48-dp-Trefffläche, 32-dp-Symbolfläche, bestehende Offline-Warteschlange unverändert. Fremde Sammlungen bleiben schreibgeschützt. PWA-Cache v12.
- Verifiziert: 58 Backendtests im vorhandenen Podman-Image ohne Netzwerk und mit temporären Datenbanken bestanden. Android `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich; 43 JVM-Tests, 0 Fehler, Lint 0 Befunde. APK-Signatur v2 gültig. Web-JS-Syntax und isolierte Ablaufprüfung für Präferenz, Ereignistrennung, Fehler-Rücksetzung und versionierten Erfolgsrequest bestanden; echte Jinja-Vorlage mit Testspielen gerendert. Firefox-Sichtprüfung mit lokal eingebundenem CSS und Platzhaltercovern: Cinematic 390 px inklusive Darstellungseinstellungen, Editorial 1200 und 320 px. `git diff --check` sauber.
- Grenzen: kein vollständiger Browser-End-to-End-Test mit laufendem Server und kein echter Android-Gerätetest. Vorhandene SDK-/Gradle-Hinweise bleiben. Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`; Version 0.10 / Code 9 unverändert. Keine Veröffentlichung, kein Commit/Push, keine Installation und kein Austausch des Produktivcontainers.

## Statusauswahl auf Covern – historischer Entwurf vom 10.11.2026

- Durch die oben dokumentierte Freigabe und Umsetzung überholt.
- Angefordert: Statusauswahl in Web (PC/Mobil) und Android über Einstellungen ein-/ausblenden; auf Covern monochrome Symbole für Gespielt (Haken), Nicht gespielt (Kreuz) und Abgebrochen (Verbotssymbol). Zunächst ausdrücklich nur einen Entwurf zeigen.
- Interaktiver Vorschlag: kompakter weißer Symbolbutton auf dunklem Hintergrund, verständliche Namen im geöffneten Menü, Schalter unter Darstellung; beide Designs und drei Ansichten im Mockup auswählbar. Cover sind schematische Platzhalter. Noch keine Freigabe oder Produktimplementierung.
- Quellstand geprüft: Web zeigt bisher ein Statusbadge (Editorial blendet es aus), Android bereits ein Text-Auswahlmenü. Anwendungscode unverändert; keine Builds oder Gerätetests für den Entwurf. Bestehende Dokumentationsänderungen erhalten. Nächster Schritt: Entwurfsfeedback und anschließend beauftragte Umsetzung; Speicherumfang der Anzeigepräferenz dabei festlegen.

## Projekt-README gestrafft – 07.11.2026

- Die Startseite stellt Web/Server und Android gemeinsam vor. Die Docker-Kurzanleitung führt von der Twitch-Anwendungsregistrierung für IGDB über `.env` bis zur ersten Anmeldung. Alle zehn Screenshots und das Projekt-Icon sind erhalten.
- Wiederherstellung, lokale Docker-/Podman-Builds und Diagnose stehen jetzt in [Serverbetrieb](docs/SERVER_BETRIEB.md). Die Fachverweise in der Android-Anleitung und im Serverreview wurden angepasst. Der vorbestehende Release-Nachtrag bleibt erhalten.
- Geprüft: alle elf Bildreferenzen entsprechen dem vorherigen Stand, relative Dateiziele existieren, Bash-Beispiele bestehen die Syntaxprüfung und `git diff --check` ist sauber. IGDB-Registrierung mit der offiziellen Anleitung abgeglichen. GitHub-API bestätigt Server-Release 0.10 und Android-APK 0.9. Der Containerstart wurde für diese Dokumentationsänderung nicht erneut ausgeführt.

## Manuelles Server-Release 0.10 geprüft – 06.11.2026

- GitHub-Release „Games Collection v0.10“ öffentlich und als Latest markiert. Tag `server-v0.10` zeigt auf den beauftragten Quellcommit `ed50fb515c2b64f6f155f55e351e4fc31082c78c`. Android-Veröffentlichung laut Betreiber noch offen.
- Der main-Workflow 42277779612 war erfolgreich. GHCR-Manifest für `:latest` mit AMD64 und ARM64 bestätigt (Digest `sha256:da2785c858906811ccfc96a8f44a8bd98efd8682c6e0fa554d81dfbf9e874963`). `:0.10` antwortet mit HTTP 404. Tag-Workflow 42281439894 scheiterte bei „Determine requested server release“. Im getaggten Commit fehlt die dort vorausgesetzte Datei `release-notes/server-0.10.md`.
- Offener Schritt für das versionierte Image: Docker-Workflow auf main mit `release_version=0.10` manuell starten. Der vorhandene Tag bleibt am Quellcommit. Danach Image und Digest prüfen und die Release Notes um Image-Digest sowie den Compose-Neustart nach dem Pull ergänzen.

## Quellstand 0.10 zur GitHub-Übergabe – 06.11.2026

- Der Betreiber beauftragt Commit und Push des gemeinsamen Stands für Web/Server und Android nach `main`. Server/Web meldet `APP_VERSION = '0.10'`. Android verwendet `versionName '0.10'` und `versionCode 9`. Enthalten sind eigene Cover, kontoweit synchronisierte Spielvorgaben, Web-Einstellungen mit Reitern, Serververwaltung mit SQLite-Backup und der Kartenwechsel in Android-Spieldetails.
- 58 Backendtests mit aktuellem Quellcode im vorhandenen Podman-Image `localhost/games_collection:0.10` bestanden. Der Testcontainer lief ohne Netzwerk und verwendete ausschließlich temporäre Testdatenbanken. `git diff --check` ohne Befunde.
- Android-Release-Prüfung `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich (2 von 63 Tasks ausgeführt). Testberichte bestätigen 43 erfolgreiche JVM-Tests, Release-Lint meldet 0 Befunde. APK-Signatur v2 und Metadaten 0.10 / Code 9 erneut verifiziert. Die lokale APK liegt unter `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`. Sicht- und Gestentest auf einem Android-Gerät stehen aus.
- Ziel ist `origin/main` im Repository `mehmet-b-90/games_collection`. Ein Push der Serverdateien startet den Docker-Workflow für `latest`. Das nummerierte Server-Release und die GitHub-APK bleiben getrennte Veröffentlichungsschritte. Die bestehenden 0.9-Downloadlinks bleiben bis zum nächsten APK-Release gültig. Der VPS wird separat aktualisiert.

## Kartenwechsel in Android-Spieldetails – 06.11.2026

- Der Betreiber hat den interaktiven Entwurf freigegeben. Umgesetzt mit dem horizontalen Compose-Pager: Abgerundete Karten in den App-Farben, die aktuelle Detailkarte folgt der Geste und der benachbarte Titel gleitet gleichzeitig von der Seite herein. Langsame Gesten rasten ab rund einem Fünftel der Seitenbreite ein, kürzere federn zurück. Schnelle Wischgesten nutzen das native Schwungverhalten. Pfeile und Position der gefilterten Liste stehen unterhalb der Karten.
- Der Titelwechsel wird erst nach dem Einrasten übernommen. Detailaktionen sind während der Bewegung und auf Nachbarkarten deaktiviert. Der Editor bleibt eine separate Ansicht. Gesperrte Titel werden weiterhin übersprungen.
- Release-Prüfung erfolgreich: 43 JVM-Tests, Lint ohne Befunde, APK-v2-Signatur und Version 0.10 / Code 9 verifiziert. Lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`. Kein Android-Gerät verbunden. Sicht- und Gestentest in beiden Designs steht aus.

## Web-Einstellungen mit Reitern – 06.11.2026

- Screenshotkorrektur: Reiter haben nun identischen Abstand zu beiden horizontalen Trennlinien: Desktop oben/unten 16 px, mobil oben/unten 12 px. Gilt für beide Designs; PWA-Cache auf v11 erhöht. CSS-Regeln und `git diff --check` geprüft; keine erneute Browser-Sichtprüfung für diese reine Abstandskorrektur.

- Betreiber hat den interaktiven Mockup-Entwurf freigegeben. Umgesetzt: Darstellung, Spielvorgaben, Konto und App als vier Reiter im bisherigen Kontodialog, jetzt „Einstellungen“. Freunde/Anfragen, Abmelden und Kontolöschung unter Konto; Serververwaltung bleibt separat und nur für Administratoren sichtbar.
- Breiterer Dialog, responsive Feldgruppen und platzsparende Reiter für beide Designs. Nur der aktive Bereich ist sichtbar; Formulare bleiben beim Reiterwechsel erhalten. Pfeiltasten sowie Home/End bedienen die Reiter; ARIA-Zuordnung und Fokusführung ergänzt. Speicheraktionen erscheinen passend zum Bereich, Design weiterhin direkt gespeichert. Vorhandene Fehlerbehandlung bleibt erhalten. Installation korrekt als „Web-App installieren“ bezeichnet. PWA-Cache v10.
- Verifiziert: 58 Backendtests bestanden im bestehenden lokalen Podman-Image mit aktuellem Quellcode, ohne Netzwerk und mit temporären Datenbanken. JS-Syntaxprüfung erfolgreich; isolierte Prüfung aller vier Reiter, Sichtbarkeit der Speicheraktionen sowie Tastaturwechsel erfolgreich. Firefox-Sichtprüfung der isoliert gerenderten echten Dialogansicht: Cinematic/Konto bei 390 px, Editorial/Spielvorgaben bei 1100 und 320 px. Dabei mobile Reiterbreiten und Plattformüberschrift korrigiert. `git diff --check` ohne Befunde.
- Grenzen: Sichtprüfung mit lokalem Bootstrap-CSS und isolierter Tab-Initialisierung, kein vollständiger Browser-End-to-End-Test von Speicherung, Installation oder Freunde-Dialogwechsel. Kein echter Smartphone-Test. Kein Datenbankumbau, Android-Build, Commit/Push oder Deployment. Bestehende lokale Änderungen erhalten.

## Standardwerte für neue Spiele – 06.11.2026

- Auftrag: Titeltyp bei der Suche, Format, Status und mehrere Besitzplattformen in Web und Android einstellbar. Umsetzung kontoweit auf dem Server. Der Betreiber hat die kontoweite Synchronisierung zwischen Web und Android am 06.11.2026 nach der ersten Übergabe ausdrücklich bestätigt; die zuvor dokumentierte Implementierungsannahme ist damit bestätigt.
- Web: Profil/Mein Konto → Standardwerte für neue Spiele. Android: Profil → Einstellungen. Explizit speichern, Fehler lassen Auswahl und Dialog bestehen. Vorgaben greifen beim neuen Hinzufügen, manuellen Anlegen und Entdecken; vorhandene Spiele und laufende Entwürfe werden nicht umgeschrieben. Ohne Konfiguration weiterhin Alle Typen/Digital/Nicht gespielt/keine Plattform.
- Neue additive Tabelle `user_game_defaults` mit Benutzer-Fremdschlüssel und Löschkaskade; keine Änderung bestehender Tabellen. API GET/PUT `/api/account/game-defaults`, Login/CSRF und vollständige serverseitige Validierung; Session-Capability `game_defaults`. Updateweg siehe README. Kein Zugriff auf Produktivdaten.
- Web lädt Vorgaben beim Seitenladen; Android bei Anmeldung/Verbindung/Synchronisierung und speichert den letzten Stand pro Server/Konto lokal für Offline-Nutzung. Einstellungen ändern verlangt online einen aktualisierten Server. Keine Echtzeitübertragung in bereits offene Webseiten. PWA-Cache v9.
- Verifiziert: 58 Backendtests bestanden im vorhandenen Podman-Testimage mit aktuellem Quellcode, ohne Netzwerk und ausschließlich temporären Datenbanken; darunter additive Schemaanlage/Datenerhalt, Kontentrennung, Validierung, CSRF, Rollback und Löschkaskade. 43 Android-JVM-Tests bestanden, Release-Lint ohne Befunde, `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich. APK-v2-Signatur gültig. JS-Syntax der geänderten Module geprüft; `git diff --check` ohne Befunde.
- Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk` (Version 0.10 / Code 9 unverändert). Keine Browser-/Gerätesichtprüfung, kein neuer Container-Image-Build, kein Commit/Push, keine Veröffentlichung. Vor Nutzung Server und Client gemeinsam aktualisieren; beide Designs auf Desktop/Mobil und Android noch visuell prüfen.

## Serververwaltung und Datenbank-Backup – 06.11.2026

- Betreiber bestätigt produktiven VPS-Betrieb mit registrierten Konten und gepflegten Sammlungen. Datenbankkompatibilität und datenerhaltende künftige Migrationen sind jetzt ausdrücklich verbindlich in `AGENTS.md` festgehalten. Kein Zugriff auf den VPS oder dessen Datenbank erfolgt.
- Web-Zugang „Serververwaltung“ bündelt Datenbank-Backup und bestehende Benutzerverwaltung in erweiterbaren Abschnitten. Benutzerliste lädt unabhängig vom Backup; Fehler bleiben im Dialog sichtbar. Eingaben umbrechen auf kleinen Displays, Beschriftungen für assistive Technik ergänzt, Modalinstanz wird wiederverwendet. PWA-Cache v8.
- Neuer `POST /api/admin/backup`: Login, Adminprüfung und bestehender CSRF-Schutz; SQLite-Online-Backup über separate Verbindung, einschließlich committeter WAL-Daten. Download als datierte eigenständige `.db` mit UTC-Zeit und `no-store`; temporäre Dateien werden geschlossen/entfernt. Zeitlimit für die Snapshot-Erstellung 20 Sekunden. Alle Tabellen einschließlich Cover und Vorgangsbelegen werden gesichert; Serverkonfiguration/Secrets außerhalb der DB sind nicht enthalten. Kein Schemaumbau oder Versionswechsel.
- Verifiziert: 55 Backendtests im vorhandenen lokalen Podman-Testimage mit aktuellem Quellcode, ohne Netzwerk und ausschließlich temporären Testdatenbanken bestanden. Neue Prüfungen: Login/Admin/CSRF, verborgene Adminansicht für normale Benutzer, eigenständig geöffneter Snapshot mit vollständigem SQL-Dump-Vergleich, Integritäts-/Fremdschlüsselprüfung, weitere Schreibbarkeit und verständlicher Fehler bei fehlgeschlagener temporärer Dateiablage. `git diff --check` ohne Befunde.
- Offen: Browser-Sichtprüfung beider Designs und Größen, Download mit realem Browser, Lastprüfung großer produktiver Datenbanken. Lokale Python-Umgebung hatte kein Flask; deshalb Containerprüfung. JavaScript-Syntaxprüfung per `node` nicht möglich, da nicht im PATH. Kein Commit/Push, Release oder Produktivdeployment. Wiederherstellungsablauf siehe [Serverbetrieb](docs/SERVER_BETRIEB.md#datenbank-sichern-und-wiederherstellen).

## Podman-Start mit eigenen Covern – 06.11.2026

- Der Betreiber meldete `ModuleNotFoundError: No module named 'PIL'` beim Workerstart und bestätigte anschließend die Ursache: Er baute mit kopierten Projektdateien in einem separaten Ordner, in dem noch eine ältere `requirements.txt` ohne Pillow lag.
- Der lokale Stand führt Pillow 12.3.0 bereits in `requirements.txt`, das Dockerfile installiert die Datei vor dem Kopieren der Anwendung. Ein frischer lokaler Podman-Build des aktuellen Stands wurde erfolgreich geprüft. Der Podman-Build und die Auswahl des lokalen Images in Compose sind unter [Serverbetrieb](docs/SERVER_BETRIEB.md#lokal-aus-dem-quellcode-bauen) beschrieben. Details der Verifikation stehen in `SERVER_REVIEW.md`.

## Wisch-Navigation in Android-Spieldetails – 06.11.2026

- In der eigenen Sammlung wechselt ein Wisch nach links zum nächsten und ein Wisch nach rechts zum vorigen sichtbaren Titel. Die aktuelle Suche, Filterung und Sortierung bestimmen die Reihenfolge. An den Listenenden bleibt der aktuelle Titel geöffnet. Jeder neu geöffnete Titel beginnt oben.
- Die horizontale Geste ist auf die Detailansicht beschränkt, damit Eingaben im Editor und offene Speichervorgänge erhalten bleiben. Titel mit bereits versuchten, noch offenen Übertragungen werden beim Blättern übersprungen, entsprechend der bestehenden Sperre beim Öffnen aus dem Raster.
- Release-Prüfung erfolgreich: 40 JVM-Tests, Lint ohne Befunde, APK-v2-Signatur und Version 0.10 / Code 9 verifiziert. Lokaler Build: `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`. Gestentest in beiden Designs auf einem Android-Gerät steht aus.

## Android und Server/Web auf 0.10 angehoben – 06.11.2026

- Folgeauftrag zur Coverauswahl: Server/Web `APP_VERSION` und Android `versionName` auf **0.10** gesetzt. Android `versionCode` von 8 auf **9** erhöht, damit der Build eine höhere interne Versionsnummer als die veröffentlichte APK hat. Die API-Protokollversion bleibt 1.
- Flask-Konfiguration meldet 0.10. 52 Backendtests bestanden. Android-Release-Build erfolgreich, vorhandene Berichte mit 40 bestandenen JVM-Tests (Test-Task UP-TO-DATE), Lint ohne Befunde. APK-v2-Signatur und Metadaten **0.10 / Code 9** geprüft. Lokale APK `android/app/build/outputs/apk/release/Games-Collection-0.10-release.apk`. Keine erneute Geräteprüfung oder neuer Container-Build.
- 0.10 ist der lokale Arbeitsstand. GitHub und Server-Images sind weiterhin auf dem veröffentlichten Stand 0.9, Google Play zuletzt intern auf 0.7 / Code 4.

## Eigene Cover im Web- und Android-Editor – 06.11.2026

- Im lokalen Arbeitsstand öffnen beide Editoren über „Cover wählen“ die Dateiauswahl beziehungsweise Android-System-Fotoauswahl. Die Vorschau gilt für neue und bestehende Spiele. „Standardcover“ stellt den IGDB-Standard wieder her. Web akzeptiert JPEG, PNG und WebP und verkleinert die Auswahl auf maximal 800 Pixel Kantenlänge. Android verkleinert auf maximal 480 Pixel und begrenzt den JPEG-Entwurf auf 48 KiB.
- Die additive SQLite-Tabelle `game_cover` wird beim Serverstart angelegt. Sie speichert das JPEG atomar mit dem Spiel und dem vorhandenen Idempotenzbeleg. Das Cover wird mit dem Spiel gelöscht. Die API liefert eine separate geschützte Coveradresse. Der Zugriff folgt der bestätigten Freundschaft; die bestehende IGDB-Adresse bleibt als Rückfall erhalten. Android nutzt die Offline-Warteschlange und benötigt zur Synchronisierung einen Server mit `custom_covers`. Der PWA-Cache steht auf v7.
- Verifiziert: 52 Backendtests und 40 Android-JVM-Tests bestanden, Release-Lint ohne Befunde, lokale APK-v2-Signatur gültig. Firefox und lokaler Gunicorn mit temporärer SQLite-Datenbank prüften Auswahl einer PNG, JPEG-Vorschau, Speichern, Wiederöffnen und Standardcover mit Cinematic Dark bei 360 px und Editorial Shelf bei 1240 px. Bootstrap und Chart.js waren im isolierten Test ausgeblendet, der Dialog wurde für den Test geöffnet. Keine Sichtprüfung auf einem Android-Gerät und kein Docker-Image neu gebaut.
- Lokaler signierter Build `android/app/build/outputs/apk/release/Games-Collection-0.9-release.apk` (0.9 / Code 8). Die Versionierung dieses Arbeitsstands entspricht dem bestehenden Projektstand. Veröffentlichung und Deployment stehen separat aus.

## Android-App 0.9 veröffentlicht – 02.11.2026

- Betreiber hat eigene Beschreibung und Screenshot ergänzt und die APK angehängt. Direkt verifiziert: [Android-App v0.9](https://github.com/mehmet-b-90/games_collection/releases/tag/android-v0.9) veröffentlicht, kein Draft/Prerelease; Tag `android-v0.9` am Commit `352efc72e253d026fe880b30f4f3f861ac6cd58f`. Dessen Android-Quellcode entspricht dem geprüften Build 0.9 / Code 8; dazwischen nur Server-Workflow/Dokumentation geändert.
- Asset **`games_collection-v0.9.apk`**, **8.240.122 Bytes**, Status `uploaded`. GitHub-Digest **`sha256:4b83008b646bf1e5d359e2c6bc5da24c509d9535c25883a4d90939a1f97e026d`** stimmt exakt mit der lokalen `android/app/build/outputs/apk/release/Games-Collection-0.9-release.apk` überein. Erneut lokal bestätigt: gültige APK-v2-Signatur und Metadaten **0.9 / Code 8**. Der vom Betreiber gewählte Asset-Dateiname bleibt erhalten; README-Links zeigen auf diesen tatsächlichen Namen. Reguläre lokale Build-Dateinamen bleiben `Games-Collection-<versionName>-release.apk`.
- Betreiberbeschreibung unverändert unter `release-notes/android-v0.9.md` gesichert; Onlinebeschreibung nicht umgeschrieben. Bisherige Releaseprüfung: 39 erfolgreiche JVM-Tests (zuletzt UP-TO-DATE), Lint 0 Befunde. Für diesen reinen Dokumentationsabgleich kein erneuter Build/Testlauf. `git diff --check` ohne Befunde; keine neue Installation oder Smartphone-/Lifecycle-Prüfung.
- READMEs, AGENTS.md und aktuelle Freundschaftshinweise auf beide veröffentlichten 0.9-Versionen abgeglichen; bestehende historische Protokolle erhalten. Keine Tags verschoben, keine Assets ersetzt. Play bleibt zuletzt bestätigt interner Test **0.7 / Code 4**, kein AAB-/Play-Upload oder Produktivdeployment. Abschlussdokumentation im bestehenden Veröffentlichungsauftrag nach `main` übertragen.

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

## Commit-/Push-Auftrag für Server/Web und Android – 02.11.2026

- Betreiber beauftragt Commit und GitHub-Push des gesamten geprüften lokalen Server-/Web-/Android-Stands auf `main`: Freundschaften, Android-Hinzufügen-Navigation und Statusbuttons, mobile Websammlung/Statistik sowie Version 9.0 (Android-Code 8), einschließlich zugehöriger Dokumentation und Tests. Releasebeschreibungen/Changelog verfasst der Betreiber selbst; keine neuen Release-Notes-Dateien, Tags oder Releaseveröffentlichungen durch diesen Auftrag. GitHub-Formulare sollen zum Schreiben offen bleiben.
- Erneut geprüft: **51 Backendtests bestanden** im vorhandenen lokalen Containerimage mit Netzwerk deaktiviert und ausschließlich temporären Testdatenbanken. Android `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon`: **BUILD SUCCESSFUL**, 63 Tasks (16 ausgeführt, 47 aktuell), **39 Tests** ohne Fehler/übersprungen, Release-Lint **0 Befunde**, APK-v2-Signatur gültig. Bestehende Toolchain/Signierung verwendet; bekannte SDK-XML-/Gradle-9-Hinweise. `git diff --check` ohne Befunde. Keine neue Browser-/Smartphone-Funktionsprüfung.
- Signierte lokale APK: `android/app/build/outputs/apk/release/Games-Collection-9.0-release.apk`; kein APK-Upload oder Play-Auftrag. README-Downloadlinks bleiben bis zur tatsächlichen Veröffentlichung bei 0.8.1. Push auf `main` startet den vorhandenen Docker-Workflow für `latest`; laufende Produktivcontainer werden dadurch nicht ersetzt. Versioniertes Serverimage/GitHub-Releases bleiben separat vorzubereiten; der Server-Tag-Workflow benötigt `release-notes/server-9.0.md` mit der vom Betreiber verfassten Beschreibung.
- Übertragung abgeschlossen: `main` auf GitHub enthält den geprüften Quellstand in **`b437693d2328ceb3d45c449551c4d5dc3e800fbc`**. SSH-Ports 22/443 nicht erreichbar; HTTPS-Abruf erfolgreich, CLI-Push mangels Zugangsdaten gescheitert. Stattdessen über die verbundene GitHub-Anbindung Tree/Commit erstellt und `main` ohne Force mit erwarteter Vorgänger-ID aktualisiert. Git-Tree **`b97864448ff7ed0d684a92921392245784d5d2e6`** stimmt exakt mit dem lokalen Prüfcommit überein; anschließend per HTTPS abgerufen und lokalen Branch nach Inhalts-/Sauberkeitsprüfung abgeglichen. `origin` bleibt unverändert `git@github.com:mehmet-b-90/games_collection.git`.
- Zwei GitHub-Neureleaseformulare mit Titeln **Games Collection v9.0** und **Android-App v9.0**, Ziel `main`, leeren Beschreibungen geöffnet. Nicht gespeichert/veröffentlicht, keine Tags erstellt. Die automatische Aktionsprüfung lehnte die Tagaktion im Serverformular mangels expliziten Tagauftrags ab; Dialog abgebrochen, Beschreibungsfeld bereitgestellt. CI-/Image-Abschluss noch nicht verifiziert; kein Produktivdeployment. Dieser nachfolgende Dokumentationscommit protokolliert die tatsächliche Übertragung.

## Android: kompaktere Statusbuttons – 02.11.2026

- Folgeauftrag anhand des Betreiber-Screenshots: sichtbare Mindesthöhe der Statusbuttons von 48 auf **32 dp** reduziert, vertikales Innenpadding von 6 auf 4 dp. Die Material-3-Mindestgröße wird ausschließlich für diesen Coverbutton lokal aufgehoben, damit sie die sichtbare Höhe nicht wieder auf 48 dp vergrößert. Text darf bei schmalen Karten/großer Schrift weiter zweizeilig wachsen. Auswahlmenü und Speicherablauf unverändert, gilt für beide Designs.
- Verifiziert: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich (63 Tasks, 17 ausgeführt / 46 aktuell); 39 Tests ohne Fehler/übersprungen, Lint 0 Befunde, APK-v2-Signatur gültig. Bestehende Toolchain/Signierung außerhalb der Sandbox verwendet; bekannte SDK-XML-/Gradle-9-Hinweise. Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-9.0-release.apk`, weiterhin 9.0 / Code 8; keine Veröffentlichung, Installation, Commits, Pushes oder Tags. Bestehende lokale Änderungen erhalten.
- Die frühere Angabe „mindestens 48 dp hohe Bedienfläche“ im ursprünglichen Statusbutton-Protokoll darunter beschreibt den überholten Stand vor dieser Screenshotkorrektur. Keine neue Geräte-/Sichtprüfung; genaue Darstellung und Touchverhalten auf dem Smartphone noch prüfen.


## Android: Status direkt auf dem Cover ändern – 02.11.2026

- Betreiberauftrag umgesetzt: Das schwebende Statuslabel der eigenen Sammlung ist ein antippbarer Button mit Pfeil und Auswahlmenü für „Nicht gespielt“, „Gespielt“, „Abgebrochen“; aktueller Wert mit Häkchen. Mindestens 48 dp hohe Bedienfläche, auf schmalen Karten zweizeilige Beschriftung mit Überlaufbegrenzung. Gemeinsame Darstellung für Cinematic Dark und Editorial Shelf; Tippen auf das übrige Cover öffnet weiterhin Details. Fremde Sammlungen bleiben schreibgeschützt.
- `CollectionViewModel.changeStatus` verwendet den aktuellen lokalen Titel anhand seiner ID und die vorhandene atomare Offline-Warteschlange samt Synchronisierung, Versionsprüfung und UUID-Idempotenz. Nur der Status wird geändert; ungesendete andere Bearbeitungen und lokale Neuanlagen bleiben erhalten. Bereits versuchte Übertragungen werden nicht ersetzt; Fehler erscheinen über den vorhandenen Hinweisdialog, ausstehende Vorgänge bleiben unter „Details“ sichtbar. Auswahl des bestehenden Wertes erzeugt keinen Schreibauftrag. Editorentwürfe werden nicht geschlossen oder zurückgesetzt. Statusoptionen für Filter, Editor und Cover zentral zusammengeführt.
- Verifiziert: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit vorhandener JDK-17-/SDK-36-Toolchain und privater Signierung erfolgreich: 63 Tasks, 18 ausgeführt / 45 aktuell; **39 Tests**, keine Fehler/übersprungen, darunter drei neue Regressionstests zu Statuswechsel/Persistenz, lokalem Create und Schutz bereits versuchter Writes. Lint **0 Befunde**; APK-v2-Signatur gültig, Metadaten **9.0 / Code 8**. Gradle lief nach lokalem Socketfehler außerhalb der Sandbox; bekannte SDK-XML-/Gradle-9-Hinweise bleiben.
- Lokale signierte APK: `android/app/build/outputs/apk/release/Games-Collection-9.0-release.apk`. Keine Installation, keine neue Geräte-/Sichtprüfung in beiden Designs; kleine Displays, große Schrift, 1–3 Poster, Menüberührung gegenüber Cover-Klick sowie Online-/Offline- und Konfliktverhalten noch am Smartphone prüfen. Backend unverändert. Vorbestehende lokale Änderungen erhalten; keine Versionserhöhung, kein Commit/Push, Tag, GitHub-/Play-Upload oder Deployment.


## Kennzahlen im Web-Statistikdialog – 02.11.2026

- Folgeauftrag umgesetzt: drei kompakte Karten „Spiele“, „Ø Bewertung“, „Plattformen“ direkt unter dem Statistikdialogkopf und oberhalb der Diagramme, entsprechend der Pfeilmarkierung und Android-Vorlage. In beiden Designs mobil nebeneinander, ebenfalls im Desktopdialog vorhanden. Die mobile Sammlung bleibt ohne Kennzahlen.
- Vorhandene serverseitige `summary` wiederverwendet: gesamte eigene Sammlung unabhängig von Filtern, Durchschnitt ausschließlich persönlicher vorhandener Bewertungen (0 zählt mit), eindeutige Besitzplattformen. Ohne Bewertungen „–“. Bestehende Neuladung nach Speichern/Löschen aktualisiert auch diese Werte; keine neue Datenberechnung oder API. Separate `.stats-summary` verhindert die bisherige Editorial-Ausblendung von `.summary-grid`; gemeinsame Kartenstile weiterverwendet. PWA-Cache v6.
- Verifiziert: isolierte Browservorschau mit aktuellem CSS/Statistik-Templateausschnitt und künstlichen Werten 3 / – / 1; Diagramm durch statischen Platzhalter ersetzt. Beide Designs bei 360 px sowie Cinematic bei 390 px visuell geprüft; DOM bestätigt Karten vor Diagrammen auch bei 320/768/1024 px. Cinematic bei 320 px: drei Karten auf derselben Zeile, kein Kartenüberlauf; Editorial-Kennzahlen sichtbar. `git diff --check` ohne Befunde. Kein vollständiger Flask-/Chart.js-End-to-End-Test oder echtes Smartphone; Backend-/Androidcode unverändert, keine neuen Tests/Builds. Vorhandene lokale Änderungen erhalten, kein Commit/Push/Release/Deployment.


## Mobile Web-Sammlung an Android angeglichen – 02.11.2026

- Betreiberauftrag anhand des markierten Screenshots: mobile Sammlung auf die Spiele konzentrieren, Kennzahlen nur in Statistik. Unterhalb von 992 px werden in beiden Designs der große Sammlungskopf samt Spielanzahl/Kennzahlen sowie die markierten Schnellfilter ausgeblendet. Einstieg direkt mit „Alle Spiele“ und Sortierung; vorhandene Suche, Filterzugang und Statistik bleiben erhalten. Desktopdarstellung unverändert.
- Umsetzung ausschließlich in den responsiven CSS-Regeln; veraltete mobile Größen-/Abstandsregeln für den ausgeblendeten Bereich entfernt. PWA-Cache von v4 auf v5 angehoben, damit aktualisierte Ressourcen beim Service-Worker-Update neu vorgeladen werden. Vorbestehende Freundschafts-, Android-, Versions- und Dokumentationsänderungen erhalten.
- Verifiziert: isolierte Browservorschau mit aktuellem CSS und aus dem Template übernommenem Sammlungsausschnitt, künstlichen Platzhalterwerten und Leerzustand. Beide Designs bei 390 px visuell geprüft; Browser-Zugänglichkeitsbaum bestätigt ausgeblendete Köpfe/Schnellfilter bei 390/768 px sowie vorhandene Desktopbereiche bei 992/1440 px. `git diff --check` ohne Befunde. Keine vollständige Flask-/End-to-End- oder echte Smartphoneprüfung; keine Backend-/Androidänderung und keine entsprechenden Tests/Builds erforderlich. Vorschau benötigte lokale Socketfreigabe; Podman war innerhalb der Sandbox nicht nutzbar. Kein Commit, Push, Release oder Deployment.

## Gemeinsame Version 9.0 vorbereitet – 02.11.2026

- Expliziter Folgeauftrag: Server/Web und Android auf **9.0** setzen (ausdrücklich 9.0, nicht 0.9.0). `files/config.py`: `APP_VERSION = '9.0'`; Android: `versionName '9.0'`, `versionCode 8` (zuvor lokal 0.8.2 / Code 7). Die bisher unveröffentlichten Freundschafts- und Android-Navigationsänderungen bleiben enthalten. Die neue Versionsnummer ändert weder Datenbankschema noch API-Protokollversion 1.
- Aktuelle READMEs, AGENTS.md, lokale APK-/Installationspfade und `docs/FRIENDS.md` abgeglichen. Datierte Historie bleibt erhalten. Veröffentlichte Artefakte/Downloadlinks bleiben bei Server/Web und GitHub-Android 0.8.1 / Android-Code 6; Play zuletzt bestätigt intern 0.7 / Code 4. Keine neuen Release Notes, Tags, Commits, Pushes, Uploads oder Produktivdeployments beauftragt/ausgeführt.
- Android `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit bestehender lokaler Toolchain/Signierung erfolgreich: 63 Tasks, 17 ausgeführt / 46 aktuell. Unit-Test-Task **UP-TO-DATE**, vorhandene Berichte mit **36 Tests**, 0 Fehler/übersprungen; kein erzwungener Testneulauf. Lint **0 Befunde**. APK-v2-Signatur gültig und Metadaten **9.0 / Code 8** per `aapt` bestätigt. Lokale signierte APK: `android/app/build/outputs/apk/release/Games-Collection-9.0-release.apk`. Bekannte SDK-XML-/Gradle-9-Hinweise bleiben. Keine Installation oder neue Geräte-/UI-Prüfung.
- Server: App-Start mit aktuellem Quellcode im tatsächlich vorhandenen lokalen Image `localhost/gamescollection_games_collection:latest`, ohne Netzwerk, mit schreibgeschütztem Mount und temporärer Datenbank geprüft; konfigurierte Version 9.0 sowie Sessionantwort HTTP 200 / API-Version 1 bestätigt. Das zuvor verwendete lokale Testimage `localhost/games-collection:0.8.1` ist inzwischen nicht vorhanden; dessen erster Aufruf schlug fehl, Wiederholung mit vorhandenem Image erfolgreich. Kein neues Image gebaut. Die 51 Backendtests vom Freundschaftsauftrag wurden für die reine Versionsänderung nicht erneut ausgeführt.

## Freundschaften und gegenseitige Sammlungseinsicht – 01.11.2026

- Neuer Betreiberauftrag umgesetzt für Server, Web/PWA und native Android-App: Anfrage über genauen Benutzernamen, getrennte Freundes-/Anfragelisten, Annehmen nur durch Empfänger, Ablehnen, Zurückziehen und Freundschaft beenden. Gegenseitiger Lesezugriff erst nach bestätigter Freundschaft. Die Freigabe umfasst die gesamte gespeicherte Sammlung inklusive Besitzplattformen, persönlicher Bewertung/Status und weiterer Spieldaten; Suche nach Titeln. Fremde Spiele bleiben unbeschreibbar.
- Neue additive Tabelle `friendship` mit kanonischem eindeutigen Benutzerpaar, Status-/Absender-Checks, Fremdschlüssel-Kaskaden und Indizes; bestehende Tabellen werden nicht umgebaut. Endpunkte unter `/api/friends`, Session-Capability `friendships`; Login, CSRF, Rollback und Eigentumsprüfungen erhalten. API-Antworten `no-store`; kein Benutzerverzeichnis, keine IGDB-Abfrage für Freundschaften. Technischer Vertrag und Grenzen: `docs/FRIENDS.md`.
- Web: eigener Bereich „Freunde“, mobil über Profil erreichbar; sichere DOM-Texte, Such-/Leer-/Fehlerzustände und Bestätigung beim Beenden. PWA-Cache auf v4 angehoben. Android: Profilaktion öffnet nativen Dialog, Zurück aus der fremden Sammlung führt zur Freundesliste; getrennte, abbrechbare, server-/kontogebundene Requests. Fremde Sammlungen werden nicht im Offline-Snapshot gespeichert und beim Schließen/Konto-/Serverwechsel verworfen. Keine Änderung der Spiel-Warteschlange. Bereits angezeigte Daten werden ohne neuen Abruf nicht aus der Ferne entfernt.
- Verifiziert: **51 Backendtests bestanden**, darunter fünf neue Freundschaftstests zu gegenseitiger Zustimmung, Rechteentzug, fremden Schreibversuchen, Validierung/Login/CSRF, doppelten/gleichzeitigen gegenseitigen Anfragen, additiver Tabelle und Kontolöschung. Ausführung im vorhandenen lokalen Image 0.8.1 mit aktuellem Quellcode, ohne Netzwerk, temporären Datenbanken und schreibgeschützten Mounts. Ein anfänglicher Test erwartete fälschlich 404 statt des bestehenden Eigentumsfehlers 403; Erwartung korrigiert, abschließender Lauf vollständig erfolgreich.
- Android `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit bestehender JDK-17-/SDK-36-Toolchain/Release-Signierung erfolgreich, **36 JVM-Tests**, keine Fehler/übersprungen; abschließend 63 Tasks (17 ausgeführt, 46 aktuell). Neuer MockWebServer-Test prüft CSRF beim Annehmen, getrennten Sammlungsabruf, Metadaten und entzogene Rechte. Lint **0 Befunde**, APK-v2-Signatur gültig, Metadaten **0.8.2 / Code 7**. Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.8.2-release.apk`. Bekannte SDK-XML-/Gradle-9- und Flask-Login-Deprecation-Hinweise bleiben.
- Webvorschau mit ausschließlich künstlichen Konten: Cinematic Dark auf Desktop, Editorial Shelf auf Desktop und mobiler Breite 390 px geprüft; Freundeliste, fremde Sammlung, Suche ohne Treffer, Annahme, Fehler bei Selbstanfrage mit erhaltener Eingabe und mobiler Profilzugang geprüft. Kein horizontaler Überlauf bei 390 px. Gunicorn-Start im temporären lokalen Container und dessen Healthcheck erfolgreich; kein neues verteilbares Image gebaut. Beim isolierten Read-only-Vorschaustart meldete Gunicorn zusätzlich einen nicht schreibbaren optionalen Steuerverzeichnis-Pfad `/home/app/.gunicorn`; HTTP-/Healthcheck liefen. Parallel verwendete private SELinux-Mountlabels störten zunächst statische Ressourcen der Vorschau; auf geteilte Labels `:ro,z` korrigiert, danach Darstellung erfolgreich. SELinux nicht deaktiviert. Vorschaucontainer nach Prüfung beendet.
- Vorbestehende lokale Versions-/Navigations-/Dokumentationsänderungen erhalten. Keine Versionsänderung, Installation/Deinstallation, Veröffentlichung, Commits, Pushes oder Tags in diesem Auftrag; vorhandene GitHub-/Play-Artefakte und Produktivserver unverändert. Für Nutzung müssen Server und Client mit diesem Quellstand bereitgestellt werden. Smartphone-/Lifecycle-/Keystore-, große Listen-/Last- und reale Nutzerprüfung offen; keine Benachrichtigung, Blockierfunktion, Anfragelimits oder Pagination ergänzt.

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

## Aktueller Einstieg / Dokumentationsabgleich – 31.10.2026

- Betreiber bestätigt den fortlaufenden Dokumentationsauftrag erneut. Aktuellen Arbeitsbaum und Markdown-Angaben abgeglichen: Android und Web/Server lokal **0.8.1**, Android **VersionCode 6**; Titeltypfilter in beiden Clients umgesetzt. Änderungen sind lokal und uncommittet. Veröffentlichung von 0.8.1, Commit und Push sind weiterhin nicht beauftragt.
- Nach bisherigen Projektprotokollen veröffentlicht: GitHub-APK 0.8 / Code 5, Server 0.8, Play-intern 0.7 / Code 4. In dieser Dokumentationsrunde kein neuer Remote-/Registry-/Play-Abgleich. Veraltete PopScore-Entwicklungshinweise in beiden READMEs korrigiert; datierte Historie erhalten.
- Fachstand: `README.md` und `android/README.md` für Bedienung/Buildpfade, `ANDROID_REVIEW.md` für Android-Prüfungen und Grenzen, `SERVER_REVIEW.md` für serverseitige Validierung und Web-Prüfungen. Dauerhafte Vorgaben zum Titeltypfilter in `AGENTS.md` ergänzt. Versions-/Prüfdetails folgen in den datierten Abschnitten unten.
- Noch offen: Android-Geräteprüfung in beiden Designs, vollständiger Web-End-to-End-Lauf gegen IGDB, Containerprüfung und eine separat beauftragte Veröffentlichung. In dieser Runde ausschließlich Dokumentation bearbeitet und `git diff --check` ausgeführt; keine neuen Produktcodeänderungen oder Test-/Buildläufe.

## Versionsstand 0.8.1 vorbereitet – 31.10.2026

- Expliziter Auftrag: Versionszahlen für Android und Web/Server auf **0.8.1** setzen. Android `versionName '0.8.1'`, `versionCode 6` (zuvor 0.8 / Code 5). Für Web/Server erstmals zentrale Produktversionskonstante `APP_VERSION = '0.8.1'` in `files/config.py` ergänzt und in die Flask-Konfiguration übernommen. API-Protokollversion 1 unverändert; die neue Konstante ersetzt keine Release-Tags oder Image-Tags.
- READMEs und AGENTS.md unterscheiden den lokalen Quellstand von veröffentlichten Artefakten. Lokale Build-/Installationspfade auf 0.8.1 aktualisiert; bestehende GitHub-Downloadlinks, Tags und Image-Beispiele bleiben bei der tatsächlich veröffentlichten 0.8. Play bleibt separat bei 0.7 / Code 4. Keine neuen Release-Notes-Dateien angelegt, da nur die Versionsanpassung beauftragt ist; eine neue Server-Notes-Datei würde beim späteren Main-Push eine Veröffentlichung anfordern.
- Verifiziert: 46 Backendtests erneut erfolgreich in isolierter Python-3.12-Umgebung mit temporärer Testdatenbank; Flask-Konfiguration zeigt 0.8.1. Android `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich (63 Tasks, 17 ausgeführt, 46 aktuell); Unit-Test-Task UP-TO-DATE, kein erzwungener Neulauf der zuvor 35 erfolgreichen Tests. Lint 0 Befunde. APK-v2-Signatur gültig; `aapt` bestätigt 0.8.1 / Code 6. Bekannte SDK-XML-/Gradle-9-/Flask-Login-Hinweise bleiben. `git diff --check` ohne Befunde.
- Lokale signierte Prüf-APK: `android/app/build/outputs/apk/release/Games-Collection-0.8.1-release.apk`. Keine neue Geräteprüfung, Installation, Containerprüfung oder Veröffentlichung; kein Commit, Push, Tag, GitHub-Upload oder Play-Upload. Bestehende lokale Titeltypfilter- und Dokumentationsänderungen erhalten.

## IGDB-Titeltypfilter auch im Web – 30.10.2026

- Folgeauftrag: den bereits lokal ergänzten Android-Titeltypfilter ebenfalls in der Web-App umsetzen. Im Spieleditor steht **Titeltyp** unter der Zeile mit Titel und Release-Jahr, mobil unmittelbar unter dem Release-Jahr. **Alle Typen** ist Standard; dieselben 15 zuvor live bestätigten IGDB-Typen wie in Android. Gemeinsame serverseitige Zuordnung für Template und API-Validierung; bestehende Theme-Farben und responsive Formularstile beibehalten.
- Der ES-Modul-Suchablauf überträgt `game_type` als Ganzzahl bzw. `null`; eine Auswahländerung verwendet die bestehende verzögerte Suche mit Abbruch und Sequenzprüfung. Das normale Formular-Reset setzt den Filter auf Alle zurück. Der Filter wird nicht als Spieldatum gespeichert. `/api/search` validiert strikt die Typ-IDs 0–14 (keine Booleans, Dezimalzahlen, Strings oder Strukturen); fehlendes Feld und `null` bleiben ungefiltert und mit älteren Clients kompatibel. Typ, Jahr und numerische IGDB-ID werden direkt in der IGDB-Abfrage vor dem Limit kombiniert. Keine Datenbankänderung oder Migration.
- Verifiziert: **46 Backendtests bestanden**, einschließlich aller Titeltypen, Vollversion-ID 0, Jahr-/ID-Kombinationen, Abwärtskompatibilität und ungültiger Werte vor jedem Upstream-Aufruf. Isolierte Python-3.12-Umgebung unter `/tmp/games-collection-web-check` mit exakt `requirements.txt`; Installation benötigte Netzfreigabe außerhalb der Sandbox. Tests ausschließlich mit eigener temporärer Datenbank, keine Produktivdaten verwendet. Flask-Login meldet weiterhin die bekannte `datetime.utcnow()`-DeprecationWarning.
- JavaScript-Syntaxprüfung erfolgreich; separater Node-Verhaltenscheck mit DOM-/Fetch-Stubs für Vollversion 0, DLC 1, Alle/null und verworfene geplante Suche erfolgreich. Lokale Browser-Sichtprüfung des gerenderten Editors in Cinematic Dark und Editorial Shelf bei Desktopgröße und 390 × 844 erfolgreich; Vorschau verwendete eine eigene temporäre Testdatenbank und einen nur dort geöffneten Editor. Kein vollständiger Live-End-to-End-Test gegen IGDB oder echtes Smartphone. Temporären Vorschauserver beendet. `git diff --check` ohne Befunde.
- Bestehende Android- und Dokumentationsänderungen erhalten. Keine Version geändert, kein Commit, Push, Tag, Release oder Deployment. Für die Webfunktion muss der Server mit dem neuen Quellstand aktualisiert werden; ein bereits veröffentlichtes Image wurde nicht geändert. Docker ist in dieser Umgebung nicht verfügbar, daher kein Containerbuild/-start geprüft.

## IGDB-Titeltypfilter in Android – 30.10.2026

- Technische Machbarkeit vor Umsetzung anhand der [offiziellen IGDB-Dokumentation](https://api-docs.igdb.com/#game) und einer erfolgreichen Live-Abfrage geprüft: `game_type` verweist auf `game_types`; das frühere `category` ist veraltet. Alle 15 aktuellen Typen mit IDs 0–14 live bestätigt. Gefilterte Battlefield-6-Suche über `game_type.type` liefert Hauptspiel und Phantom Edition als `Main Game`; Editionen sind daher nicht automatisch ausgeschlossen. Ein ergänzender Live-Lauf für numerische Typ-/Jahr-/ID-Kombinationen scheiterte anschließend mit `URLError`; diese Kombinationen sind durch lokale Tests, nicht durch diesen weiteren Live-Lauf belegt. Keine Zugangsdaten ausgegeben oder gespeichert.
- Unter dem optionalen Release-Jahr im Android-Hinzufügen-Dialog das Dropdown **Titeltyp** ergänzt. Standard **Alle Typen**, dazu Spielevollversion, DLC und sämtliche weiteren aktuell bestätigten IGDB-Typen. Vorhandener `ChoiceField` mit gemeinsamen Formularmaßen und Theme-Farben wiederverwendet; Auswahl bleibt bei Konfigurationswechseln erhalten und ist während einer Suche gesperrt.
- Typisierte Auswahl durch ViewModel und separaten IGDB-Client bis zur Abfrage geführt. `game_type` wird mit Release-Jahr bzw. numerischer IGDB-ID vor dem Trefferlimit kombiniert; kein nachträglicher Filter auf zehn ungefilterte Treffer. Kein neues Sammlungsfeld, keine Datenbank-/Server-/Webänderung und kein Serverupdate erforderlich. Bestehenden lokalen OCR-Dokumentationsnachtrag erhalten.
- Verifiziert: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit bestehender JDK-17-/SDK-36-Toolchain und privater Release-Signierung erfolgreich (63 Tasks, 44 ausgeführt, 19 aktuell). **35 Tests**, 0 Fehler/übersprungen; darunter Request-Übertragung des DLC-Typs sowie kombinierte Typ-/Jahr-/ID-Abfragen und ungefilterter Standard. Lint **0 Befunde**, APK-v2-Signatur gültig, `aapt` bestätigt 0.8 / Code 5; `git diff --check` ohne Befunde. Gradle erforderte wegen lokaler Socket-Beschränkung Ausführung außerhalb der Sandbox. Bekannte SDK-XML-/Gradle-9-Hinweise bleiben.
- Lokale Prüf-APK: `android/app/build/outputs/apk/release/Games-Collection-0.8-release.apk`. Versionsnummer unverändert; dies ist kein neuer installierbarer Release auf GitHub/Play. Keine Installation, Veröffentlichung, Commits, Pushes oder Tags. Keine neue Geräte-/Sichtprüfung in beiden Designs; auf kleinen Displays, mit Bildschirmtastatur und nach Rotation noch am Gerät prüfen. Die veröffentlichte GitHub-APK 0.8 enthält den neuen Filter noch nicht.

## OCR-Titelkamera verworfen – 30.10.2026

- Betreiber meldet, dass die OCR-Lösung für seine Ansprüche nicht gut genug funktioniert, und beauftragt das Verwerfen von `features/textcamera`. Diese Bewertung stammt vom Betreiber; kein eigener Kamera-Qualitätstest.
- Alle uncommitteten OCR-Produktänderungen einschließlich ML-Kit-Abhängigkeit, FileProvider, Oberfläche, neuer Tests und Bedienungshinweise gezielt entfernt. Auf `main` zurückgewechselt und lokalen Branch `features/textcamera` gelöscht; er enthielt keine zusätzlichen Commits gegenüber `main`. Die zugehörige lokale OCR-Prüf-APK ebenfalls entfernt, damit sie nicht mit dem wiederhergestellten Quellstand verwechselt wird.
- Kontrolliert: Produktdateien entsprechen wieder `main`, keine OCR-Referenzen in Android-Quellcode/Gradle/Manifest, `git diff --check` ohne Befunde. Kein neuer Build oder Testlauf nach reiner Wiederherstellung. Nur dieser Dokumentationsnachtrag bleibt lokal geändert; keine Commits, Pushes oder Veröffentlichungen. Eine neue Erfassungslösung ist nicht beauftragt.


## Manueller Push bestätigt – 28.10.2026

- Betreiber legt erfolgreiche Konsolenausgabe von `git push origin main` vor: Remote-main wurde von `9b51ecc` auf `3a6c1de` aktualisiert. Der zuvor dokumentierte SSH-Timeout beschreibt den früheren Agentenversuch und ist kein aktueller Nachweis einer defekten SSH-Einrichtung.
- Lokal geprüft: `HEAD` auf `main` ist `3a6c1de`, gespeicherter Tracking-Stand `origin/main` gleichauf, Arbeitsbaum vor diesem Dokumentationsnachtrag sauber. Kein erneuter Netzwerkabruf oder Push durch den Agenten.
- Der Merge von PopScore ist damit laut Betreiber-Ausgabe auf GitHub angekommen. Docker-Workflow-Erfolg und tatsächlich aktualisiertes Image `:latest` noch nicht selbst verifiziert. Folgeauftrag vom 28.10.2026: diesen Nachtrag committen und Remote aktuell halten. Weitere Veröffentlichungen oder Versionsänderungen sind damit nicht beauftragt.


## Übernahme nach main – 26.10.2026

- Betreiber bestätigt, dass PopScore im Alltag gut funktioniert, und beauftragt den Merge. Schreibweise `feature/popcore` anhand des einzigen vorhandenen Feature-Branches als `feature/popscore` verstanden. Arbeitsbaum vor Beginn sauber; lokaler Merge nach `main` konfliktfrei vorbereitet. Feature-Branch bleibt erhalten.
- Workflow berücksichtigt bereits vorhandene Server-Versionstags beim Übernehmen von Release Notes nach main: bestehende Version nicht erneut veröffentlichen, sondern nur latest/SHA bauen. Explizite Tag-Veröffentlichungen behalten ihre Prüfung gegen abweichende Commit-Ziele. Bestehende Versionstags bleiben unverändert.
- Backend: 44 Tests erneut im vorhandenen geprüften lokalen 0.8-Image ohne Netzwerk erfolgreich. Android-Produktcode seit dem verifizierten 0.8-Build unverändert; kein neuer APK-/Play-Release. Kein erneuter Geräte-/Sichttest. Neue Betreiberpräferenz dauerhaft in AGENTS.md: Android-Release-Titel `Android-App v<VERSION>`; 0.8 laut Betreiber selbst umbenannt.
- Verifiziert: vier Workflow-Shellblöcke mit `bash -n`; bestehende Release-Version auf main mit gestubbtem Git erfolgreich übersprungen; `git diff --check` ohne Befunde. Öffentlicher HTTPS-Abgleich bestätigt Remote-main und Feature-Branch unverändert auf den erwarteten Ausgangscommits.
- Nach Push nach main aktualisiert erst der erfolgreiche Docker-Workflow `latest`; laufende Server werden dadurch nicht automatisch neu gestartet. SSH-Remote-Abgleich/Push und CI-Status werden bei der Übergabe separat angegeben.


## Android-Veröffentlichung 0.8 – 25.10.2026

- Expliziter Auftrag: Android auf 0.8 erhöhen, signierte APK bauen und auf GitHub veröffentlichen. VersionCode auf 5 erhöht; bestehender Release-Schlüssel unverändert. Tag `android-v0.8`, Titel `Games Collection v0.8`, Label Latest; Notes `release-notes/android-v0.8.md`, Downloadlinks in beiden READMEs aktualisiert. Google Play bleibt beim internen Test 0.7 / Code 4; kein AAB-/Play-Upload.
- Enthalten: Entdecken mit PopScore, Projekt-Icon, Posteranzahl, Material-3-Navigation, GET-Verbindungswiederholungen und HTTP-Protokollauswahl. Entdecken benötigt Server 0.8 mit `/api/discover`; persönliche Bewertung/Besitz nicht aus IGDB übernehmen.
- Verifikation: `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` mit lokaler JDK-17-/SDK-36-Toolchain erfolgreich (63 Tasks, 17 ausgeführt / 46 aktuell). Vorhandene Unit-Testberichte: 34 Tests ohne Fehler, kein erzwungener Neulauf. Frisches Release-Lint: 0 Befunde. APK-v2-Signatur gültig, Zertifikat stimmt mit bestehendem Release-Schlüssel überein; `aapt` bestätigt 0.8 / Code 5, minSdk 26 / targetSdk 36. SDK-XML-/Gradle-9-Hinweise bleiben. Kein neuer Geräte-/Lifecycle-/Keystore-Test.
- APK: `android/app/build/outputs/apk/release/Games-Collection-0.8-release.apk`. Keine Installation/Deinstallation oder Nutzdatenänderung. Die zuvor vorbereitete Umstellung auf `server-v*` und künftige Release-Gestaltung wird mit diesem Quellstand übertragen; bestehende Server-/Android-Tags bleiben unverändert. Commit-ID mit `git log -1` ermitteln.


## Server-Release-Konvention – 25.10.2026

- Auftrag anhand des Screenshots: künftige Docker-Builds über `server-v*`, Release-Titel/H1 `Games Collection v<VERSION>`, Abschnitt `Neue Funktion`, anschließend automatisch `Veröffentlichtes Image` mit Digest; GitHub-Release-Label ausdrücklich `Latest`.
- Workflow umgestellt: Trigger, Versionsableitung, Tagprüfung/-erzeugung, Image-Metadaten und Publish-Bedingungen verwenden `server-v`. Release-Erstellung nutzt `--latest`; Container-Tag `latest` bleibt an `main` gebunden. Vorlage: `release-notes/TEMPLATE.md`. Voraussetzungen/Prüfungen/Einschränkungen bei Relevanz knapp aufnehmen, Details in den Fachdateien erhalten.
- Verifikation: alle vier Workflow-Shellblöcke mit `bash -n` erfolgreich geprüft, Tagpräfix im Workflow konsistent, `git diff --check` ohne Befunde. `actionlint` lokal nicht vorhanden; kein GitHub-Actions-Probelauf oder neuer Containerbuild (Produktcode unverändert).
- Bestehende Tags und veröffentlichte Releases unverändert; keine neue Version, kein Containerdeployment, Commit oder Push im Rahmen dieser Änderung. Arbeitsbaum war zu Beginn sauber auf `feature/popscore` mit Upstream. Die früheren Push-Blocker-Einträge sind historische Versuche; aktueller Remote-Veröffentlichungsstatus wurde hier nicht erneut online geprüft.


## Übergabe und Server-Release 0.8 – 24.10.2026

- Expliziter Auftrag: aktuellen Stand auf `feature/popscore` committen/pushen und Docker-Server 0.8 veröffentlichen. `origin` auf `https://github.com/mehmet-b-90/games_collection.git` geprüft und frisch gefetcht; Remote-Branch und Tag `docker-v0.8` existierten vor der Übergabe nicht.
- Geprüfter gemeinsamer Stand umfasst PopScore, vorhandene Branding-/Icon-/UI-/Android-Verbindungskorrekturen und Dokumentation. Keine Secrets, privaten Schlüssel, Datenbanken oder Buildausgaben werden übertragen. Android bleibt 0.7 / Code 4; kein APK-/Play-Upload.
- Release Notes: `release-notes/server-0.8.md`. Tag-Push startet den vorhandenen Docker-Workflow für `:0.8` (AMD64/ARM64) und anschließend GitHub Release Notes. `latest` bleibt an `main` gebunden; kein Merge nach main und kein laufender Produktivcontainer ersetzt. Compose für diesen Stand ausdrücklich auf `:0.8` setzen.
- Neu verifiziert: lokales 0.8-Image im Docker-Format mit Podman gebaut, 44 Backendtests bestanden, isolierter Gunicorn-Container mit HTTP 200 / `status: ok`. Erster Testmount scheiterte am SELinux-Kontext; lesender Mount mit `:z` erfolgreich.
- Android-Release-Prüfung mit vorhandener `.toolchain/env.sh` erfolgreich: 63 Tasks, 2 ausgeführt / 61 aktuell; kein erzwungener Testneulauf. Vorhandene Berichte: 34 Tests ohne Fehler, Lint ohne Befunde. Ein erster Lauf ohne lokalen Gradle-Cache scheiterte offline an fehlenden Plugins; korrekt konfigurierte Wiederholung erfolgreich. SDK-XML-/Gradle-9-Hinweise bleiben.
- Gerätesichtprüfung und erneuter Live-IGDB-/Web-Sichttest wurden bei der Übergabe nicht durchgeführt; frühere Featureprüfungen siehe unten. Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.7-release.apk`. Veröffentlichungsstatus über GitHub Actions prüfen; Commit-ID mit `git log -1` ermitteln.


## Aktuell beliebt / PopScore – umgesetzt am 24.10.2026

- Verbindliche Auswahl: beliebte Titel ausschließlich im Reiter **Entdecken**, in Web und Android. Kein PopScore-Abschnitt in der Sammlung. „+ Hinzufügen“ öffnet den vorhandenen Editor mit IGDB-Metadaten; persönliche Bewertung und Besitzplattformen bleiben ungesetzt. Bereits vorhandene IGDB-Titel sind als „In Sammlung“ markiert.
- Implementiert auf `feature/popscore`: authentifiziertes `GET /api/discover`, bis zu 100 Titel nach IGDB-Aufrufen (`popularity_type = 1`), geordneter Detailabruf und gemeinsamer Cache pro Serverprozess. 24 Stunden frisch, bei Fehlern höchstens sieben Tage alter Stand mit Kennzeichnung; 60 Sekunden Fehler-Backoff. Kein Datenbankschema geändert. Keine Garantie einer identischen IGDB-Startseitenrangfolge.
- Web: separater Reiter, responsive Coverkarten in beiden Designs, bestehender IGDB-Editor wiederverwendet, eigene Lade-/Fehler-/Leerzustände und „Aktualisieren“. Sammlung behält Filter und Sortierung beim Reiterwechsel; PopScore-Karten werden nicht von Sammlungsfiltern erfasst. Service-Worker-Cache auf v3 samt neuem Modul aktualisiert.
- Android: eigener Navigationsbereich, native Compose-Coverkarten und zustandsgetrennter Abruf. Fehler beim Entdecken schalten die Sammlung nicht offline. Ergebnisse/Jobs werden beim Konto-/Serverwechsel verworfen; ausstehende Entwürfe und Schreibvorgänge verwenden weiterhin die vorhandene Editor-/Offline-Logik. Scrollzustände der Seiten werden beim Reiterwechsel erhalten. Rangliste nur im Arbeitsspeicher, kein persistenter Android-PopScore-Cache.
- Verifiziert: **44 Backendtests**, **34 Android-JVM-Tests**, Release-Lint ohne Befunde, `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich, APK-v2-Signatur gültig, JavaScript-Syntax und `git diff --check` ohne Befunde. Live-IGDB-Abruf lieferte 100 Titel. Gunicorn-Vorschau im isolierten Container mit temporärer Datenbank; Web in beiden Designs auf Desktop und bei 390 px geprüft. Hinzufügen/Speichern/Besitzmarkierung und Erhalt des Sammlungsfilters im Browser bestätigt.
- Lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.7-release.apk`. Version 0.7 / Code 4 unverändert (Prüfbuild, kein neues veröffentlichtes Release). Echter Android-Gerätetest sowie Lifecycle-/Offline-UI-Prüfung für Entdecken bleiben offen.
- Bestehende lokale Änderungen erhalten. Kein Commit, Push, Produktivdeployment oder Upload. Für den Einsatz benötigt die App den neuen Serverendpunkt; ältere Server liefern eine Aktualisierungsaufforderung. Details: `design/popscore/README.md`, `SERVER_REVIEW.md`, `ANDROID_REVIEW.md`.


## Aktuell beliebt / PopScore – Entwurfsphase 24.10.2026

- Auftrag: „Aktuell beliebt“ für Web und native Android-App einführen; ausdrücklich zuerst Mockups zur Gestaltung vorlegen. Lokalen Branch mit `git switch -c feature/popscore` angelegt. Vorbestehende unveröffentlichte Änderungen aus `main` bleiben im Arbeitsbaum erhalten und sind nicht automatisch Teil eines späteren Feature-Commits.
- Drei interaktive Gestaltungsvorschläge erstellt: Coverleiste über der Sammlung, eigene Entdecken-Ansicht und kompakte Rangliste. Web-/Android-Vorschau sowie Cinematic Dark/Editorial Shelf vorgesehen; Details und offene Entscheidungen in `design/popscore/README.md`.
- Aktueller Stand: ausschließlich Entwürfe und Dokumentation, noch keine PopScore-Produktlogik oder API-Anbindung. Beispielcover aus der Nutzervorlage; keine Live-Rangliste. Auswahl des Entwurfs steht aus. Kein Commit, Push, Build oder Veröffentlichung.


## Kurzzeitige Android-Verbindungsfehler 23.10.2026

- Auftrag: häufige Meldung „Server nicht erreichbar“ trotz bestehender Verbindung untersuchen. Im Code bestätigt: `ApiClient` deaktiviert OkHttp-Verbindungswiederholungen; `CollectionViewModel.action` setzt nach einem einzelnen Netzwerk-`IOException` sofort `connected=false`. Ohne manuellen neuen Lauf bleibt dieser Zustand bestehen. IGDB-Provisionierungsfehler werden separat abgefangen und erklären diese Meldung nicht. Der konkrete ursprüngliche Netzwerkfehler auf dem Gerät ist ohne Laufzeitdaten nicht nachgewiesen.
- `ApiClient` wiederholt nun ausschließlich GET-Leseanfragen bei Transportfehlern höchstens zweimal, nach 500/1500 ms. Jede Wiederholung liest den vollständigen Response erneut; auch vorzeitig abgebrochene Bodies werden berücksichtigt. TLS-Fehler und empfangene HTTP-Fehlerantworten lösen keine Wiederholung aus. Cancellation unterbricht auch die Wartezeit. Vorhandene Request-Timeouts bleiben bestehen, weshalb echte Nichterreichbarkeit länger bis zur Meldung brauchen kann.
- Schreibanfragen werden dadurch nicht automatisch wiederholt; UUID-/Payload-Bindung, CSRF-Erneuerung und Kontoprüfung vor der Warteschlange bleiben erhalten. Kein Hintergrunddienst oder Netzwerkrückkehr-Trigger ergänzt. Prüfergebnisse und Geräteprüfungen siehe aktuellen Nachtrag in `ANDROID_REVIEW.md`.
- Bestehende lokale Änderungen erhalten; Version 0.7 / Code 4 unverändert. Kein Commit, Push, Serverdeployment oder Upload. Ein späterer Play-Upload benötigt weiterhin einen höheren VersionCode.

## Android-Bottom-Bar nach Screenshot 23.10.2026

- Auftrag: Bottom-Bar an die vom Betreiber angehängte Vorlage anpassen. In `CollectionUi.kt` durchgehende Material-3-`NavigationBar` statt schwebendem, schmalem Container; aktive Symbole mit pillenförmigem Hintergrund, 24-dp-Symbole und darunter dauerhaft sichtbare Beschriftungen. Systemnavigationsabstände übernimmt die Material-Komponente; Fläche reicht bis zum unteren Systembereich.
- Sammlung, Filter, Statistik und Profil samt Aktionen erhalten; die bisherige Hervorhebung angewandter Filter bleibt bestehen. Farben kommen aus Cinematic Dark bzw. Editorial Shelf, keine Übernahme der fremden Produkttexte oder grünen Screenshot-Farbpalette. Dauerhafte Gestaltungsvorgabe in `AGENTS.md` angepasst.
- Prüfungen und Einschränkungen siehe aktuellen Nachtrag in `ANDROID_REVIEW.md`. Version 0.7 / Code 4 unverändert; bestehende lokale Änderungen erhalten. Kein Commit, Push, Upload oder Release.

## Anmeldung ohne Beachtung der Groß-/Kleinschreibung 23.10.2026

- Auftrag: Benutzernamen bei der Anmeldung unabhängig von Groß-/Kleinschreibung behandeln. Im untersuchten aktuellen Quellstand bereits zentral über `normalize_username` (`strip().casefold()`) und `User.username_key` umgesetzt, sowohl `/login` als auch `/api/session`; Android reicht den Namen an diese API weiter. Keine Änderung an Produktlogik oder Datenbankschema erforderlich. Angezeigte Namensschreibweise und Passwortprüfung bleiben erhalten.
- Zusätzlicher Regressionstest bestätigt Web-/API-Anmeldung mit gemischter Schreibweise, Umlauten, ß/SS und umgebenden Leerzeichen sowie Ablehnung bei geänderter Passwortschreibweise. Alle **37 Backendtests bestanden**, aktueller Quellcode im vorhandenen Image `:0.7`, ohne Netzwerk, nur temporäre Testdatenbank. Details in `SERVER_REVIEW.md`.
- Tatsächlich auf dem Server eingesetzter Quellstand und Live-Anmeldung nicht geprüft. Falls dort Groß-/Kleinschreibung weiter relevant ist, als nächsten Schritt Deploymentstand prüfen; keine unbelegte Datenmigration oder Client-Kleinschreibung ergänzen. Kein Produktivcontainer ersetzt, kein Commit, Push oder Release.

## Serveradresse automatisch ergänzen 23.10.2026

- Android ergänzt beim Verbinden eine Serveradresse ohne Protokoll anhand der Option „HTTP für lokale Tests zulassen“: aktiviert → `http://`, deaktiviert → `https://`. Umsetzung zentral in `ServerAddress.normalize`, das bereits von der Serverauswahl verwendet wird. Explizite Protokolle bleiben erhalten; HTTP ohne Freigabe bleibt gesperrt, Origin-/TLS-Prüfungen unverändert.
- Regressionstest ergänzt für beide Optionen, Leerzeichen, Port, localhost, IPv6 und explizites HTTPS trotz HTTP-Freigabe. Einrichtungshinweis in `android/README.md` aktualisiert. Vorbestehende lokale Änderungen erhalten; Android-Version weiterhin 0.7 / Code 4, kein Commit, Push oder Upload.
- Prüfstand siehe aktuellen Nachtrag in `ANDROID_REVIEW.md`; Geräteprüfung bleibt offen.

## Ergänzungen und Dokumentationsauftrag 23.10.2026

- Der Betreiber verlangt fortlaufende Markdown-Dokumentation aller relevanten Entscheidungen und Fortschritte für eine nachvollziehbare Fortsetzung über Chats hinweg. Dauerhafte Arbeitsregel in `AGENTS.md` ergänzt; diesen Kontext und betroffene Fachdateien bei wesentlichen Fortschritten aktualisieren, einschließlich Prüfungen, Einschränkungen und nächsten Schritten.
- `.env` wurde laut Betreiber mit den Zugangswerten für lokale Tests wiederhergestellt. Vorhandensein und Git-Ignorierung anschließend geprüft; Werte nicht ausgegeben, Gültigkeit noch nicht durch Live-Anfragen getestet. Die frühere Feststellung einer fehlenden `.env` beschreibt ausschließlich den Beginn der Bestandsaufnahme.
- Der Betreiber bestätigt erneut die bereits erfolgte Veröffentlichung der Android-App als internen Test in Google Play Console. Dokumentierter Versionsstand bleibt 0.7 / Code 4; keine neue Console-Prüfung oder öffentliche Produktionsfreigabe. Einzelheiten und Fortsetzung in `android/PLAY_STORE.md`.
- Nur Dokumentation aktualisiert; kein Commit, Push oder Release. Geräte-/Live-IGDB-Prüfungen bleiben offen.

## Wiedereinstieg 23.10.2026

Aktuelle Bestandsaufnahme nach erneutem Einbinden des vorhandenen Codex-Projektordners: **[docs/WIEDEREINSTIEG.md](docs/WIEDEREINSTIEG.md)**. Dort stehen Architektur, lokale/unveröffentlichte Änderungen, vorhandene Werkzeuge und die heutigen Prüfergebnisse. Die folgenden datierten Abschnitte bleiben als Historie erhalten.

- Codex-Projekt vorhanden; `origin` wegen fehlender SSH-Authentifizierung auf HTTPS umgestellt. Fetch erfolgreich, `main` und `origin/main` auf `9b51ecc`; lokale Änderungen erhalten, kein Commit/Push.
- 36 Backendtests mit aktuellem Quellcode im vorhandenen Container-Image bestanden. Android-Release-Prüfung erfolgreich, überwiegend up-to-date; vorhandene Berichte: 26 Tests erfolgreich, Lint ohne Befunde. APK-Signatur verifiziert; keine Geräteprüfung oder Veröffentlichung.
- Zu Beginn der Bestandsaufnahme keine `.env` und kein `data/`; `.env` inzwischen wiederhergestellt (siehe Ergänzung oben). Private Android-Signierung und Werkzeugcache vorhanden. Produktivserver nicht untersucht.
- Aktuelle Compose-Datei hat einen festen `image:`-Eintrag und wertet `GAMES_COLLECTION_IMAGE` nicht aus. Ältere Hinweise dazu sind überholt; aktuelle README beachten.

## Projekt-Icon 20.10.2026

- Betreiber hat Variante 5 (weißer Controller vor drei violett/blauen Spielcovern) verbindlich für Android, Play Store, GitHub und weitere Bereiche ausgewählt. Master und technische Exporthinweise: [design/brand/README.md](design/brand/README.md).
- Im lokalen Quellstand als Android-Launcher-Icon und in Server-/Anmeldeansicht, Web-Branding, Favicons, Apple-/PWA-Icons und Repository-README integriert. Store- und GitHub-PNGs vorbereitet. Keine Veröffentlichung, kein Upload und keine Versions-/Tagänderung im Rahmen dieses Icon-Auftrags.
- Icon-Prüfung: JDK 17/SDK 36, `testReleaseUnitTest lintRelease assembleRelease --offline --no-daemon` erfolgreich; 26 Tests ohne Fehler/übersprungene Tests, Lint erfolgreich. Signierte lokale APK: `android/app/build/outputs/apk/release/Games-Collection-0.7-release.apk`. Maskenvorschau für Android/PWA/GitHub visuell geprüft, keine Prüfung im echten Launcher oder der laufenden Weboberfläche. Backend-Teststart scheitert in dieser Python-Umgebung an fehlendem Flask; Backend-Quellcode unverändert. Bereits hochgeladenes AAB und GitHub-Release nicht aktualisiert.

## Aktuelle Übergabe 20.10.2026: interner Google-Play-Test

- Persönliches Entwicklerkonto laut Betreiber vollständig verifiziert. Games Collection wurde mit Standardsprache Deutsch, Typ App und kostenloser Verteilung angelegt; rechtliche Erklärungen hat der Betreiber selbst akzeptiert.
- Android weiterhin **0.7 / Code 4**, App-ID `de.gamescollection.viewer`, minSdk 26, targetSdk 36. Signiertes AAB hochgeladen, von Google verarbeitet und als Release `4 (0.7)` gespeichert. Nach den weiteren Benutzeraktionen ist der interne Track als **Aktiv** mit diesem Release bestätigt. Ausgewählte E-Mail-Liste „Tester“ enthält drei Konten; tatsächliche Testbeitritte/Installationen sind damit nicht belegt. Keine öffentliche Produktionsveröffentlichung und kein geschlossener Test bestätigt.
- Betreiber hat Teilnahme-Link geöffnet, Store meldete „Nicht gefunden“. Google nennt mehrere Stunden mögliche Verzögerung bei der ersten Testveröffentlichung. Inzwischen hat der Betreiber den erfolgreichen Download der Testversion über Google Play bestätigt; die anfängliche Nichtverfügbarkeit ist behoben. Eine vollständige Funktionsprüfung bleibt offen. Gleiche eingetragene Google-Konten für Teilnahme und Play Store verwenden; tatsächlichen Testbeitritt prüfen. Kein erneuter Upload allein wegen dieses anfänglichen Fehlers nötig. Keine automatische Überwachung eingerichtet.
- **Signaturentscheidung:** Google-App-Signaturschlüssel verwenden; fehlende direkte Updatekompatibilität mit bisherigen Release-APKs ausdrücklich akzeptiert. Privater Schlüsselimport abgebrochen, kein privater Schlüssel exportiert/übertragen. Leerer Vorbereitungsordner auf Wunsch entfernt. Lokalen Release-Schlüssel für AAB-Uploadsignierung und direkte APKs erhalten. Keine App deinstalliert; vor Wechsel alle ausstehenden Offline-Änderungen synchronisieren. Automatischer Play-Installationsschutz ist aktiviert, Auswirkungen auf GitHub-Verteilung noch zu klären.
- Lokaler JDK-17-/SDK-36-Build: `testReleaseUnitTest lintRelease assembleRelease bundleRelease --offline --no-daemon` erfolgreich. Unit-Test-/Analyseaufgaben überwiegend aus aktuellem Cache, vorhandene Berichte: **26 Tests ohne Fehler oder übersprungene Tests**. Lint erfolgreich. AAB unter `android/app/build/outputs/bundle/release/app-release.aab`, lokale APK unter `android/app/build/outputs/apk/release/Games-Collection-0.7-release.apk`. Keine neue Geräte-/Sicht-, Lifecycle-, Keystore- oder Live-IGDB-Prüfung; Backend/Container für diesen Vorgang nicht neu geprüft.
- Release-Vorschau: drei Warnungen, keine angezeigten Fehler. Fehlende Testerauswahl inzwischen bearbeitet; keine R8-Mapping-Datei, weil Shrinking deaktiviert; fehlende native Debug-Symbole betreffen AndroidX graphics-path. Versionshinweise vom Betreiber eingefügt und in Vorschau geprüft. Kein Codeumbau zum Ausblenden der Warnungen.
- Bundle enthält den lokalen Arbeitsstand einschließlich der vorbestehenden Posteranzahl-Änderungen (1–3, Standard 2). Vorbestehende Änderungen an `.env.example`, `PROJECT_CONTEXT.md`, `android/README.md`, `CollectionUi.kt` und `CollectionViewModel.kt` erhalten. Kein Commit/Push, neuer Tag, GitHub-Release oder Asset-Austausch während dieses Play-Vorgangs. Bestehender GitHub-Download bleibt unabhängig; Quellcode-Push ersetzt ihn nicht.
- **Fortsetzung:** Nach bestätigtem Testdownload Geräteprüfungen durchführen; Store-Eintrag mit Grafiken, Datenschutz/Datensicherheit, Kontolöschung, Support und Demo-Serverzugang vervollständigen. Danach geschlossenen Test mit mindestens zwölf fortlaufend für 14 Tage angemeldeten Testern durchführen, anschließend Produktionszugang beantragen. Drei Einträge des internen Tests zählen dafür nicht. Beim Trackwechsel internen Test verlassen und geschlossenen Test separat beitreten. Neue Uploads benötigen einen VersionCode über 4; Version/Release-Auftrag abstimmen.
- Vollständiges Vorgangsprotokoll, Console-/Teilnahme-Links, öffentliche Zertifikat-Fingerabdrücke, Versionshinweise, Store-Textentwürfe und offene Aufgaben: **[android/PLAY_STORE.md](android/PLAY_STORE.md)**. Dort beim nächsten Schritt Status aktualisieren; Tester-Adressen oder Zugangsdaten nicht dokumentieren.

## Ergänzung 19.10.2026: erneute Serverprüfung

- Befunde, Korrekturen, Diagnose und Grenzen stehen in [SERVER_REVIEW.md](SERVER_REVIEW.md). Spiel-Updates versionieren jetzt auch reine Plattformänderungen; die Adminvergabe bei paralleler Erstregistrierung erfolgt atomar im INSERT.
- Zentrale DB-/Exceptionbehandlung mit Rollback, deutschen API-/HTML-Fehlern, Fehler-ID und Betreiber-Traceback. SQL-Parameter werden in DB-Exceptions verborgen; externe Fehlerlogs enthalten Typ/HTTP-Status statt potenziell vertraulicher Exceptiontexte. Strengere Typ-/Zahl-/URL-Prüfung, robuste IGDB-Antwortverarbeitung und `no-store` für APIs/Fehler/persönliche HTML-Seiten.
- **36 Backend-Tests bestanden**, zusätzlich lokaler Gunicorn-Smoke-Test mit temporärer DB. Live-IGDB-/Last- und visuelle Prüfungen offen. Der Container wurde anschließend für die Server-Veröffentlichung 0.7 geprüft. Vorbestehende lokale Änderungen einschließlich entfernter Schema-Kompatibilität bleiben erhalten; keine Migration oder Änderung von Nutzdaten während der Prüfung; anschließende Server-Veröffentlichung siehe unten.

Stand: **20.10.2026**. Grundlage sind der lokal eingesehene Quellcode, die zugänglichen Konversationen und die geprüften Play-Console-Seiten. Datierte Abschnitte unten erhalten historische Prüfstände; für die aktuelle Play-Übergabe gilt der Abschnitt oben. Die systematische Android-Stabilitätsprüfung einschließlich anschließender Umsetzung steht in [ANDROID_REVIEW.md](ANDROID_REVIEW.md); sie ist keine vollständige Sicherheitsprüfung. Frühere Assistentenantworten sind nur teilweise verfügbar; insbesondere lässt sich der Inhalt früherer nummerierter Optimierungslisten nicht vollständig rekonstruieren.

## Ziel und aktueller Arbeitsstand

Selbst gehostete Verwaltung persönlicher Videospielesammlungen mit mehreren Benutzerkonten, Weboberfläche und nativer Android-App. Produktname weiterhin Games Collection.

- Git-Remote lokal: `origin` → `https://github.com/mehmet-b-90/games_collection.git`.
- Lokal am 20.10.2026 ermittelter letzter Commit: `9b51ecc` – `Add desktop and Android screenshots to README`. Arbeitsbaum enthält lokale Änderungen; für diese Dokumentationsübergabe kein Remote-Fetch oder Push. Historischer Ausgangscommit der Android-Review vom 17.10.2026: `127619d`. Vor weiterer Übergabe `git log -1` und `git status -sb` erneut prüfen.
- Android: Version **0.7**, Code **4**; davon unabhängiges Server-Image: `ghcr.io/mehmet-b-90/games_collection:latest`, alternativ ein veröffentlichter `sha-<Commit-ID>`-Tag über `GAMES_COLLECTION_IMAGE`.
- Aktueller Auftrag: wichtige Projekt- und Play-Vorgangsinformationen in Markdown festhalten. Kein Auftrag für Commit, Push, weitere Veröffentlichung oder Serveränderungen. Frühere Umsetzungs-/Veröffentlichungsaufträge sind in den datierten Abschnitten dokumentiert.
- Frühere Geräte-/Review-Arbeiten liefen auf **linux-pc-mehmet**, Fortsetzung war für **linux-laptop-mehmet** vorgesehen. Diese Rechnerzuordnung ist kein Beleg für den aktuellen Hostnamen. Vor Weiterarbeit auf anderem Rechner Arbeitsbaum prüfen und private Build-/Signierungsdateien sicher separat übertragen.
- README-Download verweist auf `android-v0.7` / `Games-Collection-0.7-release.apk`. Aktiver interner Play-Test separat; kein öffentlicher Store-Download bestätigt. Die lokale Posteranzahl-Änderung ist im hochgeladenen AAB enthalten, ein Austausch der GitHub-APK damit nicht belegt.

## Architektur und Struktur

```text
Webbrowser ──────── HTML + JavaScript / JSON ─┐
                                            ├─ Flask + Gunicorn ─ SQLAlchemy ─ SQLite
Android (Kotlin/Compose) ── JSON + Cookies ───┘          │
                                                       └─ Twitch OAuth → IGDB
```

- `files/app.py`: App-Factory `create_app()`, Extensions, Blueprints, Fehlerbehandlung, Schema-Initialisierung; exportiertes `app` für Gunicorn.
- `files/config.py`: Umgebungsvariablen, Cookie-/DB-Konfiguration, kanonische Besitzplattformliste.
- `files/extensions.py`: SQLAlchemy, Flask-Login, Flask-WTF; SQLite-PRAGMAs.
- `files/models.py`: Benutzer, Spiele und Besitzplattformen.
- `files/validation.py`: Benutzernamennormalisierung, Payload-/URL-/Wertevalidierung.
- `files/database.py`: Commit-/Rollback-Helfer und JSON-Fehler.
- `files/idempotency.py`: benutzergebundene Wiederholung bestätigter Spieländerungen über `Idempotency-Key`, atomarer Commit des Belegs zusammen mit der Mutation.
- `files/igdb.py`: OAuth-Token-Cache und USK-/PEGI-Auswahl.
- `files/routes/`: `auth` (HTML-Anmeldung/Registrierung), `main` (Seite/Health/CSRF), `games`, `users`, `session` (native JSON-Anmeldung).
- `files/templates/`: Jinja-Templates `index.html`, `auth.html`.
- `files/static/`: gemeinsames CSS, Web-Icons und ES-Module in `js/`. Die damaligen Plattformbilder wurden am 21.11.2026 entfernt.
- `tests/test_app.py`: Backend-/Frontend-Vertragstests mit `unittest`, temporärer DB und gemockten externen Aufrufen.
- `android/`: eigenständiges Gradle-Projekt; Anleitung in `android/README.md`.
- Android-Package: `android/app/src/main/java/de/gamescollection/viewer/`; `MainActivity`, `CollectionUi`, `FormTextField`, `CollectionViewModel`, `ApiClient`, `HttpCall`, `SessionStore`, `Models`, `EditorState`, `CollectionSummary`, `NativeIcons`, `ServerAddress`.
- `Dockerfile`, `docker-compose.yaml`, `requirements.txt`, `.env.example`: Serverbetrieb; `data/` und `.env` sind nicht versioniert.

## Technologien (im Projekt festgelegt, keine Aussage über neueste Versionen)

- Docker-Basis `python:3.14.7-slim-trixie`; Flask 3.1.3, Flask-SQLAlchemy 3.1.1 / SQLAlchemy 2.0.54, Flask-Login 0.6.3, Flask-WTF 1.3.0, Gunicorn 26.2.0, Requests 2.34.2. Vollständige direkte und transitive Pins: `requirements.txt`.
- Jinja, CSS, JavaScript-ES-Module ohne Node-Buildpipeline; Bootstrap 5.3.0 und Chart.js 4.5.1 über CDN.
- Android: Kotlin/Compose-Compiler 2.2.20, Android Gradle Plugin 8.13.2, Gradle-Wrapper 8.13 mit SHA-256-Prüfsumme, JDK 17.
- Android minSdk 26 (Android 8), compileSdk/targetSdk 36, Build-Tools laut Anleitung 35.0.0; Compose BOM 2025.09.00, Material 3, Lifecycle/ViewModel, Coroutines, OkHttp 4.12.0, Coil 2.7.0. Tests mit JUnit und MockWebServer.
- App-ID/Namespace `de.gamescollection.viewer`; kein Flutter, keine WebView, keine separate Android-Datenbank.

## Datenmodell und Konsistenzentscheidungen

- `User`: Name plus eindeutiger `username_key` (`strip().casefold()`), Passwort-Hash, Adminflag und `ui_theme`.
- `Game`: Besitzer, optionale numerische IGDB-ID/URL, Titel, Cover, Release-Jahr, Entwickler/Publisher/Engine/verfügbare Plattformen, Format, Status, optionale Bewertung, Altersfreigabe und `version`.
- `GameWriteReceipt`: Request-Hash, feste Erfolgsantwort und HTTP-Status pro `(user_id, key)`. Neue zusätzliche Tabelle `game_write_receipt`, via `create_all()` angelegt; keine Änderung bestehender Spielspalten. Belege werden mit dem Konto kaskadierend gelöscht und ansonsten erhalten, damit Wiederholungen auch später erkannt werden.
- `GamePlatformOwnership`: normalisierte Besitzplattformen mit eindeutigem Paar `(game_id, platform)`; API stellt sie aus Kompatibilitätsgründen als kommagetrenntes Feld `owned_platform` dar.
- Eindeutiges `(user_id, igdb_id)` verhindert doppelte IGDB-Spiele je Benutzer; mehrere manuelle Spiele ohne IGDB-ID sind möglich.
- Fremdschlüssel mit `ON DELETE CASCADE` und ORM-Cascades: Kontolöschung entfernt zugehörige Spiele und Plattformzuordnungen.
- Checks für Bewertung 0–10, Formate `Digital`/`Physisch`, Status `Nicht gespielt`/`Gespielt`/`Abgebrochen`, Release-Jahr 1900–2100 und unterstützte Altersfreigaben.
- Updates verlangen die gelesene `version`; SQLAlchemy-Versionierung und HTTP 409 schützen gegen veraltete Schreibzugriffe. Dies nicht pauschal als Versionsprüfung aller DELETE-/Benutzeroperationen verstehen.
- Zentraler Commit-Helfer rollt bei Konflikten/DB-Fehlern zurück; Fehlerstatus u. a. 409 und 503.
- SQLite: `foreign_keys=ON`, `journal_mode=WAL`, `synchronous=NORMAL`, `busy_timeout=15000`; Connect-Timeout 15 Sekunden. WAL verbessert Leser-/Schreiberparallelität, macht SQLite aber nicht zu einer Multi-Writer-Serverdatenbank.
- `db.create_all()` legt beim Start fehlende Tabellen einschließlich `user.ui_theme` aus den Modellen an. Die separate Kompatibilitätsergänzung für `ui_theme` wurde am 19.10.2026 entfernt. Bestehende Tabellen werden nicht migriert; Alt-Datenbanken ohne diese Spalte benötigen eine gesonderte Migration.

## Authentifizierung, API und externe Dienste

- Flask-Login mit signierten clientseitigen Flask-Sitzungs-Cookies; keine eigene serverseitige Sitzungstabelle implementiert. Passwörter gehasht über Werkzeug.
- Erster registrierter Benutzer erhält Adminrechte. Eigenes Konto bearbeiten/löschen erfordert aktuelles Passwort. Bei Selbstlöschung des letzten Admins kann ein verbleibender Benutzer zum Nachfolger werden.
- CSRF auch für native Clients aktiv; Fehler tragen `X-CSRF-Error: 1`. Browser und Android erneuern dann das Token und wiederholen die abgewiesene Anfrage genau einmal.
- `GET/POST/DELETE /api/session`: Sitzungsstatus inkl. `api_version: 1`, `capabilities.idempotent_game_writes: true` und CSRF, JSON-Login, Logout; GET auch anonym. Aktuelle Android-Builds verlangen diese Capability für Spieländerungen, ältere Clients ohne Idempotenzheader bleiben kompatibel.
- `GET /api/games`: eigene Sammlung + Besitzplattformliste; `POST /api/games`, `PUT/DELETE /api/games/<id>`: CRUD.
- `POST /api/search`: `query` plus optional `release_year`; numerische Suche ohne Jahr wird als IGDB-ID behandelt.
- `/api/account` (PUT/DELETE), `/api/account/theme` (PUT), `/api/users` (GET), `/api/users/<id>` (PUT/DELETE): Kontoverwaltung/Admin.
- `GET /api/csrf-token`: angemeldeter Browser-Refresh; `GET /health`: DB-Erreichbarkeit. Geschützte APIs liefern bei fehlender Anmeldung JSON/401, nicht die Loginseite.
- Session- und Sammlungsantworten sind `no-store`. Ändernde native Anfragen senden `X-CSRFToken`, Cookie und Serveradresse als `Referer` für strenge HTTPS-CSRF-Prüfung.
- `SECRET_KEY` signiert Flask-Daten und ist ausschließlich serverseitig. IGDB benötigt **TWITCH_CLIENT_ID + TWITCH_CLIENT_SECRET**, kein Benutzerpasswort; Twitch `client_credentials` liefert ein im Prozess gecachtes Access-Token.
- IGDB-Altersfreigabe: USK vor PEGI. Cover nur erlaubte IGDB-HTTPS-Hosts; IGDB-Links auf erlaubte IGDB-Hosts begrenzt.
- Deku Deals ist ein externer Suchlink `https://www.dekudeals.com/search?q=…`, keine integrierte Preis-API und keine zugesicherte direkte Produktzuordnung.

## Umgesetzte Oberflächenfunktionen

### Web

- Registrierung, Anmeldung mit „Eingeloggt bleiben“, Benutzeradministration, eigenes Profil mit Namens-/Passwortänderung und Kontolöschung.
- Sammlung: IGDB-Suche mit Jahresfilter, manuelles Anlegen, Bearbeiten/Löschen, Mehrfachbesitzplattformen, Status/Format/Bewertung, Metadaten und Cover.
- Filter nach Text, Engine, Plattform, Status, Format, Altersfreigabe und Mindestbewertung; Sortierung und lokale Covergrößeneinstellung.
- Zwei Designs; mobil schwebende kompakte Bottom-Bar, Profil/Konto für Einstellungen/Abmelden; bereinigte redundante Navigationsknöpfe.
- Besitzplattformen stehen seit 21.11.2026 als Text auf den Sammlungskarten. Klassische Nintendo-/Sega-Plattformen sowie Wii/Wii U gehören zur kanonischen Liste in `config.py`.
- Statistiken mit Chart.js, Namen/Anzahlen/Prozentwerten; Beschriftungen in ausreichend großen Tortenstücken, Restlegende für kleine Anteile.

### Native Android-App

- Anmeldung/Abmeldung, optional dauerhaftes Login, Sammlung/Coverraster, Filter, Statistik, IGDB-Suche mit Jahr, manuelle Spiele und CRUD, externe Links.
- Top-Bar-Suchbutton öffnet schwebendes Suchfeld; Kennzahlen auf Statistik statt Sammlung. Kompakte Sortierung und schwebende Bottom-Bar.
- Im geprüften Quellstand enthalten: Coverclip nur auf Bild statt auf gesamte Karte; gruppierte Profilaktionen; gemeinsame `FormTextField`-Gestaltung; Profil → Einstellungen für Design, Dropdown mit 1–3 Postern pro Reihe (Standard 2) mit Reset und Serverwechsel.
- Die Posteranzahl steuert `GridCells.Fixed`, wird lokal als `posters_per_row` gespeichert und überlebt Serverwechsel. Tatsächliche Coverbreiten richten sich nach verfügbarer Breite/Spaltenzahl. Seit 19.10.2026 ersetzt die feste Auswahl den bisherigen Covergrößen-Slider; alte `cover_size`-Werte werden nicht übernommen, da daraus ohne Displaybreite keine eindeutige Spaltenzahl folgt. Ohne neue Auswahl gelten 2 Poster pro Reihe.
- Spielentwurf, Editiermodus und offener Vorgang liegen im ViewModel; ein einzelner Entwurf wird im `SavedStateHandle` gesichert und erst nach bestätigter Server-/Kontozuordnung restauriert. Bei explizitem Logout oder Serverwechsel wird er gelöscht; bei bloßem Sitzungsablauf bleibt er für denselben erneuten Login erhalten.
- Nach unklarer Speicher-/Löschantwort sind Payload und UUID eingefroren. „Vorgang erneut prüfen“ wiederholt denselben Vorgang; der Server replayt einen bereits bestätigten Erfolg. Geschlossener unklarer Vorgang öffnet sich über + oder Spielauswahl erneut. Saved-State bleibt nur für Editorentwürfe zuständig; gespeicherte Änderungen liegen seit 18.10.2026 dauerhaft in `OfflineCollection`/`OfflineStore`.
- API-Erstellung ist auf eine suspending IO-Factory begrenzt; HTTP-Cancellation erreicht Call und Body-Lesen. Modellumwandlung, abbrechbare Filter-/Sortierberechnung und Aggregate laufen auf Default; Suche ist 120 ms entprellt, Statistikzeilen sind einzeln lazy.
- Kontoerstellung und weitergehende Kontoverwaltung bleiben im Browser. Dauerhafte Offline-Sammlung und Warteschlange mit späterer Synchronisierung; kein eigenes Android-Backend.
- Sitzungscookies und CSRF im Speicher; nur persistente Remember-Cookies verschlüsselt via Android Keystore im privaten Speicher. Kein gespeichertes Passwort; Backups deaktiviert.
- Cookies strikt an Serverorigin inkl. Protokoll/Port gebunden, keine automatischen Redirects oder TLS-Ausnahmen. HTTP nur mit ausdrücklicher Testfreigabe. Serverwechsel löscht Sitzung; Root-URL ohne Unterpfad verwenden.

## Betrieb und Fortsetzung auf einem anderen Computer

1. Richtiges Repository klonen bzw. aktualisieren. Mit `git log -1` und `git status -sb` prüfen, ob der übergebene Stand vorhanden ist. Nicht versionierte Secrets, Daten und Signaturschlüssel separat übertragen; sie werden durch Klonen nicht mitgenommen.
2. `.env.example` als `.env` übernehmen und eigene Werte setzen. Schlüssel z. B. mit `openssl rand -hex 32` oder `python3 -c "import secrets; print(secrets.token_hex(32))"` erzeugen. Reale Secrets nicht aus dieser Dokumentation erwarten.
3. Persistentes `data/` separat und sicher übertragen, wenn benötigt. Aktuelle Daten sind nicht als entbehrlich anzusehen. Für konsistente SQLite-Sicherung bei WAL nicht blind nur die laufende `.db` kopieren; SQLite-Backupverfahren oder sauber gestoppten Server verwenden.
4. Compose: `docker compose pull` und `docker compose up -d`; Hostport 7000 → Container 5000. Lokale Builds: `docker build -t games-collection:local .` und `GAMES_COLLECTION_IMAGE=games-collection:local docker compose up -d --pull never`. Gunicorn: ein Worker, vier Threads, Timeout 60; nicht-root Benutzer (Build-UID/GID standardmäßig 1000), Healthcheck `/health`.
5. Bind-Mount-Schreibrechte passend zum Containerbenutzer sicherstellen. Auf Fedora ggf. SELinux-Kontext prüfen. Caddy-/externes Netzwerk ist aktuell in Compose **auskommentiert**; historische manuelle Netzwerkerstellung ist keine portable Voraussetzung. HTTPS/Reverse Proxy auf dem Zielrechner klären.
6. Für lokales Backend ohne Docker: Abhängigkeiten aus `requirements.txt` in einer virtuellen Umgebung installieren, `SECRET_KEY` und absoluten `DATABASE_PATH` setzen. `.env` wird durch Compose injiziert; der Python-Code lädt sie nicht selbst via dotenv.
7. Android mit JDK 17, SDK 36 und akzeptierten SDK-Lizenzen einrichten. Vorhandene private Release-Signierung sicher übertragen (siehe Nachtrag unten), dann in `android/`: `./gradlew testReleaseUnitTest lintRelease assembleRelease`. Debug-Variante bleibt für Entwicklung verfügbar. `android/local.properties`, `ANDROID_HOME`, `JAVA_HOME` sind rechnerlokal.
8. Reguläre APK liegt unter `android/app/build/outputs/apk/release/Games-Collection-0.6-release.apk`. Für Updates denselben privaten Release-Schlüssel sicher separat übertragen; private Keystores und `signing.properties` nie committen. Bisherige Debug-Installationen haben eine andere Signatur und können nicht direkt damit aktualisiert werden; keine Deinstallation ohne Synchronisierung ausstehender Offline-Änderungen.
9. Lokaler ignorierter Werkzeugcache `android/.toolchain/` wurde auf dem bisherigen Laptop genutzt; er ist kein Bestandteil eines frischen Klons und keine allgemeine Buildvoraussetzung. Keine alten absoluten Rechnerpfade voraussetzen.

## Verifikation und offene Punkte

Docker-Veröffentlichung vom **17.10.2026**: Image lokal mit Podman im Docker-Format gebaut, **25 Backend-Tests im Image bestanden**, Gunicorn gestartet und Healthcheck `/health` erfolgreich. Workflow mit `actionlint` validiert. Der tatsächliche GHCR-Buildstatus ist über GitHub Actions zu prüfen; anonymer Pull setzt die öffentliche Paketsichtbarkeit voraus.

Am **17.10.2026 auf linux-pc-mehmet** nach Umsetzung erfolgreich:

- JDK 17.0.20.1 / SDK 36: `./gradlew testDebugUnitTest lintDebug assembleDebug --offline` – **17 JVM-Tests bestanden**, **Lint ohne Befunde**, Debug-APK gebaut. Acht neue Stabilitätstests ergänzen die neun bisherigen Tests: Entwurfs-/Vorgangsserialisierung, Server-/Kontotrennung, IO-Factory, Cancel von Call bei verzögerten Headern/Body, Wiederholung nach Response-Verlust, UUID-Erhalt bei CSRF-Erneuerung, Blockieren unsicherer Writes an alten Servern und Berechnungen für 10.000 Spiele.
- Backend: **25 Tests bestanden**, `python -m unittest discover -s tests -v` mit den unveränderten Pins aus `requirements.txt`. Zusätzlich getestet: replayte Creates/Updates/Deletes, unveränderte Versionsprüfung, andere Payloads mit gleicher Kennung, parallele Creates, atomarer Rollback, Benutzertrennung, FK-Cascade, Auth/CSRF/UUID-Validierung und Erzeugen der zusätzlichen Tabelle bei bestehenden Spieldaten. Ausschließlich temporäre Testdatenbank.
- Backend-Testumgebung lokal: gebündeltes Python 3.12 unter `~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3`, Pakete isoliert in `/tmp/games-collection-review-python`, per `PYTHONPATH` eingebunden. Diese Pfade sind nicht auf `linux-laptop-mehmet` vorauszusetzen; dort eine virtuelle Umgebung mit `requirements.txt` einrichten. Die fehlende Flask-Installation der ursprünglichen Review wurde für diese Prüfungen damit umgangen.
- `git diff --check` zur Übergabe prüfen; GitHub-Remote `origin` bestätigt als `https://github.com/mehmet-b-90/games_collection.git`. Vor der Übergabe frisch gefetcht, Ausgangsstand ohne Abweichung zu `origin/main`.

Lokale APK: `android/app/build/outputs/apk/debug/app-debug.apk`. Android-Version bleibt **0.6 / Code 3**; kein neuer Tag, keine neue Release-APK, keine neue Signaturprüfung. Bisheriger GitHub-Download bleibt separat.

### Umsetzung und Fortsetzung auf linux-laptop-mehmet

F1–F5 aus [ANDROID_REVIEW.md](ANDROID_REVIEW.md) sind im Quellcode bearbeitet; die ursprünglichen Quellzeilen im Bericht beziehen sich weiterhin auf `127619d`. Die vollständige Review und Umsetzungs-/Testmatrix stehen dort. Die ursprünglichen drei temporären JVM-Proben sind durch dauerhafte Regressionstests ersetzt und für die Fortsetzung nicht erforderlich.

Nach regulärer Datensicherung den aktualisierten Server bereitstellen; er ergänzt `game_write_receipt`, ohne bestehende Tabellen umzubauen. Keine Belege ohne vereinbarte Wiederholungsfrist löschen. Aktuelle Android-Builds benötigen die Server-Capability zum Speichern/Löschen. Während dieser Arbeit wurde kein laufender Server/Container ersetzt.

**Noch nicht verifiziert:** echte Activity-Neuerstellung, systemseitige Prozesswiederherstellung, Saved-State-Größenlimits bei sehr großen Metadaten, Android-Keystore-Verhalten, Geräteperformance/Framezeiten, beide Designs auf Smartphone. ADB zeigte kein verbundenes Gerät; kein Emulator vorhanden. Bei der damaligen Android-Review war Docker nicht installiert, daher erfolgte dort keine Containerprüfung. Auf `linux-laptop-mehmet` diese Prüfungen nachholen. API-Pagination und harte Antwortlimits wurden nicht ergänzt; sehr große Antworten können weiterhin hohen Speicherbedarf verursachen.

Offen bzw. vor Fortsetzung klären:

- Falls die jüngsten UI-Änderungen auch als GitHub-Download angeboten werden sollen, ein neues bzw. aktualisiertes APK-Release separat beauftragen. Der aktuelle Auftrag umfasst Produktfixes sowie Commit/Push des Quellcodes, kein APK-Release.
- Gerätesichtprüfung: beide Designs, verschiedene Display-/Schriftgrößen, Covergrößen, Textclipping, Dialog-/Zurück-Navigation, Serverwechsel, Login/Persistenz und Fehlerfälle.
- Release-Signierung ist seit 18.10.2026 lokal eingerichtet (siehe Nachtrag); geschützte Sicherung und Übertragung auf weitere Rechner bleiben Aufgabe des Besitzers. Versions-/Tagverfahren für neue Veröffentlichungen weiterhin konkret abstimmen. Bestehende GitHub-Download-APK bleibt historischer Debug-Build, keine Play-Store-Veröffentlichung bestätigt.
- Docker-CI/CD: `.github/workflows/docker-publish.yml` baut ein AMD64-Testimage, führt die Backend-Tests und einen Container-Healthcheck aus und veröffentlicht anschließend AMD64/ARM64 in GHCR. Relevante Pushes auf `main` aktualisieren `latest` und den SHA-Tag; `docker-v*` veröffentlicht separate Versionstags. Pull Requests prüfen ohne Veröffentlichung; manueller Lauf auf `main` möglich. Neues GHCR-Paket muss einmalig vom Besitzer öffentlich gestellt werden, damit anonyme Pulls möglich sind. Kein zusätzliches Registry-Secret erforderlich. Der Buildkontext beschränkt sich auf Dockerfile, Requirements und `files/`.
- Keine allgemeine DB-Migrationslösung oder automatische WAL-Backupstrategie vorhanden.
- Öffentliches Betriebsziel, konkrete Caddy-Konfiguration, DNS/TLS und aktuelle Nutzdaten auf dem Zielrechner sind ungeklärt. Nicht aus früheren Screenshots/private IPs ableiten.
- Weitere Sicherheits-/Stabilitätsarbeiten nur nach erneuter konkreter Prüfung priorisieren. Historische Punkte „1–5“ bzw. „1, 2, 5, 6, 7 und 8“ nicht als bekannte offene Aufgaben erfinden.
- Behauptete vollständige Plattformlogoabdeckung, native Kontoverwaltung wären unzutreffend. Fehlende Funktionen nicht als bereits umgesetzt dokumentieren.

## Ergänzung 18.10.2026: Android-Offline-Synchronisierung

- `OfflineCollection.kt`: atomarer JSON-Snapshot mit Serverstand, Plattformen und Warteschlange pro Serveradresse/Benutzer-ID. Negative IDs existieren ausschließlich lokal; neue Serveranfragen verwenden weiterhin ID 0 ohne Versionsfeld.
- Änderungen zuerst dauerhaft lokal speichern, dann optional übertragen. Noch ungesendete Vorgänge können ersetzt oder verworfen werden; nach erstem Sendeversuch bleiben Payload und UUID unverändert. Erfolgsbeleg und anschließender Sammlungsabruf müssen bestätigt sein, bevor der Vorgang lokal entfernt wird.
- Synchronisierung bei erfolgreichem Verbinden/Anmelden, online beim Speichern sowie manuell über Aktualisieren/„Synchronisieren“. Kein Worker/Hintergrunddienst und kein automatischer Netzwerkrückkehr-Trigger.
- Serverseitige Sitzung/Kontobindung vor jedem Synchronisierungslauf prüfen. Abmelden/Serverwechsel behalten die getrennten Dateien, blenden sie aber aus; Wiederzugriff nach erneutem Login am ursprünglichen Konto. Deinstallation/App-Daten-Löschen verliert nicht synchronisierte Änderungen.
- Eindeutige Ablehnungen bleiben sichtbar, andere Titel können synchronisieren. Konflikte bewusst verwerfen und auf aktuellem Serverstand neu bearbeiten; kein automatisches Überschreiben. Bestehender DELETE-Vertrag bleibt ohne Versionsprüfung.
- Keine Server-, Versions-, Tag- oder Releaseänderung. IGDB-Suche benötigt weiterhin Verbindung. Geräteprüfung für Offline-Neustart, vollen Speicher, Verbindungsabbruch, Konto-/Serverwechsel und beide Designs steht aus.
- Verifikation dieses Nachtrags: `testDebugUnitTest lintDebug assembleDebug --offline` mit lokalem JDK 17/SDK 36 erfolgreich; **22 JVM-Tests**, keine Fehler, Lint ohne Befunde. Lokale Debug-APK: `android/app/build/outputs/apk/debug/app-debug.apk`. Keine Geräte-/Sichtprüfung, kein APK-Upload. Backend unverändert. Vorbestehende Änderungen an `.env.example` und `docker-compose.yaml` wurden nicht bearbeitet.

## Ergänzung 18.10.2026: Release-Build als reguläre Weitergabe

- Auftrag: auf Release-Build umstellen und Dokumentation aktualisieren; kein neuer Versions-/Tagauftrag, Commit, Push, APK-Upload oder Play-Store-Release. Android bleibt **0.6 / versionCode 3**. Vor einem nächsten veröffentlichten App-Update den VersionCode erhöhen und Version/Tag abstimmen.
- `android/app/build.gradle`: expliziter nicht debuggbarer Release-Build, separate Signierung aus lokaler `android/signing.properties`, keine Passwörter im Buildskript und kein Debug-Fallback. Ohne vollständige Signierungsdaten/Keystore bricht die Paketierung ab. Code-/Ressourcenverkleinerung zunächst deaktiviert; R8-Optimierung kann später mit eigener Geräteprüfung folgen.
- Einmalige Erzeugung über `android/create-release-key.py`: separater PKCS12-/RSA-3072-Schlüssel, 30 Jahre Laufzeit, kryptographisch zufälliges Passwort, private Dateien mit Rechten 0600. Wiederholter Aufruf verweigert Überschreiben. Keine vorhandenen Schlüssel geändert. Vorlage für eigene Schlüssel: `android/signing.properties.example`.
- Lokal angelegt: `android/keystores/games-collection-release.p12` und `android/signing.properties`. Beide sind ignoriert und werden **nicht mit Git übertragen**. Für `linux-laptop-mehmet` dieselben Dateien sicher separat kopieren; dort keinen neuen Schlüssel erzeugen. Dauerhafte geschützte Sicherung ist noch durch den Besitzer vorzunehmen.
- APK-Name automatisch aus `versionName`: `android/app/build/outputs/apk/release/Games-Collection-0.6-release.apk`. Debug bleibt für Entwicklung unter dem bisherigen Pfad verfügbar. Es handelt sich um den aktuellen lokalen Arbeitsstand einschließlich der vorbestehenden Offline-Änderungen, nicht um eine veröffentlichte neue App-Version.
- Der neue Release-Schlüssel unterscheidet sich von der bisherigen Debug-Signatur. Ein direktes Update vorhandener Debug-Installationen ist nicht möglich. Vor einem bewussten Wechsel lokale Warteschlange synchronisieren und nötige Daten sichern; keine App wurde installiert, deinstalliert oder deren Daten gelöscht.
- Bestehende lokale Änderungen an Offline-Code/-Tests, `.env.example`, `docker-compose.yaml`, `ANDROID_REVIEW.md` und bereits bearbeiteten Dokumenten bleiben erhalten. Dieser Auftrag ändert nur Build-/Signierungsworkflow und zugehörige Dokumentation.
- Verifikation: `./gradlew testReleaseUnitTest lintRelease assembleRelease --offline` erfolgreich mit JDK 17 / SDK 36; **22 Release-JVM-Tests bestanden**, **Lint ohne Befunde**. APK per `apksigner verify --verbose --print-certs` erfolgreich geprüft (v2, RSA 3072); Metadaten bestätigen Release, Version 0.6 / Code 3 und `debuggable=false`. Öffentlicher Zertifikat-SHA-256: `a7fd45c260ed64167706f8cbe4ceee61fa843c82831875e281ce06fd89e3e328`. Unterschied zur vorhandenen Debug-Signatur bestätigt.
- Negativprüfungen: In separater temporärer Projektkopie wird fehlende Release-Signierung verständlich abgewiesen; der Debug-Taskgraph benötigt keinen Release-Schlüssel. Wiederholte Schlüsselerzeugung verweigert Überschreiben, beide privaten Dateien haben Rechte 0600 und werden von Git ignoriert. `git diff --check` ohne Befunde. Keine Geräte-/Sichtprüfung, kein instrumentierter Lifecycle-/Keystore-Test, kein Commit/Push und keine Veröffentlichung. Backend und Container unverändert.

## Ergänzung 19.10.2026: direkte Android-IGDB-Suche

- `IgdbClient.kt` übernimmt die direkte HTTPS-Suche mit eigenem HTTP-Client ohne Sammlungs-Cookies; Titel/Jahr/ID und USK-vor-PEGI bleiben erhalten.
- `POST /api/igdb-token` verlangt Login und CSRF, akzeptiert nur `{}` und liefert Client-ID/Token/Restlaufzeit mit `no-store`. Kein Client-Secret in Antworten. Twitch-Tokenanforderung nutzt jetzt Form-Body statt URL-Query, Cache ist gegen parallele Threads geschützt und an die Twitch-Konfiguration gebunden. Vor Ausgabe vorhandene Tokens bei Twitch validieren.
- `SessionStore` besitzt einen separaten Namensraum/Keystore-Alias für verschlüsselte IGDB-Zugangsdaten und prüft dort den erfolgreichen Schreibabschluss. Kein Klartext- oder unverschlüsselter Speicherfallback. Cookie-Alias bleibt kompatibel. Token ist lokal an Server/Konto gebunden, wird beim Wechsel/Logout entfernt und niemals im Offline-Sammlungssnapshot oder Saved-State abgelegt.
- Initiale Bereitstellung und spätere Erneuerung über den Sammlungsserver, anschließend direkte Internet-Suche bis Tokenablauf/Widerruf. Ablaufzeit im Suchdialog. IGDB-401 meldet nicht von Games Collection ab. Kein Cloud-Dienst und kein Hintergrundworker ergänzt.
- Serverupdate erforderlich; keine Version/Tags geändert und kein Release veröffentlicht. Echte IGDB-Zugangsdaten wurden für Tests nicht verwendet. Geräteprüfung des Android Keystore, beider Designs und echter IGDB-Suche steht aus.
- Verifikation: **27 Backend-Tests** mit isolierten Paketen aus `requirements.txt` und temporärer Datenbank bestanden; **26 Android-Release-JVM-Tests**, Lint ohne Befunde, `assembleRelease` erfolgreich. APK: `android/app/build/outputs/apk/release/Games-Collection-0.6-release.apk`. Kein Live-IGDB-, Geräte-/Keystore- oder Container-Deployment-Test.

## Veröffentlichung Android 0.7 (19.10.2026)

- Android-Version 0.7, VersionCode 4; Tag `android-v0.7`, Asset `Games-Collection-0.7-release.apk` mit bestehender Release-Signatur.
- Enthält dauerhafte Offline-Sammlung/Warteschlange, direkte IGDB-Suche mit verschlüsseltem Token und Release-Build-Konfiguration. Serverupdate für `POST /api/igdb-token` erforderlich.
- Ab jetzt bei beauftragten Veröffentlichungen GitHub Release Notes pflegen. APK-Link in beiden READMEs aktualisiert. Historische Angaben zu 0.6 oben beschreiben den damaligen Stand; aktuellen Commit mit `git log -1` ermitteln.
- Vorbestehende lokale Anpassungen an `.env.example` und `docker-compose.yaml` sind nicht Teil der Übergabe. Private Signierungsdateien bleiben ignoriert.
- Geräte-/Keystore-/Live-IGDB-Prüfung weiterhin offen; die Release-Signatur ist nicht mit früheren Debug-APKs kompatibel. Vor einem bewussten Installationswechsel ausstehende Änderungen synchronisieren.

## Server-Veröffentlichung 0.7 (19.10.2026)

- Auftrag: geprüfte Serveränderungen committen/pushen und als `docker-v0.7` mit GitHub Release Notes veröffentlichen; Docker `:0.7` und `:latest` für AMD64/ARM64 bereitstellen. Notizen: `release-notes/server-0.7.md`. Android-Version, vorhandener Android-Tag und APK bleiben unverändert. Lokale Android-Änderungen und Zugangswerte gehören nicht zum Server-Commit.
- Enthält die Serverkorrekturen aus `SERVER_REVIEW.md`, die neue HTML-Fehlerseite und 36 Backend-Tests. Entfernung der alten `ui_theme`-Kompatibilitätsergänzung übernommen und dokumentiert; alte Datenbanken benötigen ggf. eine separate Migration. Keine Nutzdaten verändert.
- Lokale Verifikation: Docker-Image mit Podman im Docker-Format gebaut, 36 Tests darin bestanden, Gunicorn-Container gestartet und Healthcheck erfolgreich. GitHub Actions wiederholt Tests und Healthcheck vor der Veröffentlichung. Live-IGDB-, Geräte-, Last- und visuelle Prüfungen weiterhin offen.
- Neue Release-Notes-Datei auf `main` aktiviert die zusätzliche Versionstag-Veröffentlichung. Erst nach erfolgreichem Upload erstellt ein separater Job mit `contents: write` Tag und GitHub Release. Bestehende Versionstags dürfen keinem anderen Commit zugeordnet werden. Normale Serveränderungen veröffentlichen weiterhin nur `latest`/SHA.

## Ergebnis des Push-Versuchs am 24.10.2026

Der lokale Commit für PopScore/Server 0.8 wurde erstellt (aktuelle ID mit `git log` ermitteln). `git push -u origin feature/popscore` scheiterte an GitHub-HTTPS-Authentifizierung: „Invalid username or token“. Anschließendes `git ls-remote` bestätigte, dass der Remote-Feature-Branch weiterhin fehlt. Kein Tag angelegt/gepusht, kein GitHub Release und kein GHCR-0.8-Upload gestartet. Lokales geprüftes Image: `localhost/games-collection:0.8`. Git-Anmeldung erneuern, danach Feature-Branch pushen und `docker-v0.8` am Feature-Release-Commit anlegen/pushen; CI-Erfolg bestätigen. `.env.example` bleibt als unabhängige lokale Kommentaränderung uncommittet. Die vorläufige automatische Freigabeablehnung wegen vermuteten unvollständigen Stagings wurde durch Prüfung aller 59 Dateien geklärt; anschließend wurde der Commit freigegeben.

## Ergänzung zur Übergabe – `.env.example`

Auf ausdrücklichen Folgeauftrag wird auch die vorbestehende Entfernung des Kommentars in `.env.example` committet; die Datei enthält ausschließlich Platzhalter, keine realen Zugangswerte. SSH-Einrichtung für GitHub wird dem Betreiber als Anleitung übergeben; noch keine Schlüssel erzeugt oder Remote-Adresse geändert. Push und Docker-Veröffentlichung bleiben bis erfolgreicher Git-Authentifizierung offen.

### Veröffentlichung bestätigt – 25.10.2026

Branch `feature/popscore` und Tag `android-v0.8` erfolgreich gepusht. GitHub Release unter https://github.com/mehmet-b-90/games_collection/releases/tag/android-v0.8 veröffentlicht: Titel `Games Collection v0.8`, Label `Latest`, APK `Games-Collection-0.8-release.apk` (7,83 MB). Der auf der Release-Seite angezeigte SHA-256 `851979af53265d0812e0ae8ca27db725ab3ea68c24942b370d17f81a5d255d4f` stimmt mit der lokal gebauten und signaturgeprüften APK überein. Beide README-Downloadlinks zeigen auf dieses Asset. Release-Tag bleibt am geprüften Quellcommit; spätere Dokumentationscommits verschieben ihn nicht. Kein Play-Upload.

### Merge-Ergebnis und Push-Blocker – 26.10.2026

Lokaler Merge von `feature/popscore` nach `main` erfolgreich und konfliktfrei committet. Push nach `origin main` blieb ohne Antwort und endete nach begrenzter Laufzeit mit Timeout (Exit 124); auch SSH-Remoteprüfung auf Port 22 sowie GitHubs Alternative Port 443 mit strikter Hostschlüsselprüfung endeten im Timeout. Öffentlicher HTTPS-Abgleich funktioniert und bestätigte zuvor main noch auf dem alten Ausgangsstand. Merge daher noch nicht auf GitHub bestätigt; kein erfolgreicher CI-/latest-Build behauptet. Nächster Schritt bei wieder erreichbarem SSH: `git push origin main`, danach Docker-Workflow prüfen. Feature-Branch und vorhandene Releases/Tags bleiben erhalten.
