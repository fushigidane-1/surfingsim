// Same features as the footage analysis, on a pose in the game frame (X towards back foot, Y up, Z heel side)
window.__feat = J => {
 const S=(a,b)=>a.map((v,i)=>v-b[i]), M=(a,b)=>a.map((v,i)=>(v+b[i])/2), L=a=>Math.hypot(...a), U=a=>{const l=L(a);return a.map(v=>v/l)}, D=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
 const deg=r=>r*180/Math.PI, ang=(a,b)=>deg(Math.acos(Math.max(-1,Math.min(1,D(U(a),U(b))))));
 const an=M(J.lAn,J.rAn); const R={}; for(const k in J) R[k]=S(J[k],an); J=R;
 const hip=M(J.lHip,J.rHip), sh=M(J.lSh,J.rSh), tr=S(sh,hip);
 const knee=(ang(S(J.lHip,J.lKn),S(J.lAn,J.lKn))+ang(S(J.rHip,J.rKn),S(J.rAn,J.rKn)))/2;
 const legLen=(L(S(J.lHip,J.lKn))+L(S(J.lKn,J.lAn))+L(S(J.rHip,J.rKn))+L(S(J.rKn,J.rAn)))/2;
 const yaw=v=>deg(Math.atan2(v[2],-v[0])), r=x=>+x.toFixed(2), r3=v=>v.map(r);
 return {knee:r(knee), hipH:r(hip[1]/legLen), lean:r(ang(tr,[0,1,0])), leanFwd:r(-tr[0]/L(tr)), leanHeel:r(tr[2]/L(tr)), shYaw:r(yaw(S(J.lSh,J.rSh))), hipYaw:r(yaw(S(J.lHip,J.rHip))), shTilt:r(deg(Math.asin((J.lSh[1]-J.rSh[1])/L(S(J.lSh,J.rSh))))), frontHand:r3(S(J.lWr,J.lSh)), rearHand:r3(S(J.rWr,J.rSh)), head:r3(S(J.nose,sh)), stance:r(L(S(J.lAn,J.rAn)))};
};
