import { strict as check } from "node:assert";
import { Worker, isMainThread, workerData, parentPort } from "node:worker_threads";

// cd_core doubling on basis indices. The scalar part is omitted only after multiplication.
function sign(n, a, b) {
  if (n === 1) return 1;
  const h = n / 2;
  if (a < h) return b < h ? sign(h,a,b) : sign(h,b-h,a);
  if (b < h) return (b ? -1 : 1) * sign(h,a-h,b);
  return (b === h ? -1 : 1) * sign(h,b-h,a-h);
}

function run({q,plane}) {
  const d = ({9:2,25:2,49:3,121:2,169:2,289:3})[q] ?? 0, p = d ? Math.sqrt(q) : q;
  const list = (n,f) => Array.from({length:n}, (_,i) => f(i));
  const F = list(q,i=>i), hi = x=>Math.floor(x/p);
  const table = f=>F.map(x=>F.map(y=>f(x%p,hi(x),y%p,hi(y))));
  const A = table((a,b,c,e)=>(a+c)%p + p*((b+e)%p));
  const M = table((a,b,c,e)=>(a*c+d*b*e)%p + p*((a*e+b*c)%p));
  const neg = M[p-1], sq = F.map(x=>M[x][x]), inv = M.map(row=>row.indexOf(1));
  check(inv.slice(1).every(x=>x>0));
  const chi = x=>x===0 ? 0 : sq.includes(x) ? 1 : -1;
  const e = chi(p-1);
  check.equal(e,d || p%4===1 ? 1 : -1);

  function rank(z) {
    const size=z.length;
    const rows = [];
    for(let a=1;a<size;a++) {
      const row = list(size-1,i=>{
        const b=i+1, k=a^b;
        return sign(size,k,b)>0 ? z[k] : neg[z[k]];
      });
      for(let j=0;j<size-1;j++) {
        const t=row[j];
        if(!t) continue;
        if(!rows[j]) {
          rows[j]=row.map(x=>M[x][inv[t]]);
          break;
        }
        for(let k=j;k<size-1;k++) row[k]=A[row[k]][M[neg[t]][rows[j][k]]];
      }
    }
    return rows.filter(Boolean).length;
  }

  if(plane) {
    const add=(...xs)=>xs.reduce((r,x)=>A[r][x],0);
    const scale=(k,x)=>M[(k%p+p)%p][x];
    const C=k=>scale(k,1);
    const quart=a=>scale(-2,add(sq[sq[a]],scale(4,sq[a]),C(5)));
    let smooth=0, elliptic=1, affine=0, eligible=0, off=0;
    const transverse=[13,29,43,47].includes(q);
    for(const x of F) {
      if(sq[x]===C(-2)) smooth++;
      const rhs=add(M[x][sq[x]],sq[x],scale(-6,x),C(4));
      for(const y of F) {
        if(sq[y]===rhs) elliptic++;
        if(sq[y]===quart(x)) smooth++;
        const U=add(sq[x],1), V=add(sq[y],1), Q=add(U,V,1);
        const G=add(sq[Q],scale(-4,add(M[U][V],neg[sq[y]])));
        const a=add(x,neg[y]), b=add(x,y), t=add(sq[a],C(2));
        const w=add(M[t][b],neg[a]);
        check.equal(add(sq[w],neg[quart(a)]),M[t][G]);
        if(G) continue;
        affine++;
        if(t) check.equal(M[inv[t]][add(w,a)],b);
        if(!transverse || !x || !Q) continue;
        eligible++;
        const z=[0,x,1,0,0,0,0,0,1,0,y,1,0,0,0,0];
        check(rank(z)<14);
        const padded=z.concat(Array(16).fill(0));
        check(rank(padded)<30);
        padded[16]=1;
        // At s=1 on G=0 the A_6 cofactor is +-(Q+1)^3 (2Q+1)^2.
        const full=rank(padded)===30;
        check.equal(full,add(Q,1)!==0 && add(Q,Q,1)!==0);
        if(full) off++;
      }
    }
    check.equal(smooth,elliptic);
    check.equal(smooth-affine,2*(1+chi(C(-2))));
    if(transverse) check(off>0);
    const expected={3:6,9:12,289:320};
    if(expected[q]) check.equal(smooth,expected[q]);
    return [q,affine,smooth,elliptic,q+1-smooth,transverse?eligible:"-",transverse?off:"-"];
  }

  const index = (U,V,W)=>(U*q+V)*q+W;
  let hist, ranks = "-";
  if(q<=9) {
    // Enumerate all ordered triples against all triples before imposing W8.
    const triples=F.flatMap(a=>F.flatMap(b=>F.map(c=>[a,b,c])));
    const dot=(u,v)=>u.reduce((s,x,i)=>A[s][M[x][v[i]]],0);
    hist=Array(q**3).fill(0);
    const counts=Array(16).fill(0);
    for(const u of triples) for(const v of triples) {
      const U=dot(u,u), V=dot(v,v), W=dot(u,v);
      hist[index(U,V,W)]++;
      if(U===V && W===0) counts[rank([0,...u,0,0,0,0,0,...v,0,0,0,0])]++;
    }
    const D=q*q+q*(q*q-1), N=(1+e)*(q*q-1);
    const target=Array(16).fill(0);
    target[0]=1; target[6]=N; target[8]=D-1-N; target[10]=q**4-D;
    check.deepEqual(counts,target);
    ranks=[0,6,8,10].map(i=>counts[i]).join(",");
    // q^14 <= 9^14 < 2^53. Append four independent coordinate pairs.
    for(let i=3;i<7;i++) {
      const next=Array(q**3).fill(0);
      for(const U of F) for(const V of F) for(const W of F)
        for(const x of F) for(const y of F)
          next[index(A[U][sq[x]],A[V][sq[y]],A[W][M[x][y]])]+=hist[index(U,V,W)];
      hist=next;
    }
  }

  const n=x=>q**6+chi(neg[x])*q**3;
  let Q=0n,G=0n,I=0n,bad=0n,total=0n,w8=0n;
  for(const U of F) for(const V of F) for(const W of F) {
    const uv=M[U][V], delta=A[uv][neg[sq[W]]], s=chi(neg[U]);
    // Each factor is below 2^53. Convert before multiplying.
    const weight=U ? BigInt(n(U))*BigInt(q**5+s*q*q*(delta ? -1 : q-1))
      : BigInt(W ? 0 : n(V))+BigInt(q**6-1)*BigInt(q**5+(W ? 0 : chi(neg[V])*q**3));
    if(hist) check.equal(weight,BigInt(hist[index(U,V,W)]));
    total+=weight;
    if(U===V && !W) {
      w8+=weight;
      if(U) check.equal(weight,BigInt(q)**11n-BigInt(q)**5n);
    }
    const four=M[2][2], good=M[four][delta], mutant=M[four][uv];
    for(const m2 of sq) {
      const t=A[A[U][V]][m2];
      if(!t) Q+=weight;
      if(sq[t]===good) { G+=weight; if(!t) I+=weight; }
      if(sq[t]===mutant) bad+=weight;
    }
  }
  const x=BigInt(q), twist=BigInt(e)*(x-1n)*(x**12n-x**6n);
  check.equal(total,x**14n);
  check.equal(Q,total);
  check.equal(G,total+twist);
  check.equal(I,x**13n+(x-1n)*x**7n);
  check.equal(w8,x**12n);
  check.ok(bad>0n&&bad!==G);
  return [q,Q,G,I,Q+G-I,w8,ranks,bad-G].join(" ");
}

if(isMainThread) {
  check(process.argv.length===2 || (process.argv.length===3 && process.argv[2]==="plane"));
  const plane=process.argv[2]==="plane";
  const fields=plane ? [3,7,9,11,13,17,19,23,29,31,37,41,43,47,49,121,169,289] : [3,5,7,9,11,13,17,19,23,25,29,31,37,41,43,47,49];
  const start=q=>new Promise((resolve,reject)=>{
    const w=new Worker(new URL(import.meta.url),{workerData:{q,plane}});
    let result;
    w.on("message",s=>result=s);
    w.on("error",reject);
    w.on("exit",c=>c || !result ? reject(Error("missing field "+q)) : resolve(result));
  });
  console.log(plane ? "q affine smooth E trace eligible off" : "q Q G I union W8 ranks(0,6,8,10) mutant-minus-G");
  const traces={};
  for(let i=0;i<fields.length;i+=2)
    for(const row of await Promise.all(fields.slice(i,i+2).map(start))) {
      if(plane) {
        const [q,,,,trace]=row;
        traces[q]=trace;
        const p=Math.sqrt(q);
        if(Number.isInteger(p)) check.equal(trace,traces[p]**2-2*p);
        console.log(row.join(" "));
        continue;
      }
      console.log(row);
    }
} else parentPort.postMessage(run(workerData));
