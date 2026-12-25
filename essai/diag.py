import json,sys,base64,time,os
from selenium import webdriver
src=open('index.html').read()
os.makedirs('out',exist_ok=True)
JS=r'''
const res={}; const run=(name,f)=>{try{res[name]=f()}catch(e){res[name]='EXC '+e.message}};
run('info',()=>{const d=gl.getExtension('WEBGL_debug_renderer_info');return [navigator.userAgent,d&&gl.getParameter(d.UNMASKED_RENDERER_WEBGL),HDR,SAMPLES,gl.getSupportedExtensions().filter(x=>/float/.test(x)),devicePixelRatio]});
const stat=(fbo,w,h)=>{gl.bindFramebuffer(gl.READ_FRAMEBUFFER,fbo);const a=new Float32Array(w*h*4);while(gl.getError());gl.readPixels(0,0,w,h,gl.RGBA,gl.FLOAT,a);const e=gl.getError();let nan=0,inf=0,s=0,m=0,first=null;for(let i=0;i<a.length;i++){if(i%4==3)continue;const v=a[i];if(v!==v){nan++;if(!first)first=[(i>>2)%w,(i>>2)/w|0]}else if(!isFinite(v))inf++;else{s+=v;m=Math.max(m,v)}}return {e,nan,inf,first,mean:+(s/a.length).toFixed(5),max:+m.toFixed(3)}};
// noter la première erreur GL et son appel
const errs=[];for(const k in gl){if(typeof gl[k]==='function'&&k!=='getError'&&/^(draw|blit|clear|bind|tex|renderbuffer|framebuffer|use|uniform|enable|disable|polygon|generate)/.test(k)){const f=gl[k].bind(gl);gl[k]=(...a)=>{const r=f(...a);const e=gl.getError();if(e&&errs.length<12)errs.push(k+' '+e+' '+a.filter(x=>typeof x==='number').join(','));return r}}}
for(const t of [0,2.6,5.5,16]) run('t'+t,()=>{render(t);const o={};
 gl.bindFramebuffer(gl.FRAMEBUFFER,T.ms);o.ms=gl.checkFramebufferStatus(gl.FRAMEBUFFER);gl.bindFramebuffer(gl.FRAMEBUFFER,shFbo);o.sh=gl.checkFramebufferStatus(gl.FRAMEBUFFER);
 o.main=stat(T.main.f,T.w,T.h);o.mip0=stat(T.mips[0].f,T.mips[0].w,T.mips[0].h);o.up0=stat(T.ups[0].f,T.ups[0].w,T.ups[0].h);
 const p=new Uint8Array(4*T.w*T.h);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.readPixels(0,0,T.w,T.h,gl.RGBA,gl.UNSIGNED_BYTE,p);let s=0;for(let i=0;i<p.length;i++)if(i%4<3)s+=p[i];o.ecran=+(s/p.length).toFixed(2);return o});
res.errs=errs; return JSON.stringify(res);'''
variants={'normal':src,
 'sans-msaa':src.replace('const SAMPLES = min(4,','const SAMPLES = 0 * min(4,'),
 'sans-hdr':src.replace('const HDR = !!','const HDR = false && !!').replace('|| !!gl.getExtension("EXT_color_buffer_half_float")','')}
which=sys.argv[1]
# version vivante, sans mode test : ce que voit vraiment la personne
variants['vivant']=src
d=webdriver.Safari() if which=='safari' else webdriver.Chrome()
d.set_window_size(1024,700)
for n,s in variants.items():
    f=os.path.abspath(f'/tmp/{n}.html'); open(f,'w').write('<!doctype html><meta charset="utf-8"><script>window.TEST='+('0' if n=='vivant' else '1')+';window.onerror=(m)=>{window.ERRMSG=m}</script>'+s)
    try:
        d.get('http://localhost:8123/'+n+'.html'); time.sleep(5)
        print('==',which,n,d.execute_script('return [window.ready,window.ERRMSG]'))
        if n=='vivant': d.save_screenshot(f'out/{which}-vivant.png'); continue
        for k,v in json.loads(d.execute_script(JS)).items(): print('  ',k,json.dumps(v))
        print('   url',d.current_url); d.save_screenshot(f'out/{which}-{n}.png')
    except Exception as e: print('ECHEC',which,n,str(e)[:600])
d.quit()
