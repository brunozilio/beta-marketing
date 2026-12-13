# Baixa as trilhas (WAV) do Epidemic por id para <MEDIA>/_trilhas/<nome>.wav e grava ids.json. Edite T com os ids escolhidos.
# (Os ids abaixo são as trilhas do lote, só de exemplo: nunca repita trilha entre vídeos.)
import json, sys, os, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import es_mcp as E, sr
os.makedirs(sr.TRILHAS, exist_ok=True)
T = {'invictus': '<id>', 'goldengate': '<id>', 'welaunch': '<id>',
     'motion': '<id>', 'deorc': '<id>', 'whiff': '<id>'}
E.init()
for n, i in T.items():
    f = f'{sr.TRILHAS}/{n}.wav'
    if os.path.exists(f): continue
    r = E.call('DownloadRecording', {'id': i, 'options': {'fileType': 'WAV', 'stemType': 'FULL'}})
    url = json.loads(r['content'][0]['text'])['data']['recordingDownload']['assetUrl']
    urllib.request.urlretrieve(url, f); print('ok', n, flush=True)
ids = json.load(open(sr.TRILHAS + '/ids.json')) if os.path.exists(sr.TRILHAS + '/ids.json') else {}
ids.update(T); json.dump(ids, open(sr.TRILHAS + '/ids.json', 'w'), indent=1)
