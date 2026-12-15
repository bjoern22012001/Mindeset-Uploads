# Kalle kassiert – Videobaukasten

Deutsche animierte Geld-Geschichten, 1080×1920, 30 fps, 64–75 s. Folge 1 (Gutscheine) liegt vollständig als Beispiel bei.

## Dateien
- `lib.py` – Zeichenfunktionen (cairo): `figure` (Kalle, IK-Arme/Beine, Gesichter smile/grin/wow/shock/smirk/evil/wink/flat/sad/sleep), `voucher`, `note`, `coin`, `cup`, `pill`, `text`, `glow`, `snow`, `pop`/`ease`/`out`. Nicht verändern, nur ergänzen.
- `scenes.py` – Szenen der Folge, `SC=[(Startzeit, Funktion)]`, `DUR`. Wiederverwendbar: `cafe`, `window`, `lamp`, `shelf`, `counter`, `register`, `street`, `facade`, `cal`, `table`, `bill`, `trick`, `guest`, `walk`, `dark`. Für jede Folge neue Szenenfunktionen schreiben, Figuren und Stil behalten.
- `render.py` – Untertitel aus `words.json`; `M` ordnet Zahlwörter Ziffern zu (je Folge ergänzen). `python3 render.py still out.jpg 0 3.5 …` = Kontaktbogen, `python3 render.py seg A B teil.mp4` = Bildbereich rendern.
- `audio.py` – Stimme + synthetische Musik + Effekte → `mix.wav`. `D` = Videolänge. Alle Effektzeiten an die neue Folge anpassen.
- `thumb.py` – Titelbild. `profil.py` – Profilbild.
- `stil-referenz.jpg` – so soll es aussehen.

## Stilregeln
- Kalle (verbindlich, Wiedererkennung): Kopf = rote Registrierkasse mit mintgrünen LED-Augen, Tasten als Zähnen (eine golden), Kassenbon als Tolle und Kurbel rechts; weißer Körper, goldene Krawatte, rote Hände und Schuhe. `figure(...)` zeichnet ihn automatisch (`tie=True`). Gesicht `evil` = Euro-Augen, höchstens 2–3-mal pro Folge als Pointe einsetzen. Aussehen nie verändern.
- Kalles Kopf ist breit und hoch: Oberkante der Tolle = Fuß-y − 660 × Größe, Kopfbreite ca. 300 × Größe inkl. Kurbel. Genug Abstand zu Titeln, Lampen und Bildrand lassen.
- Kassen als Requisiten blau zeichnen (`register`), damit sie nicht mit Kalle verwechselt werden.
- Andere Personen: `guest(...)`, farbig, runder Kopf, ohne Krawatte. Keine bekannten Figuren, Marken oder Logos.
- Boden bei y=1270, Untertitel bei y≈1462, unter y≈1550 nichts Wichtiges (TikTok-Oberfläche). Schrift: Anton (Titel), Poppins Bold (Untertitel).
- `legs=False`, wenn Kalle hinter einem Tresen steht; Tresen danach zeichnen.
- Erstes Bild: Frage groß oben, Kalle mit dem Gegenstand, Bewegung sofort. Alle 3–4 s neue Szene (ca. 18–20).
- Große erfundene Zahlen: `pill(c,'Beispielrechnung',540,250)`.
- Kein Text über Gesichtern oder über anderem Text, keine Münzen/Scheine über wichtigen Zahlen.

## Ablauf
1. `pip install --break-system-packages cairocffi opencv-python-headless scipy`
2. Stimme erzeugen, als `voice.mp3` speichern; Transkript-Wortzeiten als `words.json` (`{"words":[{"text","start","end"}]}`).
3. Szenen schreiben, Szenenwechsel an Satzanfängen, Einblendungen auf das gesprochene Wort legen.
4. Kontaktbögen von allen Szenen ansehen, Fehler beheben.
5. Zwei Hälften parallel mit `seg` rendern (2 Kerne), mit concat `-c copy` verbinden, Ton mit `loudnorm=I=-14:TP=-1.5`, AAC 192k, 48 kHz, `+faststart`.
6. Länge (über 61 s), Ton- und Bildlänge und 8 Standbilder prüfen.
