"""Generate layered, hand-painted anime nature background plates for CI."""
from pathlib import Path
import cv2
import numpy as np

OUT = Path("dist/anime-nature")
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1280, 720

def rgba():
    return np.zeros((H, W, 4), dtype=np.uint8)

# Sky: soft dawn gradient with warm horizon.
sky = rgba()
for y in range(H):
    t = y / (H - 1)
    top = np.array([247, 190, 160], dtype=float)
    bottom = np.array([255, 232, 190], dtype=float)
    sky[y, :, :3] = (top * (1-t) + bottom*t).astype(np.uint8)
sky[:, :, 3] = 255
for x, y, rx, ry in [(180,150,90,25),(470,105,120,30),(930,175,100,26),(1120,95,75,20)]:
    cv2.ellipse(sky,(x,y),(rx,ry),0,0,360,(255,248,232,180),-1,cv2.LINE_AA)
cv2.imwrite(str(OUT/"sky.png"), sky)

# Far mountains and a distant, luminous valley.
far = rgba()
far_poly = np.array([[0,430],[150,260],[260,360],[440,190],[610,365],[790,225],[980,385],[1120,270],[1280,410],[1280,720],[0,720]],np.int32)
cv2.fillPoly(far,[far_poly],(190,190,218,255),cv2.LINE_AA)
cv2.polylines(far,[far_poly[:10]],False,(231,220,224,255),5,cv2.LINE_AA)
ridge = np.array([[0,520],[180,390],[340,470],[520,335],[720,490],[900,365],[1080,470],[1280,390],[1280,720],[0,720]],np.int32)
cv2.fillPoly(far,[ridge],(150,205,186,255),cv2.LINE_AA)
cv2.imwrite(str(OUT/"mountains.png"),far)

# Midground rolling green hills, layered pine and blossom trees.
mid = rgba()
hill = np.array([[0,490],[170,380],[360,450],[560,350],[760,455],[980,365],[1280,470],[1280,720],[0,720]],np.int32)
cv2.fillPoly(mid,[hill],(111,178,129,255),cv2.LINE_AA)
for x,y,s in [(90,440,1.0),(250,425,.8),(470,410,1.1),(760,425,.9),(1040,410,1.0),(1200,440,.8)]:
    cv2.rectangle(mid,(int(x-9*s),int(y)),(int(x+9*s),H),(92,105,78,255),-1)
    for dx,dy,r,c in [(-25,-20,35,(104,157,117,255)),(12,-42,42,(119,177,129,255)),(38,-12,32,(139,187,136,255))]:
        cv2.circle(mid,(int(x+dx*s),int(y+dy*s)),int(r*s),c,-1,cv2.LINE_AA)
    for dx,dy in [(-20,-45),(12,-70),(35,-30)]:
        cv2.circle(mid,(int(x+dx*s),int(y+dy*s)),int(8*s),(247,190,195,255),-1,cv2.LINE_AA)
cv2.imwrite(str(OUT/"forest.png"),mid)

# Foreground stream bank, flowering grass and a winding blue stream.
front = rgba()
bank = np.array([[0,560],[190,520],[360,585],[560,535],[760,590],[980,525],[1280,565],[1280,720],[0,720]],np.int32)
cv2.fillPoly(front,[bank],(66,137,94,255),cv2.LINE_AA)
water = np.array([[0,655],[190,610],[390,635],[590,585],[790,625],[1000,585],[1280,620],[1280,720],[0,720]],np.int32)
cv2.fillPoly(front,[water],(126,190,207,255),cv2.LINE_AA)
cv2.polylines(front,[water[:7]],False,(202,231,220,255),7,cv2.LINE_AA)
rng=np.random.default_rng(12)
for _ in range(150):
    x=int(rng.integers(0,W)); y=int(rng.integers(520,H))
    if y>650 and rng.random()<.65: continue
    col=[(250,220,170,255),(244,177,190,255),(246,238,211,255),(190,215,154,255)][int(rng.integers(0,4))]
    cv2.circle(front,(x,y),int(rng.integers(2,6)),col,-1,cv2.LINE_AA)
cv2.imwrite(str(OUT/"foreground.png"),front)
print("Generated four anime nature background layers in", OUT)
