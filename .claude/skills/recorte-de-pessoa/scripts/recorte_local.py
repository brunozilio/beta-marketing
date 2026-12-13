#!/usr/bin/env python3
# Recorte de pessoa com alfa de verdade (padrão RecorteIDEAL 1.0 / fluxo RECORTE PERFEITO):
#   RecorteSAM 1.0 (SAM 2.1 float32, refinamento em 2 passos) -> RecorteIDEAL 1.0 (MatAnyone 2 / 1 bidirecional).
# Roda na máquina local, na GPU local (CUDA ou Apple MPS; em CPU funciona, mas lento), um plano por vez.
#
#   python scripts/recorte_local.py --video bruto.mp4 --cliques cliques.json --saida recorte/
#
# Opções principais:
#   --motor matanyone2|matanyone  Motor de matting (padrão: matanyone2)
#   --dispositivo auto|cuda|mps|cpu
#                                 Onde roda (padrão: auto = cuda > mps > cpu)
#   --recortesam-modelo tiny      Variante do RecorteSAM 1.0: tiny, small, base_plus, large
#   --max-size 1080               Limite do menor lado no matting (-1 = resolução nativa)
#   --pedaco 600                  Quadros por pedaço no matting bidirecional
#   --warmup 10                   Iterações de warmup por pedaço
#   --erode 10                    Raio de erosão da máscara inicial
#   --dilate 10                   Raio de dilatação da máscara inicial
#   --so-planos 1,2               Re-roda só esses planos (índices do cliques.json) e preserva o resto
#   --so-mascara                  Só roda o RecorteSAM 1.0 (grava mask_NN.png) para conferir cliques
#                                 com `recorte_util.py qa` antes de gastar GPU no matting
#
# Overrides opcionais por plano em cliques.json:
#   "erode", "dilate", "warmup", "recortesam_modelo", "max_size" (ex.: cabelo fino: "erode": 4, "dilate": 16)
#
# Saída em <saida>/:
#   pha/00000.png ...             Alfa 8 bits (numeração = quadro da fonte, resolução original)
#   mask_00.png ...               Máscara binária do RecorteSAM 1.0 no quadro do clique de cada plano
#   tempos.json                   Telemetria de tempo, IoU, parâmetros efetivos e VRAM por plano
#
# Pesos do RecorteSAM (SAM 2.1): baixados uma vez para ~/.cache/recorte-de-pessoa/pesos
# (ou a pasta da variável de ambiente RECORTE_PESOS). Os pesos do MatAnyone vêm do Hugging Face
# no primeiro uso (cache padrão do huggingface_hub).
#
# Dependências (as mesmas que o ambiente de GPU instalava):
#   Sistema: ffmpeg, git, wget, libgl1, libglib2.0-0 (no Mac: `brew install ffmpeg git wget`)
#   Python 3.11, com:
#     pip install "torch==2.5.1" "torchvision==0.20.1" "numpy<2" opencv-python-headless pillow
#     SAM2_BUILD_CUDA=0 pip install "git+https://github.com/facebookresearch/sam2.git"
#   Motor matanyone (MatAnyone 1):
#     pip install "git+https://github.com/pq-yang/MatAnyone.git"
#     python -c "from matanyone import InferenceCore; InferenceCore('PeiqingYang/MatAnyone')"
#   Motor matanyone2 (MatAnyone 2), num ambiente (venv) SEPARADO do MatAnyone 1: o 2 fixa um
#   huggingface_hub que o 1 não aceita. O pyproject do MatAnyone2 inclui a pasta config duas vezes e
#   o pip recusa; tira-se a linha repetida antes de instalar:
#     git clone --depth 1 https://github.com/pq-yang/MatAnyone2 MatAnyone2
#     sed -i '/force-include/,/^$/d' MatAnyone2/pyproject.toml   (no Mac: sed -i '' ...)
#     pip install ./MatAnyone2
#     python -c "from huggingface_hub import snapshot_download; snapshot_download('PeiqingYang/MatAnyone2')"
#   No CUDA, instale o torch da build CUDA certa para a placa (índice do PyTorch).

from __future__ import annotations

import argparse
import gc
import inspect
import json
import os
import shutil
import tempfile
import time
import urllib.request
from pathlib import Path

RECORTESAM_VARIANTES = {
    "tiny": (
        "configs/sam2.1/sam2.1_hiera_t.yaml",
        "sam2.1_hiera_tiny.pt",
        "https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_tiny.pt",
    ),
    "small": (
        "configs/sam2.1/sam2.1_hiera_s.yaml",
        "sam2.1_hiera_small.pt",
        "https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_small.pt",
    ),
    "base_plus": (
        "configs/sam2.1/sam2.1_hiera_b+.yaml",
        "sam2.1_hiera_base_plus.pt",
        "https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_base_plus.pt",
    ),
    "large": (
        "configs/sam2.1/sam2.1_hiera_l.yaml",
        "sam2.1_hiera_large.pt",
        "https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_large.pt",
    ),
}


def _pasta_pesos() -> str:
    return os.environ.get("RECORTE_PESOS") or str(Path.home() / ".cache" / "recorte-de-pessoa" / "pesos")


def _escolher_dispositivo(pedido: str = "auto") -> str:
    """cuda > mps > cpu quando `auto`; senão confere se o pedido existe."""
    import torch

    tem_cuda = torch.cuda.is_available()
    tem_mps = bool(getattr(torch.backends, "mps", None)) and torch.backends.mps.is_available()
    if pedido == "auto":
        return "cuda" if tem_cuda else ("mps" if tem_mps else "cpu")
    if pedido == "cuda" and not tem_cuda:
        raise RuntimeError("--dispositivo cuda pedido, mas o torch não vê CUDA nesta máquina.")
    if pedido == "mps" and not tem_mps:
        raise RuntimeError("--dispositivo mps pedido, mas o torch não vê o MPS (Apple Silicon) nesta máquina.")
    return pedido


def _sincronizar(dispositivo: str) -> None:
    import torch

    if dispositivo == "cuda":
        torch.cuda.synchronize()
    elif dispositivo == "mps":
        torch.mps.synchronize()


def _liberar(dispositivo: str) -> None:
    import torch

    gc.collect()
    if dispositivo == "cuda":
        torch.cuda.empty_cache()
    elif dispositivo == "mps":
        torch.mps.empty_cache()


def _env_dispositivo(dispositivo: str) -> dict:
    """Ambiente para o CLI do MatAnyone 2 seguir o dispositivo escolhido."""
    env = dict(os.environ)
    if dispositivo == "cpu":
        env["CUDA_VISIBLE_DEVICES"] = ""
    if dispositivo == "mps":
        env.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
    return env


def _garantir_ckpt_recortesam(modelo: str, pesos_dir: str | None = None) -> tuple[str, str, bool]:
    if modelo not in RECORTESAM_VARIANTES:
        raise ValueError(f"Variante RecorteSAM inválida: {modelo!r}. Use: {', '.join(RECORTESAM_VARIANTES)}")
    cfg, nome_ckpt, url = RECORTESAM_VARIANTES[modelo]
    destino = Path(pesos_dir or _pasta_pesos()) / nome_ckpt
    if destino.exists() and destino.stat().st_size > 0:
        return cfg, str(destino), False

    destino.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{nome_ckpt}.", suffix=".part", dir=str(destino.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "recorte-de-pessoa/1.0"})
        with urllib.request.urlopen(req, timeout=180) as resp, open(tmp_path, "wb") as out:
            shutil.copyfileobj(resp, out, length=1024 * 1024)
        os.replace(tmp_path, destino)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise
    return cfg, str(destino), True


def preparar_pesos(modelos: list) -> list:
    """Baixa os pesos que faltam para a pasta local de pesos, uma única vez."""
    feitos = []
    for mod in modelos:
        cfg, ckpt, baixou = _garantir_ckpt_recortesam(mod)
        feitos.append({"modelo": mod, "cfg": cfg, "ckpt": ckpt, "baixou": baixou})
    return feitos


def _cortar(src: str, a: int, b: int, dst: str, reverso: bool = False) -> None:
    """Quadros a..b (inclusos) da fonte, sem perda visível, opcionalmente de trás para a frente."""
    import subprocess

    vf = f"select='between(n\\,{a}\\,{b})',setpts=N/FRAME_RATE/TB" + (",reverse" if reverso else "")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            src,
            "-vf",
            vf,
            "-an",
            "-c:v",
            "libx264",
            "-crf",
            "10",
            "-pix_fmt",
            "yuv420p",
            dst,
        ],
        check=True,
    )


def _matting(
    motor: str,
    video: str,
    mask: str,
    out: str,
    max_size: int,
    warmup: int,
    erode: int,
    dilate: int,
    dispositivo: str = "cuda",
) -> list[str]:
    """Roda o MatAnyone (1 ou 2) e devolve a lista ordenada dos PNG de alfa."""
    import glob
    import subprocess

    import cv2

    os.makedirs(out, exist_ok=True)
    cap = cv2.VideoCapture(video)
    try:
        min_dim = min(cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    finally:
        cap.release()
    if max_size > 0 and min_dim <= max_size:
        max_size = -1  # o CLI do MatAnyone2 quebra (new_h indefinido) com limite maior que o vídeo

    if motor == "matanyone":
        from matanyone import InferenceCore

        sig_core = inspect.signature(InferenceCore).parameters
        if "device" in sig_core:
            core = InferenceCore("PeiqingYang/MatAnyone", device=dispositivo)
        else:
            core = InferenceCore("PeiqingYang/MatAnyone")
        kwargs = {
            "input_path": video,
            "mask_path": mask,
            "output_path": out,
            "save_image": True,
            "max_size": max_size,
        }
        sig = inspect.signature(core.process_video).parameters
        if "n_warmup" in sig:
            kwargs["n_warmup"] = warmup
        elif "warmup" in sig:
            kwargs["warmup"] = warmup
        if "r_erode" in sig:
            kwargs["r_erode"] = erode
        elif "erode_kernel" in sig:
            kwargs["erode_kernel"] = erode
        if "r_dilate" in sig:
            kwargs["r_dilate"] = dilate
        elif "dilate_kernel" in sig:
            kwargs["dilate_kernel"] = dilate
        core.process_video(**kwargs)
        del core
        _liberar(dispositivo)
    else:
        subprocess.run(
            [
                "matanyone2",
                "-i",
                video,
                "-m",
                mask,
                "-o",
                out,
                "--save-image",
                "--max-size",
                str(max_size),
                "--warmup",
                str(warmup),
                "--erode-kernel",
                str(erode),
                "--dilate-kernel",
                str(dilate),
            ],
            check=True,
            env=_env_dispositivo(dispositivo),
        )

    fs = sorted(
        glob.glob(f"{out}/**/pha/*.png", recursive=True),
        key=lambda p: (str(Path(p).parent), int(Path(p).stem) if Path(p).stem.isdigit() else Path(p).stem),
    )
    if not fs:
        raise RuntimeError(f"{motor}: nenhum PNG de alfa em {out}: {sorted(glob.glob(out + '/**', recursive=True))[:20]}")
    return fs


def _plano(
    video: str,
    p: dict,
    motor: str,
    recortesam_modelo: str,
    max_size: int,
    pedaco: int,
    warmup: int,
    erode: int,
    dilate: int,
    so_mascara: bool = False,
    dispositivo: str = "cuda",
) -> dict:
    import cv2
    import numpy as np
    import torch
    from hydra import initialize_config_module
    from hydra.core.global_hydra import GlobalHydra
    from sam2.build_sam import build_sam2
    from sam2.sam2_image_predictor import SAM2ImagePredictor

    t_total_0 = time.time()
    if dispositivo == "cuda":
        torch.cuda.reset_peak_memory_stats()

    def _ov(chave: str, padrao):
        valor = p.get(chave)
        return padrao if valor is None else valor

    modelo_efetivo = str(_ov("recortesam_modelo", recortesam_modelo))
    max_size_ef = int(_ov("max_size", max_size))
    warmup_ef = max(0, int(_ov("warmup", warmup)))
    erode_ef = max(0, int(_ov("erode", erode)))
    dilate_ef = max(0, int(_ov("dilate", dilate)))
    pedaco_ef = max(2, int(pedaco))

    q, a, b = int(p["quadro"]), int(p["inicio"]), int(p["fim"])
    if a > b:
        raise ValueError(f"Plano inválido: inicio ({a}) > fim ({b})")
    if not (a <= q <= b):
        raise ValueError(f"Quadro do clique ({q}) fora do plano [{a}, {b}]")

    pos = p.get("pos") or []
    neg = p.get("neg") or []
    caixa = p.get("caixa")
    if not pos and not caixa:
        raise ValueError(f"Plano [{a}, {b}] sem cliques positivos ('pos') nem 'caixa'.")

    sam_cfg, sam_ckpt, _ = _garantir_ckpt_recortesam(modelo_efetivo)

    with tempfile.TemporaryDirectory(prefix="recorte_pessoa_") as w:
        src = str(Path(video).resolve())

        cap = cv2.VideoCapture(src)
        try:
            H, W = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)), int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            cap.set(cv2.CAP_PROP_POS_FRAMES, q)
            ok, f = cap.read()
            if not ok or f is None:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                for _ in range(q + 1):
                    ok, f = cap.read()
                    if not ok or f is None:
                        break
        finally:
            cap.release()
        if not ok or f is None:
            raise RuntimeError(f"Quadro {q} não existe no vídeo")

        pts = np.array(list(pos) + list(neg), np.float32) if (pos or neg) else None
        lab = np.array([1] * len(pos) + [0] * len(neg), np.int32) if (pos or neg) else None
        box_arr = np.array(caixa, np.float32) if caixa is not None else None

        # 1) RecorteSAM 1.0 (SAM 2.1) em float32 limpo (sem autocast bf16) e refinamento em 2 passos
        t_sam_0 = time.time()
        GlobalHydra.instance().clear()
        with initialize_config_module("sam2", version_base="1.2"):
            sam_model = build_sam2(sam_cfg, sam_ckpt, device=dispositivo)
        pred = SAM2ImagePredictor(sam_model)

        with torch.inference_mode():
            pred.set_image(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
            masks_1, ious_1, low_res_1 = pred.predict(
                point_coords=pts,
                point_labels=lab,
                box=box_arr,
                multimask_output=True,
            )
            best = int(np.argmax(ious_1))
            masks, ious_2, _ = pred.predict(
                point_coords=pts,
                point_labels=lab,
                box=box_arr,
                mask_input=low_res_1[best : best + 1],
                multimask_output=False,
            )

        iou_passo1 = float(ious_1[best])
        iou_passo2 = float(ious_2[0])
        area_passo1 = int((masks_1[best] > 0).sum())
        mask0 = (masks[0] > 0).astype(np.uint8) * 255
        _sincronizar(dispositivo)
        segundos_recortesam = time.time() - t_sam_0

        del pred, sam_model, masks, masks_1, low_res_1
        _liberar(dispositivo)

        mask_path = f"{w}/mask.png"
        cv2.imwrite(mask_path, mask0)
        res = {"mask.png": cv2.imencode(".png", mask0)[1].tobytes()}

        if so_mascara:
            res["tempos.json"] = json.dumps(
                {
                    "plano": [a, b],
                    "quadro_clique": q,
                    "quadros": 0,
                    "segundos_recortesam": round(segundos_recortesam, 2),
                    "motor": motor,
                    "dispositivo": dispositivo,
                    "recortesam_modelo": modelo_efetivo,
                    "recortesam_precisao": "float32",
                    "recortesam_iou": [round(iou_passo1, 4), round(iou_passo2, 4)],
                    "recortesam_area_px": [area_passo1, int((mask0 > 0).sum())],
                    "so_mascara": True,
                },
                ensure_ascii=False,
            ).encode()
            return res

        # 2) MatAnyone em pedaços: para a frente (q..b) e para trás (q..a),
        #    reancorando cada pedaço novo pela máscara do último quadro do anterior (alfa > 50%).
        t_mat_0 = time.time()
        alfas = {}

        def correr(ini: int, fim: int, sentido: int) -> None:
            i0, mk = ini, mask_path
            while True:
                i1 = min(i0 + pedaco_ef - 1, fim) if sentido > 0 else max(i0 - pedaco_ef + 1, fim)
                lo, hi = min(i0, i1), max(i0, i1)
                clip = f"{w}/c_{lo}_{hi}_{sentido}.mp4"
                _cortar(src, lo, hi, clip, reverso=sentido < 0)
                fs = _matting(
                    motor, clip, mk, f"{w}/o_{lo}_{hi}_{sentido}", max_size_ef, warmup_ef, erode_ef, dilate_ef, dispositivo
                )
                for k, fp in enumerate(fs):
                    n = i0 + k * sentido
                    al = cv2.imread(fp, cv2.IMREAD_GRAYSCALE)
                    if al.shape != (H, W):
                        al = cv2.resize(al, (W, H), interpolation=cv2.INTER_CUBIC)
                    if n not in alfas:
                        alfas[n] = al
                if i1 == fim:
                    return
                if i1 not in alfas:
                    raise RuntimeError(f"Quadro de transição {i1} ausente nos alfas calculados.")
                mk = f"{w}/m_{i1}.png"
                cv2.imwrite(mk, (alfas[i1] > 127).astype(np.uint8) * 255)
                i0 = i1

        correr(q, b, +1)
        if q > a:
            correr(q, a, -1)
        _sincronizar(dispositivo)
        segundos_matting = time.time() - t_mat_0

        # VRAM de pico: só medível no processo atual e no CUDA (o MatAnyone 2 roda em processo à parte).
        vram_pico = round(torch.cuda.max_memory_allocated() / 1e9, 2) if dispositivo == "cuda" else 0.0

        for n in sorted(alfas.keys()):
            res[f"pha/{n:05d}.png"] = cv2.imencode(".png", alfas[n])[1].tobytes()
        res["tempos.json"] = json.dumps(
            {
                "plano": [a, b],
                "quadro_clique": q,
                "quadros": len(alfas),
                "segundos_recortesam": round(segundos_recortesam, 2),
                "segundos_recorteideal": round(segundos_matting, 2),
                "segundos_total": round(time.time() - t_total_0, 2),
                "motor": motor,
                "dispositivo": dispositivo,
                "recortesam_modelo": modelo_efetivo,
                "recortesam_precisao": "float32",
                "recortesam_iou": [round(iou_passo1, 4), round(iou_passo2, 4)],
                "recortesam_area_px": [area_passo1, int((mask0 > 0).sum())],
                "max_size": max_size_ef,
                "warmup": warmup_ef,
                "erode": erode_ef,
                "dilate": dilate_ef,
                "vram_pico_gb": vram_pico,
            },
            ensure_ascii=False,
        ).encode()
        return res


def _gravar(saida_path: Path, i: int, res: dict, tempos: list | None) -> None:
    for k, v in res.items():
        if k == "mask.png":
            (saida_path / f"mask_{i:02d}.png").write_bytes(v)
        elif k == "tempos.json":
            if tempos is not None:
                tempos[i] = json.loads(v)
        else:
            out_file = saida_path / k
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_bytes(v)


def main(
    video: str,
    cliques: str,
    saida: str = "recorte",
    motor: str = "matanyone2",
    dispositivo: str = "auto",
    recortesam_modelo: str = "tiny",
    max_size: int = 1080,
    pedaco: int = 600,
    warmup: int = 10,
    erode: int = 10,
    dilate: int = 10,
    so_planos: str = "",
    so_mascara: bool = False,
):
    assert motor in ("matanyone", "matanyone2"), "motor: matanyone ou matanyone2"
    with open(cliques, "r", encoding="utf-8") as f_clq:
        raw_planos = json.load(f_clq)
    planos = [raw_planos] if isinstance(raw_planos, dict) else list(raw_planos)
    if not planos:
        raise ValueError(f"Nenhum plano encontrado em {cliques}")

    indices = list(range(len(planos)))
    if so_planos.strip():
        indices = sorted({int(v) for v in so_planos.split(",") if v.strip()})
        fora = [i for i in indices if not 0 <= i < len(planos)]
        if fora:
            raise ValueError(f"--so-planos fora do intervalo 0..{len(planos) - 1}: {fora}")

    if not Path(video).is_file():
        raise FileNotFoundError(f"Vídeo não encontrado: {video}")

    disp = _escolher_dispositivo(dispositivo)
    print(f"[dispositivo] {disp}" + ("  (CPU: funciona, mas lento)" if disp == "cpu" else ""), flush=True)

    saida_path = Path(saida)
    pha_dir = saida_path / "pha"
    pha_dir.mkdir(parents=True, exist_ok=True)

    modelos = sorted({str(planos[i].get("recortesam_modelo") or recortesam_modelo) for i in indices})
    print("[pesos]", json.dumps(preparar_pesos(modelos), ensure_ascii=False), flush=True)

    args_plano = (motor, recortesam_modelo, max_size, pedaco, warmup, erode, dilate, so_mascara, disp)

    # Um plano por vez na GPU local; cada plano é gravado assim que termina.
    if so_mascara:
        for i in indices:
            res = _plano(video, planos[i], *args_plano)
            _gravar(saida_path, i, res, None)
            print(res["tempos.json"].decode("utf-8"), flush=True)
        return

    tempos_path = saida_path / "tempos.json"
    tempos_antigos: list = []
    if so_planos.strip() and tempos_path.exists():
        tempos_antigos = json.loads(tempos_path.read_text(encoding="utf-8"))
    tempos: list = list(tempos_antigos) + [None] * max(0, len(planos) - len(tempos_antigos))
    tempos = tempos[: len(planos)]

    for i in indices:
        print(f"[plano {i}] {planos[i].get('inicio')}..{planos[i].get('fim')}", flush=True)
        res = _plano(video, planos[i], *args_plano)
        _gravar(saida_path, i, res, tempos)

    final_tempos = [t for t in tempos if t is not None]
    with open(tempos_path, "w", encoding="utf-8") as f_out:
        json.dump(final_tempos, f_out, indent=2, ensure_ascii=False)
    print(json.dumps(final_tempos, indent=2, ensure_ascii=False))


def _cli() -> None:
    ap = argparse.ArgumentParser(
        description="Recorte de pessoa com alfa (RecorteIDEAL 1.0): RecorteSAM 1.0 + MatAnyone, na GPU local."
    )
    ap.add_argument("--video", required=True, help="Vídeo de entrada")
    ap.add_argument("--cliques", required=True, help="cliques.json (um plano ou lista de planos)")
    ap.add_argument("--saida", default="recorte", help="Pasta de saída (padrão: recorte)")
    ap.add_argument("--motor", default="matanyone2", choices=["matanyone", "matanyone2"])
    ap.add_argument(
        "--dispositivo",
        default="auto",
        choices=["auto", "cuda", "mps", "cpu"],
        help="auto = cuda > mps > cpu (padrão: auto)",
    )
    ap.add_argument("--recortesam-modelo", default="tiny", choices=list(RECORTESAM_VARIANTES))
    ap.add_argument("--max-size", type=int, default=1080)
    ap.add_argument("--pedaco", type=int, default=600)
    ap.add_argument("--warmup", type=int, default=10)
    ap.add_argument("--erode", type=int, default=10)
    ap.add_argument("--dilate", type=int, default=10)
    ap.add_argument("--so-planos", default="", help="Índices separados por vírgula (ex.: 1,2)")
    ap.add_argument("--so-mascara", action="store_true", help="Só o RecorteSAM 1.0 (grava mask_NN.png)")
    a = ap.parse_args()
    main(
        video=a.video,
        cliques=a.cliques,
        saida=a.saida,
        motor=a.motor,
        dispositivo=a.dispositivo,
        recortesam_modelo=a.recortesam_modelo,
        max_size=a.max_size,
        pedaco=a.pedaco,
        warmup=a.warmup,
        erode=a.erode,
        dilate=a.dilate,
        so_planos=a.so_planos,
        so_mascara=a.so_mascara,
    )


if __name__ == "__main__":
    _cli()
