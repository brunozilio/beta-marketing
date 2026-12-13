"""MODELO (receita edição azul): baixa as trilhas cinematográficas escolhidas no Epidemic para cada short.
Coloque em <projeto>/_EDIT/audio_lib/ e preencha TRILHAS com o que o MCP do Epidemic devolveu.
Guarda a trilha antiga em music/_anterior, baixa o edit (vídeo + 15 s) do Epidemic como music/NN_Nome.wav,
atualiza catalog.json e plans/NN_music_plan.json."""
import os, json, shutil, subprocess, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
MUS = os.path.join(AQUI, "music")
ANT = os.path.join(MUS, "_anterior")
os.makedirs(ANT, exist_ok=True)

TRILHAS = {   # nn: (epidemic_id, título, artista, URL do edit) — URL vem do DownloadRecordingEdit (expira em ~1 dia)
    # "02": ("<id>", "Among the Clouds", "<artista>", "(link)"),
}

cat_p = os.path.join(AQUI, "catalog.json")
cat = json.load(open(cat_p, encoding="utf-8"))
por_num = {s["numero"]: s for s in cat["shorts"]}
for nn, (eid, titulo, artista, url) in TRILHAS.items():
    s = por_num[nn]
    nome = f"{nn}_{s['nome']}.wav"
    dst = os.path.join(MUS, nome)
    if os.path.exists(dst):
        ant = os.path.join(ANT, f"{nn}_{s['nome']}_{s['escolhida']['titulo'].replace(' ', '_')[:30]}.wav")
        if not os.path.exists(ant): shutil.copy2(dst, ant)
    tmp = dst + ".part"
    urllib.request.urlretrieve(url, tmp)
    os.replace(tmp, dst)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst],
                               capture_output=True, text=True).stdout)
    s["anterior_06_10"] = s["escolhida"]
    s["escolhida"] = {"epidemic_id": eid, "titulo": titulo, "artista": artista,
                      "por_que": "06/10: direção cinematográfica e emocional aprovada no #01 v9 ('Horizons'); orquestral, sem vocal",
                      "arquivo_edit": f"music/{nome}"}
    json.dump({"video": f"{os.path.basename(os.path.dirname(os.path.dirname(AQUI)))}/{nn}_{s['nome']}",
               "blocks": [{"title": titulo, "epidemic_id": eid, "artist": artista}]},
              open(os.path.join(AQUI, "plans", f"{nn}_music_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(nn, titulo, f"{dur:.2f}s", "(vídeo + 15 s =", f"{s['duracao_video_s'] + 15:.2f})", flush=True)
json.dump(cat, open(cat_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
