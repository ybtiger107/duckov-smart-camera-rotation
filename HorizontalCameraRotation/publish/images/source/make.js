// Run in the page of srv.py, after gif.js.
window.Y0=112;
window.lerp=(K,t)=>{if(t<=K[0][0])return K[0].slice(1);for(let i=1;i<K.length;i++)if(t<=K[i][0]){const a=K[i-1],b=K[i],f=(t-a[0])/(b[0]-a[0]);return a.slice(1).map((p,j)=>p+(b[j+1]-p)*f)}return K[K.length-1].slice(1)};
window.over=(s,cx,cy,tx,ty,down,X0=0,y0=Y0,k=1)=>{const P=(a,b)=>[(a-X0)*s,(b-y0)*s];const [ax,ay]=P(cx,cy),[bx,by]=P(tx,ty);const L=Math.hypot(bx-ax,by-ay),ux=(bx-ax)/L,uy=(by-ay)/L;
 x.save();x.lineCap='round';x.setLineDash([9*k,8*k]);x.strokeStyle='rgba(0,0,0,.6)';x.lineWidth=5*k;x.beginPath();x.moveTo(ax+ux*22*k,ay+uy*22*k);x.lineTo(bx-ux*26*k,by-uy*26*k);x.stroke();x.strokeStyle='#ff9a2e';x.lineWidth=2.5*k;x.stroke();x.setLineDash([]);
 if(down){x.strokeStyle='#ff9a2e';x.lineWidth=2.5*k;x.beginPath();x.arc(bx,by,21*k,0,7);x.stroke()}
 let mx=bx,my=by-48*k;x.translate(mx,my);x.scale(k,k);x.beginPath();x.roundRect(-12,-18,24,36,12);x.fillStyle='rgba(0,0,0,.75)';x.fill();x.lineWidth=2;x.strokeStyle='#fff';x.stroke();x.beginPath();x.roundRect(-3,-12,6,12,3);x.fillStyle=down?'#ff9a2e':'#888';x.fill();x.restore()};
window.KA=[[394,404,1030],[394.05,350,950],[394.067,300,849],[394.084,308,859],[394.1,281,664],[394.117,287,575],[394.134,291,548],[394.15,295,520],[394.2,320,460]];
window.FA=()=>{const F=[[394.0,90,0],[394.0,35,1]];for(let t=394.017;t<394.19;t+=1/60)F.push([t,5,1]);F.push([394.2,150,1]);return F};
window.align=async(w,name)=>{const ar=940/2560,m=mk(w,ar),s=w/2560;for(const [t,d,dn] of FA()){const [a,b]=lerp(KA,t);await m.P(t,d,0,Y0,2560,1.25,()=>over(s,1275,455,a,b,dn))}return m.done(name,14)};
window.track2=async(w,fps,name,tol)=>{const W=2100,X=330,H=640,ar=H/W,y0=140,m=mk(w,ar),s=w/W;const K=[[3.4,1962],[4.2,1969],[5.0,1938],[5.8,1873],[6.6,1937],[6.8,1948]];
 for(let t=3.4;t<6.72;t+=1/fps)await m.P(t,Math.round(100/fps),X,y0,W,1.25,()=>over(s,1275,455,lerp(K,t)[0],460,1,X,y0));return m.done(name,tol)};
window.fight2=async(w,fps,name,tol)=>{const W=2200,X=360,H=670,ar=H/W,y0=130,m=mk(w,ar);for(let t=575.2;t<578.0;t+=1/fps)await m.P(t,Math.round(100/fps),X,y0,W,1.5);m.L[m.L.length-1]=80;return m.done(name,tol)};
window.ticks=(r,g,l,wd,col)=>{x.strokeStyle=col;x.lineWidth=wd;x.lineCap='round';for(let i=0;i<4;i++){x.save();x.translate(...r);x.rotate(i*Math.PI/2);x.beginPath();x.moveTo(g,0);x.lineTo(g+l,0);x.stroke();x.restore()}};
window.mark=(s,tx,ty,down,X0,y0)=>{const bx=(tx-X0)*s,by=(ty-y0)*s;x.save();if(down){x.strokeStyle='#ff9a2e';x.lineWidth=2.5;x.beginPath();x.arc(bx,by,21,0,7);x.stroke()}x.translate(bx,by-48);x.beginPath();x.roundRect(-12,-18,24,36,12);x.fillStyle='rgba(0,0,0,.75)';x.fill();x.lineWidth=2;x.strokeStyle='#fff';x.stroke();x.beginPath();x.roundRect(-3,-12,6,12,3);x.fillStyle=down?'#ff9a2e':'#888';x.fill();x.restore()};
window.thumb=async(name,T)=>{const S=400,X=200,W=1160,y0=-40,s=S/W,m=mk(S,1),FF=FA();FF[FF.length-1][1]=220;
 for(const [t,d,dn] of FF){const [a,b]=lerp(KA,t),level=t>=394.2;await seek(t);c.width=c.height=S;x.fillStyle='#000020';x.fillRect(0,0,S,S);x.imageSmoothingQuality='high';x.filter='brightness(1.35)';x.drawImage(v,X,0,W,1080,0,-y0*s,S,1080*s);x.filter='none';
  // hide the HUD: countdown at the top left, bars and slots at the bottom
  x.fillStyle='#000020';x.fillRect(0,0,(345-X)*s,(118-y0)*s);const g=x.createLinearGradient(0,(830-y0)*s,0,(880-y0)*s);g.addColorStop(0,'rgba(0,0,32,0)');g.addColorStop(1,'rgba(0,0,32,1)');x.fillStyle=g;x.fillRect((630-X)*s,(830-y0)*s,S,S);
  // while tilted the line would run through the text, so it only shows when level
  if(level)over(s,1275,455,a,b,1,X,y0,1);else mark(s,a,b,dn,X,y0);
  x.font=`900 ${T.size}px "Microsoft YaHei"`;x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';T.lines.forEach((q,i)=>{const py=T.y+i*T.size*1.1;x.lineWidth=T.size/7;x.strokeStyle='#000';x.strokeText(q,T.x,py);x.fillStyle=i?'#ff9a2e':'#fff';x.fillText(q,T.x,py)});
  m.F.push(x.getImageData(0,0,S,S).data);m.L.push(d);if(level)await save('preview.png','image/png')}
 return m.done(name,12)};
window.PM=255;window.p0=window.p0||palette;window.palette=(f,m)=>p0(f,Math.min(m,PM));
// await align(780,'1-align.gif'); PM=72; await track2(560,7.5,'2-track.gif',34); PM=128; await fight2(640,10,'3-fight.gif',28); PM=255; await thumb('0-thumbnail.gif',{lines:['点滚轮','转视角'],size:70,x:208,y:240})