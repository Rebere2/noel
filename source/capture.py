# étape 1 : rend la scène 3D (scene.html) en images dans cap/   ->  python3 capture.py
import base64,time,os
from playwright.sync_api import sync_playwright
ICI=os.path.dirname(os.path.abspath(__file__)); out=ICI+'/cap'; ts=[i/20 for i in range(20*19)]
os.makedirs(out,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1440,'height':720}); pg.on('pageerror',lambda e:print('ERR',str(e)[:900]))
    pg.add_init_script('window.TEST=1'); pg.goto('file://'+ICI+'/scene.html'); pg.wait_for_function('window.ready',timeout=60000)
    a=time.time()
    for t in ts:
        d=pg.evaluate(f"(render({t}),cv.toDataURL('image/jpeg',.96))"); open(f'{out}/{round(t*20):04d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
    print(len(ts),'images',round(time.time()-a),'s'); b.close()
