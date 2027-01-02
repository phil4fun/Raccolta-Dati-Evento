"""Versione per il PC aziendale: un solo file HTML che si apre con doppio clic, senza internet.
- niente Google Drive, Firebase, InVettura; librerie e modelli PDF incorporati
- fonogrammi con Outlook sul web
Uso: python3 tools/build_pc.py [file di uscita] [--profilo profilo.json --firma firma.png]
Con --profilo/--firma esce una copia PERSONALE (dati e firma già pronti al primo avvio):
va consegnata solo all'interessato e non va mai messa nel repository."""
import argparse, base64, json, pathlib, re, sys
SRC = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("out", nargs="?", default="/tmp/pcbuild/Raccolta-Dati-Evento-PC.html"); ap.add_argument("--profilo"); ap.add_argument("--firma")
A = ap.parse_args(); OUT = pathlib.Path(A.out)
if (A.profilo or A.firma) and SRC in OUT.resolve().parents: sys.exit("la copia personale non va salvata dentro il repository")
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
if A.profilo or A.firma:   # primo avvio: se il browser non ha ancora dati, mette quelli della persona
    prof = json.loads(pathlib.Path(A.profilo).read_text(encoding="utf-8")) if A.profilo else None
    firma = "data:image/png;base64," + base64.b64encode(pathlib.Path(A.firma).read_bytes()).decode() if A.firma else None
    head += ('\n<script>(function(){try{var P=' + json.dumps(prof) + ',F=' + json.dumps(firma) + ';'
             'if(P&&!localStorage.getItem("rde_profilo_v1"))localStorage.setItem("rde_profilo_v1",JSON.stringify(P));'
             'if(F&&!localStorage.getItem("rde_firma"))localStorage.setItem("rde_firma",F);}catch(e){}})();</script>')
    s = re.sub(r'<title>[^<]*</title>', '<title>Raccolta Dati Evento – PC – ' + ((prof or {}).get("nome") or "personale") + '</title>', s, 1)
assert s.count("<head>") == 1
s = s.replace("<head>", "<head>\n" + head, 1)
assert "AIzaSy" not in s and "1069537973944" not in s and "b3d9e" not in s
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(s, encoding="utf-8")
print("ok", OUT, OUT.stat().st_size // 1024, "KB")
