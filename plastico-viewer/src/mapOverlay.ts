import * as THREE from 'three';
import { assess, apply } from './calibration';
import type { Pair, Transform } from './calibration';

// Approximate building symbols digitized from the original photograph (normalized image coordinates).
const symbols: [number,number][] = [[.441,.154],[.336,.484],[.439,.647],[.571,.424],[.552,.722],[.468,.569],[.386,.300],[.604,.364],[.448,.183],[.513,.765],[.784,.620],[.347,.743]];
export function createMapOverlay(scene: THREE.Scene, sidebar: HTMLElement, topView:()=>void, isTop:()=>boolean, project:(x:number,z:number)=>THREE.Vector3|null, candidate:(p:THREE.Vector3)=>boolean, references:()=>{label:string;position:[number,number,number]}[]) {
 const panel=document.createElement('details'); panel.className='map-overlay-panel';
 panel.innerHTML=`<summary>Mappa originale — registrazione</summary><label class="check"><input id="map-on" type="checkbox">Sovrapponi in vista dall'alto</label><p>Allinea la mappa usando il fiume, i crinali e gli edifici. Coordinate indicative.</p><div id="map-sliders"></div><button id="map-auto">Calibra automaticamente</button><select id="map-fit"><option value="similarity">Similitudine</option><option value="affine">Affine</option></select><pre id="map-report" style="white-space:pre-wrap"></pre><button id="map-reset">Ripristina allineamento</button><button id="map-project">Proponi posizione della località selezionata</button><p id="map-message" role="status"></p>`;
 sidebar.prepend(panel);
 const get=<T extends HTMLElement>(id:string)=>panel.querySelector<T>('#'+id)!;
 const specs=[{id:'angle',label:'Rotazione (°)',min:-180,max:180,step:1,value:90},{id:'width',label:'Larghezza mappa (m)',min:.3,max:3,step:.01,value:1.55},{id:'height',label:'Altezza mappa (m)',min:.3,max:4,step:.01,value:2.55},{id:'x',label:'Traslazione X (m)',min:-1.5,max:1.5,step:.01,value:0},{id:'z',label:'Traslazione Z (m)',min:-1.5,max:1.5,step:.01,value:0},{id:'opacity',label:'Opacità',min:0,max:1,step:.05,value:.45}];
 const group=new THREE.Group(); scene.add(group); group.visible=false;
 const material=new THREE.MeshBasicMaterial({transparent:true,opacity:.45,depthTest:false,depthWrite:false,side:THREE.DoubleSide});
 const plane=new THREE.Mesh(new THREE.PlaneGeometry(1,1),material); plane.rotation.x=-Math.PI/2; plane.renderOrder=90; group.add(plane);
 const fitKey='camalanca-map-fit-v03e';
 let ready=false; let aspect=1; let calibrated:Transform|null=null; let signature="";
 new THREE.TextureLoader().load(import.meta.env.BASE_URL + 'census/map.webp',texture=>{texture.colorSpace=THREE.SRGBColorSpace; material.map=texture;material.needsUpdate=true;aspect=texture.image.width/texture.image.height;ready=true;try { const saved=JSON.parse(localStorage.getItem(fitKey)??'null'); if(saved && saved.signature===JSON.stringify(pairs()) && ['similarity','affine'].includes(saved.method)){get<HTMLSelectElement>('map-fit').value=saved.method;auto(false);} } catch {get('map-message').textContent='Calibrazione salvata non leggibile';}},undefined,()=>{get('map-message').textContent='Impossibile caricare la mappa';});
 const values=()=>Object.fromEntries(specs.map(s=>[s.id,Number(get<HTMLInputElement>('map-'+s.id).value)]));
 function sync(){calibrated=null;get('map-report').textContent='Allineamento manuale';plane.matrixAutoUpdate=true;const v=values(); group.position.set(v.x!, .34,v.z!);group.rotation.y=-v.angle!*Math.PI/180;plane.scale.set(v.width!,v.height!,1);material.opacity=v.opacity!;for(const s of specs)get('map-out-'+s.id).textContent=String(v[s.id]);group.updateMatrixWorld(true);}
 for(const s of specs){const label=document.createElement('label');label.innerHTML=`${s.label}: <output id="map-out-${s.id}"></output><input id="map-${s.id}" type="range" min="${s.min}" max="${s.max}" step="${s.step}" value="${s.value}">`;get('map-sliders').append(label);get('map-'+s.id).addEventListener('input',()=>{if(s.id==='opacity'){material.opacity=values().opacity!;get('map-out-opacity').textContent=String(material.opacity);}else {sync();try{localStorage.removeItem(fitKey);}catch{}};});}
 sync();
 get<HTMLInputElement>('map-on').onchange=()=>{if(get<HTMLInputElement>('map-on').checked)topView();};
 get('map-reset').onclick=()=>{for(const s of specs)get<HTMLInputElement>('map-'+s.id).value=String(s.value);sync();try{localStorage.removeItem(fitKey);}catch{}};

 const pairs=():Pair[]=>{const refs=references();return refs.filter(q=>symbols[Number(q.label)-1]&&refs.filter(r=>r.label===q.label).length===1).map(q=>{const uv=symbols[Number(q.label)-1]!;return {label:q.label,u:uv[0],v:uv[1],x:q.position[0],z:q.position[2]};});};
 function auto(show=true){try{
  if(!ready)throw Error('Mappa non caricata');
  const p=pairs();const sim=assess(p,aspect,false),aff=assess(p,aspect,true);
  const chosen=get<HTMLSelectElement>('map-fit').value==='affine'?aff:sim;
  calibrated=chosen.t;signature=JSON.stringify(p);
  const [a,b,c,d,e,f]=chosen.t;
  group.position.set(0,.34,0);group.rotation.set(0,0,0);
  plane.matrixAutoUpdate=false;
  plane.matrix.set(a,-b,0,c+(a+b)/2, 0,0,1,0, d,-e,0,f+(d+e)/2, 0,0,0,1);
  plane.matrixWorldNeedsUpdate=true;group.updateMatrixWorld(true);
  const mm=(v:number)=>(v*1000).toFixed(1);
  get('map-report').textContent=`${p.length} riferimenti candidati\nSimilitudine RMS / LOO: ${mm(sim.rms)} / ${mm(sim.loo)} mm\nAffine RMS / LOO: ${mm(aff.rms)} / ${mm(aff.loo)} mm\nErrori del modello scelto (residuo / LOO):\n`+chosen.errors.map(q=>`${q.label}: ${mm(q.residual)} / ${mm(q.loo)} mm`).join('\n')+'\nStima non revisionata; verifica soprattutto fuori dai riferimenti.';
  try{localStorage.setItem(fitKey,JSON.stringify({method:get<HTMLSelectElement>('map-fit').value,signature,transform:chosen.t,aspect}));}catch{get('map-message').textContent='Calibrazione non salvata';}
  if(show){get<HTMLInputElement>('map-on').checked=true;topView();}
 }catch(e){sync();get('map-report').textContent=String(e);}}
 get('map-auto').onclick=()=>auto();get('map-fit').onchange=()=>auto();
 get('map-project').onclick=()=>{const msg=get('map-message');if(!ready||!isTop()||!get<HTMLInputElement>('map-on').checked){msg.textContent='Attiva la mappa in vista dall’alto.';return;}const selected=document.querySelector<HTMLElement>('#census-list .census-selected');const n=Number(selected?.textContent?.match(/^\s*(\d+)/)?.[1]);const uv=symbols[n-1];if(!uv){msg.textContent='Seleziona prima una località nel censimento.';return;}if(calibrated&&signature!==JSON.stringify(pairs())){msg.textContent='Riferimenti cambiati: ricalibra prima di proporre.';return;}const world=plane.localToWorld(new THREE.Vector3(uv[0]-.5,.5-uv[1],0));const xz=calibrated?apply(calibrated,uv[0],uv[1]):[world.x,world.z];const p=project(xz[0]!,xz[1]!);if(!p||!candidate(p)){msg.textContent='Nessuna posizione candidata: controlla allineamento e modalità.';return;}msg.textContent='Posizione proposta: disattiva la mappa, verifica e conferma nel censimento.';};
 return {update(){group.visible=ready&&isTop()&&get<HTMLInputElement>('map-on').checked;}};
}
