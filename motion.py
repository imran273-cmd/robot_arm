"""Host-side pose validation and single-cycle transport. Angles are commands, not measurements."""
import json
import time
from pathlib import Path

POSES=('HOME','APPROACH','PICK_OPEN','PICK_CLOSED','LIFT','PASS_ABOVE','PASS_RELEASE','REJECT_ABOVE','REJECT_RELEASE','PASS_RETREAT','REJECT_RETREAT')

def load_poses(path):
    data=json.loads(Path(path).read_text(encoding='utf-8'))
    if data.get('validated_on_hardware') is not True:
        raise ValueError('Calibration not validated on hardware; live operation locked')
    limits=data.get('limits',[]); p=data.get('poses',{})
    if len(limits)!=4 or any(not isinstance(v,list) or len(v)!=2 or any(type(x) is not int for x in v) or not 0<=v[0]<v[1]<=180 for v in limits):
        raise ValueError('Invalid joint limits')
    for name in POSES:
        angles=p.get(name)
        if not isinstance(angles,list) or len(angles)!=4 or any(type(a) is not int or not limits[i][0]<=a<=limits[i][1] for i,a in enumerate(angles)):
            raise ValueError(f'Invalid or missing pose: {name}')
    return p

def sequence(decision):
    if decision not in ('PASS','REJECT'): return ()
    return ('APPROACH','PICK_OPEN','PICK_CLOSED','LIFT',decision+'_ABOVE',decision+'_RELEASE',decision+'_RETREAT','HOME')

class SerialRobot:
    def __init__(self,port):
        import serial
        self.link=serial.Serial(port,115200,timeout=.2,write_timeout=2)
        time.sleep(2); self.link.reset_input_buffer()
    def close(self): self.link.close()
    def command(self,cmd,expected,timeout=12):
        self.link.write((cmd+'\n').encode('ascii')); self.link.flush()
        end=time.monotonic()+timeout
        while time.monotonic()<end:
            line=self.link.readline().decode('ascii',errors='replace').strip()
            if line==expected: return line
            if line.startswith('ERR'): raise RuntimeError(line)
        raise TimeoutError(f'No matching ACK for {cmd}; do not retry automatically')
    def ping(self): return self.command('PING','ACK PONG IQC3')
    def arm(self,angles):
        a=' '.join(map(str,angles));return self.command('ARM '+a,'ACK ARM '+a)
    def move(self,angles):
        a=' '.join(map(str,angles));return self.command('MOVE '+a,'ACK MOVE '+a)

def execute(robot,decision,poses):
    steps=sequence(decision)
    if not steps:return 'NOT_SENT'
    for name in steps: robot.move(poses[name])
    return 'MOTION_ACK_UNVERIFIED'
