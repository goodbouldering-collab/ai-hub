import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const scene=new T.Scene(),cam=new T.OrthographicCamera(-4,4,4,-4,.01,80),render=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
render.setSize(960,960);render.setClearColor(0xf5f3ed);document.body.append(render.domElement);
cam.position.set(0,0,20);
const pm=new T.PMREMGenerator(render);scene.environment=pm.fromScene(new RoomEnvironment(),.03).texture;scene.environmentIntensity=.68;
function light(x,y,z,intensity,tint){let l=new T.DirectionalLight(tint,intensity);l.position.set(x,y,z);scene.add(l)}
light(-5,8,5,1.6,0xfff1de);light(4,5,-6,2.3,0xfff5e7);light(5,1,4,.42,0xd6e8ff);
function group(parent,x=0,y=0,z=0){let g=new T.Group();g.position.set(x,y,z);parent.add(g);return g}
const model=group(scene),lens=group(model,.12,-.27,.96);
const mat=(color,metalness=0,roughness=.45)=>new T.MeshStandardMaterial({color,roughness,metalness});
const flat=color=>new T.MeshBasicMaterial({color});
const ivory=mat(0xfff6de,.06,.34),teal=mat(0x125758,.04,.45),black=mat(0x161f24,.32,.35),rubber=mat(0x1a2123,.06,.66),dark=mat(0x070f14,.3,.26),metal=mat(0xc6c9c3,.86,.24),red=mat(0xf4431f,.22,.26),gold=mat(0xe8ac5e,.7,.25);
function mesh(g,geo,m,x,y,z){let a=new T.Mesh(geo,m);g.add(a);a.position.set(x,y,z);return a}
const box=(g,x,y,z,w,h,d,r,m)=>mesh(g,new RoundedBoxGeometry(w,h,d,3,r),m,x,y,z);
function cyl(g,x,y,z,r,h,m,vertical=false){let a=mesh(g,new T.CylinderGeometry(r,r,h,96),m,x,y,z);if(!vertical)a.rotation.x=Math.PI/2;return a}
const ring=(g,z,r,d,m)=>mesh(g,new T.TorusGeometry(r,d,8,100),m,0,0,z);
function canvas(w,h,paint){let c=document.createElement('canvas');c.width=w;c.height=h;let ctx=c.getContext('2d');paint(ctx);let tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;return tex}
function decal(g,x,y,z,w,h,map,op=1){let a=mesh(g,new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,transparent:true,opacity:op,depthWrite:false}),x,y,z);a.renderOrder=1;return a}
function text(g,x,y,z,w,h,t,color='#122c2e'){return decal(g,x,y,z,w,h,canvas(768,144,c=>{c.fillStyle=color;c.textAlign='center';c.font='bold 110px Arial';c.fillText(t,384,112,744)}))}
let shade=canvas(256,256,c=>{let grad=c.createRadialGradient(128,128,0,128,128,128);grad.addColorStop(0,'#251d19');grad.addColorStop(.5,'#39271555');grad.addColorStop(1,'#21160700');c.fillStyle=grad;c.fillRect(0,0,256,256)});
let shadow=decal(scene,0,-2.61,-4,7.7,1.05,shade,.30);
box(model,0,0,-.13,5.4,3.54,1.88,.39,ivory);
box(model,0,.04,-.53,5.45,3.44,.49,.23,black);
box(model,0,0,.05,5.46,3.59,1.76,.37,ivory);
box(model,0,-.625,.08,5.49,2.35,1.77,.31,teal);

box(model,0,-1.69,.03,5.17,.27,1.61,.13,black);
box(model,0,1.78,0,3.96,.105,.51,.052,black);
box(model,0,1.837,0,3.65,.03,.16,.01,dark);
for(let i=0;i<9;i++)box(model,-2.365+i*.087,-.677,.975,.036,1.54,.044,.017,teal);
for(let i=-1;i<=1;i+=2){let q=group(model,i*2.76,.72,0);q.rotation.y=i*Math.PI/2;cyl(q,0,0,0,.15,.15,metal);cyl(q,0,0,.08,.085,.02,dark)}
let button=group(model,2.18,1.78,.13);
cyl(button,0,0,0,.306,.136,metal,true);cyl(button,0,.081,0,.255,.125,red,true);
cyl(model,-2.11,1.799,0,.31,.181,black,true);cyl(model,-2.11,1.89,0,.292,.022,metal,true);
for(let i=0;i<36;i++){let a=i*Math.PI/18;box(model,-2.11+.31*Math.sin(a),1.802,.31*Math.cos(a),.024,.119,.023,.008,metal)}
box(model,-1.775,1.091,.946,1.36,.693,.16,.08,metal);box(model,-1.775,1.091,1.038,1.27,.60,.05,.025,black);
box(model,-1.775,1.091,1.07,1.175,.504,.044,.022,ivory);
for(let i=0;i<22;i++)box(model,-2.326+i*.0525,1.09,1.10,.018,.48,.018,.006,metal);
box(model,1.99,1.103,.93,.898,.685,.20,.099,black);box(model,1.99,1.103,1.041,.674,.483,.065,.032,mat(0x2b424a,.75,.10));
box(model,1.956,1.234,1.077,.46,.031,.01,.004,metal);
cyl(model,1.245,1.039,.948,.117,.051,black);cyl(model,1.245,1.039,.994,.076,.045,flat(0xfc5328));
text(model,-.04,1.248,.947,1.343,.309,'F R A M E');
let badge=group(model,2.024,-.062,.966);
cyl(badge,0,0,0,.273,.12,black);cyl(badge,0,0,.08,.232,.132,red);ring(badge,.143,.19,.01,red);
text(model,2.02,-1.268,.974,.717,.177,'S — 01','#eee6cc');
for(let i=0;i<4;i++)box(model,1.8+.15*i,-.782,.967,.115,.455,.014,.006,flat([0xef4c22,0xf48b22,0xe6bd64,0xe7e6cb][i]));
decal(model,.175,-.343,.982,3.5,3.4,shade,.65);
cyl(lens,0,0,.063,1.29,.18,black);cyl(lens,0,0,.196,1.236,.161,metal);ring(lens,.224,1.234,.024,metal);
const barrel=group(lens);
cyl(barrel,0,0,.427,1.174,.366,rubber);
for(let i=0;i<128;i++){let a=i*Math.PI/64;let grip=box(barrel,1.17*Math.cos(a),1.17*Math.sin(a),.454,.047,.029,.257,.009,black);grip.rotation.z=a}
cyl(barrel,0,0,.62,1.138,.09,black);ring(barrel,.667,1.089,.02,metal);
cyl(barrel,0,0,.677,.997,.056,rubber);ring(barrel,.704,.853,.032,dark);ring(barrel,.717,.795,.016,gold);
for(let i=0;i<6;i++)ring(barrel,.73+i*.011,.76-i*.037,.023,black);
cyl(barrel,0,0,.77,.57,.102,dark);
const glass=canvas(512,512,c=>{c.beginPath();c.arc(256,256,255,0,Math.PI*2);c.clip();let grad=c.createRadialGradient(267,237,44,256,256,255);
['#020612','#081725','#133237','#193249','#0f1322','#040811'].forEach((v,i)=>grad.addColorStop(i/5,v));c.fillStyle=grad;c.fillRect(0,0,512,512);
for(let i=0;i<18;i++){c.beginPath();c.arc(256,256,219-i*5,2.92,4.51);c.lineWidth=5;c.strokeStyle='rgba(113,215,211,'+(.027+i*.008)+')';c.stroke()}
c.fillStyle='#01030c';c.beginPath();c.arc(256,256,104,0,7);c.fill();
for(let [x,y,w,h,col] of [[147,102,82,29,'#b3fbff78'],[392,408,66,21,'#d982ed74'],[186,189,32,19,'#8ea4e37c'],[212,215,13,10,'#ffffffea']]){c.fillStyle=col;c.beginPath();c.ellipse(x,y,w,h,-.55,0,7);c.fill()}});
decal(barrel,0,0,.831,1.128,1.128,glass);
const marks=canvas(1024,1024,c=>{c.fillStyle='#f8f3df';c.textAlign='center';c.font='bold 38px Arial';for(let [s,offset] of [['F R A M E   O P T I C S',0],['3 5  m m    1 : 2 . 8',Math.PI]])[...s].forEach((v,i)=>{c.save();c.translate(512,512);c.rotate(offset+(i-(s.length-1)/2)*.062);c.fillText(v,0,-412);c.restore()})});
decal(barrel,0,0,.734,2.28,2.28,marks);
const flash=mesh(scene,new T.PlaneGeometry(9,9),new T.MeshBasicMaterial({color:0xfffbef,transparent:true,opacity:0,depthWrite:false}),0,0,10);flash.renderOrder=5;
const ease=t=>t*t*(3-2*t),step=(a,b,p)=>ease(Math.max(0,Math.min(1,(p-a)/(b-a))));
window.draw=p=>{let turn=step(0,.435,p),out=step(.48,.8,p),finish=step(.74,1,p);
model.rotation.set((1-turn)*.307,(turn-1)*.71,-.118*(1-turn),'YXZ');
let zoom=1.08+.075*Math.sin(turn*Math.PI)-.18*out;
model.scale.setScalar(zoom);model.position.set(.18*(1-turn),.04+.13*Math.sin(turn*3.14)-1.89*out-4.1*finish,0);
button.position.y=1.78-.122*Math.sin(Math.PI*step(.345,.46,p));
barrel.position.z=.23*Math.sin(turn*3.14)+.05;
flash.material.opacity=.9*Math.pow(Math.sin(Math.PI*step(.419,.495,p)),4);
shadow.position.y=-2.65-1.35*out;shadow.material.opacity=.275*(1-out);
render.render(scene,cam);return render.domElement.toDataURL('image/png')};
