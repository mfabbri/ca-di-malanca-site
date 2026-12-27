export type Pair = {label:string; u:number; v:number; x:number; z:number};
export type Transform = [number,number,number,number,number,number];
export function apply(t:Transform,u:number,v:number):[number,number]{return [t[0]*u+t[1]*v+t[2],t[3]*u+t[4]*v+t[5]];}
export function minimumReferences(affine:boolean,leaveOneOut=false){return affine?(leaveOneOut?4:3):(leaveOneOut?3:2);}
export function fit(p:Pair[],aspect:number,affine:boolean):Transform {
 if(p.length<minimumReferences(affine)||!Number.isFinite(aspect)||aspect<=0)throw Error(`Riferimenti insufficienti: servono almeno ${minimumReferences(affine)} per ${affine?'affine':'similitudine'}`);
 const mean=(k:'u'|'v'|'x'|'z')=>p.reduce((s,q)=>s+q[k],0)/p.length;
 const u=mean('u'),v=mean('v'),x=mean('x'),z=mean('z');
 let a=0,b=0,c=0,d=0,e=0,f=0,g=0;
 for(const q of p){const U=(q.u-u)*aspect,V=q.v-v,X=q.x-x,Z=q.z-z;a+=U*U;b+=U*V;c+=V*V;d+=U*X;e+=V*X;f+=U*Z;g+=V*Z;}
 const det=a*c-b*b;if(a+c<1e-12)throw Error('Riferimenti coincidenti');
 let A:number,B:number,C:number,D:number;
 if(affine){if(det<=1e-8*(a+c)**2)throw Error('Riferimenti quasi collineari: l’affine richiede distribuzione bidimensionale');A=(c*d-b*e)/det;B=(a*e-b*d)/det;C=(c*f-b*g)/det;D=(a*g-b*f)/det;}
 else {A=(d+g)/(a+c);C=(f-e)/(a+c);B=-C;D=A;}
 A*=aspect;C*=aspect;
 const t:Transform=[A,B,x-A*u-B*v,C,D,z-C*u-D*v];
 if(!t.every(Number.isFinite)||A*D-B*C<=0)throw Error('Trasformazione non valida o riflessa');return t;
}
export function assess(p:Pair[],aspect:number,affine:boolean){
 if(p.length<minimumReferences(affine,true))throw Error(`Per RMS e LOO servono almeno ${minimumReferences(affine,true)} riferimenti per ${affine?'affine':'similitudine'}`);
 const t=fit(p,aspect,affine);
 const errors=p.map((q,i)=>{const [x,z]=apply(t,q.u,q.v);const [lx,lz]=apply(fit(p.filter((_,j)=>i!==j),aspect,affine),q.u,q.v);return {label:q.label,residual:Math.hypot(x-q.x,z-q.z),loo:Math.hypot(lx-q.x,lz-q.z)};});
 const rms=(k:'residual'|'loo')=>Math.sqrt(errors.reduce((s,e)=>s+e[k]**2,0)/errors.length);
 return {t,errors,rms:rms('residual'),loo:rms('loo')};
}

export function diagnose(p:Pair[],aspect:number,affine:boolean){
 const t=fit(p,aspect,affine),canLoo=p.length>=minimumReferences(affine,true);
 const errors=p.map((q,i)=>{const [x,z]=apply(t,q.u,q.v);let loo:number|null=null;if(canLoo){const [lx,lz]=apply(fit(p.filter((_,j)=>i!==j),aspect,affine),q.u,q.v);loo=Math.hypot(lx-q.x,lz-q.z);}return{label:q.label,residual:Math.hypot(x-q.x,z-q.z),loo};});
 const rms=Math.sqrt(errors.reduce((s,e)=>s+e.residual**2,0)/errors.length),loo=canLoo?Math.sqrt(errors.reduce((s,e)=>s+(e.loo??0)**2,0)/errors.length):null;
 return{t,errors,rms,loo,looAvailable:canLoo};
}

export function composeCrop(t:Transform,crop:[number,number,number,number]):Transform {
 const [left,top,right,bottom]=crop;
 if(!crop.every(Number.isFinite)||left<0||top<0||right>1||bottom>1||right-left<0.01||bottom-top<0.01)throw Error('Ritaglio non valido: serve un rettangolo interno all’immagine');
 const width=right-left,height=bottom-top;
 return [t[0]*width,t[1]*height,t[0]*left+t[1]*top+t[2],t[3]*width,t[4]*height,t[3]*left+t[4]*top+t[5]];
}
