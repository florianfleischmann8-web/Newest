import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl import *
import shots,bl
def main(shot,frames,scale,spp,out,exr=True):
    sc=reset(); t0=time.time(); a,b=min(frames),max(frames); F=sorted(set(list(range(max(0,a-1),b+2)))) if b-a<60 else sorted({x for f in frames for x in(f-1,f,f+1)})
    getattr(shots,shot)([float(f) if 0 else f for f in F]); print('setup',round(time.time()-t0),'s objs',len(sc.objects))
    r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.adaptive_min_samples=8; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=6; c.volume_bounces=1; c.transparent_max_bounces=10; c.sample_clamp_indirect=8; c.sample_clamp_direct=60; c.caustics_reflective=False; c.caustics_refractive=False
    for k,v in(('volume_step_rate',1.),('volume_max_steps',160),('volume_preview_step_rate',1.)):
        try: setattr(c,k,v)
        except Exception as e: print(k,e)
    if shot=='s5': c.volume_biased=True
    r.resolution_x=int(1920*scale); r.resolution_y=int(804*scale); r.use_motion_blur=True; r.motion_blur_shutter=.5; r.fps=24; r.use_persistent_data=True; sc.view_layers[0].use_pass_mist=True; sc.world.mist_settings.start=0; sc.world.mist_settings.depth=200; sc.world.mist_settings.falloff='LINEAR'
    s=r.image_settings
    try: s.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    s.file_format='OPEN_EXR_MULTILAYER'; s.color_depth='16'; s.exr_codec='ZIP'
    for f in frames:
        if os.path.exists(f'{out}/{shot}_{f:04d}.exr'): continue
        t1=time.time(); sc.frame_set(f); upd(f); updl(f); r.filepath=f'{out}/{shot}_{f:04d}.exr'; bpy.ops.render.render(write_still=True); print(shot,f,round(time.time()-t1,1),'s',flush=True)
if __name__=='__main__':
    shot=sys.argv[1]; fr=[int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] or '-' not in sys.argv[2] else list(range(int(sys.argv[2].split('-')[0]),int(sys.argv[2].split('-')[1])+1)); os.makedirs(sys.argv[5],exist_ok=True); main(shot,fr,float(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
