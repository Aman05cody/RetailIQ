"use client";
import {useEffect,useRef,useState} from "react";
import {RotateCw,Pause,Play,MoveHorizontal} from "lucide-react";
import * as THREE from "three";
import {RoomEnvironment} from "three/addons/environments/RoomEnvironment.js";

// Original procedural illustration of the catalog's synthetic Studio Wireless Headphones.
// The shape is not a scanned product or a specification of real hardware.
function headphones(){
 const root=new THREE.Group();
 const matte=new THREE.MeshStandardMaterial({color:0x182024,roughness:.46,metalness:.25});
 const alloy=new THREE.MeshStandardMaterial({color:0x58666c,roughness:.28,metalness:.82});
 const edge=new THREE.MeshStandardMaterial({color:0x414e53,roughness:.29,metalness:.7});
 const leather=new THREE.MeshStandardMaterial({color:0x121619,roughness:.78,metalness:.02});
 const inset=new THREE.MeshStandardMaterial({color:0x343c3f,roughness:.73,metalness:.12});
 const tide=new THREE.MeshStandardMaterial({color:0x62c8bc,roughness:.35,metalness:.6});
 const add=(geo:THREE.BufferGeometry,mat:THREE.Material,parent:THREE.Group=root)=>{const m=new THREE.Mesh(geo,mat);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m};
 const arc=(outer:number,inner:number,width:number,mat:THREE.Material,start=.04,end=Math.PI-.04)=>{
  const s=new THREE.Shape();s.absarc(0,0,outer,start,end,false);s.lineTo(inner*Math.cos(end),inner*Math.sin(end));s.absarc(0,0,inner,end,start,true);s.closePath();
  const g=new THREE.ExtrudeGeometry(s,{depth:width,bevelEnabled:true,bevelThickness:.055,bevelSize:.05,bevelSegments:4,curveSegments:48});g.translate(0,0,-width/2);const m=add(g,mat);m.position.y=.12;return m;
 };
 arc(1.44,1.28,.35,matte);
 arc(1.31,1.17,.32,leather,.45,Math.PI-.45);
 arc(1.45,1.435,.025,alloy,.23,Math.PI-.23).position.z=.19;
 for(const side of [-1,1]){
  const yoke=new THREE.Group();root.add(yoke);yoke.position.set(side*1.37,-.06,0);
  const stem=add(new THREE.CapsuleGeometry(.11,.68,6,18),alloy,yoke);stem.scale.set(.77,1,1.25);stem.position.y=-.09;stem.rotation.z=side*.11;
  const joint=add(new THREE.SphereGeometry(.19,24,16),edge,yoke);joint.position.y=-.40;
  const cup=new THREE.Group();root.add(cup);cup.position.set(side*1.25,-.72,0);cup.rotation.z=side*.12;cup.rotation.y=side*.11;
  function disc(x:number,r:number,depth:number,mat:THREE.Material){const bevel=Math.min(depth*.28,.065);const points=[new THREE.Vector2(0,-depth/2),new THREE.Vector2(r-bevel,-depth/2),new THREE.Vector2(r-bevel*.28,-depth/2+bevel*.28),new THREE.Vector2(r,-depth/2+bevel),new THREE.Vector2(r,depth/2-bevel),new THREE.Vector2(r-bevel*.28,depth/2-bevel*.28),new THREE.Vector2(r-bevel,depth/2),new THREE.Vector2(0,depth/2)];const g=new THREE.LatheGeometry(points,64);g.scale(1.16,1,.92);g.rotateZ(Math.PI/2);const m=add(g,mat,cup);m.position.x=side*x;return m}
  function ovalRing(x:number,r:number,tube:number,mat:THREE.Material){const g=new THREE.TorusGeometry(r,tube,14,72);g.scale(.92,1.16,1);g.rotateY(Math.PI/2);const m=add(g,mat,cup);m.position.x=side*x;return m}
  disc(.02,.57,.39,matte);ovalRing(.21,.53,.035,alloy);disc(.24,.48,.08,edge);
  const face=disc(.29,.43,.045,matte);face.castShadow=false;
  ovalRing(.29,.40,.012,inset);disc(-.24,.55,.17,leather);ovalRing(-.34,.41,.13,leather);disc(-.33,.34,.025,inset);
  // Physical seam + subtle control, miniature teal hardware accent.
  const ctrl=add(new THREE.CapsuleGeometry(.043,.12,5,12),tide,cup);ctrl.position.set(side*.21,-.60,.09);ctrl.rotation.x=Math.PI/2;
  const slot=add(new THREE.BoxGeometry(.06,.025,.17),leather,cup);slot.position.set(side*.03,-.655,-.12);
 }
 root.position.y=.12;return root;
}
export default function Flagship({compact=false}:{compact?:boolean}){
 const host=useRef<HTMLDivElement>(null),stage=useRef<HTMLDivElement>(null);
 const [mode,setMode]=useState<"loading"|"3d"|"fallback">("loading");
 const [paused,setPaused]=useState(false);const pauseRef=useRef(false);const input=useRef({x:0,y:0,drag:false,last:0,rotation:0});
 useEffect(()=>{pauseRef.current=paused},[paused]);
 useEffect(()=>{
  const el=host.current;if(!el)return;let renderer:THREE.WebGLRenderer|undefined,env:THREE.WebGLRenderTarget|undefined,scene:THREE.Scene|undefined,frame=0,observer:ResizeObserver|undefined,visibility:IntersectionObserver|undefined;let visible=true,disposed=false;
  const reduced=window.matchMedia("(prefers-reduced-motion: reduce)");const reducedInitially=reduced.matches;if(reducedInitially){setPaused(true);pauseRef.current=true}
  const stop=()=>{cancelAnimationFrame(frame);observer?.disconnect();visibility?.disconnect();scene?.traverse(o=>{if(o instanceof THREE.Mesh){o.geometry.dispose();const m=o.material;Array.isArray(m)?m.forEach(x=>x.dispose()):m.dispose()}});env?.dispose();renderer?.dispose();renderer?.domElement.remove()};
  try{
   renderer=new THREE.WebGLRenderer({alpha:true,antialias:true,powerPreference:"low-power"});
   renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.65));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.24;
   renderer.domElement.setAttribute("aria-label","Interactive original three-dimensional Studio headphones illustration");renderer.domElement.setAttribute("role","img");el.appendChild(renderer.domElement);
   scene=new THREE.Scene();const room=new RoomEnvironment();const pmrem=new THREE.PMREMGenerator(renderer);env=pmrem.fromScene(room,.04);scene.environment=env.texture;scene.environmentIntensity=1.15;room.dispose();pmrem.dispose();
   const camera=new THREE.PerspectiveCamera(34,1,.1,30);camera.position.set(2.7,.65,6.7);camera.lookAt(0,.18,0);
   const model=headphones();scene.add(model);
   const key=new THREE.DirectionalLight(0xffe9d3,4.1);key.position.set(-3,5,5);scene.add(key);
   const rim=new THREE.DirectionalLight(0x7ce6e2,2.6);rim.position.set(4,2,-4);scene.add(rim);
   const fill=new THREE.DirectionalLight(0xc8d7ec,1.3);fill.position.set(1,-1,5);scene.add(fill);
   const resize=()=>{if(!renderer)return;const w=el.clientWidth,h=el.clientHeight;if(w&&h){renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()}};
   observer=new ResizeObserver(resize);observer.observe(el);resize();
   visibility=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting},{rootMargin:"80px"});visibility.observe(el);
   const contextLost=(e:Event)=>{e.preventDefault();disposed=true;stop();setMode("fallback")};renderer.domElement.addEventListener("webglcontextlost",contextLost,{once:true});
   let last=0;const render=(now:number)=>{if(disposed)return;frame=requestAnimationFrame(render);if(!visible||document.hidden||now-last<25)return;const dt=last?Math.min((now-last)/1000,.06):.016;last=now;
    const state=input.current;const rect=stage.current?.getBoundingClientRect();const scroll=compact||reduced.matches?0:Math.min(1,Math.max(0,-(rect?.top||0)/Math.max(1,rect?.height||1)));
    if(!pauseRef.current&&!state.drag&&!reduced.matches)state.rotation+=dt*.19;
    model.rotation.y=THREE.MathUtils.lerp(model.rotation.y,state.rotation+scroll*.95,.075);
    model.rotation.x=THREE.MathUtils.lerp(model.rotation.x,reduced.matches?0:state.y*.08+scroll*.14,.065);
    model.rotation.z=THREE.MathUtils.lerp(model.rotation.z,-.08+scroll*.12,.065);
    camera.position.x=THREE.MathUtils.lerp(camera.position.x,2.7+(reduced.matches?0:state.x*.48),.07);camera.position.y=THREE.MathUtils.lerp(camera.position.y,.65+(reduced.matches?0:state.y*.3+scroll*.4),.07);
    camera.position.z=THREE.MathUtils.lerp(camera.position.z,6.7-scroll*.55,.06);camera.lookAt(0,.16,0);
    renderer!.render(scene!,camera);
   };frame=requestAnimationFrame(render);setMode("3d");
  }catch{stop();setMode("fallback")}
  return()=>{disposed=true;stop()};
 },[compact]);
 return <div ref={stage} className={"flagship-stage "+(compact?"compact-stage":"")} data-graphics={mode}>
  <div className="stage-halo"/><div className="stage-floor"/><div className="stage-rail"/>
  <div className="stage-canvas" ref={host} tabIndex={mode==="3d"?0:-1} aria-label="Rotate product with drag or arrow keys" onKeyDown={e=>{if(e.key==="ArrowLeft"||e.key==="ArrowRight"){e.preventDefault();input.current.rotation+=e.key==="ArrowLeft"?-.35:.35;setPaused(true)}}} onPointerDown={e=>{if(mode!=="3d")return;input.current.drag=true;input.current.last=e.clientX;e.currentTarget.setPointerCapture(e.pointerId);setPaused(true)}} onPointerMove={e=>{const r=e.currentTarget.getBoundingClientRect();input.current.x=(e.clientX-r.left)/Math.max(r.width,1)*2-1;input.current.y=(e.clientY-r.top)/Math.max(r.height,1)*2-1;if(input.current.drag){input.current.rotation+=(e.clientX-input.current.last)*.014;input.current.last=e.clientX}}} onPointerUp={()=>input.current.drag=false} onPointerCancel={()=>input.current.drag=false} onPointerLeave={()=>{input.current.x=0;input.current.y=0}}/>
  {mode!=="3d"&&<img className="stage-fallback" src="/assets/headphones.webp" alt="Studio Wireless Headphones demonstration photography"/>}
  <div className="stage-top"><span>STUDIO / WIRELESS</span><span>{mode==="3d"?"LIVE 3D":mode==="loading"?"Preparing viewer":"Product photograph"}</span></div>
  <div className="stage-bottom"><div><span className="stage-name">Studio Wireless</span><small>{mode==="3d"?<><MoveHorizontal size={14}/> Drag to explore · arrow keys</>:"Illustrative product image"}</small></div>{mode==="3d"&&<div className="stage-controls"><button aria-label={paused?"Play rotation":"Pause rotation"} onClick={()=>setPaused(v=>!v)}>{paused?<Play size={17}/>:<Pause size={17}/>}</button><button aria-label="Reset product rotation" onClick={()=>{input.current.rotation=0;input.current.x=0;input.current.y=0;setPaused(true)}}><RotateCw size={17}/></button></div>}</div>
 </div>
}
