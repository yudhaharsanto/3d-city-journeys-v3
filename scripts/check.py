"""Check the video profile and flag transitions for review. Frames start at 1."""
import json, subprocess, sys
from fractions import Fraction
from pathlib import Path
import numpy as np

path = Path(sys.argv[1]).resolve()
meta = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
video = next(s for s in meta['streams'] if s['codec_type']=='video')
audio = next((s for s in meta['streams'] if s['codec_type']=='audio'),None)
raw = subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:v:0','-vf','scale=180:320:flags=area','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
a=np.frombuffer(raw,dtype=np.uint8).reshape(-1,320,180)
diff=np.abs(np.diff(a.astype(np.int16),axis=0)).mean(axis=(1,2))
cuts=[97,229,321,420,504]
rate=float(Fraction(video['avg_frame_rate']))
duration=float(video.get('duration',meta['format']['duration']))
report=dict(dimensions=[video['width'],video['height']],fps=rate,seconds=duration,frame=len(a),
            audio_hz=int(audio['sample_rate']) if audio else None,
            audio_duration_difference_seconds=round(float(audio['duration'])-duration,4) if audio and 'duration' in audio else None,
            black_frames=(np.where(a.max(axis=(1,2))<10)[0]+1).tolist(),
            near_duplicates=(np.where(diff<.07)[0]+2).tolist(),
            largest_changes=(np.argsort(diff)[-5:][::-1]+2).tolist(),
            review_jumps=[int(i+2) for i,v in enumerate(diff) if i+2 not in cuts and v>max(18,3*np.median(diff[max(0,i-6):i+7]))])
report['v3_profile']=bool(report['dimensions']==[720,1280] and rate==24 and len(a)==576 and abs(duration-24)<.042)
print(json.dumps(report,indent=2))
