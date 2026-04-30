# 🛠 Installation im Detail

## Voraussetzungen

- Python **3.10 oder höher**
- Ein E-Mail-Konto mit SMTP-Zugang (Gmail, Outlook, eigener Provider)
- Ein KI-API-Key (kostenlos bei Groq verfügbar)

---

## 1. Python-Umgebung einrichten

### Empfohlen: virtuelle Umgebung

```bash
cd email-agent
python -m venv venv

# Aktivieren:
# macOS/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

### Pakete installieren

```bash
pip install -r requirements.txt
```

---

## 2. KI-API-Key besorgen

### Option A — Groq (EMPFOHLEN, kostenlos)

1. Auf [console.groq.com](https://console.groq.com) registrieren (kostenlos)
2. Im Dashboard zu **API Keys** → **Create API Key**
3. Schlüssel kopieren (beginnt mit `gsk_…`)
4. In `.env` eintragen:
   ```
   GROQ_API_KEY=gsk_dein_key_hier
   AI_PROVIDER=groq
   ```

**Vorteile von Groq:**
- Komplett kostenlos im Free Tier
- Sehr schnelle Antwortzeiten
- Llama 3.3 70B (große, qualitativ hochwertige Modelle)

### Option B — Anthropic Claude

1. Auf [console.anthropic.com](https://console.anthropic.com) registrieren
2. API-Key erstellen
3. In `.env`:
   ```
   ANTHROPIC_API_KEY=sk-ant-…
   AI_PROVIDER=anthropic
   ```

### Option C — OpenAI

1. Auf [platform.openai.com](https://platform.openai.com) registrieren
2. API-Key erstellen
3. In `.env`:
   ```
   OPENAI_API_KEY=sk-…
   AI_PROVIDER=openai
   ```

---

## 3. SMTP einrichten

### Bei Gmail

Gmail benötigt ein **App-Passwort** (das normale Passwort funktioniert nicht):

1. Konto-Sicherheit öffnen: [myaccount.google.com/security](https://myaccount.google.com/security)
2. **2-Faktor-Authentifizierung** aktivieren (falls noch nicht)
3. **App-Passwörter** → Neues Passwort für "E-Mail-Agent" generieren
4. In `.env`:
   ```
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USER=deine.adresse@gmail.com
   SMTP_PASSWORD=app_passwort_16_zeichen
   SMTP_USE_TLS=true
   ```

### Bei Outlook / Microsoft 365

```
SMTP_HOST=smtp.office365.com
SMTP_PORT=587
SMTP_USER=deine.adresse@firma.de
SMTP_PASSWORD=dein_passwort
SMTP_USE_TLS=true
```

### Bei eigenem Provider

Provider-Doku konsultieren — meist `smtp.<provider>.de` mit Port 587 (STARTTLS) oder 465 (SSL).

---

## 4. Absender konfigurieren

In `.env`:
```
SENDER_NAME=Vor- Nachname
SENDER_EMAIL=deine.adresse@example.com
```

`SENDER_EMAIL` muss mit dem Postfach übereinstimmen, von dem versendet wird.

---

## 5. Erste Tests

### Trockenlauf (keine echten Mails)

In `.env` setzen:
```
DRY_RUN=true
```

Dann starten:
```bash
python run.py
```

Es werden E-Mails generiert, aber **nicht versendet** — perfekt zum Testen.

### Echter Versand

`DRY_RUN=false` setzen und an eine eigene Adresse zum Test senden.

---

## 6. Profile verwalten

Für jedes Unternehmen ein eigenes Profil:

```bash
cp config/profiles/_template.json config/profiles/mein_unternehmen.json
# Datei bearbeiten — fertig.
```

Beim nächsten Start steht das Profil automatisch zur Auswahl.

---

## Troubleshooting

| Fehler                              | Lösung                                              |
| ----------------------------------- | --------------------------------------------------- |
| `Authentication failed`             | App-Passwort prüfen, 2FA aktiv?                     |
| `SMTPRecipientsRefused`             | Empfänger-Adresse falsch / Server lehnt ab          |
| `Connection refused / timeout`      | Firewall, Port prüfen (587 vs. 465)                 |
| `KI-Antwort enthält kein JSON`      | Anderes Modell probieren, Prompt-Template prüfen    |
| `ModuleNotFoundError`               | `pip install -r requirements.txt` ausführen         |
