"""Prepare a working copy, preview shots, or render a V3 film. Python 3.10+, NumPy, Pillow."""
import argparse, json, lzma, os, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

def run(*cmd):
    subprocess.run(cmd,check=True)

def prepare(work,place):
    if work.exists():
        raise SystemExit('Choose a new project directory.')
    shutil.copytree(Path(__file__).resolve().parents[1]/'assets'/'jogja',work)
    if place:
        for name in ('geometry.xz','parts.json','music.flac'):
            (work/name).unlink()
        (work/'story.json').unlink()
        (work/'place.json').rename(work/'story.json')
        print('Edit story.json and provide local geometry in meshes.npz under',work)
        return
    (work/'place.json').unlink()
    sizes=json.loads((work/'parts.json').read_text(encoding='utf8'))
    data=np.frombuffer(lzma.decompress((work/'geometry.xz').read_bytes()),dtype='<f4').reshape(-1,12)
    if sum(sizes.values())!=len(data):
        raise ValueError('The geometry file is incomplete.')
    groups=np.split(data,np.cumsum(list(sizes.values()))[:-1])
    np.savez_compressed(work/'meshes.npz',**dict(zip(sizes,groups)))
    print('Edit the working copy in',work)

def render(work,preview,frames,silent,backend):
    if not (work/'meshes.npz').is_file():
        raise SystemExit('Add local 3D geometry as meshes.npz before rendering. See references/style.md.')
    if not preview and not silent and not (work/'music.flac').is_file():
        raise SystemExit('Provide music.flac or use --silent.')
    os.chdir(work)
    sys.path.insert(0,str(work))
    run('g++','-O3','-fopenmp','-fPIC','-shared','view.cpp','-o','view.so')
    from render import get
    from compose import compose
    from shot import cuts, shot
    folder=Path('previews' if preview else 'reel/frames')
    folder.mkdir(parents=True,exist_ok=True)
    if not preview and (list(folder.glob('*.png')) or Path('reel/project.json').exists() or Path('film.mp4').exists()):
        raise SystemExit('Choose a fresh working copy to preserve the previous export.')
    for f in (frames if preview else range(1,577)):
        if not 1<=f<=576:raise ValueError(f)
        img=get(f,2)
        if shot(f)[0] in (1,2) and f not in cuts and f+1 not in cuts:
            sides=get(f-.30,1.25).astype('f')+get(f+.30,1.25)
            img=np.rint(img*.51+sides*.245).clip(0,255).astype('uint8')
        Image.fromarray(compose(f,img)).save(folder/f'{f:04}.png',compress_level=1)
        if preview or f%24==0: print(f,flush=True)
    if preview:return
    if not silent:
        run('ffmpeg','-v','error','-n','-i','music.flac','-ar','48000','-ac','2','reel/mix.wav')
    if backend=='baku':
        edit=json.loads(Path('cut.json').read_text())
        if silent:edit.pop('audio',None)
        Path('edit.json').write_text(json.dumps(edit))
        run('ba','edit','conform','--project','reel','--size','720x1280','--rate','24/1','--args','@edit.json')
        report=json.loads(subprocess.check_output(['ba','edit','verify','--project','reel','--rev','0']))
        Path('verify.json').write_text(json.dumps(report,indent=2))
        video=report['movies'][0]
        if video['frames']!=576 or video['black_frames']: raise ValueError('Review verify.json')
        shutil.copyfile(Path(report['directory'])/video['file'],'film.mp4')
    else:
        audio=[] if silent else ['-i','reel/mix.wav','-c:a','aac','-b:a','192k','-af','apad,atrim=duration=24,afade=t=out:st=23.9:d=0.1']
        run('ffmpeg','-v','error','-n','-framerate','24','-start_number','1','-i','reel/frames/%04d.png',*audio,'-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','-t','24','film.mp4')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['prepare','preview','video'])
    p.add_argument('--place',action='store_true',help='Prepare a new place without Jogja geometry or audio')
    p.add_argument('folder',type=Path)
    p.add_argument('--frame',nargs='+',type=int,default=[49,156,294,368,496,541])
    p.add_argument('--silent',action='store_true')
    p.add_argument('--export',choices=['baku','ffmpeg'],default='ffmpeg')
    a=p.parse_args()
    if a.mode=='prepare':prepare(a.folder.resolve(),a.place)
    else:render(a.folder.resolve(),a.mode=='preview',a.frame,a.silent,a.export)
