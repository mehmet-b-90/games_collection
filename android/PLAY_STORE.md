# Games Collection auf Google Play

**Direkte GitHub-APK:** [Release v0.50](https://github.com/mehmet-b-90/games_collection/releases/tag/v0.50) vom 06.12.2026, VersionCode 12. Der interne Test 0.7 / Code 4 wurde im Oktober bestätigt. Der Betreiber-Screenshot vom 10.12.2026 zeigt zusätzlich ein von Play erfasstes Bundle 0.55 / Code 14. Quellen zum Release-Abgleich stehen im [Projektkontext](../PROJECT_CONTEXT.md).

Stand: **20.10.2026**. Der interne Test ist aktiv. Eine öffentliche Produktionsveröffentlichung und ein geschlossener Test sind noch nicht bestätigt.

**Betreiberbestätigung vom 23.10.2026:** Die Android-App wurde bereits über Play Console als interner Test veröffentlicht. Dies bestätigt den dokumentierten Teststand; keine erneute Console-Prüfung, kein neuer Upload und keine Bestätigung einer öffentlichen Produktion in dieser Sitzung.

## Bestätigter interner Test vom Oktober 2026

| Punkt | Bestätigter Stand |
| --- | --- |
| Entwicklerkonto | Persönliches Konto; Kontoverifizierung laut Betreiber abgeschlossen |
| App | Games Collection, Standardsprache Deutsch (`de-DE`), Typ App, kostenlos |
| Paket | `de.gamescollection.viewer` |
| Hochgeladener Release | `4 (0.7)`: versionName 0.7, versionCode 4, minSdk 26, targetSdk 36 |
| Interner Test | In Play Console als **Aktiv** bestätigt; neuester Release `4 (0.7)` |
| Tester | E-Mail-Liste „Tester“ ausgewählt, drei eingetragene Konten; das belegt keine drei tatsächlichen Testteilnahmen |
| Store-Anzeige | Temporärer Name `de.gamescollection.viewer (unreviewed)`; vor der ersten Prüfung möglich |
| Installation | Betreiber bestätigt erfolgreichen Download der Testversion über Google Play; das anfängliche „Nicht gefunden“ ist behoben. Funktionsprüfung noch offen |
| Nächster Schritt | Store-Icon ergänzen und Funktionen auf dem Gerät prüfen |

Der Eintrag dokumentiert den ersten internen Test vom Oktober 2026. Die aktuelle direkte APK steht im oben verlinkten GitHub-Release.

## Signiertes App-Bundle 0.70 – 22.12.2026

Das aktuelle lokale `android/app/build/outputs/bundle/release/app-release.aab` stammt aus dem Arbeitsbaum auf `android/serverless`. `bundletool` validierte Paket `de.gamescollection.viewer`, Version 0.70 und VersionCode 17. Signatur und Uploadzertifikat wurden geprüft. Das eingebettete R8-Mapping stimmt mit `android/app/build/outputs/mapping/release/mapping.txt` überein. SHA-256 des AAB: `d4b7b6b2041840abf43b4e6e7257386c8f940544f5941196f51b18294d40aab3`. Der Upload steht aus.

## Signiertes App-Bundle 0.60 – 20.12.2026

Der Build 0.70 hat das App-Bundle aus Commit `e12442d` im Standard-Ausgabepfad ersetzt. `bundletool` bestätigte für dieses frühere Bundle Paket `de.gamescollection.viewer`, Version 0.60 und VersionCode 16. Die Signatur entsprach dem bisherigen Uploadzertifikat und das R8-Mapping war eingebettet. SHA-256 des früheren AAB: `d1cb5bebf7f7d79273868fcdd7338320fc986bea63a5e8bfcc6879b3511f8865`. Der Betreiber-Screenshot zeigt Code 16 in der Vorschau des geschlossenen Releases. Ein Rollout wurde dabei nicht bestätigt.

### Play-Warnung zu nativen Debugsymbolen

Die Vorschau zeigt eine Warnung zu fehlenden nativen Debugsymbolen und keinen Fehler. Im lokalen Bundle mit dem dokumentierten Hash ist `libandroidx.graphics.path.so` der einzige native Bibliotheksname. Für alle vier Architekturen sind die Dateien bytegleich mit dem AAR von AndroidX Graphics Path 1.0.1. Die ELF-Prüfung fand die dynamische Symboltabelle, aber keine statische Symboltabelle, DWARF-Abschnitte oder Debug-Verweise. Das AAR enthält auch kein separates Symbolartefakt. Eine Gradle-Einstellung kann die vom Anbieter bereits entfernten Symbole nicht wiederherstellen. Das eingebettete R8-Mapping dient Java-/Kotlin-Stacktraces. Die Warnung betrifft die Diagnose nativer Abstürze. Laut Google kann der geschlossene Rollout mit Warnungen fortgesetzt werden. [Native Debugsymbole](https://developer.android.com/build/include-native-symbols) · [Rollout bei Warnungen](https://support.google.com/googleplay/android-developer/answer/9859348?hl=de)

## Signiertes App-Bundle 0.56 – 11.12.2026

Der Build 0.56 wurde im Standard-Ausgabepfad durch 0.60 ersetzt. Er enthielt den Android-Arbeitsstand vom 11.12.2026 einschließlich der Änderungen an HTTPS-Zertifikaten, der PlayStation-Importvorschau und den Spieldaten-Beschriftungen. `bundletool validate` und die Signaturprüfung waren erfolgreich. Das Bundle meldete Paket `de.gamescollection.viewer`, Version **0.56**, VersionCode **15**, minSdk 26 und targetSdk 36. Das Uploadzertifikat stimmte mit dem bisherigen Zertifikat überein.

R8 hat den Release-Code im Full Mode optimiert und verschleiert. Die passende Zuordnungsdatei ist im Bundle eingebettet und liegt zusätzlich unter `android/app/build/outputs/mapping/release/mapping.txt`. Die Datei enthält 2.879.720 Byte unkomprimierten DEX-Code und ist insgesamt 4.335.401 Byte groß. Ihr SHA-256 lautet `7e0555e164c7817f226f702a869b3a28a9900ba0c708d0ef6aee8d586c2c8dd1`.

Der Upload und die anschließende Bewertung durch Play Console stehen aus. [Android-Prüfung](../ANDROID_REVIEW.md#android-release-bundle-056--11122026)

## Signiertes App-Bundle 0.56 – 10.12.2026

Der lokale Build vom 10.12.2026 wurde im Standard-Ausgabepfad am 11.12.2026 durch das neuere App-Bundle ersetzt. `bundletool` bestätigte damals Paket `de.gamescollection.viewer`, Version **0.56**, VersionCode **15**, minSdk 26 und targetSdk 36. Die Signatur stimmte mit dem bisherigen Uploadzertifikat überein. Das Bundle enthielt die R8-Zuordnungsdatei und 2.866.376 Byte unkomprimierten DEX-Code. Die AAB-Datei war 4.321.355 Byte groß. Ihr SHA-256 lautete `9c4b7d18fa789547aae9b6f6e61dd96e8fc68f006432ca8d323d0442a868285a`.

[Android-Prüfung vom 10.12.2026](../ANDROID_REVIEW.md#android-056--10122026)

## Play-Hinweise zu DEX und randloser Anzeige – 10.12.2026

Die Play Console zeigt im Betreiber-Screenshot für Bundle **0.55 / Code 14** eine DEX-Verschleierung von 0 % und einen Hinweis zur randlosen Android-Anzeige. Die Aufnahme belegt das erfasste Bundle und die Hinweise. Die aktuelle Track-Freigabe wurde dabei nicht geprüft. Google nennt für Apps über 10 MB DEX-Code eine Schwelle von 25 % je anwendbarer Kategorie ab 15.02.2027. [DEX-Anforderungen von Google Play](https://support.google.com/googleplay/android-developer/answer/18852573)

Der lokale Release-Build verwendet jetzt R8 und Ressourcenverkleinerung. Das signierte Vergleichsbundle 0.55 / Code 14 enthält **2.866.376 statt 22.365.836 Byte** unkomprimierten DEX-Code. Die R8-Zuordnungsdatei liegt zusätzlich im Bundle. `bundletool validate`, Paket-/Versionsabgleich, die Signaturprüfung und der Vergleich mit dem bisherigen Uploadzertifikat waren erfolgreich. Der SHA-256 des optimierten Vergleichsbundles lautet `3823ae7391220e946b71403680be245e53dc1db68010c2276c43b822ace6d866`. Die Größe ist lokal gemessen. Für den nächsten Upload wurde das optimierte Bundle 0.56 / Code 15 gebaut. [Android-Prüfung](../ANDROID_REVIEW.md#r8-und-randlose-anzeige--10122026)

## Links zur Fortsetzung

- [App-Dashboard](https://play.google.com/console/u/0/developers/9214347063282031623/app/4974864873717618364/app-dashboard)
- [Interner Test – Tester](https://play.google.com/console/u/0/developers/9214347063282031623/app/4974864873717618364/tracks/internal-testing?tab=testers)
- [Teilnahme-Link des internen Tests](https://play.google.com/apps/internaltest/4701398512557136843)
- [App-Signatur](https://play.google.com/console/u/0/developers/9214347063282031623/app/4974864873717618364/keymanagement)

Die Console-Links benötigen Berechtigungen im Entwicklerkonto; der Teilnahme-Link ist für die ausgewählten Tester bestimmt. Für den geschlossenen Test den dann in dessen Track angezeigten Link verwenden.

## Datensicherheit für Android 0.55 – Prüfung am 09.12.2026

Quellprüfung von Android-Manifest, eingebundenen Bibliotheken, Anmeldung, Sammlung, Bild-Uploads, IGDB-Suche, Freundschaften und Importen. Der Formularentwurf beginnt mit „Ja“ zur Datenerhebung. Konto-ID und Benutzername werden für Anmeldung und Kontoverwaltung übertragen. Sammlung, Wunschliste, Bewertungen, Spielzeit, Freundschaftsbeziehungen und freiwillige Bild-Uploads sind weitere Datenflüsse. Die Android-Titelsuche sendet den Suchbegriff direkt per HTTPS an IGDB. Steam- und Sony-Datenflüsse gesondert bewerten, insbesondere die optionale Sony-Kaufbibliothek. Die Quellprüfung fand kein Werbe-, Analyse- oder Crash-Reporting-SDK. SMTP-Registrierungshinweise enthalten keine Bewerberdaten.

Der Play-Build 0.55 kann nach ausdrücklicher Freigabe Benutzerdaten über HTTP an den eingestellten Server senden. Eine pauschale Verschlüsselungszusage ist deshalb für diesen Build nicht belegt. Weitergaben pro Datentyp prüfen. Besonders relevant sind IGDB, die Importdienste, die Freigabe unter Freunden und frei gewählte Instanzen, deren Betreiber Dritte sein können. Anwendbarkeit von Googles Ausnahme für erwartete, vom Nutzer ausgelöste Weitergaben anhand des jeweiligen Ablaufs bewerten. Tatsächliche IP-/Diagnoseprotokolle und ihre Verarbeitung durch Betreiber und Hoster wurden nicht verifiziert.

Die Android-Registrierung und Kontoverwaltung öffnen den Browser. Reguläre Konten können dort unter Einstellungen → Konto gelöscht werden. Für das Play-Formular ist zusätzlich ein öffentlicher und gut auffindbarer Link mit einem konkreten Löschweg erforderlich. Eine für das Formular geeignete öffentliche URL wurde bei dieser Quellprüfung nicht bestätigt. Keine Werte in Play Console gespeichert oder eingereicht. [Datensicherheit](https://support.google.com/googleplay/android-developer/answer/10787469?hl=de) · [Kontolöschung](https://support.google.com/googleplay/android-developer/answer/13327111?hl=de)

Die [Hilfeseite zur Kontolöschung](../docs/KONTO_LOESCHEN.md) ist seit 10.12.2026 auf GitHub öffentlich erreichbar. Der Abruf der gerenderten Datei auf `main` ohne Anmeldung ergab HTTP 200. Die Angabe der URL in Play Console übernimmt der Betreiber.

### Abgrenzung für selbst gehostete Instanzen – 10.12.2026

Games Collection überträgt Kontodaten und Sammlung an den ausgewählten Server. Bei einer unabhängig betriebenen Instanz erhält der App-Herausgeber diese Daten durch die App-Verteilung nicht. Auf seiner eigenen Instanz verarbeitet er sie in der Rolle des Betreibers. Daneben sendet Android Suchbegriffe direkt an IGDB. Googles allgemeine Definition bezieht sich auf Übertragungen vom Gerät. Die geprüfte Hilfe benennt keine ausdrückliche Ausnahme für frei konfigurierbare Selfhosting-Server. Wie Google diesen Fall bewertet, wurde nicht individuell bestätigt. Für 0.55 bleibt „Ja“ die aus der allgemeinen Definition abgeleitete Formularantwort. App-Daten auf unabhängig betriebenen Instanzen dürfen dabei nicht als zentrale Sammlung des Herausgebers dargestellt werden.

Paperless Mobile benötigt laut öffentlichem Store-Eintrag eine Paperless-Instanz und deklariert dort keine Datenerhebung und keine Weitergabe. Das ist die vom Entwickler bereitgestellte Angabe. Eine allgemeine Ausnahme für Selfhosting lässt sich daraus nicht ableiten. [Paperless Mobile bei Google Play](https://play.google.com/store/apps/details?id=de.astubenbord.paperless_mobile) · [Googles Definitionen und Ausnahmen](https://support.google.com/googleplay/android-developer/answer/10787469?hl=de)

## Prüfzugang über eine separate VPS-Instanz

Der Betreiber richtet für die App-Prüfung von 0.55 eine separate Games-Collection-Instanz auf seinem VPS ein. Vorgesehen sind eine von außen erreichbare HTTPS-Adresse, ein eigenes Datenverzeichnis mit Beispieldaten und ein wiederverwendbares reguläres Demokonto. Die App verbindet sich über ihre frei konfigurierbare Serveradresse mit der Testinstanz. Die Bereitstellung und der Anmeldetest von außerhalb des privaten Netzes stehen aus. Die Zugangsdaten gehören ausschließlich in die Play Console unter **Anmeldedaten**. [Vorgaben für den Prüfzugang](https://support.google.com/googleplay/android-developer/answer/15748846?hl=de)

## Signierung und Vertriebswege

Der Betreiber hat ausdrücklich entschieden, **einen von Google verwalteten App-Signaturschlüssel** zu verwenden. Die fehlende direkte Updatekompatibilität mit bisherigen lokal signierten Release-APKs wurde akzeptiert. Nach Speichern und Neuladen in Play Console bestätigt:

- Google-App-Signatur, SHA-256: `27:D6:E9:02:C5:67:3C:C5:25:64:65:83:E9:8F:A2:53:71:4B:E5:DD:69:D2:96:00:FA:B4:AF:84:20:AD:88:2F`.
- Bisherige lokale Release-Signatur, mit `apksigner` geprüft: `A7:FD:45:C2:60:ED:64:16:77:06:F8:CB:E4:CE:EE:61:FA:84:3C:82:83:18:75:E2:81:CE:06:FD:89:E3:E3:28`.

Die Fingerabdrücke sind öffentliche Zertifikatsdaten. Der vorhandene lokale Schlüssel bleibt für die AAB-Uploadsignierung und die bisherige direkte APK-Verteilung erhalten. Google signiert die daraus für Play generierten APKs mit seinem eigenen Schlüssel. Die privaten Dateien `signing.properties` und `keystores/` bleiben ignoriert und müssen sicher gesichert und auf weitere Build-Rechner übertragen werden. Keinen neuen lokalen Schlüssel erzeugen oder vorhandene Schlüssel überschreiben.

Vor einem bewussten Wechsel von der bisherigen APK zur Play-Version sämtliche Offline-Änderungen synchronisieren und nötige Daten sichern. Deinstallation oder App-Daten-Löschen entfernt private App-Daten; während dieses Vorgangs wurde keine App installiert oder deinstalliert. Eine parallele Installation ist mit derselben App-ID nicht möglich.

**Abgebrochener Import:** Zunächst war die verschlüsselte Übernahme des bisherigen privaten Schlüssels über Googles PEPK-Werkzeug erlaubt. Die Downloads von PEPK und öffentlichem Verschlüsselungsschlüssel lieferten über die Browsersteuerung keine zugänglichen Dateien. Anschließend entschied der Betreiber für den Google-Schlüssel und beauftragte das Entfernen des leeren Ordners `android/.toolchain/play-signing/`. Dieser Ordner ist entfernt. Es wurde kein privater Schlüssel exportiert oder übertragen; der Import ist nicht fortzusetzen.

**Automatischer Installationsschutz:** In Play Console aktiviert, nicht von uns deaktiviert. Der angezeigte Hinweis kündigt eine Installationsquellenprüfung und Aufforderung zum Download über Google Play bei anderen Quellen an. Auswirkungen auf die parallele APK-Verteilung über GitHub sind vor weiteren Veröffentlichungen zu klären.

## App-Bundle 0.55 für den geschlossenen Test – 09.12.2026

Der lokale Build `./gradlew --offline --no-daemon bundleRelease` erzeugte `app/build/outputs/bundle/release/app-release.aab` aus dem Arbeitsbaum. `bundletool validate` und der Manifestabgleich bestätigten Paket `de.gamescollection.viewer`, Version 0.55 und VersionCode 14. `jarsigner` bestätigte die Signatur mit den bereits vom früheren Bundle bekannten Warnungen. Der Zertifikatfingerabdruck stimmt mit dem dokumentierten Uploadzertifikat überein. SHA-256 des AAB: `4b7bd44e4bd28796cfc34c1aa0aff210a41b4255c88c788bb925784398c55fc7`.

Vorgeschlagener interner Release-Name: `0.55 (14) – Geschlossener Test`. Der Betreiber-Screenshot vom 10.12.2026 zeigt das erfasste Bundle. Eine Track-Freigabe wurde dabei nicht geprüft.

## Build, Quellstand und Prüfungen

Lokaler Build mit vorhandenem JDK 17, SDK 36 und privater Release-Signierung:

```bash
cd android
source .toolchain/env.sh
./gradlew --offline --no-daemon testReleaseUnitTest lintRelease assembleRelease bundleRelease
```

`env.sh` und Werkzeugcache sind lokale, ignorierte Einrichtungen. Für einen anderen Rechner JDK 17, Android SDK und Signierung gemäß [README](README.md) einrichten. Der erste Versuch scheiterte vor dem Build an der Sandbox-Netzwerkbeschränkung („Could not determine a usable wildcard IP“); der Wiederholungslauf mit lokalen Socket-Rechten war erfolgreich. Keine Netzwerk- oder Zertifikatsprüfung in der App wurde abgeschwächt.

- Build erfolgreich; Unit-Test- und Analyseaufgaben überwiegend aus dem aktuellen Gradle-Cache wiederverwendet, kein erzwungener vollständiger Neulauf.
- Vorhandene Release-Testberichte: **26 Tests, keine Fehler, keine übersprungenen Tests**. Release-Lint erfolgreich.
- App Bundle erstellt und signiert: `app/build/outputs/bundle/release/app-release.aab` (7.732.568 Bytes).
- Lokale APK: `app/build/outputs/apk/release/Games-Collection-0.7-release.apk` (8.052.226 Bytes).
- `jarsigner -verify` bestätigt die AAB-Signatur, meldet aber selbst signiertes Zertifikat, fehlenden Zeitstempel und Unterschiede zwischen JarFile-/JarInputStream-Lesewegen wegen Manifest-Anordnung. Google hat den Upload anschließend verarbeitet und als Artefakt angenommen.
- SDK-XML- und Gradle-Veraltungshinweise vorhanden. Shrinking war bei diesem historischen Testbuild noch deaktiviert.
- Keine neue Geräte-/Sicht-, Lifecycle-, Keystore- oder Live-IGDB-Prüfung. Die offenen Punkte aus [ANDROID_REVIEW.md](../ANDROID_REVIEW.md) bleiben bestehen. Backend und Container wurden für diesen Play-Vorgang nicht neu geprüft oder bereitgestellt.

Der Build enthält den lokalen Arbeitsstand einschließlich der bereits vorher vorhandenen Änderungen an der Posteranzahl (1–3 pro Reihe, Standard 2). Es ist kein reiner Build eines unveränderten Git-Commits. Vorbestehende Änderungen an `.env.example`, `PROJECT_CONTEXT.md`, `android/README.md`, `CollectionUi.kt` und `CollectionViewModel.kt` wurden erhalten. Build-Metadaten beweisen daher nicht, dass alle enthaltenen Änderungen bereits gepusht oder im GitHub-APK-Asset enthalten sind.

Version und VersionCode wurden nicht geändert. **VersionCode 4 ist in Play bereits verwendet; ein neues Bundle benötigt einen höheren Code.** VersionName, Code und ggf. GitHub-Release-Auftrag vor einem neuen installierbaren Release abstimmen. Vorhandene Tags nicht verschieben.

## Geprüfte Warnungen der Release-Vorschau

Die Vorschau zeigte drei Warnungen und keine als Fehler ausgewiesene Meldung:

| Warnung | Einordnung / weiteres Vorgehen |
| --- | --- |
| Keine Tester festgelegt | Inzwischen ist der interne Test aktiv und die Liste „Tester“ mit drei Konten ausgewählt. Diese ursprüngliche Ursache ist damit bearbeitet; nachträgliche Warnungsprüfung nicht erneut durchgeführt. |
| Keine Offenlegungsdatei | `minifyEnabled false`: keine R8-Verschleierung und keine passende Mapping-Datei. Für diesen Build kein angezeigter Veröffentlichungsblocker. |
| Keine nativen Debug-Symbole | Enthaltene Bibliothek `libandroidx.graphics.path.so` aus AndroidX graphics-path 1.0.1. Die geprüfte arm64-Bibliothek ist bereits ohne vollständige Debug-Symbole ausgeliefert. Fehlende Symbole begrenzen native Absturzdiagnosen, verhindern den internen Test aber nicht. |

## Versionshinweise des ersten internen Releases

Der Betreiber hat folgenden Text eingefügt; er wurde in der Vorschau bestätigt:

```text
<de-DE>
Erste Testversion von Games Collection.

• Spielesammlung durchsuchen, filtern und verwalten
• Spiele über IGDB suchen oder manuell hinzufügen
• Sammlung offline nutzen und Änderungen später synchronisieren
• Statistiken und zwei wählbare Designs
• Ein bis drei Poster pro Reihe

Voraussetzung: eigener kompatibler Games-Collection-Server und Benutzerkonto.

Bitte meldet Fehler und Darstellungsprobleme sowie Auffälligkeiten bei Anmeldung, Offline-Nutzung und Synchronisierung.
</de-DE>
```

## Teilnahme und „Nicht gefunden“

Google weist darauf hin, dass der Link bei einer erstmaligen Testveröffentlichung mehrere Stunden bis zur Verfügbarkeit benötigen kann. Daher nicht allein wegen der anfänglichen Meldung erneut hochladen oder einen neuen Release erstellen. Ein genauer Freischaltzeitpunkt ist nicht zugesichert.

1. Teilnahme-Link mit einem Google-Konto aus der ausgewählten Testerliste öffnen.
2. Auf der Teilnahmeseite dem Test beitreten, anschließend den angebotenen Play-Store-Link öffnen.
3. Im Play Store dasselbe Google-Konto verwenden. Ein Eintrag in der E-Mail-Liste ersetzt den Beitritt nicht.
4. Nach einigen Stunden erneut versuchen. Bleibt der Fehler bestehen, Track-/Releasestatus, ausgewählte Liste, tatsächlichen Testbeitritt, verwendetes Google-Konto und Gerätekompatibilität prüfen.

Der interne Test ist nicht über die normale öffentliche Store-Suche auffindbar. Drei Konten in der Liste sind keine Bestätigung dreier Installationen. Inzwischen hat der Betreiber den erfolgreichen Download der Testversion über Google Play bestätigt. Die anfängliche Nichtverfügbarkeit ist damit behoben; eine vollständige Geräte-/Funktionsprüfung ist dadurch nicht belegt. Es wurde keine automatische Überwachung oder Erinnerung eingerichtet.

## Store-Texte

**App-Name:** Games Collection

**Kurzbeschreibung** (56 von 80 Zeichen, laut Betreiber in Play Console übernommen)

> Client für den selbst hostbaren Dienst Games Collection.

**Vollständige Beschreibung** (laut Betreiber am 10.12.2026 samt GitHub-Link in Play Console übernommen)

```text
Games Collection ist der Android-Client für den gleichnamigen, selbst hostbaren Dienst zur Verwaltung deiner Videospielesammlung. Die App benötigt eine erreichbare Games-Collection-Instanz und ein Benutzerkonto auf dieser Instanz.

Den Server für den Selbstbetrieb findest du zusammen mit der Installationsanleitung auf GitHub.
https://github.com/mehmet-b-90/games_collection

Gib beim Start der App die Adresse deiner Instanz ein und melde dich mit deinem Konto an.

Deine Sammlung auf dem Smartphone

• Füge Spiele über die IGDB-Suche oder manuell hinzu.
• Erfasse digitale und physische Exemplare mit Plattform und optionaler Ausgabe.
• Halte Spielstatus, Bewertung und Spielzeit fest. Ergänze eigene Cover und markiere, welche DLCs und Erweiterungen du besitzt.
• Durchsuche, filtere und sortiere deine Spiele und sieh dir die Statistiken zu deiner Sammlung an.

Spiele entdecken und Sammlungen teilen

• Entdecke beliebte Titel und merke Spiele auf deiner Wunschliste vor.
• Erhalte bei aktivierten Benachrichtigungen Hinweise, wenn für vorgemerkte Spiele ein passender Veröffentlichungstermin vorliegt und erreicht ist.
• Sieh dir die Sammlungen bestätigter Freunde auf derselben Instanz an.

Auch offline verfügbar

Deine bereits geladene Sammlung bleibt unterwegs verfügbar. Die App speichert Änderungen auf dem Gerät und synchronisiert sie, sobald sie deine Instanz wieder erreicht. Wähle zwischen Cinematic Dark und Editorial Shelf und passe die Covergröße an.
```

Am 10.12.2026 geprüft. Die veröffentlichten Metadatenregeln enthalten kein allgemeines URL-Verbot für die vollständige Beschreibung. Die GitHub-Adresse führt zur benötigten Server-Software und ihrer Installationsanleitung. Die Freigabe und Darstellung des konkreten Store-Eintrags stehen zur Prüfung aus. [Metadatenrichtlinie](https://support.google.com/googleplay/android-developer/answer/9898842?hl=de) · [Leitfaden für Store-Einträge](https://support.google.com/googleplay/android-developer/answer/13393723?hl=de)

## Vorstellungsgrafik – 10.12.2026

[PNG für Play Console](../design/brand/play-store-feature-graphic.png). ImageGen gestaltete drei fiktive Spielcover in Violett und Blau mit dem Schriftzug „Games Collection“ und dem Untertitel „Client für deine Spielesammlung“. Die Gestaltung greift die Farbwelt und das Covermotiv des App-Icons für die breitere Store-Fläche auf.

Den exportierten 24-Bit-PNG mit 1024 × 500 Pixeln, ohne Alphakanal und mit 720.711 Byte technisch geprüft und visuell kontrolliert. Der Betreiber hat den Upload in Play Console am 10.12.2026 mit KI-Label bestätigt. [Vorgaben für Vorschau-Assets](https://support.google.com/googleplay/android-developer/answer/9866151?hl=de)

## Smartphone-Screenshots – 10.12.2026

Vier Android-Aufnahmen des Betreibers wurden proportional und vollständig in einen einheitlichen Geräterahmen mit violett-blauem Hintergrund und Abstand zu den Bildrändern gesetzt. Die Profilaufnahme zeigt den Demo-Benutzernamen. Die Serveradresse ist im Store-Asset verpixelt. Sie ist für den separaten Prüfzugang vorgesehen.

1. [Sammlung](../design/brand/play-store-screenshots/play-store-screenshot-01-sammlung.png)
2. [Entdecken](../design/brand/play-store-screenshots/play-store-screenshot-02-entdecken.png)
3. [Filter](../design/brand/play-store-screenshots/play-store-screenshot-03-filter.png)
4. [Profil](../design/brand/play-store-screenshots/play-store-screenshot-04-profil.png)

Alle vier Dateien visuell kontrolliert und als RGB-PNG ohne Transparenz geprüft. Das Hochformat beträgt 1.080 × 1.920 Pixel (9:16). Jede Datei liegt unter 8 MB. Der Betreiber hat den Upload aller vier Dateien in Play Console am 10.12.2026 ohne KI-Label bestätigt. [Vorgaben für Smartphone-Screenshots](https://support.google.com/googleplay/android-developer/answer/9866151?hl=de)

## KI-Kennzeichnung der Store-Assets – 10.12.2026

Google sieht eine Selbsterklärung je Bild oder Video vor. Ob ein KI-Label erforderlich ist, richtet sich nach den anwendbaren Vorschriften. Die Play-Console-Hilfe nennt keine Prozentgrenze und keine ausdrückliche Ausnahme für teilweise KI-generierte Bilder. Bei einem kennzeichnungspflichtigen Bestandteil bezieht sich das Label auf das Asset als Ganzes. Für die mit ImageGen erstellte Vorstellungsgrafik ist das KI-Label empfohlen. Die vier Smartphone-Assets wurden aus echten App-Aufnahmen mit technisch gezeichnetem Rahmen und Hintergrund zusammengesetzt. Auch die Verpixelung erfolgte mit klassischer Bildbearbeitung. Diese Bearbeitungen begründen kein KI-Label. Laut Betreiber ist das KI-Label für die Vorstellungsgrafik gesetzt und bei den vier Smartphone-Screenshots frei geblieben. Die öffentliche Darstellung und Googles Prüfung wurden noch nicht verifiziert. [Google Play zur Selbsterklärung](https://support.google.com/googleplay/android-developer/answer/17262077?hl=de)

## Offene Schritte bis zur öffentlichen Veröffentlichung

1. Download des internen Tests ist laut Betreiber erfolgreich. Beide Designs, Anmeldung, Serverwechsel, Offline-Warteschlange, Konflikte und Synchronisierung auf echten Geräten prüfen.
2. Länder, Zielgruppe und Store-Kategorie festlegen. App ist auf Wunsch des Betreibers kostenlos; der Wechsel zu kostenpflichtig ist nach kostenloser Veröffentlichung nicht mehr möglich.
3. Die Datenschutzerklärung der zuständigen Instanz unter **Serververwaltung → Datenschutz & Impressum** erstellen und veröffentlichen. Die öffentliche URL in der Play Console hinterlegen. Android zeigt den Button unter Einstellungen → Info, wenn der Server die Veröffentlichung meldet.
4. Datensicherheitsformular wahrheitsgemäß ausfüllen; Kontolöschungsanforderungen und Weblink prüfen. Kontoverwaltung über den Browser ist bereits vorhanden; keine pauschale Behauptung „keine Datenerhebung“ übernehmen.
5. Support-Kontakt und Store-Symbol vorbereiten.
6. Für Googles Prüfung einen erreichbaren Demo-Server, separates Testkonto und vollständige englische Zugangsanleitung bereitstellen. Keine Hauptkonto-Zugangsdaten oder Secrets in Markdown/Git ablegen.
7. Geschlossenen Test einrichten, mindestens zwölf tatsächliche Tester gewinnen und mindestens 14 Tage fortlaufende Teilnahme sicherstellen. Noch keine zwölf Tester bestätigt. Interner Test zählt dafür nicht. Beim Wechsel vom internen zum geschlossenen Test müssen Teilnehmer den internen Test zuerst verlassen und dem geschlossenen beitreten; dessen eigenen Link verwenden.
8. Nach erfülltem geschlossenen Test Produktionszugang beantragen und Googles Entscheidung abwarten. Anschließend Produktionsrelease separat vorbereiten. Kontoverifizierung allein ersetzt diese Schritte nicht.
9. Für neue Uploads höheren VersionCode abstimmen; Release-Hinweise mit Änderungen, Voraussetzungen, Prüfungen und Einschränkungen pflegen. GitHub-Release/Tag/Asset nur bei entsprechendem Auftrag aktualisieren und dann mit README konsistent halten.

## Offizielle Grundlagen

Am 20.10.2026 für diesen Vorgang nachgeschlagen; aktuelle Pflichtfelder beim Fortsetzen erneut in Play Console prüfen.

- [Interne, geschlossene und offene Tests; Verfügbarkeit und Teilnahme](https://support.google.com/googleplay/android-developer/answer/9845334?hl=de)
- [Testanforderungen für persönliche Konten](https://support.google.com/googleplay/android-developer/answer/14151465?hl=de)
- [App-Signierung und Play App Signing](https://developer.android.com/studio/publish/app-signing)
- [Google-Play-Programmrichtlinien einschließlich Nutzerdaten](https://support.google.com/googleplay/android-developer/answer/18258653?hl=de)
- [Anforderungen zur Kontolöschung](https://support.google.com/googleplay/android-developer/answer/13327111?hl=de)
- [Native Debug-Symbole](https://developer.android.com/build/include-native-symbols)

Die Annahme eines Bundles und ein aktiver interner Test sind keine vollständige Sicherheits-/Geräteprüfung und keine Produktionsfreigabe durch Google.
## Ausgewähltes Projekt-Icon (20.10.2026)

Verbindliches Motiv: weißer Controller vor drei violett/blauen Spielcovern, Variante 5. Fertiger Store-Export: `../design/brand/play-store-icon-512.png` (512 × 512, RGBA-PNG, deckend). Master und Exportworkflow: [Branding](../design/brand/README.md). Im lokalen Android-Quellstand integriert; der Upload des Store-Icons ist noch offen. Bereits veröffentlichte Bundles behalten das alte Launcher-Icon bis zu einer neuen Veröffentlichung mit höherem VersionCode.
