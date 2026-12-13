import json,subprocess,sys,os
D=os.environ.get("LEE_SRC") or sys.exit("Defina LEE_SRC com a pasta do bruto da palestra (Cam A/, Cam B/, ZOOM0007/, REELS/).")
J=json.load(open(D+"/REELS/02_decupado_/cortes_.json")); name=sys.argv[1]; tag=sys.argv[2]
ZA=J["zoom_of_camA_t0"]; C=J["cams"]
F={"A":D+"/Cam A/C0066_1.mp4","B2":D+"/Cam B/FX3_0302.MP4","B3":D+"/Cam B/FX3_0303.MP4","B4":D+"/Cam B/FX3_0304.MP4","B4b":D+"/Cam B/FX3_0304.MP4"}
segs=J["reels"][name]["segments"]; cmd=["ffmpeg","-v","error","-y"]
for s in segs:
    zs=ZA if s["cam"]=="A" else C[s["cam"]]
    cmd+=["-ss",f'{s["talk_in"]+ZA-zs:.4f}',"-t",f'{s["talk_out"]-s["talk_in"]:.4f}',"-i",F[s["cam"]]]
fc="".join(f"[{i}:v]scale=3840:2160,fps=24000/1001,setsar=1,curves=all='0/0 0.25/0.15 0.5/0.47 0.75/0.82 1/1',eq=saturation=1.45:contrast=1.08,setpts=PTS-STARTPTS[v{i}];" for i in range(len(segs)))
fc+="".join(f"[v{i}]" for i in range(len(segs)))+f"concat=n={len(segs)}:v=1:a=0[v]"
subprocess.run(cmd+["-filter_complex",fc,"-map","[v]","-c:v","libx264","-preset","veryfast","-crf","16","-x264-params","rc-lookahead=8:threads=4:sync-lookahead=0","-bf","2","-pix_fmt","yuv420p",f"{tag}/plate_g.mp4"],check=True)
subprocess.run(["ffmpeg","-v","error","-y","-i",D+f"/REELS/02_decupado_/{name}.mp4","-vn","-ac","2","-ar","48000",f"{tag}/voice.wav"],check=True)
print("ok")
