"""KIT per i colleghi.
- kit/app.html (nel repository di Filippo): l'app senza i suoi identificativi; legge Google Drive e Firebase da config.js.
- KIT zip per i colleghi: index.html e' un piccolo caricatore che scarica kit/app.html a ogni apertura
  (aggiornamento automatico) e lo conserva per l'uso senza rete.
Uso: python3 tools/build_kit.py [cartella di uscita]"""
import pathlib, re, shutil, sys, zipfile
SRC = pathlib.Path(__file__).resolve().parent.parent  # the repository
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/kitbuild/Raccolta-Dati-Evento")
APP_URL = "https://phil4fun.github.io/Raccolta-Dati-Evento/kit/app.html"
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir(parents=True)
s = (SRC / "index.html").read_text(encoding="utf-8")
def rep(pat, new):
    global s; s2, n = re.subn(pat, new, s); assert n == 1, pat; s = s2
rep(r'const GOOGLE_CLIENT_ID = "[^"]*";', 'const GOOGLE_CLIENT_ID = ((window.RDE_CONFIG || {}).googleClientId || "").trim() || "__DA_CONFIGURARE__";')
rep(r'const FB_CONFIG = \{[^}]*\};', 'const FB_CONFIG = (window.RDE_CONFIG || {}).firebase || { apiKey: "__DA_CONFIGURARE__" };')
rep(r'(function loadFirebase\(\) \{\n)', r'\1    if (!FB_CONFIG.apiKey || String(FB_CONFIG.apiKey).startsWith("__")) { toast("La sincronizzazione tra telefoni non è ancora configurata (file config.js)."); return Promise.reject(new Error("firebase non configurato")); }\n')
CFG_LOADER = ('<script>/* config.js sempre aggiornato: lo riscarica a ogni apertura (senza la cache di 10 minuti di GitHub); senza rete usa l’ultima copia */'
  '(function(){var t=null;try{var x=new XMLHttpRequest();x.open("GET","config.js?v="+Date.now(),false);x.send();if(x.status===200&&/RDE_CONFIG/.test(x.responseText))t=x.responseText;}catch(e){}'
  'if(t){try{localStorage.setItem("rde_config_js",t);}catch(e){}}else{try{t=localStorage.getItem("rde_config_js");}catch(e){}}'
  'if(t){try{(0,eval)(t);}catch(e){}}'
  'if(!window.RDE_CONFIG)document.write(\'<script src="config.js"><\\/script>\');})();</script>')
assert s.count("<head>") == 1
s = s.replace("<head>", "<head>\n" + CFG_LOADER, 1)
rep(r'\} catch \(e\) \{ console\.error\(e\); toast\("Accesso non riuscito: riprova\."\); \}', '} catch (e) { console.error(e); if (!/non configurato/.test(String(e && e.message))) toast("Accesso non riuscito: riprova."); }')
# no personal Cloudflare address for the map picker? the InVettura links stay (public site)
assert "AIzaSy" not in s and "1069537973944" not in s and "b3d9e" not in s
(SRC / "kit").mkdir(exist_ok=True)
(SRC / "kit" / "app.html").write_text(s, encoding="utf-8")
(OUT / "index.html").write_text((SRC / "tools" / "loader.html").read_text(encoding="utf-8").replace("__APP_URL__", APP_URL), encoding="utf-8")
for f in ["apple-touch-icon.png", "icon-192.png", "icon-512.png", "manifest.webmanifest", "firebase-app-compat.js", "firebase-auth-compat.js", "firebase-firestore-compat.js", "jspdf.umd.min.js", "jspdf.plugin.autotable.min.js", "jszip.min.js", "pdf-lib.min.js", "exceljs.min.js"]:
    shutil.copy(SRC / f, OUT / f)
sw = (SRC / "sw.js").read_text()
sw = re.sub(r'rde-v\d+', 'rde-kit-8', sw).replace('"index.html", ', '"index.html", "config.js", ')
sw = sw.replace('url.pathname.endsWith("/index.html"))', 'url.pathname.endsWith("/index.html") || url.pathname.endsWith("/config.js"))')
sw = sw.replace('c.put("index.html", cp)', 'c.put(url.pathname.endsWith("/config.js") ? "config.js" : "index.html", cp)').replace('caches.match("index.html")', 'caches.match(url.pathname.endsWith("/config.js") ? "config.js" : "index.html")')
assert 'ks.filter((k) => k !== VERSION)' in sw
sw = sw.replace('ks.filter((k) => k !== VERSION)', 'ks.filter((k) => k !== VERSION && k !== "rde-app")')  # keep the loader's copy of the app
(OUT / "sw.js").write_text(sw)
(OUT / "config.js").write_text('''// Raccolta Dati Evento – impostazioni personali.
// Lascia tutto vuoto se per ora non usi Google Drive e la sincronizzazione tra due telefoni:
// l'app funziona lo stesso. Quando le attivi, incolla qui i codici seguendo la guida (Parte 2 e Parte 3).
window.RDE_CONFIG = {
  // Parte 2 – Google Drive: incolla tra le virgolette l'ID client (finisce con .apps.googleusercontent.com)
  googleClientId: "",

  // Parte 3 – Due telefoni sincronizzati: sostituisci null con il blocco firebaseConfig copiato da Firebase
  firebase: null
};
''')
(OUT / "README.md").write_text("# Raccolta Dati Evento\n\nCopia personale dell'app. Le impostazioni personali sono nel file `config.js`.\n")
z = OUT.parent / "Raccolta-Dati-Evento_KIT.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for p in sorted(OUT.iterdir()): zf.write(p, p.name)
print("ok", len(list(OUT.iterdir())), "file", z.stat().st_size // 1024, "KB")
