# 💾 Chat-Backup – KI-Chats mit einem Klick sichern

Sichert den gerade offenen Chat von **ChatGPT, Claude, Copilot, Gemini und Grok** als
Markdown (.md), HTML und JSON. Alles läuft lokal in deinem Browser: keine Server,
keine Kosten, keine Zugangsdaten.

## Installieren (einmalig, ca. 2 Minuten)

1. Diesen Ordner `chat-backup-extension` auf deinen Rechner laden (bei GitHub: *Code → Download ZIP*, dann entpacken).
2. In Chrome oder Edge die Adresse `chrome://extensions` (Edge: `edge://extensions`) öffnen.
3. Oben rechts **Entwicklermodus** einschalten.
4. **„Entpackte Erweiterung laden“** klicken und den Ordner `chat-backup-extension` wählen.
5. Das Puzzle-Symbol in der Browserleiste öffnen und das Tool anheften 📌.

## Benutzen

1. Den Chat in einem Tab öffnen (z. B. claude.ai, grok.com, copilot.microsoft.com).
2. Auf das Tool-Symbol klicken, **„Alles sichern“** drücken.
3. Die Dateien landen im Download-Ordner, benannt nach `anbieter_titel_datum`.

Tipp: Bei sehr langen Chats den Haken „erst ganz nach oben laden“ gesetzt lassen.
Das Tool scrollt dann automatisch hoch, damit auch alte Nachrichten mitgesichert werden.

## Gut zu wissen

- **Die Seiten ändern ihr Layout öfter.** Wenn ein Anbieter etwas umbaut, meldet das Tool
  „Layout hat sich vermutlich geändert“ und sichert trotzdem den gesamten Seitentext.
  Dann Claude bitten, die Liste `SITES` in `extractor.js` anzupassen.
- **Ein Chat pro Klick.** Für *alle* Chats auf einmal sind die offiziellen Exporte besser:
  - Claude: Einstellungen → Datenschutz → „Daten exportieren“ (kommt per E-Mail)
  - ChatGPT: Einstellungen → Datenverwaltung → „Daten exportieren“
  - Gemini: [takeout.google.com](https://takeout.google.com) → „Meine Aktivitäten“ / Gemini-Apps
  - Grok und Copilot bieten (Stand heute) keinen vollständigen Export, hier hilft dieses Tool.
- Bilder werden als Link gesichert, nicht als Datei.
- Andere Seiten (z. B. Perplexity): Es wird der Seitentext gesichert. Für feste Unterstützung
  einen Eintrag in `SITES` ergänzen.
- Datenschutz: Das Tool sendet nichts ins Netz. Es liest nur den Tab, auf den du klickst.

## Backup-Routine (empfohlen)

Einmal pro Woche wichtige Chats sichern und die Dateien in einen Cloud-Ordner legen
(Google Drive, Nextcloud o. Ä.). Dann hast du auch bei Kontoverlust eine Kopie.
