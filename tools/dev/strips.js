const shots=[],cv=document.createElement('canvas'),x=cv.getContext('2d'); const w=250,h=340,N=10; cv.width=w*N; cv.height=h*6; let row=0; const eye=[3.0,1.5,2.7];
const strip=(name,o,times,spd=0,pre)=>{ T.spawn([name],1); const a=T.actors[0]; if(spd){a.speed=spd;a.vz=spd;a.base('move',.01);} T.step(1/60,90); if(o.play) a.play(o.play,o.pre||0,o.post||0,!!o.full); if(o.base) a.base(o.base,.1); if(o.flinch) a.flinch(2); let t=0; times.forEach((q,i)=>{ while(t<q-1e-4){T.step(1/60);t+=1/60;} T.draw(w,h,eye,[0,1.0,0],33); x.drawImage(T.r.domElement,i*w,row*h); }); row++; };
const R=(a,b,n=N)=>Array.from({length:n},(_,i)=>a+(b-a)*i/(n-1));
strip('solenne',{},R(0,.63),4.1); strip('solenne',{play:'staff_atkA'},R(0,.8)); strip('solenne',{play:'staff_blink'},R(0,.6)); strip('solenne',{play:'staff_scream'},R(0,.8)); strip('solenne',{base:'death'},R(0,1.9)); strip('tamaya',{play:'staff_atkB'},R(0,.8),4.1);
shots.push(cv.toDataURL('image/jpeg',.86)); return {shots};
