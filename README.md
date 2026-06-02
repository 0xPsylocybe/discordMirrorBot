# 🌉 Discord Mirror Bot

> 🇪🇸 [Leer en español](README.es.md)

A Discord bot that acts as a **bidirectional bridge** between two channels: a private one (the "command") and a public one (the "audience"). Messages from the private channel are broadcast to the public one as anonymous embeds, and replies from the public channel are relayed back to the private one.


## How it works

```
Private channel (you write)
        │
        ▼  [anonymous embed]
Public channel (everyone sees)
        │
        ▼  [auto-relay]
Private channel (you see replies)
```

---

## ⚙️ Setup

### 1. Clone the repository

```bash
git clone https://github.com/TU_USUARIO/discordMirrorBot.git
cd discordMirrorBot
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your environment variables

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

Edit `.env` — see `.env.example` for all available options.

### 4. Run the bot

```bash
# Copy the example and fill in your .env, then:
python mirror_network.py
```

---

## 🔑 Getting your bot token

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application → **Bot** tab → **Reset Token**
3. Under **Privileged Gateway Intents**, enable **Message Content Intent**
4. Under **OAuth2 → URL Generator**, select `bot` and the following permissions:
   - `Read Messages / View Channels`
   - `Send Messages`
   - `Embed Links`
   - `Manage Webhooks` *(only needed for `mirror_network`)*
5. Use the generated URL to invite the bot to your server

---

## 🔍 Getting channel IDs

Enable **Developer Mode** in Discord:  
`Settings → Advanced → Developer Mode`

Then right-click any channel → **Copy ID**.

---

## 📁 Project structure

```
discordMirrorBot/
├── mirror_network.example.py  # Multi-bot mirror network (template)
├── .env                       # Your credentials (do NOT commit)
├── .env.example               # Configuration template
├── requirements.txt           # Dependencies
└── .gitignore                 # Protects .env and mirror_network.py
```

---

## ⚠️ Security notice

**Never commit your `.env` file to GitHub.** The included `.gitignore` already protects it, but double-check before pushing.

---

## 📄 License

MIT — use freely.
