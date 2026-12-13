"""Carrega o faster-whisper large-v3: CUDA float16 se houver GPU NVIDIA, senão CPU int8 (macOS e máquinas sem NVIDIA).
No Windows, registra as DLLs cublas/cudnn do pip."""
import os, site

def modelo():
    if hasattr(os, "add_dll_directory"):
        for sp in site.getsitepackages() + [site.getusersitepackages()]:
            for sub in ("cublas", "cudnn"):
                d = os.path.join(sp, "nvidia", sub, "bin")
                if os.path.isdir(d):
                    os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
    import ctranslate2
    from faster_whisper import WhisperModel
    if ctranslate2.get_cuda_device_count() > 0:
        return WhisperModel("large-v3", device="cuda", compute_type="float16")
    return WhisperModel("large-v3", device="cpu", compute_type="int8")
