# Lizenzprüfung für Games Collection

Stand 21.12.2026 · lokaler Arbeitsbaum 0.60 mit Zwei-Faktor-Anmeldung · Android-VersionCode 16.

## Empfehlung

**MIT für den eigenen Code von Server, Web und Android**, wenn eine unkomplizierte Weitergabe im Vordergrund steht und auch Weiterentwicklungen mit geschlossenem Quellcode zulässig sein sollen. MIT erlaubt auch kommerzielle Nutzung. Bei Kopien oder wesentlichen Teilen bleiben Copyright- und Lizenzhinweis erhalten. [MIT-Lizenztext](https://opensource.org/license/mit)

**AGPL-3.0-only**, wenn Nutzerinnen und Nutzer auch bei fremd betriebenen, geänderten Servern den zugehörigen Quellcode bekommen sollen. § 13 erfasst die Interaktion über das Netz auch ohne Weitergabe des Images. Für Games Collection wäre ein gut sichtbarer, kostenloser Quellcode-Download passend zum jeweils laufenden Serverstand sinnvoll, erreichbar für Web- und API-Nutzer. Bei Weitergabe abgedeckter Binärversionen gilt zusätzlich § 6. Für eine AGPL-APK umfasst das Quellcodeangebot den Stand des jeweiligen Builds einschließlich der erforderlichen Buildskripte und der nach § 1 einzubeziehenden Komponenten. Soll das Netzwerk-Copyleft nur für den Server gelten, lässt sich eigener Code des separaten Android-Clients unter MIT anbieten. Die Übergänge zwischen Server, ausgeliefertem Web-Frontend und Android-Client dann ausdrücklich dokumentieren. Beide Lizenzen erlauben kommerzielle Weitergabe und kommerziellen Betrieb unter ihren jeweiligen Bedingungen. [AGPLv3 §§ 1, 6 und 13](https://opensource.org/license/agpl-3.0)

Die geprüften Anwendungsbibliotheken stehen beiden Optionen grundsätzlich offen. Die Wahl der Projektlizenz und ihre Umsetzung stehen aus.

## Server und Web

Die Liste enthält alle 25 Pins aus [requirements.txt](../requirements.txt). Geprüft wurden die versionsgenauen PyPI-Metadaten und bei uneindeutigen Angaben die mitgelieferten Lizenztexte. Die Linux-Wheels für Pillow, cryptography und cffi wurden auch auf gebündelte Bestandteile bzw. Lizenztexte geprüft. Die angegebenen Versionen der transitiven Pakete stammen aus dem lesbaren lokalen AMD64-Image 0.60.

| Lizenz | Pakete |
| --- | --- |
| BSD-3-Clause | Flask 3.1.3, Flask-SQLAlchemy 3.1.1, Flask-WTF 1.3.0, click 8.5.0, idna 3.20, itsdangerous 2.2.0, Jinja2 3.1.6, MarkupSafe 3.0.3, Werkzeug 3.1.8, WTForms 3.2.2, mistune 3.2.1 |
| MIT | Flask-Login 0.6.3, gunicorn 26.2.0, blinker 1.9.0, charset-normalizer 3.5.1, SQLAlchemy 2.0.54, urllib3 2.8.0, pyotp 2.9.0 |
| MIT und PSF-2.0 | greenlet 3.5.6 |
| PSF-2.0 | typing_extensions 4.16.0 |
| Apache-2.0 | requests 2.34.2 |
| Apache-2.0 oder BSD-3-Clause | cryptography 51.0.1. Die Linux-Wheels enthalten auch OpenSSL mit eigenen Hinweisen. |
| MIT-CMU | Pillow 12.3.0. Die Wheels für AMD64 und ARM64 enthalten weitere native Bibliotheken, darunter FreeType, libjpeg und libwebp. Der kombinierte Lizenztext im Wheel enthält Hinweise zu Drittbibliotheken. |
| BSD-3-Clause mit MIT-Altbestand | qrcode 8.2. Das Wheel dokumentiert zusätzlich MIT-lizenzierte Teile der übernommenen QR-Code-Implementierung. |
| MPL-2.0 | certifi 2026.7.22 mit Mozilla-CA-Bundle. Dateibezogenes Copyleft. Lizenz- und Herkunftshinweise sowie die Pflichten für weitergegebene MPL-Dateien beachten. |
| MIT-0 und BSD-3-Clause | Die transitiven Pakete cffi 2.1.1 und pycparser 3.12. Die Versionen sind in requirements.txt derzeit nicht festgelegt. |

[PyPI-Metadaten zu certifi](https://pypi.org/project/certifi/2026.7.22/) · [Mozilla zur Weitergabe unter der MPL 2.0](https://www.mozilla.org/en-US/MPL/2.0/FAQ/) · [Pillow auf PyPI](https://pypi.org/project/Pillow/12.3.0/) · [Cryptography zu statisch gelinkten Wheels](https://cryptography.io/en/latest/installation/#static-wheels) · [Apache 2.0 § 4](https://www.apache.org/licenses/LICENSE-2.0)

Das Web lädt Bootstrap 5.3.0 einschließlich Popper im JavaScript-Bundle und Chart.js 4.5.1 einschließlich @kurkle/color 0.3.2 per jsDelivr. Alle vier Bibliotheken stehen unter MIT. Die Vorlagen enthalten die CDN-Verweise und die geprüften JavaScript-Dateien die Kopfhinweise für Bootstrap bzw. Chart.js und @kurkle/color. Bei einer eigenen Auslieferung der Bundles die vollständigen mitgelieferten Lizenz- und Copyright-Hinweise bewahren. CSS verwendet Schriftfamilien des Systems, im Arbeitsbaum fanden sich keine gebündelten Schriftdateien. [Bootstrap](https://getbootstrap.com/docs/5.3/about/license/) · [Popper-Paket](https://registry.npmjs.org/@popperjs/core/2.11.7) · [Chart.js-Paket](https://registry.npmjs.org/chart.js/4.5.1) · [@kurkle/color-Paket](https://registry.npmjs.org/@kurkle/color/0.3.2)

### Docker

Das [Dockerfile](../Dockerfile) verwendet `python:3.14.7-slim-trixie`. Im lokalen Image waren unter anderem Bash, Coreutils und dpkg unter GPL-Bedingungen sowie glibc unter LGPL-Bedingungen nachweisbar. Die gemeinsame Auslieferung dieser eigenständigen Systemkomponenten lässt eine MIT-Lizenz für den Games-Collection-Code zu. Beim Weitergeben des Images auf GHCR gelten die Lizenzbedingungen der mitgelieferten Debian-Pakete weiter. Dazu gehört der zur ausgelieferten Paketversion passende Quellcode gemäß der jeweiligen GPL-/LGPL-Lizenz. Für eine belastbare Veröffentlichung ein Inventar je Image-Digest und Plattform erstellen, Copyright-/Lizenztexte behalten und den Zugang zu den zugehörigen Quellen samt Debian-Patches nach den jeweiligen Lizenzbedingungen absichern. CPython und SQLite haben eigene Bedingungen bzw. eine Public-Domain-Freigabe des SQLite-Kerns. Caddy im Compose-Beispiel wird als eigenes Image bezogen. [Debian zur Binärweitergabe](https://www.debian.org/CD/vendors/legal) · [Python-Lizenz](https://docs.python.org/3.14/license.html) · [SQLite](https://www.sqlite.org/copyright.html)

Das Projekt-Dockerfile kopiert derzeit `requirements.txt` und `files/`. Eine künftige Projektlizenz im Repository-Stamm braucht daher eine ausdrückliche Aufnahme ins Image oder eine andere geeignete Beilage zum ausgelieferten Artefakt.

## Android

Die SDK-Abhängigkeitsliste des lokalen Release-Builds meldet 107 Koordinaten einschließlich BOMs und Metadatenmodule. 106 Koordinaten weisen Apache-2.0 direkt in den Maven-POMs oder im übergeordneten POM aus. Dazu gehören AndroidX und Compose einschließlich Material und Material Icons, Kotlin und Coroutines, OkHttp und Okio, Coil, JetBrains Annotations und transitiv Guava ListenableFuture und JSpecify. Die weitere Koordinate ist commonmark-java 0.24.0 unter BSD-2-Clause. [AndroidX Graphics Path 1.0.1](https://dl.google.com/dl/android/maven2/androidx/graphics/graphics-path/1.0.1/graphics-path-1.0.1.pom) · [Coil Compose 2.7.0](https://repo.maven.apache.org/maven2/io/coil-kt/coil-compose/2.7.0/coil-compose-2.7.0.pom) · [CommonMark 0.24.0](https://repo.maven.apache.org/maven2/org/commonmark/commonmark/0.24.0/commonmark-0.24.0.pom)

JUnit 4.13.2 (EPL-1.0), das Test-JSON-Artefakt `org.json:json:20240303` (laut POM Public Domain) und MockWebServer (Apache-2.0) sind als Testabhängigkeiten deklariert. Gradle, die Plugins und das Android-SDK gehören zur Build-Werkzeugkette. Der eingecheckte Gradle Wrapper ist mit seinen eigenen Hinweisen zu berücksichtigen. [JUnit 4.13.2](https://repo.maven.apache.org/maven2/junit/junit/4.13.2/junit-4.13.2.pom) · [JSON 20240303](https://repo.maven.apache.org/maven2/org/json/json/20240303/json-20240303.pom) · [Gradle-Lizenz](https://github.com/gradle/gradle/blob/v8.13.0/LICENSE)

In der lokalen Release-APK und im AAB waren mehrere AndroidX-Lizenztexte und ein OkHttp-Hinweis zur Public Suffix List vorhanden. Der BSD-Lizenztext aus der CommonMark-JAR war in beiden Archivlisten nicht vorhanden. Für künftige Releases die erforderlichen Drittanbietertexte und Copyright-Hinweise mitliefern und nach dem Build in der APK und im AAB prüfen. Ein lokal erreichbarer Eintrag unter „Info“ ist für direkte APKs und für Play gleichermaßen geeignet, wenn er die erforderlichen Texte enthält. [Apache-2.0 § 4](https://www.apache.org/licenses/LICENSE-2.0) · [BSD-2-Clause](https://opensource.org/license/bsd-2-clause)

## Daten, Dienste und Gestaltung

- Die Projektlizenz sollte auf Material begrenzt werden, für das der Betreiber die erforderlichen Rechte hat. IGDB-Spieldaten, Spielcover, Nutzerbilder und fremde Marken unterliegen eigenen Rechten und Bedingungen. Auch bei Logo, Avataren und Store-Bildern den vorgesehenen Lizenzumfang ausdrücklich festlegen. Bei Repository- und Store-Screenshots die sichtbaren Spielcover mitprüfen. Herkunft des Projektlogos und der Avatare ist im [Branding-Verzeichnis](../design/brand/README.md) und im [Projektkontext](../PROJECT_CONTEXT.md) dokumentiert.
- IGDB verlangt sichtbare Quellenangabe. Diese ist in Web und Android unter „Info“ vorhanden, im Web zusätzlich bei PopScore. IGDB beschreibt für kommerzielle API-/Datennutzung einen eigenen Zusatzvertrag. Steam-Daten unterliegen den Valve-API-Bedingungen. Der PlayStation-Import verwendet serverseitige HTTP-Aufrufe, orientiert sich am Community-Tokenfluss und ist von den Sony-Bedingungen abhängig. Die MIT-Lizenz der dokumentierenden JavaScript-Bibliothek psn-api erteilt keine Sony-Dienstrechte. [IGDB-API](https://api-docs.igdb.com/) · [IGDB-Partnerschaften](https://www.igdb.com/partners) · [Valve](https://steamcommunity.com/dev/apiterms) · [psn-api](https://psn-api.achievements.app/) · [PlayStation](https://www.playstation.com/de-de/legal/terms-of-service/)

## Stand der Prüfung und Umsetzung

Geprüft wurden der aktuelle Arbeitsbaum, die Manifeste, die CDN-Bundles, Paketmetadaten und ausgewählte Lizenztexte, die Android-Release-Abhängigkeitsliste samt Maven-POMs, die Einträge in der lokalen APK und im lokalen AAB sowie Debian- und Python-Paketdateien des lokalen AMD64-Images. Das Registry-Manifest zu `latest` verwies beim Abruf auf Revision `e12442d` für AMD64 und ARM64. Die veröffentlichten Image-Layer, die ältere GitHub-APK und die von Play ausgelieferten Splits wurden nicht paketweise geprüft. Die Prüfung umfasst keine vollständige Herkunftsprüfung aller Medien und keine Freigabe der API-Nutzung.

Nach der Entscheidung die Projektlizenz und ihren Geltungsbereich im Repository festhalten, die Lizenz in Web und Android unter „Info“ anzeigen und die Drittanbieterhinweise bei jeder Auslieferung mitführen. Bei AGPL die Bereitstellung des versionsgenauen Quellcodes in die Release- und Serverabläufe aufnehmen. Bei beiden Optionen bleibt die paketgenaue Prüfung der weitergegebenen Images samt Nachweis der Quellbereitstellung offen.
