export type Pair = {label:string; u:number; v:number; x:number; z:number};
export type Transform = [number,number,number,number,number,number];
export function apply(t:Transform,u:number,v:number):[number,number]{return [t[0]*u+t[1]*v+t[2],t[3]*u+t[4]*v+t[5]];}
export function fit(p:Pair[],aspect:number,affine:boolean):Transform {
 if(p.length<3||!Number.isFinite(aspect)||aspect<=0)throw Error('Riferimenti insufficienti');
 const mean=(k:'u'|'v'|'x'|'z')=>p.reduce((s,q)=>s+q[k],0)/p.length;
 const u=mean('u'),v=mean('v'),x=mean('x'),z=mean('z');
 let a=0,b=0,c=0,d=0,e=0,f=0,g=0;
 for(const q of p){const U=(q.u-u)*aspect,V=q.v-v,X=q.x-x,Z=q.z-z;a+=U*U;b+=U*V;c+=V*V;d+=U*X;e+=V*X;f+=U*Z;g+=V*Z;}
 const det=a*c-b*b;if(det<=1e-8*(a+c)**2||a+c<1e-12)throw Error('Riferimenti quasi collineari');
 let A:number,B:number,C:number,D:number;
 if(affine){A=(c*d-b*e)/det;B=(a*e-b*d)/det;C=(c*f-b*g)/det;D=(a*g-b*f)/det;}
 else {A=(d+g)/(a+c);C=(f-e)/(a+c);B=-C;D=A;}
 A*=aspect;C*=aspect;
 const t:Transform=[A,B,x-A*u-B*v,C,D,z-C*u-D*v];
 if(!t.every(Number.isFinite)||A*D-B*C<=0)throw Error('Trasformazione non valida o riflessa');return t;
}
export function assess(p:Pair[],aspect:number,affine:boolean){
 if(p.length<4)throw Error('Servono almeno quattro riferimenti');
 const t=fit(p,aspect,affine);
 const errors=p.map((q,i)=>{const [x,z]=apply(t,q.u,q.v);const [lx,lz]=apply(fit(p.filter((_,j)=>i!==j),aspect,affine),q.u,q.v);return {label:q.label,residual:Math.hypot(x-q.x,z-q.z),loo:Math.hypot(lx-q.x,lz-q.z)};});
 const rms=(k:'residual'|'loo')=>Math.sqrt(errors.reduce((s,e)=>s+e[k]**2,0)/errors.length);
 return {t,errors,rms:rms('residual'),loo:rms('loo')};
}
