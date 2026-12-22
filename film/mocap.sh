cd /tmp; curl -sSL -o i.txt https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/cmu-mocap-index-text.txt; wc i.txt; grep -iE "crouch|duck|throw|rifle|gun|shoot|aim|crawl|kneel|dive|run|soldier|cover|hide|fall|stagger|shot|sneak|dodge|limp|wound" i.txt | cut -c1-110 | head -260
curl -sS "https://api.polyhaven.com/assets?t=hdris" | python3 -c "
import json,sys
for k,v in json.load(sys.stdin).items():
    t=v.get('tags',[])+v.get('categories',[])
    if any(x in t for x in ('overcast','sunset','sunrise/sunset','partly cloudy')) and 'outdoor' in t: print(k,t[:9])" | head -70
curl -sS "https://api.polyhaven.com/assets?t=textures" | python3 -c "
import json,sys
print(' '.join(k for k,v in json.load(sys.stdin).items() if any(x in k for x in ('concrete','brick','plaster','rubble','mud','gravel','asphalt','sand','dirt','rust','ground','debris','wall'))))"
