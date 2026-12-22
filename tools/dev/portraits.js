T.floor.visible=false; T.r.setClearColor(0,0); const N=512, cv=document.createElement('canvas'); cv.width=N*4; cv.height=N*4; const x=cv.getContext('2d'); const names=['garrun','wrenna','cindra','maelis','sable','solenne','tamaya'];
const full={garrun:[.1,1.35,4.6,1.22,0],wrenna:[.0,1.30,4.0,1.18,.30],cindra:[.0,1.42,4.2,1.30,-.02],maelis:[.0,1.42,4.2,1.30,0],sable:[.0,1.30,4.0,1.16,.15],solenne:[.0,1.42,4.2,1.28,-.1],tamaya:[-.05,1.42,4.2,1.28,.15]};
const head={garrun:[.12,1.80,1.75,1.74],wrenna:[.0,1.60,1.25,1.58],cindra:[.0,1.68,1.35,1.66],maelis:[.0,1.68,1.35,1.64],sable:[.02,1.60,1.3,1.56],solenne:[.0,1.64,1.42,1.62],tamaya:[.0,1.62,1.25,1.60]};
const hp={};
names.forEach((n,i)=>{ T.spawn([n],1); const a=T.actors[0]; T.step(1/60,110); const f=full[n]; a.yaw=f[4]||0; T.step(1/60,40); T.draw(N,N,[f[0]+.35,f[1]+.05,f[2]],[f[0],f[3],0],30); x.drawImage(T.r.domElement,(i%4)*N,(i>>2)*N);
 const h=a.point(5,[a.ch.J[15],a.ch.J[16]+.10,a.ch.J[17]]); hp[n]=[h.x.toFixed(2),h.y.toFixed(2),h.z.toFixed(2)]; const d=head[n][2]; T.draw(N,N,[h.x+Math.sin(a.yaw+.18)*d,h.y+.06,h.z+Math.cos(a.yaw+.18)*d],[h.x,h.y-.02,h.z],26); x.drawImage(T.r.domElement,(i%4)*N,(2+(i>>2))*N); });
const url=cv.toDataURL('image/png'); return {shots:[url], hp};
