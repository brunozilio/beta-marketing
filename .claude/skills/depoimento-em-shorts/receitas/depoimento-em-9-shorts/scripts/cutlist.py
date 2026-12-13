"""Write <root>/EXPORTS 16x9/CUTLIST.md from cuts.json (run with cwd = _EDIT). argv[1]: version label, e.g. v2"""
import json, sys
from proj import P, ROOT, FPS
from wordtools import words

ver = sys.argv[1] if len(sys.argv) > 1 else "v1"
c = json.load(open("cuts.json", encoding="utf-8"))
kind = {"AGENTE": "ÓTICA DO AGENTE", "CLIENTE": "ÓTICA DO CLIENTE", "MIX": "MIX AGENTE + CLIENTE"}
L = [f"# {P['client']} — {len(c)} shorts (16:9) · {ver}\n",
     f"Projeto DaVinci: **{P['client']} - Shorts 16x9** · Exports em `EXPORTS 16x9/` (versões anteriores em `_versao_anterior/`)\n",
     f"Agente: **{P['agent']}** · Cliente: **{P['client_people']}**\n",
     "⏸️ = pausa dramática após o hook (marcador amarelo na timeline).\n"]
def heard(g):
    """every word (any speaker) inside the segment's audio range: the partner's lines the engine keeps in the audio
    ("And I'm Amorim", "Saved my life") are dropped from g["text"], which only follows the main speaker"""
    a, b = g["zf0"] / FPS, g["zf1"] / FPS
    return " ".join(w["text"] for w in words(g["take"]) if a <= (w["start"] + w["end"]) / 2 <= b)

for i, (n, s) in enumerate(c.items(), 1):
    d = s["total_frames"] / FPS
    L.append(f"\n---\n\n## {i:02d} · {s['title']}  \n`{i:02d}_{n}` · {kind.get(s['kind'], s['kind'])} · **{d:.0f}s** · {len(s['segs'])} planos\n")
    beats = {}
    for g in s["segs"]:
        beats.setdefault(g["beat"], []).append(g)
    for b, gs in beats.items():
        L.append(f"- **{'HOOK · ' if gs[0]['hook'] else ''}{gs[0]['who']}:** {' '.join(heard(g) for g in gs)}{' ⏸️' if any(g.get('pause_after') for g in gs) else ''}")
    print(f"{i:02d} {n:40s} {d:5.1f}s")
out = ROOT / "EXPORTS 16x9"
out.mkdir(exist_ok=True)
open(out / "CUTLIST.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
