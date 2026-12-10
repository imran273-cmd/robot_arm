"""Fixed pickup station, matte dark background, one ball per ROI."""
import cv2
import numpy as np

DEFAULT_ROI = (0.25, 0.15, 0.75, 0.85)


def inspect(frame, roi=DEFAULT_ROI):
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = (int(roi[0]*w), int(roi[1]*h), int(roi[2]*w), int(roi[3]*h))
    crop = frame[y1:y2, x1:x2]
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    # Bright foreground against a matte black background. Unknown colors are not accepted.
    fg = cv2.inRange(hsv, (0, 0, 85), (179, 255, 255))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, kernel)
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    ch, cw = crop.shape[:2]
    result = dict(decision='HOLD', reason='Tidak ada satu bola yang valid di ROI', yellow=0.0, white=0.0, center=None, radius=None)
    candidates = []
    for c in contours:
        area = cv2.contourArea(c)
        if area < max(150, .012 * cw * ch):
            continue
        bx, by, bw, bh = cv2.boundingRect(c)
        perimeter = cv2.arcLength(c, True)
        (cx, cy), r = cv2.minEnclosingCircle(c)
        circularity = 4*np.pi*area/(perimeter**2) if perimeter else 0
        # Do not ignore large partial objects touching the ROI.
        if bx <= 2 or by <= 2 or bx+bw >= cw-2 or by+bh >= ch-2:
            result['reason'] = 'Objek menyentuh batas ROI; posisikan ulang'
            return result, annotate(frame, roi, result)
        if circularity >= .70 and min(bw,bh)/max(bw,bh) >= .78 and area/(np.pi*r*r) >= .70 and r >= 12:
            candidates.append((cx,cy,r))
        else:
            result['reason'] = 'Bentuk objek tidak cukup bulat / ada gangguan'
            return result, annotate(frame, roi, result)
    if len(candidates) != 1:
        if len(candidates)>1: result['reason']='Lebih dari satu bola di ROI'
        return result, annotate(frame, roi, result)
    cx, cy, r = candidates[0]
    # Inner disk removes dark edge and background; all pixels count, including logo.
    mask = np.zeros((ch,cw), np.uint8)
    cv2.circle(mask, (round(cx),round(cy)), max(1,round(r*.82)), 255, -1)
    yellow = cv2.inRange(hsv, (5,75,85), (35,255,255))
    white = cv2.inRange(hsv, (0,0,125), (179,60,255))
    total = max(1,cv2.countNonZero(mask))
    yr = cv2.countNonZero(cv2.bitwise_and(yellow,mask))/total
    wr = cv2.countNonZero(cv2.bitwise_and(white,mask))/total
    result.update(yellow=round(yr*100,1),white=round(wr*100,1),center=[round(cx+x1),round(cy+y1)],radius=round(r))
    if yr >= .65 and wr <= .22:
        result.update(decision='PASS', reason='Bola kuning/oranye terdeteksi')
    elif wr >= .65 and yr <= .15:
        result.update(decision='REJECT', reason='Bola putih terdeteksi')
    else:
        result['reason']='Warna campuran / pencahayaan tidak meyakinkan'
    return result, annotate(frame,roi,result)


def annotate(frame, roi, result):
    img = frame.copy()
    h,w=img.shape[:2]
    color={'PASS':(70,205,110),'REJECT':(75,75,240),'HOLD':(0,195,255),'FAULT':(0,195,255)}[result['decision']]
    cv2.rectangle(img,(int(roi[0]*w),int(roi[1]*h)),(int(roi[2]*w),int(roi[3]*h)),color,2)
    if result.get('center') is not None:
        cv2.circle(img,tuple(result['center']),result['radius'],color,2)
    cv2.putText(img,result['decision'],(12,32),cv2.FONT_HERSHEY_SIMPLEX,.85,color,2,cv2.LINE_AA)
    return img


def consensus(results):
    last=results[-1].copy()
    last['frames']=[r['decision'] for r in results]
    if len(results)!=3 or any(r['decision'] not in ('PASS','REJECT') for r in results) or len(set(last['frames']))!=1:
        last.update(decision='HOLD',reason='Tiga frame belum memberikan keputusan valid yang sama')
        return last
    c=np.array([r['center'] for r in results]); radii=np.array([r['radius'] for r in results])
    if np.max(np.linalg.norm(c-c[0],axis=1)) > max(4, .20*radii[0]) or np.max(abs(radii-radii[0])) > max(3,.20*radii[0]):
        last.update(decision='HOLD',reason='Posisi/ukuran bola berubah antar-frame')
    return last


def demo_frame(kind):
    im=np.full((480,640,3), 30, np.uint8)
    if kind!='empty':
        color={'yellow':(15,165,250),'white':(235,235,235),'unknown':(220,80,40),'mixed':(15,165,250)}[kind]
        cv2.circle(im,(320,240),88,color,-1,cv2.LINE_AA)
        if kind=='mixed': cv2.ellipse(im,(320,240),(88,88),0,90,270,(235,235,235),-1)
        cv2.putText(im,'40+', (296,248),cv2.FONT_HERSHEY_SIMPLEX,.6,(40,40,40),2,cv2.LINE_AA)
    return im
