import * as T from "three";
import {createSpeechDriver} from "./speech.js";
import {canTalk,introCode,applyExpression} from "./expressions.js";
import {createAntennaSignal,SIGNAL_SECONDS,patternFor} from "./antenna.js";

function loopLength(clipLength,rate=1){
  const period=SIGNAL_SECONDS/rate;
  if(!clipLength)return period;
  // Shortest interval in which both 24 fps source tracks complete whole cycles.
  const body=Math.round(clipLength*24),lamp=Math.round(period*24);
  const gcd=(a,b)=>b?gcd(b,a%b):a;
  return body/gcd(body,lamp)*period;
}
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { cleanClip } from "./common.js";

const V = (x=0,y=0,z=0) => new T.Vector3(x,y,z);
const rad = x=>x*Math.PI/180;
const canonicalHeight=3;
const fov=24;
const FOV_SCALE = Math.tan(rad(fov/2));
const clamp = T.MathUtils.clamp;
const directions = {studio:[17,8],front:[0,0],quarter:[45,7],left:[-90,0],right:[90,0],back:[180,0],top:[0,89.998],bottom:[0,-89.998]};

function screenGradient(){
  const material = new T.ShaderMaterial({
    depthTest:false,depthWrite:false,
    vertexShader:'varying vec2 p; void main(){p=uv;gl_Position=vec4(position.xy,1.0,1.0);}',
    fragmentShader:'varying vec2 p; void main(){float a = smoothstep(0.,.77,distance(p,vec2(.48,.49)));gl_FragColor=vec4(mix(vec3(.997,1.,1.),vec3(.903,.934,.942),a),1.);}'
  });
  const quad = new T.Mesh(new T.PlaneGeometry(2,2),material);
  quad.renderOrder=-1e6;
  quad.frustumCulled=false;
  return quad;
}

// A live height map of the underside softens contacts on the ground.
// The wider layer also keeps the floating Basic shell visually anchored.
class Floor {
  constructor(){
    this.texture = new T.WebGLRenderTarget(256,256,{minFilter:T.LinearFilter,magFilter:T.LinearFilter});
    this.camera = new T.OrthographicCamera(-3,3,3,-3,.01,1.6);
    this.camera.up.set(0,0,1);
    this.camera.position.set(0,-.08,0);
    this.camera.lookAt(0,0,0);
    this.depth = new T.MeshDepthMaterial({side:T.DoubleSide,depthPacking:T.BasicDepthPacking});
    const shader = new T.ShaderMaterial({
      transparent:true,depthWrite:false,depthTest:true,
      uniforms:{depths:{value:this.texture.texture},strength:{value:1}},
      vertexShader:'varying vec2 loc;void main(){loc=vec2(uv.x,1.-uv.y);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:[
        'varying vec2 loc;uniform sampler2D depths;uniform float strength;',
        'void main(){',
        'float soft=0.;float close=0.;',
        'for (int i=0;i<20;i++){',
        'float z=float(i)+.5;float a=z*2.3999632;vec2 offset=vec2(cos(a),sin(a))*sqrt(z/20.);',
        'float d=texture2D(depths,loc+.024*offset).r;',
        'close+=pow(d,14.);soft+=pow(texture2D(depths,loc+.065*offset).r,2.);}',
        'vec2 c=(loc-.5)*vec2(5.2,6.3);float broad=exp(-dot(c,c));',
        'gl_FragColor=vec4(.055,.13,.16,(.031*close+.007*soft+.105*broad)*strength);}'
      ].join("\n")
    });
    this.mesh = new T.Mesh(new T.PlaneGeometry(6,6),shader);
    this.mesh.rotation.x=-Math.PI/2;
    this.mesh.renderOrder=-1;
  }
  update(renderer,scene,center,enabled){
    this.mesh.visible=false;
    if(!enabled)return;
    this.mesh.position.set(center.x,-.009,center.z);
    this.camera.position.set(center.x,-.08,center.z);
    scene.overrideMaterial=this.depth;
    renderer.setRenderTarget(this.texture);
    renderer.setClearColor(0,1);
    renderer.render(scene,this.camera);
    renderer.setRenderTarget(null);
    scene.overrideMaterial=null;
    this.mesh.visible=true;
  }
}

// Keep the GLB intact. Unit conversion and centering live only on a preview parent.
export async function loadModel(buffer,label,custom=false){
  const manager=new T.LoadingManager();
  manager.setURLModifier(url=>{
    if (!/^(?:data|blob):/i.test(url)) throw new Error("Use a GLB with embedded resources.");
    return url;
  });
  const gltf=await new GLTFLoader(manager).parseAsync(buffer,"");
  const meshes=[];
  const morphs = new Map();
  const materials = new Map();
  const root = new T.Group();
  root.add(gltf.scene);
  root.updateMatrixWorld(true);
  gltf.scene.traverse(node=>{
    if(!node.isMesh)return;
    node.frustumCulled=false;
    const feature=/eye|face|smile/i.test(node.name+" "+node.geometry.name);
    node.castShadow=node.receiveShadow=!custom&&!feature;
    meshes.push(node);
    for (const material of [node.material].flat()){
      if(material && !materials.has(material))materials.set(material,{original:material,variants:{}});
    }
    node.userData.__studioMaterial = node.material;
    for (const [name,i] of Object.entries(node.morphTargetDictionary||{})){
      if (!morphs.has(name)) morphs.set(name, {name,items:[],override:null});
      morphs.get(name).items.push({mesh:node,i,base:node.morphTargetInfluences[i]});
    }
  });
  if(!custom&&label!=="Basic"){
    // Fit the viewport to the neutral bind pose below the opening performance.
    const skeletons=new Set(meshes.map(m=>m.skeleton).filter(Boolean));
    for(const skeleton of skeletons)skeleton.pose();
    root.updateMatrixWorld(true);
  }
  const box = new T.Box3().setFromObject(root,true);
  const initial = box.getSize(V());
  if (!meshes.length || !Number.isFinite(initial.length()) || initial.length()===0)
    throw new Error("This GLB has no visible mesh.");
  const scale = canonicalHeight / (initial.y || Math.max(initial.x,initial.z));
  const mid=box.getCenter(V());
  root.scale.setScalar(scale);
  root.position.set(-mid.x,(label==="Basic" && !custom)?0:-box.min.y,-mid.z).multiplyScalar(scale);
  root.updateMatrixWorld(true);
  const width = Math.max(initial.x,initial.z)*scale;
  const samples=meshes.map(mesh=>({
    mesh,count:mesh.geometry.getAttribute('position').count,
    step:Math.max(1,Math.ceil(mesh.geometry.getAttribute('position').count/280))
  }));
  const clips=gltf.animations.filter(clip=>clip.duration>0).map((clip,id)=>({
    clip,label:cleanClip(clip.name||"Action "+(id+1)),id,box:null
  }));
  const model={
    buffer,label,custom,root,clips,morphs,meshes,materials,samples,width,
    mixer:new T.AnimationMixer(gltf.scene),current:null,action:null,
    rest:new T.Box3().setFromObject(root,true),bounds:null
  };
  model.signal=custom?null:createAntennaSignal(root);
  model.expression={preset:"auto",strength:1};
  model.speech=custom?null:createSpeechDriver(root);
  return model;
}

export function disposeModel(model){
  model.signal?.dispose();
  model.mixer.stopAllAction();
  model.mixer.uncacheRoot(model.mixer.getRoot());
  for(const mesh of model.meshes){mesh.geometry.dispose();mesh.skeleton?.dispose()}
  const textures=new Set();
  for(const {original,variants} of model.materials.values()){
    for (const value of Object.values(original))if(value?.isTexture)textures.add(value);
    original.dispose();
    for (const material of Object.values(variants))material.dispose();
  }
  for (const texture of textures) texture.dispose();
}

// Micro-grain in object space follows the skin when a bone moves.
function suede(material){
  material.roughness=.87;
  material.onBeforeCompile = shader=>{
    shader.vertexShader="varying vec3 grainPosition;\n"+shader.vertexShader.replace("#include <begin_vertex>",
        "#include <begin_vertex>\ngrainPosition=position;");
    shader.fragmentShader=[
      "varying vec3 grainPosition;",
      "float fleck(vec3 p){",
      "p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);",
      "return fract((p.x+p.y)*p.z);}",
      "float suedeNoise(vec3 p){",
      "vec3 i=floor(p), f=smoothstep(vec3(0.),vec3(1.),fract(p));",
      "float a=mix(mix(fleck(i),fleck(i+vec3(1,0,0)),f.x),mix(fleck(i+vec3(0,1,0)),fleck(i+vec3(1,1,0)),f.x),f.y);",
      "float b=mix(mix(fleck(i+vec3(0,0,1)),fleck(i+vec3(1,0,1)),f.x),mix(fleck(i+vec3(0,1,1)),fleck(i+vec3(1,1,1)),f.x),f.y);",
      "return mix(a,b,f.z)-.5;}"
    ].join("\n")+"\n"+shader.fragmentShader.replace("#include <opaque_fragment>",[
      "float nap=suedeNoise(grainPosition*130.)*.22+suedeNoise(grainPosition*246.)*.10;",
      "float velvet=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);",
      "outgoingLight=outgoingLight*(1.+nap)+vec3(.36,.85,.84)*velvet*(.21+nap);",
      "#include <opaque_fragment>"
    ].join("\n"));
  };
  return material;
}
function lookFor(model,style){
  function getMaterial(m){
    if(style==="original" || !m?.isMeshStandardMaterial||/socket|seam/i.test(m.name))return m;
    const cache = model.materials.get(m).variants;
    if(cache[style])return cache[style];
    let x;
    if (style==="plush"){
      x=/ivory|graphic/i.test(m.name)?m:suede(m.clone());
    } else if (style==="flat") {
      x=new T.MeshBasicMaterial({
        color:m.color,map:m.map,alphaMap:m.alphaMap,side:m.side,opacity:m.opacity,
        transparent:m.transparent,alphaTest:m.alphaTest,vertexColors:m.vertexColors
      });
    } else {
      x=m.clone();
      x.roughness=style==="matte"?.95:.27;
      x.metalness=0;
      x.roughnessMap=null;
      x.metalnessMap=null;
      if(x.isMeshPhysicalMaterial){x.clearcoat=style==="vinyl"?.45:0;x.clearcoatRoughness=.25}
    }
    return cache[style]=x;
  }
  for(const mesh of model.meshes){
    const source=mesh.userData.__studioMaterial;
    const seam=/socket|seam/i.test(mesh.name+" "+mesh.geometry.name);
    mesh.material=seam?source:Array.isArray(source)?source.map(getMaterial):getMaterial(source);
  }
}

function unoverride(model){
  for(const morph of model.morphs.values()){
    for (const item of morph.items) {
      item.mesh.morphTargetInfluences[item.i]=item.base;
    }
  }
}
function evaluate(model,t){
  unoverride(model);
  if (model.action){
    model.action.time=clamp(t,0,model.current.clip.duration);
    model.mixer.update(0);
  }
  for(const morph of model.morphs.values()){
    for (const item of morph.items){
      item.base=item.mesh.morphTargetInfluences[item.i];
      if(morph.override!==null)item.mesh.morphTargetInfluences[item.i]=morph.override;
    }
  }
  applyExpression(model);
  model.root.updateMatrixWorld(true);
}

function setAction(model,entry){
  unoverride(model);
  model.mixer.stopAllAction();
  // Remember resting morph weights before activating the next clip.
  for(const morph of model.morphs.values())for(const item of morph.items)
    item.base=item.mesh.morphTargetInfluences[item.i];
  model.current=entry||null;
  model.expression={preset:"auto",strength:1};
  model.action=entry?model.mixer.clipAction(entry.clip).reset().play():null;
  if (entry && !entry.box) {
    const b=new T.Box3();
    const v=V();
    for (let n=0;n<=12;n++){
      evaluate(model,n/12*entry.clip.duration);
      for(const {mesh,count,step} of model.samples) {
        for (let i=0;i<count;i+=step) {
          mesh.getVertexPosition(i,v);
          b.expandByPoint(v.applyMatrix4(mesh.matrixWorld));
        }
      }
    }
    entry.box=b;
  }
  model.bounds=entry?.box || model.rest;
  evaluate(model,0);
}

export class StudioScene {
  constructor(surface,changed){
    this.surface=surface;
    this.changed=changed;
    this.renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true,powerPreference:"high-performance"});
    this.canvas=this.renderer.domElement;
    surface.appendChild(this.canvas);
    this.renderer.shadowMap.enabled=true;
    this.renderer.shadowMap.type=T.VSMShadowMap;
    this.renderer.shadowMap.autoUpdate=false;
    this.scene=new T.Scene();
    this.gradient=screenGradient();
    this.floor=new Floor();
    this.scene.add(this.gradient,this.floor.mesh);
    this.light=1;
    this.lights=[];
    const key=(x,y,z,color,intensity)=>{
      const light = new T.DirectionalLight(color,intensity);
      light.position.set(x,y,z);
      this.scene.add(light);
      this.lights.push({light,intensity});
      return light;
    };
    const main=key(-4,7,4.5,0xfffaf6,2.18);
    main.target.position.set(0,1.5,0);
    this.scene.add(main.target);
    main.castShadow=true;
    main.shadow.mapSize.set(384,384);
    Object.assign(main.shadow.camera,{left:-2.5,right:2.5,top:2.9,bottom:-2.9,near:.2,far:15});
    main.shadow.camera.updateProjectionMatrix();
    Object.assign(main.shadow,{bias:-.0005,normalBias:.044,radius:14,blurSamples:14,intensity:.52});
    key(4,1,4,0xeef9ff,.73);
    key(2.6,5.5,-3.2,0xedffff,1.96);
    key(-3,1,-4,0xffffff,1.55);
    const ambient = new T.HemisphereLight(0xffffff,0xd8e7ee,1.39);
    this.scene.add(ambient);
    this.lights.push({light:ambient,intensity:ambient.intensity});
    this.ortho=new T.OrthographicCamera(-1,1,1,-1,.1,120);
    this.perspective=new T.PerspectiveCamera(fov,1,.35,120);
    this.camera=this.perspective;
    this.camera.position.set(0,1.5,9);
    this.controls=new OrbitControls(this.camera,this.canvas);
    this.controls.enablePan=true;
    this.controls.zoomSpeed=.72;
    this.controls.rotateSpeed=.64;
    this.controls.maxZoom=5;this.controls.minZoom=.4;
    this.controls.addEventListener("change",()=>{this.dirty=true;if(!this.locked)this.changed()});
    this.dirty=true;this.locked=false;this.busy=false;
    this.model=null;
    this.bg="studio";this.shadow=true;this.style="original";
    this.time=0;this.centroid=V();
    this.signalState="off";this.signalOffset=0;this.signalLevel=0;
    this.signalSpeed=2;this.signalStyle="pulse";this.signalPatterns=new Map();
    this.signalSolo=false;
    this.resize();
  }
  get bodyLength(){return this.model?.current?.clip.duration || 0}
  get activeSignal(){return this.model?.signal ? this.signalState||"off" : "off"}
  get pulsing(){return this.activeSignal!=="steady"&&this.activeSignal!=="off"}
  get activeVoice(){
    if(!this.model||this.model.custom)return null;
    const code=introCode(this.model.current);
    if(code)return this.intros?.[code]||null;
    return canTalk(this.model.current)&&this.model.speech?this.recording||null:null;
  }
  get duration(){return this.activeVoice?.duration||(this.pulsing?loopLength(this.bodyLength,this.signalSpeed):this.bodyLength)}
  get signalPattern(){return this.signalPatterns.get(this.activeSignal)||patternFor(this.activeSignal)}
  get signalSettings(){return {style:this.signalStyle,pattern:this.signalPattern}}
  get signalPeriod(){return SIGNAL_SECONDS/this.signalSpeed}
  get signalTime(){return ((this.time*this.signalSpeed+this.signalOffset)%SIGNAL_SECONDS+SIGNAL_SECONDS)%SIGNAL_SECONDS}
  updateSignal(){
    this.signalLevel=this.model?.signal?.update(this.activeSignal,this.signalTime,this.signalSettings)||0;
    this.dirty=true;
  }
  setSignal(state,phase=0){
    this.signalState=state;
    if(this.time>this.duration)this.time=this.duration?this.time%this.duration:0;
    if(!this.pulsing)this.signalSolo=false;
    this.signalOffset=phase-this.time*this.signalSpeed;
    this.updateSignal();
  }
  get zoom(){
    return this.camera===this.ortho?this.ortho.zoom:this.defaultDistance/this.controls.getDistance();
  }
  get orientation(){return V().subVectors(this.camera.position,this.controls.target).normalize()}
  set zoom(z){
    const value=clamp(z,.4,5);
    if(this.camera===this.ortho){this.camera.zoom=value;this.camera.updateProjectionMatrix()}
    else this.camera.position.copy(this.orientation.multiplyScalar(this.defaultDistance/value).add(this.controls.target));
    this.controls.update();
    this.dirty=true;this.changed();
  }
  setLight(value){
    this.light=value;
    for(const {light,intensity} of this.lights)light.intensity=intensity*value;
    this.dirty=true;
  }
  applyLook(style){
    this.style=style;
    if(this.model)lookFor(this.model,style);
    this.updateSignal();
  }
  setModel(model){
    if(this.model)this.scene.remove(this.model.root);
    this.model=model;
    this.scene.add(model.root);
    this.applyLook(this.style);
    this.select(null);
  }
  select(entry){
    if (!this.model)return;
    setAction(this.model,entry);
    this.time=0;this.signalOffset=0;this.shadowDirty=true;
    this.updateSignal();
    this.centroid.copy(this.model.bounds.getCenter(V()));
    this.reframe(false);
  }
  setPose(time){
    if(!this.model)return;
    this.time=time;
    const voice=this.activeVoice;
    const clock=(this.pulsing||voice)&&this.bodyLength?time%this.bodyLength:time;
    evaluate(this.model,clock);
    if(voice?.speech)this.model.speech.apply(voice.speech,time);
    this.shadowDirty=true;
    this.updateSignal();
  }
  halfHeight(aspect){
    if(!this.model)return 2;
    const size=this.model.bounds.getSize(V());
    return Math.max(Math.max(canonicalHeight,size.y)*.660,Math.max(size.x,size.z)*.650/aspect);
  }
  resize(){
    if(this.busy)return;
    const dpr=Math.min(devicePixelRatio||1,2);
    this.w=Math.max(1,Math.round(this.surface.clientWidth*dpr));
    this.h=Math.max(1,Math.round(this.surface.clientHeight*dpr));
    this.renderer.setSize(this.w,this.h,false);
    const pan=this.controls.target.clone().sub(this.centroid);
    this.reframe(false);
    this.controls.target.add(pan);
    this.camera.position.add(pan);
    this.controls.update();
  }
  reframe(reset){
    const aspect=this.w/this.h;
    const half=this.halfHeight(aspect);
    const zoom=(reset?1:this.zoom)||1;
    const direction=this.orientation;
    this.locked=true;
    this.defaultDistance=half/FOV_SCALE;
    this.controls.minDistance=this.defaultDistance/5;
    this.controls.maxDistance=this.defaultDistance/.4;
    this.controls.target.copy(this.centroid);
    this.camera.position.copy(direction.multiplyScalar(this.defaultDistance/(this.camera===this.ortho?1:zoom)).add(this.centroid));
    this.perspective.aspect=aspect;
    this.ortho.top=half;this.ortho.bottom=-half;this.ortho.left=-half*aspect;this.ortho.right=half*aspect;
    this.ortho.zoom=zoom;
    this.perspective.updateProjectionMatrix();this.ortho.updateProjectionMatrix();
    this.controls.update();
    this.locked=false;
    this.dirty=true;
  }
  setCamera(orthographic){
    const dest=orthographic?this.ortho:this.perspective;
    if(this.camera===dest)return;
    const zoom=this.zoom;
    const dir=this.orientation;
    this.camera=dest;this.controls.object=dest;
    dest.position.copy(dir.multiplyScalar(this.defaultDistance/(orthographic?1:zoom)).add(this.controls.target));
    this.ortho.zoom=zoom;
    this.ortho.updateProjectionMatrix();
    this.controls.update();this.dirty=true;
  }
  angle(name){
    if (!directions[name])return;
    const [yaw,pitch]=directions[name];
    this.locked=true;
    this.controls.target.copy(this.centroid);
    this.camera.position.setFromSphericalCoords(this.defaultDistance,rad(90-pitch),rad(yaw)).add(this.centroid);
    this.camera.zoom=1;this.camera.updateProjectionMatrix();
    this.controls.update();
    this.locked=false;this.dirty=true;
  }
  rotate(yaw){
    this.camera.position.sub(this.controls.target).applyAxisAngle(V(0,1,0),yaw).add(this.controls.target);
    this.controls.update();
  }
  draw(camera=this.camera,bg=this.bg,shadow=this.shadow){
    this.gradient.visible=false;
    const halo=this.model?.signal?.halo;
    if(halo)halo.visible=false;
    // Camera-only orbits can reuse both world-space shadow maps.
    const drawFloor=shadow&&camera.position.y>.01;
    if(this.shadowDirty)this.floor.stale=true;
    if(drawFloor&&this.floor.stale){
      this.floor.update(this.renderer,this.scene,this.centroid,true);
      this.floor.stale=false;
    }else this.floor.mesh.visible=drawFloor;
    if(halo)halo.visible=this.signalLevel>0;
    this.renderer.shadowMap.needsUpdate=!!this.shadowDirty;
    this.shadowDirty=false;
    this.renderer.setClearColor(bg==="clear"||bg==="studio"?0:bg,bg==="clear"?0:1);
    this.gradient.visible=bg==="studio";
    this.renderer.render(this.scene,camera);
    this.dirty=false;
  }
  // Render with independent camera matrices, leaving the live viewport untouched.
  capture({w,h,bg,shadow,yaw=0}){
    const camera=this.camera.clone();
    const aspect=w/h;
    const half=this.halfHeight(aspect);
    const direction=this.orientation.applyAxisAngle(V(0,1,0),yaw);
    if(camera.isOrthographicCamera){
      camera.top=half;camera.bottom=-half;camera.left=-half*aspect;camera.right=half*aspect;
    }else camera.aspect=aspect;
    camera.position.copy(direction.multiplyScalar(half/FOV_SCALE/(camera.isOrthographicCamera?1:this.zoom)).add(this.controls.target));
    camera.lookAt(this.controls.target);
    camera.updateProjectionMatrix();
    if(this.canvas.width!==w||this.canvas.height!==h)this.renderer.setSize(w,h,false);
    this.draw(camera,bg,shadow);
    return this.canvas;
  }
  thumbnails(models){
    const stage=new T.Scene();
    for(const source of this.scene.children)if(source.isLight)stage.add(source.clone());
    const camera=new T.OrthographicCamera(-1.81,1.81,1.81,-1.81,.1,100);
    this.renderer.setSize(156,156,false);
    this.renderer.setClearColor(0,0);
    for(const model of models.values()){
      stage.add(model.root);
      const center=model.rest.getCenter(V());
      camera.position.copy(center).add(V(1,1.3,10));
      camera.lookAt(center);
      this.renderer.render(stage,camera);
      model.thumbnail=this.canvas.toDataURL("image/png");
      stage.remove(model.root);
    }
    this.renderer.setSize(this.w,this.h,false);
  }
}
