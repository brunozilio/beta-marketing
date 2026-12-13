import cv2,json,os,sys
D=os.environ.get("LEE_SRC") or sys.exit("Defina LEE_SRC com a pasta do bruto da palestra (Cam A/, Cam B/, ZOOM0007/, REELS/).")
J=json.load(open(D+"/REELS/02_decupado_/cortes_.json"))["reels"]["R2_Cheque"]
segs=J["segments"]; print(J["duration"])
cap=cv2.VideoCapture("r2/plate.mp4"); fps=cap.get(cv2.CAP_PROP_FPS)
tiles=[]
for k,s in enumerate(segs):
    d=(segs[k+1]["reel_in"] if k+1<len(segs) else J["duration"])-s["reel_in"]
    print(k,s["cam"],round(s["reel_in"],2),round(d,2))
    cap.set(cv2.CAP_PROP_POS_FRAMES,int((s["reel_in"]+d*0.4)*fps)); ok,f=cap.read()
    f=cv2.resize(f,(960,540))
    for x in range(0,960,120): cv2.line(f,(x,0),(x,540),(0,255,255),1); cv2.putText(f,str(x*4),(x+2,12),0,0.4,(0,255,255),1)
    for y in range(0,540,135): cv2.line(f,(0,y),(960,y),(0,255,255),1); cv2.putText(f,str(y*4),(2,y+12),0,0.4,(0,255,255),1)
    cv2.putText(f,f"#{k} {s['cam']}",(400,520),0,0.8,(0,0,255),2); tiles.append(f)
rows=[cv2.hconcat(tiles[i:i+3]+[tiles[0]*0]*(3-len(tiles[i:i+3]))) for i in range(0,len(tiles),3)]
cv2.imwrite("r2/shots.jpg",cv2.vconcat(rows))
