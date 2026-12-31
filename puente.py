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
