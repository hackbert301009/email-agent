# 📧 SterilVision Email Agent

> KI-gestützter E-Mail-Agent zur Akquise neuer Kunden – konfigurierbar, mehrsprachig, mit Review-Funktion.

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-production--ready-success.svg)]()

---

## 🎯 Was kann das Tool?

Ein modularer E-Mail-Agent, der individuell formulierte Akquise-E-Mails generiert und versendet. Du gibst die Zielgruppe, Anzahl und den gewünschten Sprachstil vor – die KI erledigt den Rest.

**Workflow:**

```
Input → KI-Generierung → Review-Phase → Versand → Logging
```

**Features:**

- 🎯 **Freie Zielgruppen-Definition** – QM-Leiter, AEMP-Stationen, Krankenhäuser, Banken oder beliebige eigene Eingaben
- 🤖 **KI-gestützte Personalisierung** – jede E-Mail wird individuell formuliert (keine Templates)
- 🎨 **Sprachstile umschaltbar** – formal, professionell, freundlich, direkt, technisch, beratend
- 🌍 **Mehrsprachig** – Deutsch, Englisch, weitere konfigurierbar
- ✅ **Review vor Versand** – jede E-Mail kann angesehen, bearbeitet, abgelehnt oder freigegeben werden
- 🔌 **Multi-Provider** – Groq (kostenlos), Anthropic Claude, OpenAI – per Config umschaltbar
- 🧩 **Wiederverwendbar** – Profile-System erlaubt Nutzung für SterilVision *und* andere Unternehmen
- 📝 **Logging** – jede gesendete E-Mail wird dokumentiert
- 🔒 **Sicher** – API-Keys und Zugangsdaten in `.env`, niemals im Code

---

## 📁 Projektstruktur

```
email-agent/
├── README.md                  # Diese Datei
├── requirements.txt           # Python-Abhängigkeiten
├── .env.example               # Vorlage für API-Keys/Zugangsdaten
├── .gitignore
├── run.py                     # Haupt-Einstiegspunkt (CLI)
│
├── src/
│   ├── __init__.py
│   ├── agent.py               # Orchestrierung des gesamten Workflows
│   ├── ai_provider.py         # KI-API-Abstraktion (Groq/Anthropic/OpenAI)
│   ├── email_generator.py     # E-Mail-Generierung mit der KI
│   ├── email_sender.py        # SMTP-Versand
│   ├── reviewer.py            # Interaktive Review-Phase
│   ├── style_manager.py       # Sprachstil-Verwaltung
│   └── utils.py               # Helfer (Logging, Validierung)
│
├── config/
│   ├── settings.py            # Globale Einstellungen
│   ├── styles.json            # Definierte Sprachstile
│   └── profiles/              # Unternehmensprofile (wiederverwendbar)
│       ├── sterilvision.json  # SterilVision-Profil (vorkonfiguriert)
│       └── _template.json     # Vorlage für neue Profile
│
├── templates/
│   └── prompt_template.md     # Master-Prompt für die KI
│
├── data/
│   └── recipients.csv.example # Beispiel-Empfängerliste
│
├── logs/                      # Versand-Logs (auto-generiert)
│
├── tests/
│   └── test_basic.py          # Grundlegende Tests
│
└── docs/
    ├── SETUP.md               # Detaillierte Installationsanleitung
    └── USAGE.md               # Nutzungsanleitung mit Beispielen
```

---

## 🚀 Schnellstart

### 1. Installation

```bash
# Abhängigkeiten installieren
pip install -r requirements.txt

# Konfiguration anlegen
cp .env.example .env
```

### 2. API-Key besorgen (kostenlos)

**Empfohlen: Groq** (kostenlos, sehr schnell, sehr großzügig)

1. Auf [console.groq.com](https://console.groq.com) registrieren
2. Unter "API Keys" einen Key erstellen
3. In `.env` eintragen: `GROQ_API_KEY=gsk_...`

### 3. SMTP-Zugangsdaten eintragen

In `.env`:
```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=deine.adresse@example.com
SMTP_PASSWORD=app_password_hier
SENDER_NAME=Dein Name
```

> 💡 Bei Gmail: App-Passwort verwenden, nicht das normale Passwort. Anleitung: [support.google.com/accounts/answer/185833](https://support.google.com/accounts/answer/185833)

### 4. Starten

```bash
python run.py
```

Das Programm fragt dich interaktiv:

1. **Profil** wählen (z.B. SterilVision)
2. **Zielgruppe** beschreiben (z.B. "QM-Leiter in Krankenhäusern in Norddeutschland")
3. **Anzahl** der E-Mails
4. **Sprachstil** auswählen
5. **Empfängerliste** angeben (CSV oder direkt eintippen)
6. **Review** jeder generierten E-Mail
7. **Versand** der freigegebenen E-Mails

---

## 🎨 Sprachstile

Vordefinierte Stile (in `config/styles.json` erweiterbar):

| Stil            | Wann nutzen                                    |
| --------------- | ---------------------------------------------- |
| `formal`        | Erstkontakt zu Behörden, Banken, Großkunden    |
| `professional`  | Standard-Akquise im B2B-Bereich                |
| `friendly`      | Zweitkontakt, Follow-ups, Networking           |
| `direct`        | Entscheider, die Klartext schätzen             |
| `technical`     | QM-Leiter, AEMP, technische Ansprechpartner    |
| `consultative`  | Wenn Beratung & Lösung im Vordergrund stehen   |

Eigene Stile lassen sich beliebig hinzufügen.

---

## 🔁 Mehrere Unternehmen / Profile

Das Tool ist **global einsetzbar**. Jedes Unternehmen bekommt ein eigenes Profil unter `config/profiles/`:

```bash
# Neues Profil erstellen
cp config/profiles/_template.json config/profiles/dein_unternehmen.json
# Datei bearbeiten – fertig.
```

Beim Start wählst du das Profil aus.

---

## 🧪 Tests

```bash
python -m pytest tests/
```

---

## 🔒 Sicherheitshinweise

- **`.env`** niemals committen – steht bereits in `.gitignore`
- **Empfängerlisten** unter `data/` werden ebenfalls nicht versioniert
- **DSGVO**: Stelle sicher, dass du eine rechtliche Grundlage für die Kontaktaufnahme hast (berechtigtes Interesse, vorhandene Geschäftsbeziehung, Einwilligung)
- **Spam vermeiden**: Das Tool versendet mit Verzögerung zwischen E-Mails (`SEND_DELAY_SECONDS` in `.env`)

---

## 📚 Weiterführende Doku

- [Installation im Detail](docs/SETUP.md)
- [Nutzung mit Beispielen](docs/USAGE.md)

---

## 📝 Lizenz

MIT – frei nutzbar, modifizierbar, kommerziell einsetzbar.

---

**Entwickelt für SterilVision** · Wiederverwendbar für jedes Unternehmen.
