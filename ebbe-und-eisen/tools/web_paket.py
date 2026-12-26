#!/usr/bin/env python3
"""Macht aus build/web ein Paket mit eigener Ladeseite; die große wasm-Datei wird geteilt (< 32 MB je Datei).
Aufruf: python3 tools/web_paket.py"""
import os, shutil
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build")
W, O = os.path.join(R, "web"), os.path.join(R, "paket")
os.makedirs(O, exist_ok=True)
for f in ("index.js", "index.pck", "index.audio.worklet.js", "index.audio.position.worklet.js"):
    shutil.copy(os.path.join(W, f), os.path.join(O, "spiel.bin" if f.endswith(".pck") else f))
data = open(os.path.join(W, "index.wasm"), "rb").read()
half = len(data) // 2
for i, part in enumerate((data[:half], data[half:])):
    open(os.path.join(O, "motor%d.bin" % (i + 1)), "wb").write(part)
pck = os.path.getsize(os.path.join(W, "index.pck"))
open(os.path.join(O, "index.html"), "w").write('''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>Ebbe &amp; Eisen</title>
<meta name="claude:search" content="Ebbe &amp; Eisen: ein Festungsduell im Browser. Zwei Burgen an einem Damm im Watt, man spannt ein Geschütz, ruft Schwertkämpfer, Reiter und Katapulte und achtet auf Ebbe und Flut. Mittelalterliches Strategie- und Burgverteidigungsspiel mit Feldzug, Endlosmodus und Werkstatt, für Handy im Querformat und PC.">
<style>
html,body{margin:0;height:100%;overflow:hidden;background:#1d140e;color:#eadbb4;font:18px/1.4 system-ui,sans-serif;touch-action:none;-webkit-user-select:none;user-select:none}
canvas{display:block;outline:none}
#load,#turn{position:fixed;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;text-align:center;background:linear-gradient(#3d2a1c,#1d140e);padding:24px;box-sizing:border-box}
#load b{font-size:44px}#bar{width:min(320px,70vw);height:12px;background:#0d0906}#bar i{display:block;height:100%;width:0;background:#c9922f}
#gpu{max-width:560px;color:#ffb27a}
#turn{display:none;background:#1d140eee}
@media(orientation:portrait) and (max-width:700px){#turn{display:flex}}
</style></head><body>
<canvas id="canvas" tabindex="0"></canvas>
<div id="load"><b>Ebbe &amp; Eisen</b><div id="bar"><i></i></div><span id="msg">Lädt …</span><small id="gpu"></small></div>
<div id="turn"><b>Bitte drehe dein Handy quer</b><span>Das Spiel läuft im Querformat.</span></div>
<script src="index.js"></script>
<script>
{
const total=@TOTAL, bar=document.querySelector('#bar i'), msg=document.getElementById('msg'), real=window.fetch.bind(window);
let got=0;
async function part(url){
  const r=await real(url); if(!r.ok) throw new Error(url+': '+r.status);
  if(!r.body) return new Uint8Array(await r.arrayBuffer());
  const rd=r.body.getReader(), out=[];
  for(;;){const {done,value}=await rd.read(); if(done) break; out.push(value); got+=value.length; const p=Math.min(100,got/total*100); bar.style.width=p+'%'; msg.textContent='Lädt … '+Math.round(p)+' %';}
  return new Blob(out);
}
// Die Engine fragt nach index.wasm; geliefert werden die beiden Hälften.
window.fetch=async(u,o)=>{
  const n=String(u&&u.url||u);
  if(n.endsWith('index.wasm')){const ps=await Promise.all([part('motor1.bin'),part('motor2.bin')]); return new Response(new Blob(ps),{headers:{'Content-Type':'application/wasm'}});}
  if(n.endsWith('index.pck')) return new Response(new Blob([await part('spiel.bin')]));
  return real(u,o);
};
// Schwache Geräte: Die Auflösung sinkt schrittweise, bis das Spiel flüssig läuft.
const own=Object.getOwnPropertyDescriptor(window,'devicePixelRatio')||Object.getOwnPropertyDescriptor(Window.prototype,'devicePixelRatio');
const native=()=>own&&own.get?own.get.call(window):1;
let quality=1, running=false, t0=0, last=0, n=0, worst=0, slow=0, before=0, old=1, check=0, rest=0;
try{Object.defineProperty(window,'devicePixelRatio',{configurable:true,get:()=>Math.min(native(),2560/Math.max(innerWidth,innerHeight,1))*quality});}catch(e){}
const watch=t=>{
  requestAnimationFrame(watch);
  if(!running||document.hidden||!t0){t0=last=t;n=worst=0;return}
  n++; worst=Math.max(worst,t-last); last=t;
  if(t-t0<1500) return;
  const fps=n*1000/(t-t0); t0=0;
  if(worst>700) return;                       // Ladepause, sagt nichts über die Geschwindigkeit
  if(check){                                  // Hat die letzte Senkung geholfen? Sonst zurück, z. B. wenn ein Stromsparmodus auf 30 Bilder begrenzt
    if(--check===0&&fps<before*1.12){quality=old;rest=40;}
    return;
  }
  if(rest>0){rest--;return}
  slow=fps<40?slow+1:0;
  if(slow>1&&quality>0.45){before=fps;old=quality;quality=Math.max(0.45,quality*Math.min(0.85,Math.max(0.6,Math.sqrt(fps/45))));slow=0;check=2;}
};
requestAnimationFrame(watch);
// Ohne Grafikkarte rechnet der Prozessor jedes Bild: darauf hinweisen, denn das lässt sich im Browser abstellen.
try{
  const gl=document.createElement('canvas').getContext('webgl2'), x=gl&&gl.getExtension('WEBGL_debug_renderer_info');
  const card=gl?String(gl.getParameter(x?x.UNMASKED_RENDERER_WEBGL:gl.RENDERER)):'';
  window.ebbeKarte={name:card};
  if(/swiftshader|llvmpipe|basic render|software/i.test(card)) document.getElementById('gpu').textContent='Dein Browser nutzt gerade keine Grafikkarte, das Spiel läuft deshalb langsamer. Abhilfe: in den Browser-Einstellungen unter „System“ die Hardwarebeschleunigung einschalten und den Browser neu starten.';
  const lose=gl&&gl.getExtension('WEBGL_lose_context'); if(lose) lose.loseContext();
}catch(e){}
const fail=e=>{msg.textContent='Start nicht möglich: '+(e&&e.message||e)};
try{
  const engine=new Engine({args:[],canvasResizePolicy:2,executable:'index',mainPack:'index.pck',focusCanvas:true,fileSizes:{'index.pck':@PCK,'index.wasm':@WASM},gdextensionLibs:[],ensureCrossOriginIsolationHeaders:false});
  engine.startGame().then(()=>{const hint=document.getElementById('gpu').textContent; setTimeout(()=>{document.getElementById('load').style.display='none';running=true},hint?3500:0)},fail);
}catch(e){fail(e)}
}
</script></body></html>
'''.replace('@TOTAL', str(len(data) + pck)).replace('@PCK', str(pck)).replace('@WASM', str(len(data))))
print({f: os.path.getsize(os.path.join(O, f)) for f in os.listdir(O)})
