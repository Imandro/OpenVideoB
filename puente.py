# -*- coding: utf-8 -*-
import json, os, sys, traceback

PROGRAMA = r"C:\Users\mario\Downloads\Historias 3D\programa"
if PROGRAMA not in sys.path:
    sys.path.insert(0, PROGRAMA)
os.chdir(PROGRAMA)

import nucleo  # noqa: E402
from pathlib import Path  # noqa: E402


def out(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))


def err(msg):
    out({"ok": False, "error": str(msg)})


def leer_arg(i=2):
    if len(sys.argv) <= i:
        return {}
    p = sys.argv[i]
    if p == "-":
        raw = sys.stdin.read()
    else:
        raw = Path(p).read_text(encoding="utf-8-sig")
    raw = raw.strip()
    if not raw:
        return {}
    return json.loads(raw)


def cmd_raiz(_args):
    out({"ok": True, "raiz": str(nucleo.carpeta_proyectos())})


def cmd_voces(_args):
    voz_d, vel_d = nucleo.voz_por_defecto()
    out({
        "ok": True,
        "voces": nucleo.lista_voces(),
        "velocidades": nucleo.lista_velocidades(),
        "voz_defecto": voz_d,
        "velocidad_defecto": vel_d,
        "calidades": list(nucleo.CALIDADES.keys()),
        "formatos": list(nucleo.FORMATOS.keys()),
        "formato_defecto": nucleo.FORMATO_DEFECTO,
        "subtitulos_defecto": nucleo.SUBTITULOS_DEFECTO,
    })


def cmd_comprobar(args):
    texto = str(args.get("texto") or "")
    r = nucleo.comprobar(texto)
    out(r)


def _raiz(args):
    salida = args.get("salida") or args.get("raiz") or None
    return nucleo.carpeta_proyectos(salida)


def cmd_crear(args):
    texto = str(args.get("texto") or "")
    c = nucleo.comprobar(texto)
    if not c.get("ok"):
        out(c)
        return
    voz_d, vel_d = nucleo.voz_por_defecto()
    voz = args.get("voz") or voz_d
    velocidad = args.get("velocidad") or vel_d
    calidad = args.get("calidad") or "final"
    formato = args.get("formato") or nucleo.FORMATO_DEFECTO
    subtitulos = args.get("subtitulos")
    if subtitulos is None:
        subtitulos = nucleo.SUBTITULOS_DEFECTO
    if not nucleo.voz_valida(voz):
        out({"ok": False, "error": "Esa voz no es válida. Usa list_voices para ver las voces disponibles."})
        return
    if not nucleo.velocidad_valida(str(velocidad)):
        out({"ok": False, "error": "Esa velocidad no es válida (ejemplo: +15%)."})
        return
    if calidad not in nucleo.CALIDADES:
        out({"ok": False, "error": "Calidad no válida. Usa 'rapida' o 'final'."})
        return
    if formato not in nucleo.FORMATOS:
        out({"ok": False, "error": "Formato no válido. Usa '9:16' o '16:9'."})
        return
    raiz = _raiz(args)
    proy = nucleo.Proyecto.nuevo(raiz, c["texto"], voz, str(velocidad), calidad, formato, bool(subtitulos))
    out({"ok": True, "proyecto": proy.resumen(), "comprobacion": {
        "titulo": c.get("titulo"),
        "planos": c.get("planos"),
        "duracion": c.get("duracion"),
        "escenas": c.get("escenas"),
        "personajes": c.get("personajes"),
        "avisos": c.get("avisos"),
        "notas": c.get("notas"),
    }})


def cmd_listar(args):
    raiz = _raiz(args)
    proyectos = []
    for p in nucleo.proyectos(raiz):
        proyectos.append(p.resumen())
    out({"ok": True, "raiz": str(raiz), "proyectos": proyectos})


def cmd_detalle(args):
    raiz = _raiz(args)
    ident = str(args.get("id") or args.get("video") or "")
    proy = nucleo.proyecto_de(raiz, ident)
    out({"ok": True, "proyecto": proy.detalle()})


def cmd_resultado(args):
    raiz = _raiz(args)
    ident = str(args.get("id") or args.get("video") or "")
    proy = nucleo.proyecto_de(raiz, ident)
    out({"ok": True, "proyecto": proy.resumen(), "resultado": proy.resultado()})


def _python_base():
    # Python para crear el venv si no existe (preferir el que ejecuta este script)
    return sys.executable


def _venv_python():
    return Path(PROGRAMA) / ".entorno" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def _run(cmd, cwd=None):
    import subprocess
    p = subprocess.run(cmd, cwd=cwd or PROGRAMA, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout


def cmd_setup(args):
    vpy = _venv_python()
    creado_venv = False
    if not vpy.exists():
        codigo, salida = _run([_python_base(), "-m", "venv", str(Path(PROGRAMA) / ".entorno")])
        if codigo != 0:
            out({"ok": False, "error": "No pude crear el entorno virtual (.entorno).", "detalle": salida[-4000:]})
            return
        creado_venv = True
    req = Path(PROGRAMA) / "requisitos.txt"
    codigo, salida = _run([str(vpy), "-m", "pip", "install", "--upgrade", "pip"])
    # no fatal si falla upgrade pip
    if req.exists():
        codigo, salida2 = _run([str(vpy), "-m", "pip", "install", "-r", str(req)])
        if codigo != 0:
            out({"ok": False, "error": "No pude instalar dependencias de Python.", "detalle": (salida2 or salida)[-4000:]})
            return
        salida = (salida + "\n" + salida2)[-4000:]
    # check ffmpeg (imageio-ffmpeg suele proveerlo)
    ffmpeg_ok = False
    ffmpeg_path = ""
    try:
        import imageio_ffmpeg
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
        ffmpeg_ok = bool(ffmpeg_path and Path(ffmpeg_path).exists())
    except Exception:
        pass
    # navegador
    nav = None
    try:
        nav = nucleo.navegador()
    except Exception:
        nav = None
    out({
        "ok": True,
        "venv_python": str(vpy),
        "creado_venv": creado_venv,
        "ffmpeg": ffmpeg_ok,
        "ffmpeg_path": ffmpeg_path,
        "navegador": str(nav) if nav else None,
        "mensaje": "Dependencias listas." if ffmpeg_ok and nav else "Dependencias Python listas. Revisa navegador/ffmpeg si falta algo.",
    })


def cmd_doctor(_args):
    vpy = _venv_python()
    ffmpeg_ok = False
    ffmpeg_path = ""
    try:
        import imageio_ffmpeg
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
        ffmpeg_ok = bool(ffmpeg_path and Path(ffmpeg_path).exists())
    except Exception:
        pass
    nav = None
    try:
        nav = nucleo.navegador()
    except Exception:
        nav = None
    out({
        "ok": True,
        "venv_existe": vpy.exists(),
        "venv_python": str(vpy),
        "ffmpeg": ffmpeg_ok,
        "ffmpeg_path": ffmpeg_path,
        "navegador": str(nav) if nav else None,
        "raiz_proyectos": str(nucleo.carpeta_proyectos()),
    })


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    args = leer_arg(2)
    cmds = {
        "raiz": cmd_raiz,
        "voces": cmd_voces,
        "comprobar": cmd_comprobar,
        "crear": cmd_crear,
        "listar": cmd_listar,
        "detalle": cmd_detalle,
        "resultado": cmd_resultado,
        "setup": cmd_setup,
        "doctor": cmd_doctor,
    }
    fn = cmds.get(cmd)
    if fn is None:
        err("Comando desconocido: %s" % cmd)
        return
    fn(args)


if __name__ == "__main__":
    try:
        main()
    except nucleo.Fallo as e:
        err(e)
    except Exception as e:
        err("%s: %s" % (type(e).__name__, e))
