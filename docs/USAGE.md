# 📖 Nutzungsanleitung

## Schnellstart

```bash
python run.py
```

Das Programm führt dich durch alle Schritte. Du kannst jederzeit mit `Strg+C` abbrechen.

---

## Der Workflow im Detail

### Schritt 1 — Profil wählen

Beim Start zeigt der Agent alle verfügbaren Unternehmensprofile aus `config/profiles/`. Wähle z.B. **Sterilvision**.

### Schritt 2 — Zielgruppe definieren

Du kannst aus den im Profil hinterlegten Zielgruppen wählen (z.B. *QM-Leiter*, *AEMP-Stationen*, *Krankenhauseinkauf*, *Banken*) **oder** eine eigene frei eingeben:

```
Zielgruppe: QM-Leiter in Universitätskliniken in Süddeutschland
Herausforderungen: MDR-Übergangsfristen, Personalmangel, Audits
```

Eigene Zielgruppen werden für die Generierung sofort genutzt — ohne Konfigurationsdatei zu ändern.

### Schritt 3 — Anzahl

Wie viele E-Mails sollen erzeugt werden? (z.B. `10`)

### Schritt 4 — Sprachstil

Wähle aus den vordefinierten Stilen. Wenn die Zielgruppe eine Empfehlung hat, wird sie mit ⭐ markiert.

| Stil           | Wann?                                                  |
| -------------- | ------------------------------------------------------ |
| `formal`       | Banken, Behörden, Erstkontakt zu Großunternehmen       |
| `professional` | Standard B2B                                           |
| `friendly`     | Networking, Follow-ups                                 |
| `direct`       | Geschäftsführung, Entscheider mit wenig Zeit           |
| `technical`    | QM, AEMP, technische Ansprechpartner                   |
| `consultative` | Wenn Lösung & Beratung im Vordergrund                  |

### Schritt 5 — Sprache

Standard: Deutsch. Auch Englisch / Französisch / Spanisch verfügbar.

### Schritt 6 — Empfänger

Zwei Wege:

**A) Aus CSV laden**
Dateipfad eingeben. Format:
```csv
email,name,organization
qm@klinikum-x.de,Dr. Schmidt,Klinikum X
einkauf@klinik-y.de,,Klinik Y
```

**B) Manuell eintippen**
Empfänger einer nach dem anderen — Name und Organisation sind optional.

### Schritt 7 — Call-to-Action

Du kannst die im Profil hinterlegte Handlungsaufforderung übernehmen oder anpassen.

### Schritt 8 — Generierung

Die KI erzeugt für jeden Empfänger eine **individuelle** E-Mail (kein Template-Spam).

### Schritt 9 — Review

Pro E-Mail kannst du:
- ✓ **Freigeben** — wird versendet
- ✏️ **Bearbeiten** — Betreff/Body anpassen
- ✗ **Ablehnen** — wird nicht versendet
- ⚡ **Alle restlichen freigeben** — Schnellfreigabe
- ⏹ **Abbrechen** — Review beenden

### Schritt 10 — Versand

Bestätigen und der Agent versendet alle freigegebenen E-Mails mit Anti-Spam-Verzögerung. Jeder Versand wird im Log dokumentiert.

---

## Beispiel-Sessions

### Beispiel 1: 5 E-Mails an QM-Leiter

```
Profil:        SterilVision
Zielgruppe:    QM-Leiter (vordefiniert)
Anzahl:        5
Stil:          ⭐ Technisch
Sprache:       de
Empfänger:     5 manuell eingegeben
CTA:           "Hätten Sie Interesse an einem 15-minütigen Gespräch…"
```

### Beispiel 2: Akquise bei Banken

```
Profil:        SterilVision
Zielgruppe:    Banken (vordefiniert)
Anzahl:        3
Stil:          ⭐ Formal
Sprache:       de
Empfänger:     CSV-Datei
```

### Beispiel 3: Eigene Zielgruppe

```
Profil:        SterilVision
Zielgruppe:    [eigene] "Hygienebeauftragte in Pflegeheimen"
                Herausforderungen: Heimaufsicht, Schulungspflicht, MRSA-Prävention
Anzahl:        8
Stil:          Beratend
Sprache:       de
```

---

## Trockenlauf

In `.env`: `DRY_RUN=true` setzen — der Agent generiert E-Mails und führt das Review durch, **versendet aber nichts**. Ideal zum Testen neuer Profile oder Stile.

---

## Logs ansehen

```bash
# Alle Aktivitäten:
cat logs/agent_2026-05-01.log

# Nur Versand-Journal (JSON-Lines):
cat logs/sent_2026-05.jsonl
```

---

## Tipps für hohe Antwortquoten

1. **Personalisierung** — Name und Organisation in der CSV macht die KI deutlich treffsicherer
2. **Spezifische Zielgruppe** — "QM-Leiter in Krankenhäusern in NRW" schlägt "QM-Leute"
3. **Konkrete Pain-Points** — je präziser, desto relevanter die E-Mail
4. **Stil zur Empfänger-Persona passen** — Banken anders als AEMP-Personal
5. **Versand-Timing** — Dienstag bis Donnerstag, vormittags
6. **Trockenlauf machen** — vor Massenversand 1-2 Probemails an dich selbst senden

---

## DSGVO-Hinweis

Stelle sicher, dass für jede Kontaktaufnahme eine **rechtliche Grundlage** besteht (Art. 6 DSGVO):

- Berechtigtes Interesse (B2B, fachliche Kontaktaufnahme zu beruflicher Funktion)
- Bestehende Geschäftsbeziehung
- Einwilligung

Im Zweifel rechtliche Beratung einholen.
