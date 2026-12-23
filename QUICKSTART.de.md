[Windows · Deutsch](docs/de.md)

[**Mit KI installieren**](https://aihub.centurymin.com/de/#agent-install)

> Installiere AI Hub Community auf diesem PC nach der Anleitung unter https://aihub.centurymin.com/ai-install.md. Prüfe den Download und behalte meine Daten und Einstellungen bei. Hilf mir bei der Projektauswahl, verbinde diesen Client und prüfe die lokale MCP-Übergabe.

Für die erste Version ist Windows 11 x64 vorgesehen. Windows 10, Windows auf ARM, macOS, Linux und weitere Systeme sind ungeprüft. Keine Kompatibilitätsgarantie. Technischer Support ist nur für Windows 11 x64 geplant.

[**Für Windows herunterladen · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe)

**0.3.1** · AI Hub über das Startmenü öffnen. Zum Entfernen Einstellungen → Apps → Installierte Apps → AI Hub Community → Deinstallieren wählen. MyHub-Daten bleiben standardmäßig erhalten.

Ab Version 0.2.7 öffnet sich AI Hub unter Windows in einem eigenen Fenster. Mit × beenden Sie die App. Bei einem Update können Sie es sofort installieren und neu starten oder die Installation verschieben.

**[Cloud-Kopien öffnen ↗](https://aihub.centurymin.com/billing/cloud)** · Lesen Sie die letzte Übergabe auf dem Smartphone, auch wenn der PC ausgeschaltet ist. Community umfasst ein Projekt, Pro bis zu zehn.

Wählen Sie in der Windows-App unter Web und Mobilgeräte Notizen, Entscheidungen und den nächsten Schritt aus. Prüfen Sie die Auswahl, melden Sie sich mit Google an und geben Sie den Einmalcode zum Senden in der App ein. Verwenden Sie auf dem Smartphone dasselbe Konto.

Bei 0.2.3 oder 0.2.4 schließen Sie AI Hub und aktualisieren Sie einmal im selben Ordner. Ab 0.2.5 prüft die Windows-App beim Start einmal täglich auf signierte Updates von GitHub. Öffnen Sie Pro in der App und lassen Sie den Tab geöffnet. Nach der Zahlungsbestätigung startet Pro automatisch.

Die Ersteinrichtung lädt Python und Pakete von NuGet und PyPI und benötigt Internet. Danach läuft Community offline ohne Konto.

CLI · Python 3.12

# Erste Schritte mit AI Hub Community

[English](README.md) · [한국어](QUICKSTART.ko.md) · [日本語](QUICKSTART.ja.md) · [简体中文](QUICKSTART.zh-CN.md) · [Español](QUICKSTART.es.md) · [Português (Brasil)](QUICKSTART.pt-BR.md) · [Français](QUICKSTART.fr.md) · [Deutsch](QUICKSTART.de.md)

Ein KI-Assistent meldet, dass das Deployment abgeschlossen ist. Der Wiederherstellungstest steht aber noch aus. In diesem Beispiel **verschiebst du die Freigabe** und prüfst, welche Informationen beim nächsten Assistenten ankommen.

Du brauchst Windows x64 und Python 3.12. Entpacke den Quellcode in einen neuen Ordner mit Schreibzugriff. Öffne PowerShell in dem Ordner, der `demo.py` enthält. Bei der Installation werden bei Bedarf Pakete heruntergeladen. Anschließend läuft das Beispiel offline und ohne Konto bei einem KI-Anbieter.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps .
.\.venv\Scripts\python.exe -I -X utf8 demo.py
```

## Vorschlag im Terminal bestätigen

1. `Review reason:` — Lies den Vorschlag. Wenn du zustimmst, gib eine Begründung ein, etwa `Der Wiederherstellungstest steht noch aus.`, und drücke die Eingabetaste.
2. `Type project ID to confirm:` — Gib `atlas` ein und drücke die Eingabetaste. Vor der Bestätigung kannst du mit Ctrl+C abbrechen.

Ein neuer Prozess liest die bestätigte Entscheidung. Die folgenden zwei Zeilen zeigen, dass die Freigabe verschoben wurde und als Nächstes die Wiederherstellung getestet werden soll.

```text
Approved decision: Hold the release
Next action: Run the recovery test
```

Die Demo führt kein echtes Deployment aus. Bei jedem Durchlauf entsteht ein neuer Ordner mit dem Präfix `handoff-`. Die in der letzten Zeile genannte JSON-Datei enthält nur ein Projekt. Für die Wiederherstellung aller Projekte brauchst du eine vollständige Sicherung.

[MCP-Verbindung, Sicherung und Wiederherstellung (Englisch)](OPERATIONS.md)
