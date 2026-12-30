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

function run(q) {
  const d = ({9:2,25:2,49:3})[q] ?? 0, p = d ? Math.sqrt(q) : q;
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

  function rank(u,v) {
    const z = [0,...u,0,0,0,0,0,...v,0,0,0,0];
    const rows = [];
    for(let a=1;a<16;a++) {
      const row = list(15,i=>{
        const b=i+1, k=a^b;
        return sign(16,k,b)>0 ? z[k] : neg[z[k]];
      });
      for(let j=0;j<15;j++) {
        const t=row[j];
        if(!t) continue;
        if(!rows[j]) {
          rows[j]=row.map(x=>M[x][inv[t]]);
          break;
        }
        for(let k=j;k<15;k++) row[k]=A[row[k]][M[neg[t]][rows[j][k]]];
      }
    }
    return rows.filter(Boolean).length;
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
      if(U===V && W===0) counts[rank(u,v)]++;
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
  check.notEqual(G,total-twist);
  check.equal(I,x**13n+(x-1n)*x**7n);
  check.equal(w8,x**12n);
  return [q,Q,G,I,Q+G-I,w8,ranks,bad-G].join(" ");
}

if(isMainThread) {
  const fields=[3,5,7,9,11,13,17,19,23,25,29,31,37,41,43,47,49];
  const start=q=>new Promise((resolve,reject)=>{
    const w=new Worker(new URL(import.meta.url),{workerData:q});
    let result;
    w.on("message",s=>result=s);
    w.on("error",reject);
    w.on("exit",c=>c || !result ? reject(Error("missing field "+q)) : resolve(result));
  });
  console.log("q Q G I union W8 ranks(0,6,8,10) mutant-minus-G");
  let detected=false;
  for(let i=0;i<fields.length;i+=2)
    for(const row of await Promise.all(fields.slice(i,i+2).map(start))) {
      console.log(row);
      detected ||= !row.endsWith(" 0");
    }
  check(detected);
} else parentPort.postMessage(run(workerData));
