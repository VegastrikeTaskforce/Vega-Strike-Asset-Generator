# Vega-Strike-Asset-Generator

1. Was könnte der Generator übernehmen?
Sternensysteme
Planeten, Monde, Umlaufbahnen, Asteroidengürtel, Sonnen und Sprungpunkte.
Raumschiffe
Schiffsklassen, Rumpfformen, Größen, Antriebe, Waffenpositionen und Ausstattungsvarianten.
Stationen und Gebäude
Raumstationen, Werften, Handelszentren, Industrieanlagen und planetare Einrichtungen.
Planeten und Landschaften
Oberflächen, Klimazonen, Vegetation, Städte und Rohstoffvorkommen.
Objekte und Ausstattungen

Qualitätskontrolle Python-Skripte
Spielintegration Vega-Strike-Dateiformate
Ein wichtiger Punkt: Wir müssen die bestehenden Vega-Strike-Formate berücksichtigen. Ein schönes Modell allein reicht nicht. Es muss auch mit der Engine funktionieren.

Damit hätten wir später auch ein Werkzeug, mit dem die Community Designs überprüfen und ergänzen kann.
Der erste konkrete Entwicklungsschritt
Ich würde noch keinen Generator programmieren.
Zuerst brauchen wir einen Asset-Scanner für das vorhandene Vega-Strike-Repository.
Er soll:
Das Repository rekursiv durchsuchen.
Alle relevanten Modell-, Textur-, Konfigurations- und Audiodateien erfassen.
Dateiformate und Verzeichnisstrukturen erkennen.
Zusammengehörige Dateien identifizieren.
Einen strukturierten JSON-Bestand erzeugen.
Einen Bericht über den vorhandenen Asset-Bestand erstellen.
Damit haben wir eine belastbare Grundlage für alle weiteren Arbeiten.
Und wichtig: Wir verändern zunächst keine einzige Originaldatei. Die gesamte Analyse erfolgt lesend und die Ergebnisse landen in einem separaten Arbeitsverzeichnis.

1.1 Ein besonders interessanter Ansatz: Designregeln statt Einzelmodelle

Beispiel Schiffsgenerator:
Wir definieren einmal eine Designfamilie:
Fraktionszugehörigkeit
Schiffsklasse
Größenbereich
Rumpfform
Antriebsanordnung
Waffenpositionen
Material und Farbgebung

Der Generator erstellt daraus beispielsweise 30 unterschiedliche Frachter einer Fraktion.
Dabei sehen die Schiffe verwandt aus, unterscheiden sich aber in ihren konkreten Formen und Ausstattungen.
Das Gleiche wäre für Raumstationen, Werften und Industrieanlagen möglich.

1.2 Meine Empfehlung für unser Projekt
Ich würde ein separates Python-Projekt namens VS-Design-Generator anlegen.
Nicht direkt in der Engine programmieren, sondern zunächst unabhängig entwickeln und die Ergebnisse anschließend in Vega Strike übernehmen.
Eine wichtige Frage zur Ausrichtung:
Soll der Generator ausschließlich bestehende Vega-Strike-Assets erweitern und variieren, oder sollen wir damit auch vollständig neue Designs erzeugen, die es im ursprünglichen Vega Strike noch gar nicht gibt?
Ich würde Letzteres bevorzugen. Damit könnten wir langfristig einen erheblichen Teil der Designarbeit automatisieren.

2. Bestandsaufnahme – Was existiert bereits?
Zunächst analysieren wir das komplette vorhandene Asset-Verzeichnis.
Dabei erfassen wir beispielsweise:
Kategorie Zu erfassende Informationen
Raumschiffe Modelle, Klassen, Fraktionen, Größen
Raumstationen Typen, Bauformen, Funktionen
Planeten Modelle, Oberflächen, Texturen
Gebäude Gebäudetypen, industrielle Nutzung
Objekte Container, Trümmer, Asteroiden
Texturen Materialien, Farben, Oberflächen
Effekte Triebwerke, Explosionen, Beleuchtung
Das soll möglichst automatisiert geschehen.

Merkmal Beschreibung
Objekt-ID ship_001
Kategorie Raumschiff
Klasse Frachter
Rumpfform Langgestreckt
Antriebe Heckseitig
Tragflächen Seitlich
Bewaffnung Optional
Materialien Metall / Verbundwerkstoff
Fraktion Aus Bestandsdaten
Illustratives Beispiel, noch keine Analyse eines konkreten Vega-Strike-Modells.
Wichtig: Wir unterscheiden zwischen tatsächlich aus Dateien auslesbaren Eigenschaften und Eigenschaften, die eine visuelle Analyse erfordern.

3. Design- und Technikregeln ableiten
Jetzt wird es interessant.
Wir vergleichen die vorhandenen Objekte miteinander und suchen nach wiederkehrenden Mustern.
Beispiele:
Welche Rumpfformen verwendet eine Fraktion?
Welche Größenverhältnisse gibt es zwischen Jägern und Frachtern?
Wo befinden sich typischerweise Antriebe?
Welche Materialien und Farbpaletten werden verwendet?
Welche technischen Komponenten sind bestimmten Schiffsklassen zugeordnet?
Welche Eigenschaften unterscheiden zivile und militärische Schiffe?
Daraus entsteht ein Regelwerk.
Dieses Regelwerk soll nicht auf Vermutungen basieren, sondern auf den tatsächlich vorhandenen Designs.


4. Regelanalyse
Ermittelt Design- und Technikstandards

5. Designgenerator
Erzeugt regelkonforme Varianten vorhandener Designs

6. Vega-Strike-Export
Kompatible Assets und Konfigurationen
Ein zusätzlicher Gedanke: Designkatalog
Ich würde parallel einen visuellen Katalog aufbauen.
Für jedes vorhandene Objekt:
Vorschaubild
Originaldateiname
Kategorie und Unterkategorie
Technische Eigenschaften
Zugehörige Texturen
Abhängigkeiten
Erkannte Designregeln
Damit hätten wir später auch ein Werkzeug, mit dem die Community Designs überprüfen und ergänzen kann.

***************************************************
1. Handarbeit

2. AssetScanner und visueller Katalog
Repo 

Mein Vorschlag für die weitere Untersuchung: Wir analysieren zuerst die tatsächlichen Verzeichnisse und ihre Dateien, erstellen eine vollständige Bestandsliste und gruppieren anschließend die vorhandenen Gestaltungselemente nach ihrer Funktion im Spiel.
Erst danach legen wir fest, welche Arbeiten sich automatisieren lassen.
Die beiden wichtigen Repositories:
Assets-Production
Assets-Masters

3. 

4.

5.

vega-strike-cloudflare-api

vega-strike-cloudflare-api/
├── src/
│   └── index.js
├── test/
├── package.json
├── wrangler.toml
└── README.md

Bei Cloudflare Dashboard anmelden.
Links auf Workers & Pages gehen.
Create application auswählen.
Create Worker auswählen.
Einen Namen vergeben.
Worker erstellen und anschließend über die URL testen.
Dein erster Endpunkt könnte beispielsweise so aussehen:
https://meine-api.mein-account.workers.dev
Meine Empfehlung für deine Infrastruktur
Ich würde zunächst nichts an deinem bestehenden Server verändern.
Du hast bereits deine Python-FastAPI-Infrastruktur. Deshalb würde ich zwei Möglichkeiten getrennt betrachten:
Cloudflare Worker als API: Kleine Funktionen direkt bei Cloudflare betreiben.
Cloudflare Worker als Proxy: Anfragen entgegennehmen, prüfen und an deine vorhandene Python-API weiterleiten.
Später kannst du D1 für kleine SQL-Datenbanken und R2 für Dateien ergänzen.

vega-strike-asset-generator

Aufgabe des Repositories zunächst:
Vorhandene Vega-Strike-Repositories analysieren.
Assets inventarisieren.
Dateiformate und Abhängigkeiten erkennen.
Beschreibungen der vorhandenen Gestaltungselemente erstellen.
Daraus später Design- und Technikregeln ableiten.
Technisch:
Python 3
Git
JSON für Inventar und Metadaten
Blender-Anbindung gegebenenfalls später
Docker optional für eine reproduzierbare Entwicklungsumgebung.
Wichtig: Das neue Repository arbeitet zunächst ausschließlich lesend auf den vorhandenen Vega-Strike-Dateien.