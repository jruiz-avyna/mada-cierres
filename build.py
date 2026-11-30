#!/usr/bin/env python3
"""Genera el panel a partir de src/panel.html.

Salida (en dist/):
  app.js      Todo el código del panel (estilos, pantallas y lógica). Es lo que
              se publica al cambiar el código: los datos no se tocan.
  index.html  Página con los datos cifrados (vault), la carga de app.js y una
              copia de seguridad del código por si app.js faltara.

Uso:
  python3 build.py                     # panel vacío (pantalla de "Primera vez")
  python3 build.py --vault vault.json  # index.html con los datos cifrados indicados

El propio panel vuelve a escribir index.html cada vez que alguien guarda,
con la misma plantilla que index_html() de aquí abajo (función buildHtml del
panel). Si cambias una, cambia la otra.
"""
import argparse, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent
VAULT_LINE = '<script type="application/json" id="vault">' + "__VAULT" + "_JSON__" + "</script>"

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700'
         '&family=Figtree:wght@400;500;600;700&display=swap" rel="stylesheet">\n')


def between(text, start, end, what):
    i = text.find(start)
    j = text.find(end, i + len(start)) if i >= 0 else -1
    if i < 0 or j < 0:
        sys.exit(f"src/panel.html: no encuentro {what}")
    return text[i + len(start):j]


def safe_inline(js):
    """Lo que va dentro de un <script> en línea no puede contener '</script' ni '<!--'."""
    return js.replace("</script", "<\\/script").replace("</SCRIPT", "<\\/SCRIPT").replace("<!--", "<\\!--")


def build_app(src):
    if src.count(VAULT_LINE) != 1:
        sys.exit("src/panel.html debe contener la línea del vault exactamente una vez")
    css = between(src, "<style>\n", "\n</style>", "el bloque <style>")
    body = between(src, "<body>\n", VAULT_LINE, "el contenido de <body>").rstrip() + "\n"
    main = between(src, VAULT_LINE + "\n\n<script>\n", "\n</script>\n</body>", "el <script> principal")
    app = (
        "/* MADA Salones · Cierres — generado por build.py a partir de src/panel.html. No editar a mano. */\n"
        "(function(){\n"
        "  if(window.__MADA_APP) return;\n"
        "  window.__MADA_APP = true;\n"
        "  window.__MADA_BOOT = document.currentScript;\n"
        f"  var CSS = {json.dumps(css, ensure_ascii=False)};\n"
        f"  var BODY = {json.dumps(body, ensure_ascii=False)};\n"
        "  var vault = document.getElementById(\"vault\");\n"
        "  Array.prototype.slice.call(document.querySelectorAll(\"style\")).forEach(function(n){ n.parentNode.removeChild(n); });\n"
        "  var st = document.createElement(\"style\"); st.textContent = CSS; document.head.appendChild(st);\n"
        "  document.body.innerHTML = BODY;\n"
        "  if(vault) document.body.appendChild(vault);\n"
        + main + "\n"
        "})();\n"
    )
    return safe_inline(app)


def index_html(vault, app):
    vault_json = json.dumps(vault, separators=(",", ":")).replace("<", "\\u003c")
    return ('<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>MADA Salones · Cierres</title>\n' + FONTS + '</head>\n<body>\n'
            '<script type="application/json" id="vault">' + vault_json + '</script>\n'
            '<script src="app.js"></script>\n<script id="app-inline">\n' + safe_inline(app) + '\n</script>\n'
            '</body>\n</html>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", help="JSON con los datos cifrados del panel publicado")
    ap.add_argument("--out", default=str(ROOT / "dist"), help="carpeta de salida")
    a = ap.parse_args()

    src = (ROOT / "src" / "panel.html").read_text(encoding="utf-8")
    app = build_app(src)

    if a.vault:
        vault = json.loads(pathlib.Path(a.vault).read_text(encoding="utf-8"))
        if not isinstance(vault.get("users"), list):
            sys.exit("El vault no tiene la lista de usuarios")
    else:
        vault = {"v": 1, "users": [], "data": None}

    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "app.js").write_text(app, encoding="utf-8")
    html = index_html(vault, app)
    (out / "index.html").write_text(html, encoding="utf-8")
    print(f"OK {out}/app.js ({len(app):,} bytes) · {out}/index.html ({len(html):,} bytes, {len(vault['users'])} usuarios)")


if __name__ == "__main__":
    main()
