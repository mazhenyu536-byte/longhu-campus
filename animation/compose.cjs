const fs=require('fs'),{spawn}=require('child_process'),{once}=require('events')
const test=process.argv.includes('sample')
if(test)fs.mkdirSync('sample',{recursive:true})
const W=1920,H=1080,N=W*H*3
const paths=(p,f)=>p+'/'+String(f).padStart(4,'0')+'.jpg'
const inputs=[]
const indices=test?[10,24,42,57,72,83,92,108,119,132,148,167,193,215,249,272,307,333,396,417,432,455,492,696]:Array.from({length:1152},(_,i)=>i)
for(const f of indices){
 if(f<456)inputs.push(paths('study',f))
 if(f>=408)inputs.push(paths('color',f))
}
for(const p of inputs)if(!fs.existsSync(p)||fs.statSync(p).size<20000)throw Error(p)
fs.writeFileSync('order.txt',inputs.map(x=>'file '+x+'\n').join(''))
const ff=a=>spawn('ffmpeg',['-nostdin','-y','-hide_banner','-loglevel','error',...a],{windowsHide:true,stdio:['pipe','pipe','inherit']})
const read=ff(['-threads','4','-r','24','-f','concat','-safe','1','-i','order.txt','-an','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','pipe:1'])
const raw=['-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','pipe:0']
const grade="scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,hqdn3d=0.72:0.57:2.09:1.69,unsharp=5:5:0.23:3:3:0,vignette=angle=0.369"
const sound='[1:a]volume=1.035[mel];[2:a]volume=0.79[fx];[mel][fx]amix=inputs=2:normalize=0,alimiter=limit=0.86:level=0:latency=1,afade=out:st=47.1:d=0.9[out]'
const tracks=['乐器.wav','音效.wav'].every(f=>fs.existsSync(f))?['-i','乐器.wav','-i','音效.wav','-filter_complex_threads','6','-filter_complex',sound,'-map','0:v','-map','[out]']:['-map','0:v','-an']
const write=test?ff([...raw,'-vf',grade+',scale=496:278','-q:v','2','sample/%02d.jpg']):
 ff([...raw,...tracks,'-vf',grade+',ass=credit.ass,fade=in:s=0:n=11,fade=out:s=1132:n=19','-threads','10','-c:v','libx264','-crf','15','-preset','veryfast','-g','48','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','288k','-movflags','+faststart','-metadata','title=郑州经贸学院 · 龙湖校区 | 一镜成景','Longhu-OneTake.mp4'])
const rc=once(read,'close'),wc=once(write,'close')
function smooth(u){return u>=1?1:u<=0?0:u*u*(3-2*u)}
function byte(x){return x>255?255:x<0?0:x+.5|0}
const tables=[[],[],[],[],[],[]]
for(let v=0;v<256;v++){
 const p=(v-128)*1.13+120,q=(v-128)*1.047+128,h=v/255
 tables[0][v]=byte(p);tables[1][v]=byte(p-1);tables[2][v]=byte(p-3)
 tables[3][v]=byte(q-1+10*h);tables[4][v]=byte(q+1.3);tables[5][v]=byte(q+4-9*h)
}
const [r0,g0,b0,r1,g1,b1]=tables
function finish(f,a,b){
 const out=Buffer.allocUnsafe(N)
 if(f<153){
  // Edge drawing derived directly from the moving clay render.
  const z=new Int16Array(W*H)
  for(let k=0,j=0;k<z.length;k++,j+=3)z[k]=(a[j]+2*a[j+1]+a[j+2])>>2
  for(let y=0,k=0,j=0;y<H;y++)for(let x=0;x<W;x++,k++,j+=3){
   let l=z[k],g=(x>1&&y>1&&x<W-2&&y<H-2)?Math.abs(z[k-1]-z[k+1])+Math.abs(z[k-W]-z[k+W])+.34*(Math.abs(z[k-2]-z[k+2])+Math.abs(z[k-2*W]-z[k+2*W])):0
   g=Math.min(1,Math.max(0,(g-3.5)*.022))
   const gold=smooth((a[j]-a[j+2]+3)/34)*smooth((l-95)/70)
   let s=(f-32)/117*1.49-.20-(.63*y/H+.37*x/W)
   const reveal=smooth(s*2.95+.5),lit=smooth((f/31*1.4-.6*x/W-.4*y/H+.052)*3)
   const ink=g*(.12+.88*lit)
   const v=smooth((l-98)/126),blush=33*Math.max(0,1-Math.abs(s)*7.4)
   const red=6+v*14+ink*144+gold*169,green=16+v*25+ink*162+gold*85,blue=28+v*34+ink*161+gold*11
   out[j]=byte(red+(r0[a[j]]-red)*reveal+blush)
   out[j+1]=byte(green+(g0[a[j+1]]-green)*reveal+blush*.68)
   out[j+2]=byte(blue+(b0[a[j+2]]-blue)*reveal+blush*.35)
  }
 }else if(f<408){
  for(let j=0;j<N;j+=3){out[j]=r0[a[j]];out[j+1]=g0[a[j+1]];out[j+2]=b0[a[j+2]]}
 }else if(f<456){
  // Both layers share a camera transform. Light expands from the glazed facade.
  const u=(f-408)/47,sc=.52+.18*(u-.5)
  for(let y=0,j=0;y<H;y++)for(let x=0;x<W;x++,j+=3){
   const dx=x/W-sc,dy=(y/H-.24)*.565,dist=Math.sqrt(dx*dx+.96*dy*dy)
   const s=u*1.116-.172-dist+.052*dx
   const k=smooth(s*4.2+.47),sun=Math.max(0,1-Math.abs(s)*5.85)
   const shine=sun*sun*(3-2*sun)*(1-u*.52)
   out[j]=byte(r0[a[j]]*(1-k)+r1[b[j]]*k+shine*56)
   out[j+1]=byte(g0[a[j+1]]*(1-k)+g1[b[j+1]]*k+shine*38)
   out[j+2]=byte(b0[a[j+2]]*(1-k)+b1[b[j+2]]*k+shine*12)
  }
 }else{
  const u=.60*smooth((f-1060)/39)
  for(let j=0;j<N;j+=3){
   out[j]=byte(r1[b[j]]*(1-u)+8*u)
   out[j+1]=byte(g1[b[j+1]]*(1-u)+19*u)
   out[j+2]=byte(b1[b[j+2]]*(1-u)+30*u)
  }
 }
 return out
}
async function main(){
 let frame=Buffer.allocUnsafe(N),used=0,idx=0,pending
 for await(const buf of read.stdout){
  let start=0
  while(start<buf.length){
   const take=Math.min(N-used,buf.length-start)
   buf.copy(frame,used,start,start+take);used+=take;start+=take
   if(used<N)continue
   const f=indices[idx]
   if(f>=408&&f<456&&!pending)pending=frame
   else{
    const out=finish(f,pending||frame,frame);pending=null
    if(!write.stdin.write(out))await once(write.stdin,'drain')
    if(idx%24===0)console.log(idx,f)
    idx++
   }
   frame=Buffer.allocUnsafe(N);used=0
  }
 }
 write.stdin.end()
 if((await rc)[0]||(await wc)[0]||idx!==indices.length||used||pending)throw Error('Incomplete '+idx)
 console.log('Complete',idx)
}
main().catch(e=>{console.error(e);write.kill();read.kill();process.exitCode=1})
