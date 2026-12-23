# AI Hub Community · Deutsch

[**Mit KI installieren**](https://aihub.centurymin.com/de/#agent-install)

> Installiere AI Hub Community auf diesem PC nach der Anleitung unter https://aihub.centurymin.com/ai-install.md. Prüfe den Download und behalte meine Daten und Einstellungen bei. Hilf mir bei der Projektauswahl, verbinde diesen Client und prüfe die lokale MCP-Übergabe.

[**Für Windows herunterladen · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe) · [**Mit dem Quellcode starten**](../QUICKSTART.de.md)

**0.3.1** · AI Hub über das Startmenü öffnen. Zum Entfernen Einstellungen → Apps → Installierte Apps → AI Hub Community → Deinstallieren wählen. MyHub-Daten bleiben standardmäßig erhalten.

Ab Version 0.2.7 öffnet sich AI Hub unter Windows in einem eigenen Fenster. Mit × beenden Sie die App. Bei einem Update können Sie es sofort installieren und neu starten oder die Installation verschieben.

**[Cloud-Kopien öffnen ↗](https://aihub.centurymin.com/billing/cloud)** · Lesen Sie die letzte Übergabe auf dem Smartphone, auch wenn der PC ausgeschaltet ist. Community umfasst ein Projekt, Pro bis zu zehn.

Wählen Sie in der Windows-App unter Web und Mobilgeräte Notizen, Entscheidungen und den nächsten Schritt aus. Prüfen Sie die Auswahl, melden Sie sich mit Google an und geben Sie den Einmalcode zum Senden in der App ein. Verwenden Sie auf dem Smartphone dasselbe Konto.

Bei 0.2.3 oder 0.2.4 schließen Sie AI Hub und aktualisieren Sie einmal im selben Ordner. Ab 0.2.5 prüft die Windows-App beim Start einmal täglich auf signierte Updates von GitHub. Öffnen Sie Pro in der App und lassen Sie den Tab geöffnet. Nach der Zahlungsbestätigung startet Pro automatisch.

SHA256SUMS gilt nur für die separate EXE-Datei. Prüfen Sie das Quellcode-ZIP mit der Prüfsumme, die dem Archiv separat beiliegt.

[English](en.md) · [한국어](ko.md) · [日本語](ja.md) · [简体中文](zh-CN.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Português do Brasil](pt-BR.md)

## Download und Voraussetzungen

Für die erste Version ist Windows 11 x64 vorgesehen. Windows 10, Windows auf ARM, macOS, Linux und weitere Systeme sind ungeprüft. Keine Kompatibilitätsgarantie. Technischer Support ist nur für Windows 11 x64 geplant.

### Für Windows herunterladen

`AIHub-Community.exe` · [EXE SHA-256](../SHA256SUMS) · ≥ 1 GiB · .NET Framework 4.8 · Edge / Chrome

Unsignierte Vorabversion. Prüfen Sie die Prüfsumme vor der Installation.

## Installation

Die Ersteinrichtung lädt Python und Pakete von NuGet und PyPI und benötigt Internet. Danach läuft Community offline ohne Konto. Wählen Sie einen privaten lokalen Ordner. Administratorrechte sind nicht nötig. Verknüpfungen sind optional.

**Installieren** → **AI Hub öffnen** → Neues Projekt → Erste Notiz → KI-Verbindungen

Installationsoptionen · Durchsuchen / Desktopverknüpfung · Einrichtung überspringen · Erste Schritte

![Installation](images/setup-de.png)

## Beispiel in fünf Minuten

**Beispiel öffnen** → **Prüfung** → **Genehmigen** / **Ablehnen**

Lesen Sie den Vorschlag, begründen und bestätigen Sie die Entscheidung. Prüfen Sie das Ergebnis auf der Startseite. Kein Konto erforderlich.

![Beispiel · Freigabe vorbereiten](images/home-de.png)

## KI verbinden · MCP

Installieren Sie den gewünschten Client separat. Öffnen Sie das Projektprofil und bitten Sie um eine Übergabe. Eigene Profile für dieses Projekt erstellen. Standardeinstellungen bleiben erhalten.

**KI-Verbindungen** → **Einrichten** → **Codex öffnen** / **Claude Code öffnen** → Frage kopieren → Erneut prüfen

Vorhandene CLI-Anmeldungen und Einstellungen können genutzt werden. Globale Einstellungen bleiben unverändert.

**Web und Mobilgeräte** · ChatGPT wird nicht automatisch verbunden. Sende unten ausgewählte Einträge und füge diese MCP-URL per OAuth in einer kompatiblen App hinzu. https://mcp.centurymin.com/mcp

Lokaler Test ohne Anmeldung. KI-Apps können Daten an Anbieter senden und Kosten verursachen.

## Sichern und wiederherstellen

**Sicherung und Wiederherstellung** → **Jetzt sichern** → **Als Kopie wiederherstellen**

Einträge, Entscheidungen und Prüfungen sichern. Wiederherstellung erstellt eine Kopie und behält das Original. Prüfen Sie, ob die Kopie aktiv ist. Starten Sie KI-Sitzungen mit dem passenden Profil neu. Bewahren Sie eine Sicherung geschützt auf einem anderen Laufwerk auf.

`MyHub/data` · `MyHub/recovered-*` · `MyHub/connections`

## Datenschutz

Daten liegen in MyHub. Keine Übermittlung von Nutzungsstatistiken. Prüfen Sie, was Sie mit KI-Apps teilen. Lokaler Test ohne Anmeldung. KI-Apps können Daten an Anbieter senden und Kosten verursachen.

## Häufige Fragen und Fehlerbehebung

Geht das offline? Ja. Bei Problemen alle Sitzungen schließen, Schreibrechte prüfen und denselben Pfad erneut verwenden. Vor Updates sichern.

- **Installieren oder reparieren** — Schreibrechte und Speicherplatz prüfen und erneut versuchen. MyHub behalten.
- **Unterbrochenes Update wiederherstellen** — Daten und Sicherungen in MyHub bleiben erhalten. Schließen Sie zuerst AI Hub und alle verbundenen Apps.
- **App entfernen** — AI Hub wird automatisch geschlossen. Einträge, Sicherungen und MCP-Einstellungen bleiben in MyHub. Das Abo läuft weiter.

Für die erste Version ist Windows 11 x64 vorgesehen. Windows 10, Windows auf ARM, macOS, Linux und weitere Systeme sind ungeprüft. Keine Kompatibilitätsgarantie. Technischer Support ist nur für Windows 11 x64 geplant.

## Versionshinweise · 0.2.5

Acht Sprachen, lokale Prüfung und eine Vorschau des Windows-Installationsprogramms.

Für die erste Version ist Windows 11 x64 vorgesehen. Windows 10, Windows auf ARM, macOS, Linux und weitere Systeme sind ungeprüft. Keine Kompatibilitätsgarantie. Technischer Support ist nur für Windows 11 x64 geplant.

[Offline-Wiederherstellung der installierten Version (Englisch)](../SUPPORT.md#windows-offline-recovery)

[Community / Pro](EDITIONS.md) · [CLI](../OPERATIONS.md)


### Cloud-Kopien öffnen · 0.2.6

Nur die Projekt-ID, die Version und die ausgewählten Texte werden manuell gesendet. Der Server kann sie entschlüsseln. Der Zugriff endet nach 30 Tagen. Abgelaufene Kopien werden alle 30 Minuten entfernt. Die verbundene KI kann bis zu sieben Tage nach Freigabe auch neue Kopien lesen. Ein Widerruf oder das Löschen einer Kopie ändert das lokale Projekt nicht. Senden Sie keine Geheimnisse.

MCP (OAuth) · https://mcp.centurymin.com/mcp · handoff / search
