# Deckel auf – Videobaukasten

Deutsche 3D-Erklärfolgen (Alltagstechnik), 1920×1080, 24 fps, 8–10 min, dazu je 2 Shorts 1080×1920. Folge 1 (Zapfpistole) liegt vollständig als Code-Beispiel bei, ihre Bilder und Tonaufnahmen nicht.

## Dateien
- `stil-folge1.jpg`, `stil-shorts.jpg`, `stil-thumbnail.jpg` – so soll es aussehen. Zuerst ansehen.
- `txt.py` – Sprechertext in 10 Kapiteln. Länge, Ton und Aufbau sind das Vorbild.
- `model.py` – Geometrie-Helfer (`half_shell`, `half_solid`, `catmull`, `rod`, `box`, `sphere`, `mat`) und das Pistolenmodell. Helfer übernehmen, Modell je Folge neu bauen.
- `stage.py` – Licht, Kamera, Render-Einstellungen, `run()` mit `prev` (3 Vorschaubilder je Einstellung), `shot`, `still`.
- `noz.py`, `sets.py`, `zapf_szene_aussen.py` – Einstellungen der Folge 1 (Beispiele für bewegte Einstellungen und Standbilder; `sets.py` enthält auch das Regal und den Wasserkocher).
- `eng.py` – Bildmischung (Zoomfahrt, Schilder, Texte). `edit.py` – Zeitleiste, Pausen, Vollbild-Grafiken. `edl.py` – Schnittliste.
- `audio.py` – Stimme, Effekte, Musik → `mix.wav`, dazu `stems.npz` für die Shorts.
- `w.py` – Wortzeiten mit faster-whisper (im Ordner `v/` starten, `initial_prompt` anpassen). `srt.py` – Untertitel (Dateiname am Ende anpassen).
- `shorts.py` + `kurz.py` – Shorts aus der fertigen Zeitleiste, ohne neue Stimme und ohne neues 3D-Rendern.

## Technik
- `pip install --break-system-packages bpy faster-whisper opencv-python-headless` (Blender als Python-Modul, getestet mit 5.3.1 und Python 3.13). Schrift Poppins unter `/usr/share/fonts/truetype/google-fonts/`.
- Rendern: Cycles auf 2 CPU-Kernen, 1280×720, 5 Abtastungen + Entrauschen, rund 4,5 s je Bild. Budget je Folge: höchstens ca. 2.200 neue Bilder (knapp 3 Stunden) plus ca. 15 Standbilder in 2304×1296. Kurze Schleifen (3–8 s) und Zoomfahrten über Standbilder füllen 8 Minuten.
- Nur eine große Aufgabe gleichzeitig, im Hintergrund starten, Fortschritt prüfen. `shot` überspringt fertige Bilder und kann nach Abbruch einfach neu gestartet werden.
- Schnittflächen mit kleinem y-Abstand bauen, sonst flimmern sie. Nichts schweben lassen.

## Stilregeln
- Orange = das entscheidende Teil, sonst nichts. Alles andere grau/dunkel, Flüssigkeit türkis. Dunkler Hintergrund.
- Spruch „Deckel auf!“ bei ca. 0:30 mit dem Blick ins Innere. Am Ende kommt das „Teil der Folge“ ins Regal, dann der Ausblick auf die nächste Folge.
- Ablauf: Alltagssituation (0:00–0:30), Deckel auf (–1:15), Normalbetrieb (–5:00), was schiefgeht (–8:00), Merksatz, Regal, Ausblick.
- Schilder kurz (1–3 Wörter), nie über dem wichtigen Teil, Anker genau auf dem Teil.
- Kein Nachbau fremder Videos, keine Marken, keine Logos.

## Shorts (`kurz.py`)
`spans` = Abschnitte (Kapitel, von, bis) in Sekunden der Stimmdatei, `crop` = (Kapitel, von, bis, Mitte 0–1, Breite in Pixeln von 1920), `extra` = zusätzliche Einblendungen, `ohne` = Schilder der Folge ausblenden. Dann `python3 audio.py`, `python3 shorts.py info`, `still a`, `enc a datei.mp4`. 40–58 s, jeder Short muss ohne die Folge verständlich sein. Bei `enc` nur einen Dateinamen ohne Ordner angeben.
