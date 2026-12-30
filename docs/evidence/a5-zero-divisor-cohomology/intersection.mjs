import {strict as check} from "node:assert";
import {readFileSync} from "node:fs";
import {Worker, isMainThread, parentPort, workerData} from "node:worker_threads";

const source=readFileSync(new URL("../a5-kernel-attachments/w8_component_models.py",import.meta.url),"utf8");
const range=n=>Array.from({length:n},(_,i)=>i);
function table(name,n) {
  const rows=source.split(name+": tuple[Form, ...] = (\n")[1].split("\n)")[0].split("\n");
  check.equal(rows.length,n);
  return rows.map(line=>{
    const terms=[...line.matchAll(/\(\((-?\d+), (-?\d+)\), (\d+)\)/g)].map(
      ([,a,b,j])=>[Number(a),Number(b),Number(j)-1]);
    check(terms.length>0);
    check.equal(line,"    ("+terms.map(([a,b,j])=>"(("+a+", "+b+"), "+(j+1)+")").join(", ")+(terms.length===1?",":"")+"),");
    return terms;
  });
}
const X=table("MAP20",16), Y=table("MAP30",20), L=table("LINEAR20",9), K=table("LINEAR30",4);
const pairs=[[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]];
const sym=[0,1,3,4,6,9], wedge=[4,0,1,2,3,5];
const zero=[0,0], one=[1,0], j=[0,1];
const mul=([a,b],[c,d])=>[a*c-b*d || 0,a*d+b*c || 0];
const add=([a,b],[c,d])=>[a+c,b+d];
function exact() {
  const D=[one,[0,-2],[0,-2],one];
  const images=[];
  for(const k of [4,6,10,13,15,16,17,18,19,20,22]) {
    const y=Array(25).fill(zero);
    y[k]=one;
    y[8]=mul([-1,0],y[17]);
    for(const h of [11,12,14,21]) y[h]=mul(j,y[h===11?16:h+1]);
    const apply=T=>T.map(row=>row.reduce((s,[a,b,i])=>add(s,mul([a,b],y[i+1])),zero));
    const x=apply(X), v=apply(Y);
    for(const z of [...apply(L),...apply(K),...v.slice(11),...[2,5,7,8].map(i=>x[i])])
      check.deepEqual(z,zero);
    const s=[v[0],v[1],zero,v[2],v[3],zero,v[4],zero,zero,v[5]];
    let t=0;
    for(let a=0;a<4;a++) for(let b=a;b<4;b++) {
      check.deepEqual(x[t],mul(mul(D[a],D[b]),s[t]));
      t++;
    }
    const w=[...v.slice(6,11),mul([-1,0],v[10])];
    pairs.forEach(([a,b],i)=>check.deepEqual(mul([2,0],x[10+i]),mul(mul(D[a],D[b]),w[wedge[i]])));
    images.push(v.slice(0,11));
  }
  for(const row of images) check.equal(row.filter(([a,b])=>a||b).length,1);
  check.equal(new Set(images.map(row=>row.findIndex(([a,b])=>a||b))).size,11);
}

// Fraction-free elimination over Z[i] on a frame in its stated row order.
function determinant(rows) {
  const m=rows.map(row=>{
    const v=Array.from({length:24},()=>[0n,0n]);
    for(const [a,b,t] of row) v[t]=[v[t][0]+BigInt(a),v[t][1]+BigInt(b)];
    return v;
  });
  const times=([a,b],[c,d])=>[a*c-b*d,a*d+b*c];
  let previous=[1n,0n], flip=1n;
  for(let k=0;k<23;k++) {
    const pivot=m.findIndex((r,t)=>t>=k && (r[k][0] || r[k][1]));
    check(pivot>=0);
    if(pivot!==k) {
      [m[k],m[pivot]]=[m[pivot],m[k]];
      flip=-flip;
    }
    const [c,d]=previous, norm=c*c+d*d;
    for(let t=k+1;t<24;t++) for(let u=k+1;u<24;u++) {
      const [a,b]=times(m[k][k],m[t][u]), [e,f]=times(m[t][k],m[k][u]);
      const top=times([a-e,b-f],[c,-d]);
      m[t][u]=top.map(x=>{
        check.equal(x%norm,0n);
        return x/norm;
      });
    }
    previous=m[k][k];
  }
  return m[23][23].map(x=>flip*x);
}

function test([q,i]) {
  const F=range(q), mod=x=>(x%q+q)%q;
  check.equal(mod(i*i),q-1);
  const inv=F.map(x=>F.find(y=>mod(x*y)===1));
  const lines=n=>n===0?[]:[...range(q**(n-1)).map(k=>[1,...range(n-1).map(t=>Math.floor(k/q**t)%q)]),
    ...lines(n-1).map(a=>[0,...a])];
  // Invert each complete 24 by 24 frame separately, dropping redundant w34.
  function inverse(T) {
    const m=T.map((row,k)=>{
      const v=Array(48).fill(0);
      for(const [a,b,t] of row) v[t]=mod(v[t]+a+i*b);
      v[24+k]=1;
      return v;
    });
    for(let k=0;k<24;k++) {
      const pivot=m.findIndex((r,t)=>t>=k && r[k]);
      check(pivot>=0);
      [m[k],m[pivot]]=[m[pivot],m[k]];
      m[k]=m[k].map(x=>mod(x*inv[m[k][k]]));
      for(let t=0;t<24;t++) if(t!==k && m[t][k])
        m[t]=m[t].map((x,u)=>mod(x-m[t][k]*m[k][u]));
    }
    return m.map(row=>row.slice(24).flatMap((x,t)=>x?[[x,t]]:[]));
  }
  const left=inverse([...X.slice(0,15),...L]), right=inverse([...Y,...K]);
  const sets=[new Set(),new Set(),new Set()];
  function insert(k,M,v) {
    const y=M.map(row=>mod(row.reduce((s,[x,t])=>s+x*(v[t]??0),0)));
    const scale=inv[y.find(Boolean)];
    check(scale);
    sets[k].add(String.fromCharCode(...y.map(x=>mod(x*scale))));
  }
  for(const [x,y,z] of lines(3)) {
    const a=[x,y,0,z], s=a.flatMap((b,t)=>a.slice(t).map(c=>mod(b*c)));
    const eq=[-y,x,-z,0], pivot=eq.findIndex(Boolean);
    const seen=new Set();
    for(const b of F) for(const c of F) for(const d of F) {
      const u=[b,c,d];
      u.splice(pivot,0,0);
      u[pivot]=mod(-inv[mod(eq[pivot])]*u.reduce((r,v,t)=>r+v*eq[t],0));
      const w=pairs.map(([h,k])=>mod(a[h]*u[k]-a[k]*u[h]));
      check.equal(mod(w[0]+w[5]),0);
      const key=w.join(",");
      if(seen.has(key)) continue;
      seen.add(key);
      for(const S of w.some(Boolean)?[s,Array(10).fill(0)]:[s]) {
        insert(0,left,[...S,...w.slice(0,5)]);
        const v=[...sym.map(t=>S[t]),w[1],w[2],w[3],w[4],w[0]];
        insert(1,right,v);
        v[7]=mod(-v[7]);
        insert(2,right,v);
      }
    }
    check.equal(seen.size,q*q);
  }
  const [a,b,m]=sets, P2=q*q+q+1, P3=P2+q**3;
  check.equal(a.size,P3+q*q*P2);
  check.equal(a.size,b.size);
  check.equal(m.size,b.size);
  let missed=0;
  for(const point of a) {
    check(b.has(point));
    if(!m.has(point)) missed++;
  }
  check(missed>0);
  const union=(1+q*q)*P3+P3+q*q*P2+q**3*(P2+q)-a.size;
  check.equal(union,(1+q*q)*P3+q**3*(P2+q));
  return [q,i,a.size,b.size,m.size,missed,union].join(" ");
}

if(!isMainThread) parentPort.postMessage(test(workerData));
else {
  exact();
  check.deepEqual(determinant([...X.slice(0,15),...L]),[0n,512n]);
  check.deepEqual(determinant([...Y,...K]),[0n,-32n]);
  console.log("p i left right mutant lost union-derived");
  const start=job=>new Promise((resolve,reject)=>{
    const worker=new Worker(new URL(import.meta.url),{workerData:job});
    let row;
    worker.on("message",v=>row=v);
    worker.on("error",reject);
    worker.on("exit",n=>!n && row ? resolve(row) : reject(Error("missing result")));
  });
  for(const [p,i] of [[5,2],[13,5]])
    for(const row of await Promise.all([start([p,i]),start([p,p-i])])) console.log(row);
}
