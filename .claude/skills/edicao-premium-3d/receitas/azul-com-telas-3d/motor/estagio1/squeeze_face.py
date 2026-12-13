import cv2, numpy as np, mediapipe as mp, sys
# face mesh landmarks: pupils approx via eye corners; 33/133 left eye corners, 362/263 right eye corners; 13/14 lips; 152 chin; 10 forehead
fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, refine_landmarks=True, max_num_faces=1)
for f in sys.argv[1:]:
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    if im.dtype != np.uint8: im = (im / 257).astype(np.uint8)
    H, W = im.shape[:2]
    r = fm.process(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    if not r.multi_face_landmarks: print(f, 'no face'); continue
    L = r.multi_face_landmarks[0].landmark
    P = lambda i: np.array([L[i].x * W, L[i].y * H])
    pupL = P(468); pupR = P(473)   # iris centers (refine_landmarks)
    mouth = (P(13) + P(14)) / 2
    eyec = (pupL + pupR) / 2
    ipd = np.linalg.norm(pupR - pupL)
    em = np.linalg.norm(mouth - eyec)
    # face width at cheekbones (234/454) and height forehead(10)-chin(152)
    fw = np.linalg.norm(P(454) - P(234)); fh = np.linalg.norm(P(152) - P(10))
    # outer eye corners distance vs eye width
    print(f.split('/')[-1], f'IPD={ipd:.1f}px eye-mouth={em:.1f}px ratio={ipd/em:.3f} | faceW/faceH={fw:.0f}/{fh:.0f}={fw/fh:.3f}')
