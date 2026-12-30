import {strict as check} from "node:assert";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {Worker, isMainThread, parentPort, workerData} from "node:worker_threads";

const read=name=>readFileSync(new URL("../"+name,import.meta.url),"utf8");
const {cells}=JSON.parse(read("a5-kernel-attachments/weight-slice-fiber-relations-result.json"));
function input(suffix,sign) {
  const log=read("a5-exceptional-fibers/working/runs/iso-induced-slice-map/relations-i"+suffix+"-qi.log");
  const lines=log.split("\n").filter(s=>s.startsWith("RELATION "));
  const record=cells.find(c=>c.incidence==="Iso->N"+sign);
  check.equal(new Set(lines).size,68);
  check.equal(lines.length,68);
  check.equal(createHash("sha256").update([...lines].sort().join("\n")+"\n").digest("hex"),record.relations_sha256);
  return lines.map(line=>line.slice(9).split(" ").map(term=>{
    const [,x,y,s]=term.match(/^(\d+),(\d+):(.+)$/);
    const values={"1":[1,0],"-1":[-1,0],"2":[2,0],"-2":[-2,0],
      "(i)":[0,1],"(-i)":[0,-1],"(2*i)":[0,2],"(-2*i)":[0,-2]};
    check(values[s] && +x>=1 && +x<=+y && +y<=17);
    return [+x,+y,...values[s]];
  }));
}
const R=input("m","-"), plus=input("p","+");
check.deepEqual(plus,R.map(row=>row.map(([x,y,a,b])=>[x,y,a,-b||0])));
const pivots=[4,1,13,17,7,12,14,15];
const free=[[1,5,6,7],[2,3,7],[10,14,17],[15,16],[12,14,15],[14,15],[15],[]];

// Gaussian dyadics with a checked common denominator.
const unit=256n;
const mono=k=>new Map([[k,[unit,0n]]]);
function quotient(x,d) {
  check.equal(x%d,0n);
  return x/d;
}
function substitute(row,v) {
  const sum=new Map();
  for(const [x,y,re,im] of row) {
    if(v[x]?.size===0 || v[y]?.size===0) continue;
    for(const [m,[a,b]] of v[x]) for(const [n,[c,d]] of v[y]) {
      const k=[...m+n].sort().join("");
      const [u,w]=sum.get(k)??[0n,0n];
      const s=a*c-b*d, t=a*d+b*c;
      sum.set(k,[u+BigInt(re)*s-BigInt(im)*t,w+BigInt(re)*t+BigInt(im)*s]);
    }
  }
  return new Map([...sum].filter(([,z])=>z[0]||z[1]));
}

function chart(h) {
  const v=Array(18), steps=[];
  for(const k of pivots.slice(0,h)) v[k]=new Map();
  if(h<8) v[pivots[h]]=mono("");
  for(const k of free[h]??[]) v[k]=mono(String.fromCharCode(64+k));
  // Solve only a single term with a constant unit coefficient, or
  // take the radical of an isolated square. Never divide by a variable.
  for(let round=0;round<17;round++) {
    const before=steps.length;
    for(const [j,row] of R.entries()) {
      const unknown=row.filter(([x,y])=>v[x]?.size!==0 && v[y]?.size!==0 && (!v[x]||!v[y]));
      if(unknown.length!==1) continue;
      const term=unknown[0], [x,y,re,im]=term;
      const k=v[x]?y:x, other=v[x]?x:y;
      if(x!==y && other!==pivots[h]) continue;
      const rest=substitute(row.filter(t=>t!==term),v);
      if(x===y && rest.size) continue;
      const a=BigInt(re), b=BigInt(im), den=unit*(a*a+b*b);
      v[k]=new Map([...rest].map(([m,[s,t]])=>[m,[quotient(-s*a-t*b,den),quotient(s*b-t*a,den)]]));
      steps.push(k+"="+(j+1)+(x===y?"*":""));
    }
    if(before===steps.length) break;
  }
  for(let k=1;k<=17;k++) check(v[k],"pivot "+pivots[h]+" missing "+k);
  for(const [j,row] of R.entries()) check.equal(substitute(row,v).size,0,"residual "+(j+1));
  if(h===8) check(v.slice(1).every(f=>!f.size));
  return {v,steps};
}
const range=n=>Array.from({length:n},(_,k)=>k);
function replay(q) {
  const p=({9:3,25:5})[q]??q, F=range(q), hi=x=>Math.floor(x/p);
  const mod=x=>(x%p+p)%p;
  const table=f=>F.map(x=>F.map(y=>f(x%p,hi(x),y%p,hi(y))));
  // Adjoin sqrt(2) at 9 and 25. The selected i at 25 lies in F5.
  const A=table((a,b,c,d)=>mod(a+c)+p*mod(b+d));
  const M=table((a,b,c,d)=>mod(a*c+2*b*d)+p*mod(b*c+a*d));
  const inv=M.map(row=>row.indexOf(1)), i=F.find(t=>M[t][t]===p-1);
  check(i && inv.slice(1).every(x=>x>0));
  const coeff=(a,b)=>A[mod(a)][M[mod(b)][i]];
  const rows=R.map(row=>row.map(([x,y,a,b])=>[x,y,coeff(a,b)]));
  function value(row,v) {
    let s=0;
    for(const [x,y,c] of row) s=A[s][M[c][M[v[x]][v[y]]]];
    return s;
  }
  const key=v=>{
    const t=inv[v.find(Boolean)];
    return String.fromCharCode(...v.slice(1).map(x=>M[t][x]));
  };
  const points=new Set(), totals=[];
  // Control: the first relation with the sign of its square reversed.
  const flipped=rows[0].map(([x,y,c])=>[x,y,x===y?M[p-1][c]:c]);
  check.equal(rows[0].filter(([x,y])=>x===y).length,1);
  let changed=0;
  for(const h of range(8)) {
    const {v}=chart(h);
    const polys=v.map(poly=>[...poly].map(([m,[a,b]])=>[
      M[coeff(Number(a%BigInt(p)),Number(b%BigInt(p)))][inv[256%p]],
      [...m].map(c=>free[h].indexOf(c.charCodeAt(0)-64))
    ]));
    const count=q**free[h].length;
    for(let n=0;n<count;n++) {
      const args=free[h].map((_,j)=>Math.floor(n/q**j)%q);
      const z=polys.map(poly=>{
        let s=0;
        for(const [u,indices] of poly) {
          let t=u;
          for(const j of indices) t=M[t][args[j]];
          s=A[s][t];
        }
        return s;
      });
      check.equal(z[pivots[h]],1);
      for(const k of pivots.slice(0,h)) check.equal(z[k],0);
      for(const [j,k] of free[h].entries()) check.equal(z[k],args[j]);
      for(const row of rows) check.equal(value(row,z),0);
      if(value(flipped,z)) changed++;
      if(q<=9) points.add(key(z));
    }
    totals.push(count);
  }
  check(changed>0);
  const total=totals.reduce((a,b)=>a+b);
  check.equal(total,1+q+2*q*q+3*q**3+q**4);

  // Independent projective search in natural order. No chart formulas
  // or radical steps. Branch on a variable in a nearly determined row.
  let nodes=0, found=0;
  if(q<=9) {
    check.equal(points.size,total);
    const z=Array(18).fill(-1);
    z[0]=0;
    function search() {
      check(++nodes<=2000000,"inconclusive search");
      let best=Infinity, k=0;
      for(const row of rows) {
        let mask=0;
        for(const [x,y] of row) {
          if(!z[x]||!z[y]) continue;
          if(z[x]<0) mask|=1<<x;
          if(z[y]<0) mask|=1<<y;
        }
        if(!mask) {
          let s=0;
          for(const [x,y,c] of row)
            if(z[x] && z[y]) s=A[s][M[c][M[z[x]][z[y]]]];
          if(s) return;
        } else {
          let size=0;
          for(let b=mask;b;b&=b-1) size++;
          if(size<best) {best=size;k=31-Math.clz32(mask);}
        }
      }
      if(!k) k=z.indexOf(-1);
      if(k<0) {
        check(points.delete(key(z)));
        found++;
        return;
      }
      for(const t of F) {z[k]=t;search();}
      z[k]=-1;
    }
    for(let j=1;j<=17;j++) {
      z[j]=1;
      search();
      z[j]=0;
    }
    check.equal(points.size,0);
  }
  return [q,i,totals.join(","),total,changed,found||"-",nodes||"-"].join(" ");
}

if(!isMainThread) parentPort.postMessage(replay(workerData));
else {
  for(const h of range(9)) console.log(pivots[h]??"none",chart(h).steps.join(" "));
  console.log("q i cells total mutant-rejections search nodes");
  const start=q=>new Promise((resolve,reject)=>{
    const w=new Worker(new URL(import.meta.url),{workerData:q});
    let row;
    w.on("message",s=>row=s);
    w.on("error",reject);
    w.on("exit",n=>n||!row?reject(Error("missing field")):resolve(row));
  });
  for(const pair of [[5,9],[13,25]])
    for(const row of await Promise.all(pair.map(start))) console.log(row);
}
