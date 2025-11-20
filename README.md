# Bot de Discord - Liga Axis 2025 🏆

Bot de Discord para gestionar una liga competitiva de Brawl Stars con sistema de registro de teams, calendario automático, gestión de partidos y clasificación.

## 📋 Características

- ✅ **Registro de teams** con roles y canales privados
- ✅ **Generación automática de calendario** en format Round Robin
- ✅ **Selección aleatoria de mapas** (Best of 3) basados en el pool competitivo LCQ
- ✅ **Gestión de partidos** con canales temporales
- ✅ **Sistema de points** y tabla de clasificación automática
- ✅ **Cambio de horarios** con validación de 24 horas
- ✅ **Persistencia de datos** en JSON

## 🚀 Configuración del Bot

### 1. Crear el Bot en Discord Developer Portal

1. Ve a [Discord Developer Portal](https://discord.com/developers/applications)
2. Haz clic en **"New Application"**
3. Dale un name a tu aplicación (ej: "Axis 2025 Bot")
4. Ve a la sección **"Bot"** en el menú lateral
5. Haz clic en **"Add Bot"**
6. Copia el **Token** del bot (lo necesitarás más adelante)

### 2. Configurar Permisos del Bot

En la sección **"Bot"** del Developer Portal:

#### Privileged Gateway Intents (requerido):
- ✅ **Presence Intent**
- ✅ **Server Members Intent**
- ✅ **Message Content Intent**

#### Permisos del Bot (OAuth2 > URL Generator):
Selecciona el scope **"bot"** y **"applications.commands"**, luego marca estos permisos:
- ✅ **Administrator** (recomendado para facilitar la configuración)

O selecciona manualmente:
- ✅ Manage Roles
- ✅ Manage Channels
- ✅ View Channels
- ✅ Send Messages
- ✅ Manage Messages
- ✅ Embed Links
- ✅ Attach Files
- ✅ Read Message History
- ✅ Mention Everyone
- ✅ Use Slash Commands

### 3. Invitar el Bot a tu Servidor

1. En **OAuth2 > URL Generator**, selecciona:
   - **Scopes:** `bot` y `applications.commands`
   - **Permissions:** Administrator (o los permisos listados arriba)
2. Copia la URL generada y ábrela en tu navegador
3. Selecciona tu servidor e invita al bot

### 4. Configurar el Proyecto

1. Crea un archivo `.env` en la raíz del proyecto:
```bash
DISCORD_BOT_TOKEN=tu_token_aqui
```

2. Reemplaza `tu_token_aqui` con el token que copiaste del Developer Portal

### 5. Preparar los Canales de Discord

Crea los siguientes canales en tu servidor con estos IDs **O** modifica los IDs en el código (`main.py` líneas 20-23):

- **Canal Horarios:** Para publicar el calendario (ID: `1436813742221557866`)
- **Canal results:** Para publicar los results (ID: `1436813742221557867`)
- **Canal Clasificación:** Para la tabla de posiciones (ID: `1436813742674411673`)
- **Canal Reclamaciones:** Para disputas (ID: `1436813741697138778`)

**Cómo obtener el ID de un canal:**
1. Activa el Modo Desarrollador en Discord (Configuración > Avanzado > Modo Desarrollador)
2. Haz clic derecho en el canal > Copiar ID

### 6. Ejecutar el Bot

```bash
python main.py
```

Si todo está configurado correctamente, verás:
```
Bot conectado como TuBot#1234
Sincronizados X comandos slash
```

## 📝 Comandos del Bot

### Comandos para Usuarios

#### `/registro`
Registra un nuevo team en la liga.
```
/registro name_team:<name> logo_url:<url> captain:@usuario jugador2:@usuario jugador3:@usuario [suplente1:@usuario] [suplente2:@usuario]
```
- Crea un rol para el team
- Crea canales privados (texto y voz)
- Asigna roles a los players

#### `/list_teams`
Muestra todos los teams registrados en la liga.

#### `/list_matches`
Muestra todos los partidos programmed con su status.

#### `/change_schedule`
Cambia la date/hora de un partido (solo captaines o admins).
```
/change_schedule id_partido:<número> new_date:<AAAA-MM-DD HH:MM>
```
- Los captaines pueden cambiar con más de 24h de antelación
- Los admins pueden cambiar en cualquier momento

### Comandos de Administración

#### `/generar_calendario`
Genera el calendario completo en format Round Robin (todos contra todos).
- Asigna mapas aleatorios (Bo3) a cada partido
- Publica el calendario en el canal de horarios

#### `/iniciar_partido`
Inicia un partido específico.
```
/iniciar_partido id_partido:<número>
```
- Crea un canal temporal para el partido
- Menciona a los captaines
- Muestra los mapas del Bo3

#### `/report_result`
Reporta el result de un partido.
```
/report_result id_partido:<número> winner:<name_team>
```
- Suma 3 points al winner
- Actualiza la clasificación
- Publica el result
- Elimina el canal temporal del partido

## 🗺️ Pool de Mapas (Brawl Stars LCQ)

El bot selecciona aleatoriamente 3 modos diferentes y 1 mapa de cada modo para cada partido:

- **Brawl Ball:** Center Stage, Pinball Dreams, Beach Ball, Sunny Soccer
- **Gem Grab:** Hard Rock Mine, Last Stop, Double Swoosh, Undermine
- **Knockout:** Flaring Phoenix, Goldarm Gulch, New Horizons, Out in the Open
- **Heist:** Kaboom Canyon, Safe Zone, Hot Potato, Bridge Too Far
- **Hot Zone:** Dueling Beetles, Ring of Fire, Open Business, Parallel Plays
- **Bounty:** Shooting Star, Canal Grande, Snake Prairie, Hideout

## 📊 Sistema de Puntos

- **Victoria:** 3 points
- **Derrota:** 0 points

La clasificación se ordena por:
1. Puntos totales
2. Matches ganados (en caso de empate)

## 💾 Persistencia de Datos

Todos los datos se guardan automáticamente en `data.json`:
- Teams registrados
- Matches programmed
- results y estadísticas
- Clasificación

## 🛠️ Dependencias

- `discord.py` >= 2.6.4
- `python-dotenv` >= 1.2.1

## ❓ Solución de Problemas

### El bot no responde a los comandos slash
- Asegúrate de que el bot tiene los permisos necesarios
- Verifica que los **Privileged Gateway Intents** están activados
- Espera unos minutos para que Discord sincronice los comandos

### Error: "No se encontró DISCORD_BOT_TOKEN"
- Verifica que el archivo `.env` existe en la raíz del proyecto
- Asegúrate de que el token está correctamente copiado

### Los canales privados no se crean
- El bot necesita permisos de **Manage Channels** y **Manage Roles**
- El rol del bot debe estar por encima de los roles que intenta asignar

### Los emojis personalizados no se muestran
- Los emojis en el código son específicos de tu servidor
- Actualiza los IDs de los emojis en `main.py` (líneas 25-27) con tus propios emojis

## 📄 Licencia

Este bot fue creado para la liga Axis 2025 de Brawl Stars.

---

**¡Buena suerte en la liga! 🏆**
