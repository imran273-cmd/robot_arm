import base64, csv, os, threading, time
from datetime import datetime
from pathlib import Path
import cv2
import numpy as np
import requests
from flask import Flask, jsonify, render_template, request, send_file
from vision import inspect, consensus, annotate, demo_frame, DEFAULT_ROI

ROOT=Path(__file__).resolve().parent
app=Flask(__name__)
CAMERA_URL=os.environ.get('CAMERA_URL','http://192.168.1.18/capture')
FLIP=os.environ.get('CAMERA_FLIP','none')
LOG_DIR=ROOT/'logs'
LOCK=threading.Lock()
FIELDS=['time','mode','decision','reason','yellow','white','frames','cycle_ms','actuator']


def capture():
    response=requests.get(CAMERA_URL,timeout=(3,5))
    response.raise_for_status()
    frame=cv2.imdecode(np.frombuffer(response.content,np.uint8),cv2.IMREAD_COLOR)
    if frame is None: raise ValueError('Respons bukan gambar JPEG yang dapat dibaca')
    if FLIP=='horizontal': frame=cv2.flip(frame,1)
    elif FLIP=='vertical': frame=cv2.flip(frame,0)
    elif FLIP=='both': frame=cv2.flip(frame,-1)
    return frame


def jpeg(frame):
    ok,b=cv2.imencode('.jpg',frame,[cv2.IMWRITE_JPEG_QUALITY,85])
    if not ok: raise ValueError('JPEG encode failed')
    return 'data:image/jpeg;base64,'+base64.b64encode(b).decode('ascii')


def log_path(mode): return LOG_DIR/(mode+'_inspection.csv')


def append_log(mode,row):
    LOG_DIR.mkdir(exist_ok=True)
    path=log_path(mode)
    new=not path.exists() or path.stat().st_size==0
    with path.open('a',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS)
        if new: writer.writeheader()
        writer.writerow({k:row.get(k,'') for k in FIELDS})


@app.get('/')
def index(): return render_template('index.html',camera_url=CAMERA_URL)


@app.get('/api/connection')
def connection():
    if not LOCK.acquire(blocking=False): return jsonify(ok=False,message='Inspeksi sedang berjalan'),409
    try:
        f=capture()
        return jsonify(ok=True,message=f'Camera OK | {f.shape[1]} × {f.shape[0]}',image=jpeg(f))
    except Exception as e: return jsonify(ok=False,message=str(e)),503
    finally: LOCK.release()


@app.post('/api/inspect')
def run_inspect():
    data=request.get_json(silent=True) or {}
    mode=data.get('mode','demo'); kind=data.get('kind','yellow')
    if mode not in ('demo','camera') or kind not in ('yellow','white','unknown','mixed','empty'):
        return jsonify(error='Mode/sampel tidak valid'),400
    try:
        roi=tuple(float(x) for x in data.get('roi',DEFAULT_ROI))
        if len(roi)!=4 or not (0<=roi[0]<roi[2]<=1 and 0<=roi[1]<roi[3]<=1 and roi[2]-roi[0]>=.2 and roi[3]-roi[1]>=.2): raise ValueError()
    except (ValueError,TypeError): return jsonify(error='ROI tidak valid'),400
    if not LOCK.acquire(blocking=False): return jsonify(error='Inspeksi sedang berjalan'),409
    t=time.perf_counter()
    try:
        results=[]; frame=None
        try:
            for i in range(3):
                frame=demo_frame(kind) if mode=='demo' else capture()
                if frame.shape[0]<100 or frame.shape[1]<100: raise ValueError('Resolusi terlalu kecil')
                result,_=inspect(frame,roi); results.append(result)
                if i<2 and mode=='camera': time.sleep(.18)
            result=consensus(results)
        except Exception as e:
            result=dict(decision='FAULT',reason=str(e),yellow=0,white=0,frames=[r['decision'] for r in results],center=None,radius=None)
        result.update(time=datetime.now().isoformat(sep=' ',timespec='seconds'),mode=mode,cycle_ms=round((time.perf_counter()-t)*1000),actuator='SIMULATED' if mode=='demo' and result['decision'] in ('PASS','REJECT') else 'NOT_SENT')
        row={**result,'frames':' / '.join(result['frames'])}
        if data.get('record',True) is True: append_log(mode,row)
        result['image']=jpeg(annotate(frame,roi,result)) if frame is not None else None
        return jsonify(result)
    finally: LOCK.release()


@app.get('/api/history/<mode>')
def history(mode):
    if mode not in ('demo','camera'): return jsonify(error='invalid mode'),400
    with LOCK:
        p=log_path(mode)
        if p.exists():
            with p.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
        else: rows=[]
    counts={k:sum(r['decision']==k for r in rows) for k in ('PASS','REJECT','HOLD','FAULT')}
    return jsonify(counts=counts,rows=rows[-40:][::-1])


@app.get('/api/csv/<mode>')
def export(mode):
    if mode not in ('demo','camera'): return 'invalid mode',400
    p=log_path(mode)
    if not p.exists(): return 'Belum ada log',404
    return send_file(p,as_attachment=True,download_name=p.name)

if __name__=='__main__': app.run(host='127.0.0.1',port=int(os.environ.get('PORT','5000')),debug=False,threaded=True)
