import os,sys; sys.path.insert(0,os.path.dirname(__file__))
from assets import get
import json
T='rubble concrete_debris cracked_concrete broken_wall damaged_plaster rough_plaster_broken concrete_wall_008 rebar_reinforced_concrete asphalt_04 asphalt_02 dry_ground_rocks gravel_concrete red_brick_plaster_patch_02 brown_mud_dry burned_ground_01 rough_concrete grey_plaster_02 painted_plaster_wall brick_wall_006 muddy_tracks'.split()
H='kloppenheim_06_puresky kloppenheim_02_puresky belfast_sunset_puresky industrial_sunset_puresky kloofendal_48d_partly_cloudy_puresky aristea_wreck_puresky'.split()
os.makedirs('tex',exist_ok=True); os.makedirs('hdri',exist_ok=True)
for t in T:
    get(f'https://api.polyhaven.com/files/{t}','tex/_j')
    try: j=json.load(open('tex/_j'))
    except Exception as e: print('no',t,e); continue
    os.remove('tex/_j')
    for k,o in(('Diffuse','diff'),('nor_gl','nor'),('Rough','rough'),('Displacement','disp')):
        try: get(j[k]['2k']['jpg']['url'],f'tex/{t}_{o}.jpg')
        except Exception as e: print('miss',t,k,e)
for h in H:
    get(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/{h}_4k.hdr',f'hdri/{h}.hdr')
print(len(os.listdir('tex')),os.listdir('hdri'))
