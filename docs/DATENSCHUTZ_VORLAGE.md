## Datenschutzerklärung für Games Collection

Stand 10. Dezember 2026

Games Collection ist für den privaten, selbst gehosteten Betrieb gedacht, etwa für die eigene Spielesammlung oder einen persönlich eingeladenen Freundeskreis. Die Android-App verbindet sich mit der Games-Collection-Instanz, die du in der App einstellst. Die Webanwendung verwendet die Instanz, deren Adresse du im Browser öffnest.

### Betreiber deiner Instanz

Die App sendet Kontodaten und Sammlungsänderungen für Anmeldung und Synchronisierung ausschließlich an die gewählte Instanz. Betreibst du sie selbst, verwaltest du die Daten in der SQLite-Datenbank deines Servers. Ansonsten verwaltet sie die Person oder Organisation, die den Server betreibt. Bei einer Instanz des App-Herausgebers nimmt dieser die Betreiberrolle wahr.

Unter **Einstellungen** in der Android-App siehst du die eingestellte Serveradresse. Bei Fragen zu deinen auf dieser Instanz gespeicherten Daten wende dich an ihren Betreiber. Die Datenflüsse der Online-Funktionen sind im Abschnitt „IGDB und weitere externe Dienste“ beschrieben.

### Konto, Sammlung und Synchronisierung

Für ein Konto werden dein Benutzername, eine interne Kontokennung und ein Passwort-Hash gespeichert. Beim Anmelden wird dein eingegebenes Passwort zur Prüfung an den eingerichteten Server gesendet. Die App speichert das Sitzungscookie lokal verschlüsselt und verwendet es, um weitere Anfragen deinem Konto zuzuordnen. Eine E-Mail-Adresse ist für die Registrierung nicht erforderlich.

Je nach Einstellung des Servers erfolgt die Registrierung direkt, über einen Einladungslink oder nach Freigabe durch die Serververwaltung. Bei einer Freigabeanfrage speichert der Server deinen Benutzernamen, den Passwort-Hash und den Zeitpunkt der Anfrage. Bei eingerichtetem E-Mail-Versand informiert der Server die konfigurierte Verwaltungsadresse über die Anfrage. Bei Freigabe wird aus der Anfrage ein Konto. Bei Ablehnung wird die Anfrage gelöscht.

Dein Server speichert die Inhalte, die du in der App erfasst oder übernimmst. Dazu gehören Spiele und Wunschlisteneinträge, Besitzplattformen und Exemplare, DLC-Besitz, Status, Bewertungen, eigene Spielzeiten, eigene Bilder und kontoweite Einstellungen. Die App ruft diese Daten ab und überträgt Änderungen zur Synchronisierung. Dadurch stehen sie auch bei der Anmeldung mit demselben Konto im Browser zur Verfügung. Die Webanwendung nutzt Sitzungscookies für die Anmeldung und den Schutz von Formularen.

### Speicherung auf dem Android-Gerät

Die App speichert im privaten App-Speicher unter anderem die Serveradresse, lokale Einstellungen, eine Kopie der eigenen Sammlung und ausstehende Änderungen. Dadurch kannst du die Sammlung offline verwenden. Ausstehende Änderungen werden bei erneuter Verbindung mit dem zugehörigen Server und Konto übertragen. Die App schließt ihren Speicher in der Android-Konfiguration von System-Backups und der Übernahme auf ein anderes Gerät aus.

Du kannst lokale App-Daten über die Android-Einstellungen löschen. Dabei gehen auch Änderungen verloren, die noch nicht synchronisiert wurden. Bereits synchronisierte Daten bleiben auf dem Server gespeichert.

### Bilder, Freundschaften und Benachrichtigungen

Für ein eigenes Cover oder Profilbild öffnet die App die Android-Fotoauswahl und erhält Zugriff auf das ausgewählte Bild. Beim Speichern wird das vorbereitete Bild an deinen Server übertragen. Eigene Profilbilder werden ohne Bildmetadaten gespeichert. Du kannst dein eigenes Profilbild oder Cover durch die Standardanzeige ersetzen.

Freundschaftsanfragen werden über den genauen Benutzernamen gestellt. Sobald die andere Person die Anfrage annimmt, könnt ihr gegenseitig eure Sammlungen und die für Freunde freigegebenen Profilbilder und eigenen Cover sehen. Wunschliste, eigene Spielzeit und die Auswahl eigener DLCs sind privat. Wenn du eine Freundschaft entfernst, endet der Zugriff für weitere Abrufe.

Wenn du Benachrichtigungen zulässt, kann Android dich über neu erkannte eingehende Freundschaftsanfragen und verfügbare Wunschlistenspiele informieren. Die App erzeugt diese Meldungen aus Daten, die sie von deinem Server abruft. Du kannst die Berechtigung in den Android-Einstellungen ändern.

### IGDB und weitere externe Dienste

- **IGDB und Twitch.** Wenn du in Android die Online-Titelsuche nutzt, sendet die App die Suchanfrage direkt per HTTPS an IGDB. Als Benutzereingaben enthält sie den Suchbegriff oder die IGDB-ID und gegebenenfalls das Erscheinungsjahr und den Titeltyp. IGDB erhält dabei die IP-Adresse deiner Verbindung. Die Anfrage verwendet einen technischen Zugang der gewählten Instanz. Der Server bezieht diesen über Twitch und die App speichert ihn lokal verschlüsselt. Standardcover werden vom IGDB-Bildserver geladen, wenn sie angezeigt werden. Für Spieldaten wie Spielzeiten oder Erweiterungen kann auch der Sammlungsserver IGDB abfragen.
- **Steam.** Wenn du Steam freiwillig verknüpfst, öffnet sich die Steam-Anmeldung im Browser. Der Sammlungsserver erhält deine Steam-Kennung und ruft für die Importvorschau die verfügbaren Bibliotheksdaten und Spielzeiten ab. Du wählst aus, welche Spiele du übernimmst. Wenn du die Verknüpfung trennst, bleiben die übernommenen Sammlungseinträge erhalten.
- **PlayStation Network.** Wenn du den optionalen Import nutzt, sendet die App den von dir eingegebenen Sony-Sitzungscode an deinen Sammlungsserver. Dieser verwendet ihn gegenüber Sony, um verfügbare Bibliotheksdaten, Spielzeiten und Trophäen abzurufen. Ein daraus erstellter Zugriffstoken kann serverseitig verschlüsselt gespeichert werden, damit du Trophäen erneut abgleichen kannst. Deine Auswahl bestimmt, welche Spiele in die Sammlung übernommen werden.
- **Weboberfläche.** Beim Öffnen der Webanwendung kann dein Browser Bibliotheken und Stylesheets von jsDelivr laden. Dabei erhält der Dienst die IP-Adresse und die für den Abruf üblichen Verbindungsdaten.
- **Externe Links.** Wenn du einen Link zu IGDB, Deku Deals oder einer anderen externen Website öffnest, verbindet sich dein Browser mit diesem Anbieter. Der Suchlink zu Deku Deals enthält den Spieltitel. Für die weitere Verarbeitung durch den jeweiligen Anbieter gilt dessen Datenschutzerklärung.
- **Google Play.** Wenn du Games Collection über Google Play installierst oder aktualisierst, verarbeitet Google die für den Storebetrieb anfallenden Daten nach seiner eigenen Datenschutzerklärung. Die App bindet keine Werbe- oder Analyse-SDKs ein.

### Serverbetrieb, Empfänger und Schutz

Bei Serveranfragen fallen technisch erforderliche Verbindungsdaten wie die IP-Adresse an. Je nach Konfiguration können der Server, ein vorgeschalteter Proxy oder der Hostinganbieter Zugriffe und Fehler protokollieren. Die Serververwaltung verarbeitet Kontodaten zur Benutzerverwaltung und kann Datenbanksicherungen erstellen. Bei aktiviertem Versand von Registrierungshinweisen verarbeitet auch der eingesetzte E-Mail-Dienst die dafür benötigten Daten.

Bei einer HTTPS-Verbindung sind Daten auf dem Übertragungsweg zwischen App und Sammlungsserver verschlüsselt. Wenn du für einen lokalen Testserver ausdrücklich HTTP einrichtest, erfolgt die Übertragung zu diesem Server unverschlüsselt.

Der Instanzbetreiber informiert über seine Hosting- und E-Mail-Dienste, deren Verarbeitungsorte und gegebenenfalls über Übermittlungen außerhalb des Europäischen Wirtschaftsraums und die dafür maßgeblichen Garantien.

### Privater Betrieb und Rechtsgrundlagen

Wenn eine Privatperson die Instanz ausschließlich für persönliche oder familiäre Zwecke betreibt, kann für ihre Verarbeitung die Haushaltsausnahme gelten. Bei einer Instanz für Freunde kommt es auf den tatsächlichen Nutzerkreis und den Zweck des Betriebs an. Ein Einladungslink begrenzt den Zugang. [Art. 2 Abs. 2 Buchst. c DSGVO und Erwägungsgrund 18](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX%3A32016R0679)

Soweit die DSGVO für die Verarbeitung des Betreibers gilt, richtet sich die Rechtsgrundlage nach dem jeweiligen Zweck. Besteht ein wirksamer Nutzungsvertrag, kommt für die zur Erfüllung erforderliche Verarbeitung für Konto, Anmeldung und Synchronisierung Art. 6 Abs. 1 Buchst. b DSGVO in Betracht. Für erforderliche Maßnahmen zum sicheren Betrieb und zur Missbrauchsabwehr kann nach einer Interessenabwägung Art. 6 Abs. 1 Buchst. f DSGVO in Betracht kommen. Die Betreiberangaben der konkreten Instanz benennen die tatsächlich verwendeten Rechtsgrundlagen. [Art. 6 DSGVO](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX%3A32016R0679)

### Speicherdauer und Löschung

Der Server speichert dein Konto und deine Sammlung, solange sie bestehen. Du kannst einzelne Sammlungseinträge und hochgeladene Bilder über die jeweiligen Bearbeitungsfunktionen entfernen. Zur Kontolöschung öffnest du aus dem Android-Profil die Kontoverwaltung im Browser. Dort wählst du unter **Einstellungen → Konto** die Option **Konto löschen** und bestätigst mit deinem aktuellen Passwort. Dadurch werden das Konto und die zugehörigen Sammlungsdaten aus der aktiven Datenbank gelöscht. Das letzte Administratorkonto ist technisch vor versehentlicher Löschung geschützt.

Je nach Serverbetrieb können ältere Kopien bis zur regulären Löschung in Sicherungen verbleiben. Für lokal gespeicherte Kopien kannst du zusätzlich die App-Daten in den Android-Einstellungen löschen.

Der Betreiber gibt die Aufbewahrungsfristen oder die Kriterien dafür an, insbesondere für Protokolle, Backups und offene Registrierungsanfragen.

### Deine Rechte

Soweit die DSGVO anwendbar ist, hast du nach Maßgabe der gesetzlichen Voraussetzungen das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung und Datenübertragbarkeit. Einer Verarbeitung auf Grundlage berechtigter Interessen kannst du unter den Voraussetzungen von Art. 21 DSGVO widersprechen. Eine erteilte Einwilligung kannst du mit Wirkung für die Zukunft widerrufen. Du kannst deine Rechte beim Betreiber deiner Instanz geltend machen und dich bei einer Datenschutzaufsichtsbehörde beschweren. [DSGVO, insbesondere Art. 12–22 und 77](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX%3A32016R0679)
