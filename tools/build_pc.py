"""Versione per il PC aziendale: un solo file HTML che si apre con doppio clic, senza internet.
- niente Google Drive, Firebase, InVettura; librerie e modelli PDF incorporati
- fonogrammi con Outlook sul web
Uso: python3 tools/build_pc.py [file di uscita]"""
import base64, json, pathlib, re, sys
SRC = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/pcbuild/Raccolta-Dati-Evento-PC.html")
s = (SRC / "index.html").read_text(encoding="utf-8")
def rep(pat, new, n=1):
    global s; s2, k = re.subn(pat, new, s); assert k == n, (pat, k); s = s2
rep(r'const GOOGLE_CLIENT_ID = "[^"]*";', 'const GOOGLE_CLIENT_ID = "__PC__";')
rep(r'const FB_CONFIG = \{[^}]*\};', 'const FB_CONFIG = { apiKey: "__PC__" };')
rep(r'\n\s*window\.sendRagToDrive = sendRagToDrive;', '')
rep(r'\n\s*window\.sendModuloToDrive = sendModuloToDrive;', '')
rep(r'if \("serviceWorker" in navigator\) navigator\.serviceWorker\.register\("sw\.js"\)\.catch\(\(\) => \{\}\);', '')
rep(r'<title>[^<]*</title>', '<title>Raccolta Dati Evento – PC</title>')
js = lambda t: json.dumps(t).replace("</", "<\\/")
libs = {f"./{f}": (SRC / f).read_text(encoding="utf-8") for f in ["pdf-lib.min.js", "jspdf.umd.min.js", "jspdf.plugin.autotable.min.js", "jszip.min.js", "exceljs.min.js"]}
libs["https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/dist/pdf-lib.min.js"] = libs["./pdf-lib.min.js"]
mods = {"A0413": "A0413-infortunio-sul-lavoro.pdf", "A0414": "A0414-infortunio-in-itinere.pdf"}
emb = {k: base64.b64encode((SRC / "moduli" / v).read_bytes()).decode() for k, v in mods.items()}
head = ('<script>window.RDE_PC = true; document.documentElement.classList.add("pc");</script>\n'
        '<script>window.RDE_LIBS = {' + ",".join(js(k) + ":" + js(v) for k, v in libs.items()) + '};</script>\n'
        '<script>window.MOD_EMBED = ' + json.dumps(emb) + ';</script>')
assert s.count("<head>") == 1
s = s.replace("<head>", "<head>\n" + head, 1)
assert "AIzaSy" not in s and "1069537973944" not in s and "b3d9e" not in s
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(s, encoding="utf-8")
print("ok", OUT, OUT.stat().st_size // 1024, "KB")
