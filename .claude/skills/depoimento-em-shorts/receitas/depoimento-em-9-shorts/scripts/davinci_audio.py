# Runs INSIDE DaVinci Resolve via `run_script_unsafe`:
#   EDIT = r"<project>\_EDIT"; ONLY = [1, 2, 3]; exec(open(r"<skill>\scripts\davinci_audio.py", encoding="utf-8").read())
# Resolve's AI dialogue tools on the master audio of the numbered timelines, from project.json "audio_ai":
#   {"voice_isolation": 100, "dialogue_leveler": {"mode": "OPTIMIZE_MODERATE_LEVELS", "reduce_loud": true, "lift_soft": true,
#    "background_reduction": true}}
# Voice Isolation is set on the whole A1 track (continuous, no per-cut edges); the Dialogue Leveler is per A1 item
# (the API only has it on items). Measured on Shannon Hay: VI 100 took the pauses -15 dB and the HVAC hum tones to ~0 dB
# above the floor with speech bands within 1 dB; the leveler took the LRA 8.1 -> 5.3 LU with no level steps at the cuts.
import json, os
P = json.load(open(os.path.join(EDIT, "project.json"), encoding="utf-8"))
A = P["audio_ai"]; DL = A.get("dialogue_leveler")
p = resolve.GetProjectManager().GetCurrentProject()
ONLY = globals().get("ONLY") or list(range(1, 100))
tls = {t.GetName(): t for t in (p.GetTimelineByIndex(i) for i in range(1, p.GetTimelineCount() + 1)) if t}
report = {}
for name in sorted(tls):
    if not (name[:2].isdigit() and int(name[:2]) in ONLY): continue
    tl = tls[name]; p.SetCurrentTimeline(tl)
    vi = tl.SetVoiceIsolationState(1, {"isEnabled": bool(A.get("voice_isolation")), "amount": int(A.get("voice_isolation") or 0)})
    n_dl = 0; items = tl.GetItemListInTrack("audio", 1)
    for it in items:
        if DL:
            ok = [it.SetProperty("AudioDialogueLevelerEnabled", True),
                  it.SetProperty("AudioDialogueLevelerMode", getattr(resolve, "DIALOGUE_LEVELER_MODE_" + DL.get("mode", "OPTIMIZE_MODERATE_LEVELS"))),
                  it.SetProperty("AudioDialogueLevelerReduceLoudDialogue", bool(DL.get("reduce_loud", True))),
                  it.SetProperty("AudioDialogueLevelerLiftSoftDialogue", bool(DL.get("lift_soft", True))),
                  it.SetProperty("AudioDialogueLevelerBackgroundReduction", bool(DL.get("background_reduction", True)))]
            n_dl += all(ok)
        else:
            it.SetProperty("AudioDialogueLevelerEnabled", False)
    report[name] = dict(voice_isolation=tl.GetVoiceIsolationState(1), leveler=f"{n_dl}/{len(items)}")
resolve.GetProjectManager().SaveProject()
result = report
