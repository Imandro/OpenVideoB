# OpenVideoB

**OpenVideoB** es un servidor **MCP** escrito en **Blood** que envuelve el pipeline de **Historias 3D** para crear vídeos 3D desde un guion, consultar estado, listar voces/proyectos y cancelar/reanudar renders.

Funciona por `stdio` (JSON-RPC MCP) y está pensado para integrarse con OpenCode/agentes.

---

## Qué hace

- Comprueba un guion de rodaje (`check_script`)
- Crea un proyecto y lanza el render en segundo plano (`create_video`)
- Consulta progreso/estado en tiempo real (`video_status`)
- Obtiene resultado final (mp4, srt, capítulos, miniaturas) (`video_result`)
- Lista voces y proyectos (`list_voices`, `list_videos`)
- Reanuda o cancela (`resume_video`, `cancel_video`)
- Auto-instala dependencias necesarias al usarse (`setup` automático + herramienta `setup`)


## Capturas (flujo real)

### 1. Inicio de la app de Historias 3D
La UI donde se pega el guion para generar el v?deo.

![Inicio](docs/capturas/01-inicio.png)

### 2. Guion pegado
Ejemplo de guion corto listo para comprobar.

![Guion pegado](docs/capturas/02-guion-pegado.png)

### 3. Comprobaci?n del guion
El sistema detecta t?tulo, duraci?n, planos, personajes y avisos.

![Comprobaci?n](docs/capturas/03-comprobacion.png)

### 4. Opciones de generaci?n
Selecci?n de voz, velocidad, calidad, formato y subt?tulos.

![Opciones](docs/capturas/04-opciones-voz.png)

### 5. Render en marcha
Estado de progreso durante la creaci?n del v?deo.

![Render en marcha](docs/capturas/08-render-en-marcha.png)

### 6. Resultado final
Salida con v?deo, miniaturas, subt?tulos y cap?tulos.

![Resultado final](docs/capturas/07-resultado-final.png)

### 7. Frame real del v?deo generado
Frame extra?do del MP4 generado en una prueba real con OpenVideoB.

![Frame real](docs/capturas/09-video-real-frame.png)

---

## Requisitos

- Windows (x86 o x64)
- [Blood](https://bloodlang.org) (para compilar)
- Python 3.11+ (para el entorno de Historias 3D)
- Navegador instalado (Chrome/Edge/Brave) para el render
- Internet para voces `edge-tts` (cuando se necesite)

> El MCP apunta por defecto a la instalación local de Historias 3D en:
> - `C:\Users\mario\Downloads\Historias 3D\programa`
> - venv: `C:\Users\mario\Downloads\Historias 3D\programa\.entorno\Scripts\python.exe`

---

## Instalación / Build

```powershell
cd "C:\Users\mario\Downloads\OpenVideoB"
blood check
blood build openvideob.main -o openvideob.exe
```

---

## Registrar en OpenCode

```powershell
opencode mcp add openvideob -- "C:\Users\mario\Downloads\OpenVideoB\openvideob.exe"
opencode mcp list
```

---

## Tutorial rápido (uso con agente/MCP)

### 1) Verificar entorno (opcional)
Llama a la herramienta `doctor`.

### 2) Comprobar guion
`check_script` con:

```txt
REPARTO
  narrador: voz

ESCENA: noche / interior / cocina
  narrador: A medianoche, una taza se desliza sola por la mesa.
  narrador: Dentro aparece una nota que dice: mañana empieza tu suerte.
```

### 3) Crear vídeo
`create_video` con:
- `texto`: el guion
- `calidad`: `"rapida"` (prueba) o `"final"`
- `formato`: `"9:16"` o `"16:9"` (opcional)
- `salida`: carpeta raíz de proyectos (opcional)

Respuesta incluye `proyecto.carpeta`, `pid` y estado inicial.

### 4) Consultar progreso
`video_status` con `video` = id/carpeta del proyecto.

### 5) Resultado
`video_result` cuando termine (`fase` = `hecho`).

---

## Herramientas MCP

- `setup` — instala/verifica dependencias (venv + pip + checks)
- `doctor` — diagnóstico (venv, ffmpeg, navegador, rutas)
- `check_script` — valida guion y devuelve resumen/avisos
- `create_video` — crea proyecto y lanza render en segundo plano
- `video_status` — estado, progreso, posible atasco
- `video_result` — resultado final del proyecto
- `list_voices` — voces/velocidades disponibles
- `list_videos` — proyectos en la carpeta raíz
- `resume_video` — relanza un proyecto
- `cancel_video` — solicita cancelación

---

## Auto-setup (cuando se usa el MCP)

Al iniciar el servidor MCP y antes de operaciones clave, OpenVideoB ejecuta un setup automático:

1. Verifica si existe el venv de Historias 3D
2. Si falta, lo crea
3. Instala dependencias desde `programa/requisitos.txt`
4. Comprueba `ffmpeg` y navegador
5. Guarda una marca (`.openvideob_setup_ok`) para evitar reinstalaciones en cada uso

> Nota: la instalación de paquetes Python puede tardar la primera vez.

---

## Estructura

```text
OpenVideoB/
  main.blood       # Servidor MCP en Blood
  puente.py        # Puente Python hacia nucleo.py (Historias 3D)
  package.blood    # Manifest Blood
  package.lock
  openvideob.exe   # Binario compilado (opcional)
```

---

## Prueba real realizada

Se probó con un guion corto (~9s, 3 planos, calidad rápida):
- `create_video` creó el proyecto y lanzó el render en segundo plano
- `video_status` mostró progreso `dibujo -> montaje -> hecho (100%)`
- se generó `Mi historia.mp4` + `subtitulos.srt` + `capitulos.txt`

---

## Notas

- Este MCP depende de la estructura de Historias 3D (rutas locales configuradas en constantes).
- Si mueves Historias 3D, actualiza las constantes/rutas en `main.blood` y `puente.py`.
- Para Windows x86, compila/usa binarios compatibles con x86 (Python/ffmpeg/navegador/Blood según corresponda).