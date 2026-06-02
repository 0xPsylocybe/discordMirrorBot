# 🌉 Discord Mirror Bot

Un bot de Discord que actúa como **puente bidireccional** entre dos canales: uno privado (el "mando") y uno público (la "audiencia"). Los mensajes del canal privado se emiten al canal público como embeds anónimos, y las respuestas del canal público se reenvían de vuelta al canal privado.

Además, soporta una red multi-bot con **clonación pasiva** del servidor: todo lo que se hable en los canales del servidor fuente se refleja automáticamente en un servidor espejo mediante webhooks.

## Cómo funciona

```
Canal privado (tú escribes)
        │
        ▼  [embed anónimo]
Canal público (todos ven)
        │
        ▼  [reenvío automático]
Canal privado (tú ves las respuestas)
```

---

## ⚙️ Instalación

### 1. Clona el repositorio

```bash
git clone https://github.com/TU_USUARIO/discordMirrorBot.git
cd discordMirrorBot
```

### 2. Instala las dependencias

```bash
pip install -r requirements.txt
```

### 3. Configura tus variables de entorno

Copia el archivo de ejemplo y rellena tus valores:

```bash
cp .env.example .env
```

Edita `.env` — consulta `.env.example` para ver todas las opciones disponibles.

### 4. Ejecuta el bot

```bash
python mirror_network.py
```

---

## 🔑 Cómo obtener el token del bot

1. Ve al [Portal de Desarrolladores de Discord](https://discord.com/developers/applications)
2. Crea una nueva aplicación → pestaña **Bot** → **Reset Token**
3. En **Privileged Gateway Intents**, activa **Message Content Intent**
4. En **OAuth2 → URL Generator**, selecciona `bot` y los siguientes permisos:
   - `Read Messages / View Channels`
   - `Send Messages`
   - `Embed Links`
   - `Manage Webhooks` *(solo necesario para la red espejo)*
5. Usa la URL generada para invitar el bot a tu servidor

---

## 🔍 Cómo obtener los IDs de canal

Activa el **Modo Desarrollador** en Discord:  
`Ajustes → Avanzado → Modo Desarrollador`

Luego haz clic derecho sobre cualquier canal → **Copiar ID**.

---

## 🤖 Añadir más bots

El script está preparado para ejecutar varios bots en paralelo, cada uno con su propio canal de mando. Para añadir uno nuevo:

1. Copia el bloque `"BOT_A"` en `mirror_network.example.py` y renómbralo (`BOT_B`, `BOT_C`...).
2. Añade las variables correspondientes a tu `.env`:
   ```env
   BOT_B_TOKEN=TU_TOKEN
   BOT_B_COMMAND_CHANNEL=ID_CANAL_PRIVADO
   BOT_B_TARGET_CHANNEL=ID_CANAL_PUBLICO
   ```

---

## 📁 Estructura del proyecto

```
discordMirrorBot/
├── mirror_network.example.py  # Red multi-bot (plantilla pública)
├── .env                       # Tus credenciales (NO subir al repo)
├── .env.example               # Plantilla de configuración
├── requirements.txt           # Dependencias
└── .gitignore                 # Protege .env y mirror_network.py
```

---

## ⚠️ Aviso de seguridad

**Nunca subas tu archivo `.env` a GitHub.** El `.gitignore` incluido ya lo protege, pero compruébalo antes de hacer cualquier commit.

Si usas tu propio `mirror_network.py` con nombres de nodos personalizados, ese archivo también está excluido del repositorio por defecto. Comparte siempre la versión `.example.py`.

---

## 📄 Licencia

MIT — úsalo libremente.
