curl -sSL -D - -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36" -o p.html https://www.mediafire.com/file/vm64xg0vta64qgl/GroundExplosionVDB.zip/file | grep -iE "^HTTP|location|server|content-type"; wc p.html; grep -oiE "<title>[^<]*|captcha|challenge|cf-[a-z-]+|error[^<]{0,80}" p.html | sort | uniq -c | head -20; grep -oE 'href="[^"]*download[^"]*"' p.html | head; grep -n -i "downloadButton" p.html | cut -c1-400 | head
python -c "
import bpy
try:
    import openvdb; print('openvdb ok',openvdb.LIBRARY_VERSION if hasattr(openvdb,'LIBRARY_VERSION') else '')
except Exception as e: print(e); import pyopenvdb
"
