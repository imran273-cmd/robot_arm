"""One cycle only, using real camera. Default is dry run. No automatic retries."""
import argparse, csv, time
from datetime import datetime
from pathlib import Path
from motion import load_poses, sequence, SerialRobot, execute
from vision import inspect, consensus

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',action='store_true');parser.add_argument('--port',default='COM3')
    parser.add_argument('--poses',default='calibration/poses.json');args=parser.parse_args()
    poses=load_poses(args.poses) if args.live else None
    from app import capture
    if args.live:
        print('Close Arduino Serial Monitor and stop Flask preview. Support arm; verify taught HOME and clear workspace. Physical power switch must be accessible.')
        if input('Type ARM to enable ONE cycle: ')!='ARM':return
    robot=None; decision='FAULT'; status='NOT_SENT'; reason=''; t=time.monotonic()
    try:
        results=[]
        for i in range(3):
            result,_=inspect(capture()); results.append(result)
            if i<2: time.sleep(.18)
        result=consensus(results);decision=result['decision'];reason=result['reason']
        print(decision,reason,result['yellow'],result['white']);print('Planned:',sequence(decision))
        if args.live and sequence(decision):
            robot=SerialRobot(args.port);robot.ping()
            status='COMMAND_STARTED_UNVERIFIED'; robot.arm(poses['HOME']);status=execute(robot,decision,poses)
            print('Inspect actual bin manually; ACK is not physical confirmation.')
    except Exception as e:
        reason=str(e);status='FAULT_MOTION_UNCERTAIN' if status=='COMMAND_STARTED_UNVERIFIED' else 'FAULT_NO_MOTION_COMMAND';print(reason)
        print('Stop; do not retry blindly. Support arm before switching servo power off.')
    finally:
        if robot:robot.close()
        p=Path('logs/commission.csv');p.parent.mkdir(exist_ok=True);new=not p.exists() or p.stat().st_size==0
        with p.open('a',newline='',encoding='utf-8') as f:
            w=csv.writer(f)
            if new:w.writerow(['time','mode','decision','status','reason','elapsed_ms'])
            w.writerow([datetime.now().isoformat(),'live' if args.live else 'dry',decision,status,reason,round((time.monotonic()-t)*1000)])
        print('Status:',status,'(servo may still hold position after serial closes)')
if __name__=='__main__':main()
