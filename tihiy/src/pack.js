// asset access: inlined base64 (single file build) or fetch (hosted build)
// hosted build: real download progress, files marked with the version so nothing stale is taken from the cache
const DL=globalThis.__DL, url=n=>n+(globalThis.__V?'?v='+globalThis.__V:'');
async function grab(n){ const r=await fetch(url(n)); if(!r.ok) throw new Error('asset '+n+' '+r.status); if(!DL||!r.body) return r.arrayBuffer(); const rd=r.body.getReader(),c=[]; let k=0; for(;;){ const {done,value}=await rd.read(); if(done) break; c.push(value); k+=value.length; DL.got=(DL.got||0)+value.length; DL.on?.(Math.min(1,DL.got/DL.total)); } const o=new Uint8Array(k); let p=0; for(const x of c){ o.set(x,p); p+=x.length; } return o.buffer; }
export async function bytes(name){
  const A=globalThis.__A; 
  if(A&&A[name]){ const s=A[name]; A[name]=null; const r=await fetch('data:application/octet-stream;base64,'+s); return r.arrayBuffer(); }
  const el=document.getElementById('a:'+name);
  if(el){ const s=el.textContent; el.remove(); return b64(s); }
  if(globalThis.__PK&&name.endsWith('.webp')){ const a=await (globalThis.__PKp??=grab(globalThis.__PK).then(ab=>{ const n=new DataView(ab).getUint32(0,true); return {ab,h:JSON.parse(new TextDecoder().decode(new Uint8Array(ab,4,n))),b:4+n}; })); const e=a.h[name]; if(e) return a.ab.slice(a.b+e[0],a.b+e[0]+e[1]); }
  return grab('data/'+name);
}
const LUT=new Uint8Array(256); 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'.split('').forEach((c,i)=>LUT[c.charCodeAt(0)]=i);
export function b64(s){
  if(Uint8Array.fromBase64){ try{ return Uint8Array.fromBase64(s).buffer }catch(e){} }
  s=s.trim(); const n=s.length, pad=s.endsWith('==')?2:s.endsWith('=')?1:0, o=new Uint8Array(n/4*3-pad); let j=0;
  for(let i=0;i<n;i+=4){ const v=LUT[s.charCodeAt(i)]<<18|LUT[s.charCodeAt(i+1)]<<12|LUT[s.charCodeAt(i+2)]<<6|LUT[s.charCodeAt(i+3)]; o[j++]=v>>16; o[j++]=v>>8; o[j++]=v; }
  return o.buffer;
}
const T={u8:Uint8Array,i8:Int8Array,u16:Uint16Array,i16:Int16Array,u32:Uint32Array,f32:Float32Array};
export async function pack(name){
  let ab=await bytes(name); const u=new Uint8Array(ab,0,2);
  if(u[0]===0x1f&&u[1]===0x8b) ab=await new Response(new Blob([ab]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const n=new DataView(ab).getUint32(0,true), h=JSON.parse(new TextDecoder().decode(new Uint8Array(ab,4,n))), base=4+n;
  return {m:h.m,has:k=>k in h.a,get(k){ const a=h.a[k]; return a?new T[a[0]](ab,base+a[1],a[2]):null },w:k=>h.a[k][3]};
}
export async function image(name,opt){ const b=await bytes(name); return createImageBitmap(new Blob([b],{type:name.endsWith('png')?'image/png':name.endsWith('jpg')?'image/jpeg':'image/webp'}),opt); }
