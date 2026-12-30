import {strict as check} from "node:assert";
import {Worker, isMainThread, parentPort, workerData} from "node:worker_threads";

const range=n=>Array.from({length:n},(_,i)=>i);

// Quotient by T^r+cT+d, chosen without a root for r=2,3.
function field(p,r) {
  const q=p**r, F=range(q), B=range(p), mod=x=>(x%p+p)%p;
  const [c,d]=r===1 ? [0,0] : B.flatMap(i=>B.map(j=>[i,j])).find(
    ([i,j])=>B.every(t=>mod(t**r+i*t+j)!==0));
  const digits=F.map(x=>range(r).map(i=>Math.floor(x/p**i)%p));
  const pack=a=>a.reduceRight((s,t)=>p*s+mod(t),0);
  const A=digits.map(a=>digits.map(b=>pack(a.map((t,i)=>t+b[i]))));
  const M=digits.map(a=>digits.map(b=>{
    const v=Array(2*r-1).fill(0);
    for(let i=0;i<r;i++) for(let j=0;j<r;j++) v[i+j]+=a[i]*b[j];
    for(let k=2*r-2;k>=r;k--) {
      v[k-r]-=d*v[k];
      v[k-r+1]-=c*v[k];
    }
    return pack(v.slice(0,r));
  }));
  check(M.slice(1).every(row=>row.includes(1)));
  return {q,F,A,M,c,d};
}

// Direct projective image sets over prime fields. Normalize the first
// nonzero coordinate, allowing repeated presentations of a boundary point.
function images(p) {
  const F=range(p), mod=x=>(x%p+p)%p;
  const inv=F.map(x=>F.find(y=>mod(x*y)===1));
  const scale=(v,s)=>v.map(x=>mod(x*s));
  const lines=n=>n===0 ? [] : [
    ...range(p**(n-1)).map(k=>[1,...range(n-1).map(i=>Math.floor(k/p**i)%p)]),
    ...lines(n-1).map(a=>[0,...a])
  ];
  function insert(set,v) {
    const t=v.find(Boolean);
    if(t) set.add(scale(v,inv[t]).join(""));
  }
  const base=lines(4), boundary=new Set(), X=new Set(), Y=new Set();
  const restrictedBoundary=new Set();
  const sx=new Set(), sy=new Set();
  // Control: the second cut without the tangent direction over [0,0,1].
  const untangent=new Set();
  for(const [x,y,h,z] of base) {
    const a=[x,y,h,z], s=a.flatMap((b,i)=>a.slice(i).map(f=>mod(b*f)));
    const wedge=new Map();
    for(const [i,j,k,l] of base) {
      if(mod(x*j-y*i+h*l-z*k)) continue;
      const w=[x*j-y*i,x*k-h*i,x*l-z*i,y*k-h*j,y*l-z*j,h*l-z*k].map(mod);
      for(const b of F) {
        const v=scale(w,b);
        wedge.set(v.join(""),v);
      }
    }
    const n=[x**3,x*x*y,x*x*z,x*y*y,x*y*z,x*z*z,y**3,y*y*z,y*z*z].map(mod);
    const dirs=x||y ? [n] : lines(2).map(([i,j])=>[0,0,0,0,0,i,0,0,j]);
    for(const w of wedge.values()) {
      insert(boundary,w);
      if(!h) insert(restrictedBoundary,w);
      insert(X,[...s,...w]);
      if(!mod(x*x+y*y+h*h+z*z) && !mod(y*y+2*h*h+4*z*z)) insert(sx,[...s,...w]);
      if(h) continue;
      insert(Y,[...s,...w,...Array(9).fill(0)]);
      insert(sy,[...s,...w,...Array(9).fill(0)]);
      insert(untangent,[...s,...w,...Array(9).fill(0)]);
      for(const v of dirs) for(const b of F) {
        const point=[...scale(s,b),...w,...v];
        insert(Y,point);
        if(!mod(v[7]+3*v[5]+10*v[2]+8*v[0])) {
          insert(sy,point);
          if(x||y) insert(untangent,point);
        }
      }
    }
  }
  check.deepEqual(restrictedBoundary,boundary);
  const totals=[X,Y,sx,sy].map(S=>S.size+boundary.size);
  check.equal(untangent.size+boundary.size,totals[3]-p**3);
  return totals;
}

function count([p,r]) {
  const {q,F,A,M,c,d}=field(p,r);
  const sq=F.map(x=>M[x][x]), neg=M[p-1], roots=F.map(x=>sq.filter(y=>y===x).length);
  let affine=0, cubic=1, pencil=1; // cubic infinity and monic pencil at infinity
  for(const x of F) {
    const rhs=M[neg[x]][M[A[1][M[2][x]]][A[3][M[4][x]]]];
    const det=M[x][M[A[x][neg[1]]][M[A[x][neg[2]]][A[x][neg[4]]]]];
    pencil+=roots[det]-1;
    for(const y of F) {
      if(sq[y]===rhs) cubic++;
      // Solve Z+W=−X−Y, 2Z+4W=−Y for the last two squares.
      const W=M[(p+1)/2][A[M[2][sq[x]]][sq[y]]];
      const Z=neg[A[A[sq[x]][sq[y]]][W]];
      affine+=roots[Z]*roots[W];
    }
  }
  const curve=(affine-1)/(q-1);
  check.equal(curve,cubic);
  check.equal(curve,q+1+pencil);
  const P2=q*q+q+1, P3=P2+q**3, B=P3+q*q*P2;
  const totals=[P3+q*q*P3,B+q**3*(P2+q),P3+q*q*curve,B+q**3*cubic];
  check(totals.every(Number.isSafeInteger));
  if(q<=7) check.deepEqual(images(p),totals);
  return [p,r,c,d,curve,q+1-curve,...totals];
}

if(!isMainThread) parentPort.postMessage(count(workerData));
else {
  const start=job=>new Promise((resolve,reject)=>{
    const w=new Worker(new URL(import.meta.url),{workerData:job});
    let row;
    w.on("message",v=>row=v);
    w.on("error",reject);
    w.on("exit",n=>!n && row ? resolve(row) : reject(Error("missing row")));
  });
  const jobs=[5,7,11,13,17].flatMap(p=>range(p<=7?3:2).map(i=>[p,i+1]));
  const traces={};
  console.log("p r c d curve A C20 C30 cut20 cut30");
  for(let i=0;i<jobs.length;i+=2) {
    for(const row of await Promise.all(jobs.slice(i,i+2).map(start))) {
      const [p,r,,,,a]=row;
      if(r===1) traces[p]=[2,a];
      else {
        const b=traces[p];
        check.equal(a,b[1]*b[r-1]-p*b[r-2]);
        b.push(a);
      }
      console.log(row.join(" "));
    }
  }
  check(Object.values(traces).some(b=>b[1]));
}
