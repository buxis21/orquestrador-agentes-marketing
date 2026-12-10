#!/usr/bin/env python3
"""Genera los archivos de los agentes de marketing del orquestador a partir de sus repos de GitHub.

Uso: python3 sync.py [--pull]
Lee cada repo de repos/<nombre> (lo clona si falta; con --pull trae lo último),
y escribe site/agentes.json y site/agentes/<id>.md con las reglas del agente,
la documentación del repo y el commit del que salen.

Los agentes que salen de una skill de Claude (no de un repo) leen su SKILL.md de
SKILLS_DIR/<skill>, skills/<skill>, /mnt/skills/user/<skill> o de las skills
sincronizadas en ~/.claude/plugins. Si no la encuentra, deja el agente como estaba.
"""
import glob, hashlib, json, os, subprocess, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
OWNER = "buxis21"
AGENTS = [
    {"id": "video", "name": "Vídeo", "repo": "westlabs-video", "color": "#2b8fc7", "kind": "video",
     "desc": "Monta reels de casos de éxito a partir de las transcripciones de los clips.",
     "docs": [], "examples": [],
     "sugg": ["Monta un reel de 60 s con estas transcripciones", "Dame 3 ganchos posibles", "Versión de 25 s para anuncio"]},
    {"id": "publi", "name": "Publicidad", "repo": "publi-westlabs", "color": "#e07a3f", "kind": "text",
     "desc": "Guiones de TikTok y Reels, textos para publicar y anuncios de Meta.",
     "docs": [], "examples": ["guiones/*.md"],
     "sugg": ["Guion de TikTok sobre el crédito FUNDAE", "Copies para el reel de un caso de éxito", "3 ganchos para un vídeo de oferta"]},
    {"id": "newsletter", "name": "Newsletter", "repo": "newsletter", "color": "#7b5cd6", "kind": "text",
     "desc": "Correos de anuncio y newsletter de Westlabs AI School para vender formaciones.",
     "docs": ["CLAUDE.md", "plantillas/venta-formacion/README.md"], "examples": [],
     "sugg": ["Correo de venta de la formación de Claude", "Newsletter de enero para clientes"]},
    {"id": "portadas", "name": "Portadas de Instagram", "repo": None, "skill": "carrusel-instagram-westlabs", "color": "#c9477f", "kind": "text",
     "desc": "Carruseles para Instagram con foto del equipo: te prepara el guion de cada slide y el encargo para montarlo.",
     "docs": ["SKILL.md"], "examples": [],
     "sugg": ["Carrusel sobre los errores al usar ChatGPT en la empresa", "Portada para anunciar la formación de Claude", "Pasa esta idea a carrusel"]},
]


def git(repo, *a):
    return subprocess.check_output(["git", "-C", repo, *a], text=True).strip()


def find_skill(name):
    home = os.path.expanduser("~")
    cands = [os.path.join(os.environ.get("SKILLS_DIR", ""), name) if os.environ.get("SKILLS_DIR") else None,
             os.path.join(HERE, "skills", name), os.path.join("/mnt/skills/user", name), os.path.join(home, ".claude", "skills", name)]
    cands += sorted(glob.glob(os.path.join(home, ".claude", "plugins", "*", "*", name, "skills", name)))
    for c in cands:
        if c and os.path.isfile(os.path.join(c, "SKILL.md")):
            return c
    return None


def own_commit():
    """Commit de este mismo repo (el del orquestador), si lo hay."""
    try:
        return {"commit": git(HERE, "log", "-1", "--format=%h"), "commitDate": git(HERE, "log", "-1", "--format=%cI"), "commitMsg": git(HERE, "log", "-1", "--format=%s")}
    except Exception:
        return {}


def main():
    pull = "--pull" in sys.argv
    out = os.path.join(HERE, "site", "agentes")
    os.makedirs(out, exist_ok=True)
    comun = open(os.path.join(HERE, "reglas", "comun.md"), encoding="utf8").read().strip()
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    try:
        prev = {m["id"]: m for m in json.load(open(os.path.join(HERE, "site", "agentes.json"), encoding="utf8"))["agents"]}
    except Exception:
        prev = {}
    meta = []
    for a in AGENTS:
        m = {k: a[k] for k in ("id", "name", "repo", "color", "kind", "desc", "sugg")}
        m["pending"] = bool(a.get("pending"))
        if a.get("skill"):
            m["skill"] = a["skill"]
            path = find_skill(a["skill"])
            if not path:
                old = prev.get(a["id"], {})
                if old.get("commit") and os.path.exists(os.path.join(out, a["id"] + ".md")):
                    print(f"aviso: no encuentro la skill {a['skill']}; dejo {a['id']} como estaba")
                    m.update({k: old[k] for k in ("commit", "commitDate", "files", "chars") if k in old})
                else:
                    print(f"aviso: no encuentro la skill {a['skill']}; {a['id']} queda pendiente")
                    m["pending"] = True
                meta.append(m)
                continue
            parts = [comun, "", "=== REGLAS DEL AGENTE ===", open(os.path.join(HERE, "reglas", a["id"] + ".md"), encoding="utf8").read().strip()]
            raw = b""
            for rel in a["docs"]:
                with open(os.path.join(path, rel), "rb") as fh:
                    data = fh.read()
                raw += data
                parts += ["", f"=== SKILL {a['skill']}: {rel} ===", data.decode("utf8").strip()]
            ver = hashlib.sha256(raw).hexdigest()[:7]
            old = prev.get(a["id"], {})
            m["commit"] = ver
            m["commitDate"] = old["commitDate"] if old.get("commit") == ver and old.get("commitDate") else now
            m["files"] = list(a["docs"])
            open(os.path.join(out, a["id"] + ".md"), "w", encoding="utf8").write("\n".join(parts) + "\n")
            m["chars"] = len("\n".join(parts))
        elif a["repo"]:
            path = os.path.join(HERE, "repos", a["repo"])
            if not os.path.exists(path):
                subprocess.check_call(["git", "clone", "-q", "--depth", "1", "--filter=blob:limit=2m",
                                       f"https://github.com/{OWNER}/{a['repo']}", path])
            elif pull:
                subprocess.check_call(["git", "-C", path, "pull", "-q", "--ff-only"])
            m["url"] = f"https://github.com/{OWNER}/{a['repo']}"
            m["commit"] = git(path, "log", "-1", "--format=%h")
            m["commitDate"] = git(path, "log", "-1", "--format=%cI")
            m["commitMsg"] = git(path, "log", "-1", "--format=%s")
            parts = [comun, "", "=== REGLAS DEL AGENTE ===", open(os.path.join(HERE, "reglas", a["id"] + ".md"), encoding="utf8").read().strip()]
            for label, pats in (("DOCUMENTACIÓN DEL REPO", a["docs"]), ("EJEMPLOS DEL REPO", a["examples"])):
                files = [f for p in pats for f in sorted(glob.glob(os.path.join(path, p)))]
                for f in files:
                    rel = os.path.relpath(f, path)
                    parts += ["", f"=== {label} {a['repo']}: {rel} ===", open(f, encoding="utf8").read().strip()]
            m["files"] = [os.path.relpath(f, path) for p in a["docs"] + a["examples"] for f in sorted(glob.glob(os.path.join(path, p)))]
            open(os.path.join(out, a["id"] + ".md"), "w", encoding="utf8").write("\n".join(parts) + "\n")
            m["chars"] = len("\n".join(parts))
        meta.append(m)
    # El orquestador: sus reglas y un resumen de cada agente para saber a quién encargar qué.
    orq = [open(os.path.join(HERE, "reglas", "orquestador.md"), encoding="utf8").read().strip(), "", "=== AGENTES DISPONIBLES ==="]
    for a, m in zip(AGENTS, meta):
        orq.append(f"- id {a['id']} · {a['name']}{' (PENDIENTE DE CONECTAR)' if m['pending'] else ''}: {a['desc']}")
    for a, m in zip(AGENTS, meta):
        if m["pending"]:
            continue
        rules = open(os.path.join(HERE, "reglas", a["id"] + ".md"), encoding="utf8").read().strip()
        orq += ["", f"=== QUÉ HACE {a['name'].upper()} (id {a['id']}), SEGÚN SUS REGLAS ===", rules[:2500]]
    open(os.path.join(out, "orq.md"), "w", encoding="utf8").write("\n".join(orq) + "\n")
    meta.insert(0, {"id": "orq", "name": "Orquestador", "repo": "orquestrador-agentes-marketing", "url": f"https://github.com/{OWNER}/orquestrador-agentes-marketing",
                    "color": "#3aa7d6", "kind": "orq", "pending": False, **own_commit(), "chars": len("\n".join(orq)),
                    "desc": "Cuéntale lo que necesitas: decide qué agentes lo hacen, en qué orden, y les prepara el encargo.",
                    "sugg": ["Quiero lanzar la formación de Claude en enero", "Tengo las transcripciones de un caso de éxito: sácale todo el partido", "Campaña de FUNDAE para diciembre"]})
    json.dump({"owner": OWNER, "syncedAt": now, "agents": meta}, open(os.path.join(HERE, "site", "agentes.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    for m in meta:
        print(m["id"], m.get("commit", "-"), m.get("chars", 0))


if __name__ == "__main__":
    main()
