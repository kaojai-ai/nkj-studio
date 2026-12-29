import {actionKey,canonical,extremes,canTalk,introductions,introCode,isTalking} from "./expressions.js";
import {prepareAudio,readVoice,readIntro,startVoice,pauseVoice,voiceClock} from "./voice.js";
import {SIGNAL_STATES,SIGNAL_SECONDS,signalLevel,patternFor,MAX_BEATS} from "./antenna.js";
import {CAST,FORMS,library,bindPicker} from "./cast.js";
import {snapshot,morphForms,MORPH_SECONDS} from "./transition.js";
import {$,all,pressed,rangeFill,clipIcon,initIcons,updateIcon,nice,notify} from "./common.js";
import {StudioScene,loadModel,disposeModel} from "./scene.js";
import {bindExport} from "./export.js";

initIcons();
let models=new Map(),character="KaoJai",modelBytes,setTitle,openingPose=true;
const reduceMotion=matchMedia("(prefers-reduced-motion: reduce)").matches;
let view,playing=false,spinning=false,repeat=true,loading=false;
let currentTab="motion",activeForm="Full",lastDirection,faceControls=[];
let lastTime=performance.now();
const styleActive=(selector,key,value)=>all(selector).forEach(el=>pressed(el,el.dataset[key]===value));
function chooseTab(tab){
  if(tab==="face"&&!view.model?.morphs.size)tab="motion";
  if(tab==="signal"&&!view.model?.signal)tab="motion";
  currentTab=tab;
  for(const btn of all("[data-tab]")){
    pressed(btn,btn.dataset.tab===tab);
    $(btn.dataset.tab).hidden=btn.dataset.tab!==tab;
  }
  $("panel").scrollTop=0;
}

function cameraLabel(value){
  const menu=$("angle");
  menu.value=value;
  $("cameraName").textContent=menu.selectedOptions[0].textContent;
}
function cameraChanged(){
  if(!view)return;
  const current=view.orientation;
  if (lastDirection&&current.distanceTo(lastDirection)>.001)cameraLabel("custom");
  lastDirection=current;
  $("zoomValue").textContent=Math.round(view.zoom*100)+"%";
}
function setSpin(on){
  spinning=on;
  pressed($("spin"),on);
  if(on)$("hint").classList.add("hide");
}
function setAngle(name){
  setSpin(false);
  view.angle(name);cameraLabel(name);
  lastDirection=view.orientation;
  cameraChanged();
}
function focus(){
  const on=document.body.classList.toggle("focus");
  pressed($("expand"),on);
  updateIcon($("expand"),on?"contract":"expand");
}
function setPlaying(on){
  view.signalSolo=false;
  $("signalSolo").checked=false;
  pauseVoice();
  playing=Boolean(on&&view.duration);
  if(playing&&view.activeVoice&&!view.busy)startVoice(view.activeVoice,view.time,+$("speed").value,repeat);
  updateIcon($("play"),playing?"pause":"play");
  $("play").title=playing?"Pause (Space)":"Play (Space)";
  $("play").setAttribute("aria-label",playing?"Pause":"Play");
}
function togglePlay(){
  if(!playing&&view.time>=view.duration){view.signalOffset=0;view.setPose(0)}
  setPlaying(!playing);
}
function timeline(){
  $("scrub").value=view.time;
  if(!$("captions").hidden)for(const line of $("captions").children)
    line.classList.toggle("spoken",view.time>=+line.dataset.start&&view.time<+line.dataset.end);
  if(!$("waveform").hidden)$("waveform").style.setProperty("--voice-progress",(view.time/view.duration*100)+"%");
  $("now").textContent=view.time.toFixed(2);
  rangeFill($("scrub"));
  syncSignal();
}
function configureTimeline(){
  const entry=view.model.current;
  const playingClip=Boolean(entry);
  $("scrub").max=view.duration||1;
  for(const id of ["scrub","play","start","loop","speed"])$(id).disabled=!view.duration;
  pressed($("rest"),!playingClip);
  const name=entry?displayName(entry):"Rest pose";
  const state=SIGNAL_STATES.find(s=>s.id===view.activeSignal);
  $("clipName").textContent=name+(view.activeSignal!=="off"?" · "+state.name:"");
  $("end").textContent=view.duration.toFixed(2);
  for(const button of all(".action"))pressed(button,+button.dataset.id===entry?.id);
}
let actionVersion=0,group="all";
const introReady={},intros=JSON.parse($("introAudio").textContent);
$("introAudio").remove();
function displayName(entry){
  return view.model.custom?entry.label:introductions[actionKey(entry)]?.name||entry.label;
}
function takeDuration(entry){
  return (!view.model.custom&&intros[introCode(entry)]?.duration)||entry.clip.duration;
}
function pickAction(entry,autoplay=true,keep=null,at=0){
  openingPose=false;
  const sameVoice=keep?.voice&&(keep.voice===view.intros[introCode(entry)]||canTalk(entry)&&keep.voice===view.recording);
  if(!sameVoice)setPlaying(false);
  const version=++actionVersion;
  view.select(entry);
  if(keep){
    view.model.expression=keep.expression;
    view.signalOffset=keep.phase-keep.time*view.signalSpeed;
  }
  view.setPose(keep?.time??at);
  configureTimeline();renderVoicePanel();timeline();syncFace();
  const code=introCode(entry);
  if(!view.model.custom&&code&&!view.activeVoice&&intros[code]?.audio){
    // Open Web Audio in the user's click. Ignore stale completions after a
    // different selection, a manual seek or a late form change.
    $("exportBtn").disabled=true;
    introReady[code]??=readIntro(intros[code].audio,takeDuration(entry),displayName(entry));
    introReady[code].then(voice=>{
      if(version!==actionVersion)return;
      const start=autoplay&&view.time===0;
      view.intros[code]=voice;
      view.setPose(view.time);
      configureTimeline();renderVoicePanel();timeline();
      setPlaying(start);
    }).catch(()=>{
      introReady[code]=null;
      if(version!==actionVersion)return;
      notify("Audio unavailable. Playing the animation silently.");
      setPlaying(autoplay);
    }).finally(()=>{if(version===actionVersion)$("exportBtn").disabled=false});
    return;
  }
  $("exportBtn").disabled=false;
  if(!sameVoice)setPlaying(autoplay&&Boolean(entry));
  if(keep?.solo&&view.pulsing){
    view.signalSolo=true;
    syncSignal();
  }
}

function filterActions(next){
  group=next;
  $("voice").hidden=next!=="talk"||$("filter").hidden;
  styleActive("[data-group]","group",next);
  let visible=0;
  for(const button of all(".action")){
    button.hidden=next!=="all"&&button.dataset.kind!==next;
    if(!button.hidden)visible++;
  }
  $("count").textContent=visible||"";
}
function renderActions(kept){
  const {clips,custom}=view.model;
  $("actions").replaceChildren();
  const priority=[...Object.keys(introductions),"wave","dance","speak","explain","listen","nod","shakehead","highfive","idle",
    "bounce","hello","wai","jump","walk","run","celebrate","bow","lookaround","think","point","present",...Object.keys(extremes)];
  const rank=clip=>{const i=priority.indexOf(actionKey(clip));return i===-1?priority.length:i};
  const ordered=custom?clips:[...clips].sort((a,b)=>rank(a)-rank(b));
  for (const entry of ordered){
    const button=document.createElement("button");
    button.className="action";button.dataset.id=entry.id;
    button.dataset.kind=isTalking(entry)?"talk":extremes[actionKey(entry)]?"rare":"move";
    button.title=entry.label+" · "+takeDuration(entry).toFixed(2)+" s";
    const name=document.createElement("span");
    name.textContent=displayName(entry);
    button.append(clipIcon(name.textContent),name);
    button.onclick=()=>pickAction(entry);
    $("actions").append(button);
  }
  if(!clips.length){
    const note=document.createElement("p");
    note.className="note";note.textContent="This GLB contains no animation clips.";
    note.style.gridColumn="1 / -1";$("actions").append(note);
  }
  $("filter").hidden=custom||!clips.some(canTalk);
  const form=FORMS.indexOf(view.model.label);
  const opening=CAST[character].start[form];
  const same=kept&&!kept.opening&&clips.find(c=>c.label===kept.label);
  const fallback=kept?.label==="Explain"&&view.recording&&clips.find(c=>actionKey(c)==="speak");
  const first=kept?.rest?null:same||fallback||(!custom&&clips.find(c=>actionKey(c)===opening))||ordered[0];
  const keepGroup=!$("filter").hidden&&first&&all(".action").some(b=>+b.dataset.id===first.id&&b.dataset.kind===group);
  filterActions(keepGroup?group:"all");
  const greeting=!custom&&!same&&!fallback&&!kept?.rest;
  const at=greeting?CAST[character].cue[form]/24:0;
  if(kept&&greeting)kept.time=at;
  pickAction(first,kept?kept.playing:!reduceMotion,kept,at);
  openingPose=greeting;
}

function renderVoicePanel(){
  const {custom,current,clips,speech}=view.model;
  if(custom||!clips.some(isTalking)){
    $("captions").hidden=true;$("waveform").hidden=true;
    return;
  }
  const intro=introCode(current),voice=view.recording,live=view.activeVoice;
  const use=clips.some(c=>actionKey(c)==="explain")?"Speak or Explain":"Speak";
  $("voiceName").textContent=intro?displayName(current):voice?.name||"Dialogue";
  $("voiceName").title=$("voiceName").textContent;
  const recorded=character==="KaoJai"?"Recording":"N'KaoJai demo";
  $("voiceCaption").textContent=intro?(intros[intro]?.audio?recorded:"Silent take")+" · "+takeDuration(current).toFixed(2)+" s"
    :live?live.duration.toFixed(2)+" s · Local":"For "+use;
  const captions=$("captions");
  captions.replaceChildren();captions.hidden=true;
  if(intro&&intros[intro]?.sentences.length){
    captions.hidden=false;
    captions.lang=intro==="EN"?"en":"th";
    for(const sentence of intros[intro].sentences){
      const line=document.createElement("p");
      line.textContent=sentence.text;
      line.dataset.start=sentence.start;line.dataset.end=sentence.end;
      captions.append(line);
    }
  }
  $("addVoice").hidden=!speech;
  $("addVoice").title="Choose local audio for "+use;
  $("removeVoice").title="Remove "+(voice?.name||"recording");
  $("addVoice").querySelector("span").textContent=voice?"Replace":"Add voice";
  $("removeVoice").hidden=!voice;
  $("waveform").hidden=!live?.speech;
  $("waveform").replaceChildren();
  if(live?.speech){
    const data=live.speech.curve;
    for(let i=0;i<72;i++){
      const bar=document.createElement("span");
      let peak=0;
      for(let j=Math.floor(i*data.length/72);j<(i+1)*data.length/72;j++)peak=Math.max(peak,data[j]);
      bar.style.height=(2+18*peak)+"px";
      $("waveform").append(bar);
    }
  }
}
function bindVoice(){
  for(const button of all("[data-group]"))button.onclick=()=>filterActions(button.dataset.group);
  $("addVoice").onclick=()=>{
    try{
      prepareAudio().catch(()=>{});
      $("voiceFile").click();
    }catch(error){notify(error.message)}
  };
  $("voiceFile").onchange=async event=>{
    const file=event.target.files[0],model=view.model,version=actionVersion;
    event.target.value="";
    if(!file||view.busy)return;
    $("addVoice").disabled=true;
    $("removeVoice").disabled=true;
    $("voiceCaption").textContent="Reading recording…";
    try{
      const recording=await readVoice(file);
      if(version!==actionVersion||view.busy)return;
      view.recording=recording;
      const entry=canTalk(model.current)?model.current:model.clips.find(c=>actionKey(c)==="speak");
      if(group!=="all")filterActions("talk");
      pickAction(entry);
    }catch(error){notify(error.message)}
    finally{
      $("addVoice").disabled=false;
      $("removeVoice").disabled=false;
      renderVoicePanel();
    }
  };
  $("removeVoice").onclick=()=>{
    view.recording=null;
    if(canTalk(view.model.current))pickAction(view.model.current,playing);
    else renderVoicePanel();
  };
}

function syncFace(){
  if(!view.model.custom){
    const {preset,strength}=view.model.expression;
    styleActive("[data-expression]","expression",preset);
    const slider=$("strength");
    if(slider){
      slider.parentElement.hidden=!extremes[preset];
      slider.value=Math.round(strength*100);
      $("strengthValue").textContent=slider.value+"%";
      rangeFill(slider);
    }
    return;
  }
  for (const {slider,morph,out} of faceControls){
    const value=morph.override ?? morph.items[0].base;
    const percent=Math.round(value*100);
    if(slider.value!==String(percent))slider.value=percent;
    out.textContent=percent+"%";
    out.classList.toggle("active",morph.override!==null);
    rangeFill(slider);
  }
}
function renderFace(){
  const {morphs,custom}=view.model;
  faceControls=[];
  $("morphs").replaceChildren();
  document.querySelector('[data-tab="face"]').hidden=!morphs.size;
  const redraw=()=>{view.setPose(view.time);syncFace()};
  if(!custom){
    const actions=document.createElement("div");actions.className="segments";
    const choices=document.createElement("div");choices.id="rareFaces";
    const select=preset=>{
      if(isTalking(view.model.current)&&preset!=="auto")pickAction(null,false);
      view.model.expression={preset,strength:1};
      redraw();
    };
    const option=(parent,preset,label)=>{
      const button=document.createElement("button");
      button.textContent=label;
      button.dataset.expression=preset;
      button.onclick=()=>select(preset);
      parent.append(button);
    };
    option(actions,"auto","Follow action");option(actions,"calm","Calm");
    const names=new Set([...morphs.keys()].map(canonical));
    for(const [preset,{targets,label}] of Object.entries(extremes)){
      if(targets.every(key=>names.has(key)))option(choices,preset,label);
    }
    const amount=document.createElement("div");
    amount.innerHTML='<div class="slideline"><label for="strength">Intensity</label><output id="strengthValue" for="strength"></output></div><input type="range" id="strength" min="0" max="100" value="100">';
    $("morphs").append(actions,choices,amount);
    $("strength").oninput=()=>{view.model.expression.strength=+$("strength").value/100;redraw()};
    $("resetFace").onclick=()=>select("calm");
    $("expressionNote").textContent="The eyes stay round and the smile stays still during everyday actions. Pick a rare expression to hold it. Choosing a new action restores its original face.";
    syncFace();
    return;
  }
  $("expressionNote").textContent="Adjust a shape to hold its value. Reset follows the animation again.";
  let index=0;
  for (const morph of morphs.values()){
    const row=document.createElement("div");row.className="slideline";
    const slider=document.createElement("input");slider.type="range";
    slider.id="face-"+(++index);slider.min=0;slider.max=100;slider.value=0;
    const label=document.createElement("label");label.htmlFor=slider.id;
    label.textContent=nice(morph.name).replace(/ ([LR])$/,(_,side)=>side==="L"?" · Left":" · Right");
    const out=document.createElement("output");out.setAttribute("for",slider.id);
    row.append(label,out);
    $("morphs").append(row,slider);
    slider.oninput=()=>{morph.override=+slider.value/100;redraw()};
    faceControls.push({morph,slider,out});
  }
  $("resetFace").onclick=()=>{for(const m of morphs.values())m.override=null;redraw()};
  syncFace();
}

function syncSignal(){
  const color=view.activeSignal!=="off";
  document.querySelector('[data-tab="signal"]').classList.toggle("lit",color);
  if(currentTab!=="signal")return;
  $("signalValue").textContent=color?Math.round(view.signalLevel*100)+"%":"Off";
  $("signalValue").classList.toggle("lit",color);
  $("lightTrace").style.setProperty("--phase",100*view.signalTime/SIGNAL_SECONDS+"%");
  $("signalSolo").checked=view.signalSolo;
}

function drawRhythm(){
  const pattern=view.signalPattern;
  const settings=view.signalSettings;
  $("pulseLayout").hidden=!pattern;
  $("lightTrace").classList.toggle("rainbow",view.activeSignal==="rainbow");
  $("signalClock").textContent=view.signalPeriod.toFixed(2)+" s";
  if(!pattern)return;
  const points=Array.from({length:301},(_,x)=>{
    const value=signalLevel(view.activeSignal,x*SIGNAL_SECONDS/300,settings);
    return x+","+(37-32*value).toFixed(2);
  });
  $("lightCurve").setAttribute("points",points.join(" "));
  const row=$("beats");
  row.replaceChildren();
  for(const [index,mark] of Array.from(pattern).entries()){
    const btn=document.createElement("button");
    const short=mark===".";
    btn.dataset.beat=short?"short":"long";
    btn.title="Beat "+(index+1)+": "+btn.dataset.beat+". Switch to "+(short?"long":"short");
    btn.setAttribute("aria-label",btn.title);
    btn.onclick=()=>{
      editPattern(pattern.slice(0,index)+(short?"-":".")+pattern.slice(index+1));
      row.children[index].focus({preventScroll:true});
    };
    row.append(btn);
  }
  $("shortBeat").disabled=$("longBeat").disabled=pattern.length>=MAX_BEATS;
  $("undoBeat").disabled=pattern.length<=1;
  $("resetRhythm").disabled=pattern===patternFor(view.activeSignal);
}

function renderSignal(){
  document.querySelector('[data-tab="signal"]').hidden=!view.model.signal;
  styleActive("[data-signal]","signal",view.activeSignal);
  styleActive("[data-rate]","rate",String(view.signalSpeed));
  styleActive("[data-style]","style",view.signalStyle);
  $("signalControls").hidden=!view.pulsing;
  $("haloControls").hidden=view.activeSignal==="off";
  $("haloOpacity").oninput();
  drawRhythm();
  syncSignal();
}

// The light may loop on a held pose. Changing a light setting never starts
// a voice, seeks a recording or changes the speed of the body.
function startPattern(state,phase=0){
  view.setSignal(state,phase);
  if(!view.duration)setPlaying(false);
  view.signalSolo=view.pulsing&&!playing;
  configureTimeline();
  renderSignal();
  timeline();
}
function editPattern(pattern){
  view.signalPatterns.set(view.activeSignal,pattern);
  startPattern(view.activeSignal);
}

function bindSignal(){
  $("haloOpacity").oninput=()=>{
    $("haloValue").textContent=$("haloOpacity").value+"%";
    view.model?.signal?.setHalo(+$("haloOpacity").value/100);
    view.updateSignal();rangeFill($("haloOpacity"));
  };
  for(const signal of SIGNAL_STATES){
    const btn=document.createElement("button");
    btn.dataset.signal=signal.id;
    const dot=document.createElement("i");
    dot.setAttribute("aria-hidden","true");
    btn.append(dot,signal.name);
    btn.onclick=()=>startPattern(signal.id);
    $("states").append(btn);
  }
  for(const btn of all("[data-rate]"))btn.onclick=()=>{
    const phase=view.signalTime;
    view.signalSpeed=Number(btn.dataset.rate);
    startPattern(view.activeSignal,phase);
  };
  for(const btn of all("[data-style]"))btn.onclick=()=>{
    view.signalStyle=btn.dataset.style;
    startPattern(view.activeSignal);
  };
  $("shortBeat").onclick=()=>editPattern(view.signalPattern+".");
  $("longBeat").onclick=()=>editPattern(view.signalPattern+"-");
  $("undoBeat").onclick=()=>editPattern(view.signalPattern.slice(0,-1));
  $("resetRhythm").onclick=()=>editPattern(patternFor(view.activeSignal));
  $("signalSolo").onchange=event=>{
    const on=event.target.checked;
    setPlaying(!on);
    view.signalSolo=on;
    syncSignal();
  };
}
function showModel(model,keep=false){
  const first=!view.model || !lastDirection;
  const previous=view.model;
  const kept=keep&&!previous?.custom?{
    label:previous.current?.label,rest:!previous.current,time:view.time,playing,
    opening:openingPose,expression:{...previous.expression},phase:view.signalTime,
    solo:view.signalSolo,voice:view.activeVoice,pan:view.controls.target.clone().sub(view.centroid)
  }:null;
  const from=kept&&!reduceMotion&&previous.character===model.character?snapshot(view):null;
  finishChange();
  if(!model.custom)activeForm=model.label;
  view.setModel(model);
  const subject=model.custom?model.label:CAST[model.character].name+" "+model.label;
  view.canvas.setAttribute("aria-label",subject+". Drag to orbit. Scroll or pinch to zoom.");
  styleActive("[data-form]","form",model.custom?null:model.label);
  $("customFile").hidden=!model.custom;
  $("customFile").querySelector("span").textContent=model.label;
  renderFace();
  renderActions(kept);
  chooseTab(currentTab);renderSignal();
  if(first||model.custom)setAngle("studio");
  if(kept){
    view.camera.position.add(kept.pan);
    view.controls.target.add(kept.pan);
    view.controls.update();
  }
  cameraChanged();
  view.resize();
  if(from){
    view.morph=morphForms(view,from);
    view.morph?.update(0);
  }
  view.draw();
  lastTime=performance.now();
}

function finishChange(){
  if(!view.morph)return;
  view.morph.dispose();
  view.morph=null;
}

// Parse only the selected character. Keep the three forms ready to switch,
// then release the old family's geometries, skeletons and GPU materials.
async function chooseCharacter(id){
  if(loading||view.busy||id===character&&!view.model?.custom&&models.size)return;
  if(id===character&&models.size){
    const previous=view.model;
    showModel(models.get(activeForm));
    if(previous.custom)disposeModel(previous);
    return;
  }
  loading=true;
  const next=new Map(),previous=view.model,first=!models.size;
  const old=models;
  $("character").disabled=true;
  $("exportBtn").disabled=true;
  const wait=setTimeout(()=>{
    $("loading").textContent="Opening "+CAST[id].name+"…";
    $("loading").hidden=false;
  },250);
  try{
    for(const form of FORMS){
      const model=await loadModel(modelBytes(id,form),form);
      model.character=id;
      next.set(form,model);
    }
    finishChange();
    view.thumbnails(next);
    for(const [form,model] of next)$(form.toLowerCase()+"Img").src=model.thumbnail;
    character=id;models=next;
    setTitle(id);
    showModel(models.get(activeForm),!first);
    for(const model of old.values())disposeModel(model);
    if(previous?.custom)disposeModel(previous);
    for(const button of all("[data-form]"))button.disabled=false;
  }catch(error){
    if(first)throw error;
    console.error(error);
    notify("Couldn’t open "+CAST[id].name+". Try a fresh copy of Studio.");
    for(const model of next.values())disposeModel(model);
  }finally{
    clearTimeout(wait);
    $("loading").hidden=true;
    $("character").disabled=false;
    loading=false;
  }
}

function setBackground(bg){
  view.bg=bg;view.dirty=true;
  styleActive("[data-bg]","bg",bg);
  const custom=!all("[data-bg]").some(el=>el.dataset.bg===bg);
  const swatch=$("customSwatch");
  pressed(swatch,custom);
  swatch.style.backgroundColor=custom?bg:"";
  const dark=bg.startsWith("#")&&[1,3,5].map(n=>parseInt(bg.slice(n,n+2),16))
    .reduce((value,c,i)=>value+c*[.213,.715,.072][i],0)<125;
  $("hint").classList.toggle("white",dark);
  swatch.style.color=custom&&dark?"white":"";
}
function setMaterial(style){
  view.applyLook(style);
  styleActive("[data-material]","material",style);
}
function setBrightness(){
  view.setLight(+$("brightness").value/100);
  $("intensity").textContent=$("brightness").value+"%";
  rangeFill($("brightness"));
}
function bindView(){
  if(navigator.maxTouchPoints>0)$("zoomHint").textContent="Pinch to zoom";
  bindSignal();bindVoice();
  for(const btn of all("[data-tab]"))btn.onclick=()=>{chooseTab(btn.dataset.tab);syncFace();syncSignal()};
  for(const btn of all("[data-form]"))btn.onclick=()=>{
    if(!loading&&models.has(btn.dataset.form)&&view.model!==models.get(btn.dataset.form)){
      const previous=view.model;
      showModel(models.get(btn.dataset.form),true);
      if(previous?.custom)disposeModel(previous);
    }
  };
  $("closeFile").onclick=()=>{
    const old=view.model;
    showModel(models.get(activeForm));
    if(old?.custom)disposeModel(old);
  };
  $("angle").onchange=e=>setAngle(e.target.value);
  $("fit").onclick=()=>setAngle("studio");
  $("zoomValue").onclick=()=>view.zoom=1;
  $("plus").onclick=()=>view.zoom*=1.16;
  $("minus").onclick=()=>view.zoom/=1.16;
  $("spin").onclick=()=>setSpin(!spinning);
  $("expand").onclick=focus;
  view.controls.addEventListener("start",()=>{
    $("hint").classList.add("hide");
    setSpin(false);
  });
  $("rest").onclick=()=>pickAction(null,false);
  $("scrub").oninput=e=>{openingPose=false;setPlaying(false);view.signalOffset=0;view.setPose(+e.target.value);timeline();syncFace()};
  $("start").onclick=()=>{openingPose=false;setPlaying(false);view.signalOffset=0;view.setPose(0);timeline();syncFace()};
  $("play").onclick=togglePlay;
  $("loop").onclick=()=>{repeat=!repeat;pressed($("loop"),repeat);if(playing&&view.activeVoice)setPlaying(true)};
  $("speed").onchange=()=>{$("speedName").textContent=$("speed").selectedOptions[0].textContent;if(playing&&view.activeVoice)setPlaying(true)};
  for(const btn of all("[data-material]"))btn.onclick=()=>setMaterial(btn.dataset.material);
  for(const btn of all("[data-bg]")){
    if(btn.dataset.bg.startsWith("#"))btn.style.backgroundColor=btn.dataset.bg;
    btn.onclick=()=>setBackground(btn.dataset.bg);
  }
  $("brightness").oninput=setBrightness;setBrightness();
  $("color").oninput=e=>setBackground(e.target.value);
  $("shadow").onchange=e=>{view.shadow=e.target.checked;view.dirty=true};
  $("ortho").onchange=e=>{view.setCamera(e.target.checked);cameraChanged()};
  $("resetLook").onclick=()=>{
    setMaterial("original");setBackground("studio");
    $("brightness").value=100;setBrightness();
    $("shadow").checked=true;view.shadow=true;
    $("ortho").checked=false;view.setCamera(false);
  };
  window.addEventListener("keydown",e=>{
    if(view.busy||loading||e.ctrlKey||e.metaKey||e.altKey||e.target.matches("input,select,textarea"))return;
    if (e.code==="Space"&&!e.target.matches("button")){e.preventDefault();togglePlay()}
    if(e.code==="KeyR")setAngle("studio");
    if(e.code==="KeyF"||e.code==="Escape"&&document.body.classList.contains("focus"))focus();
  });
  new ResizeObserver(()=>view.resize()).observe(view.surface);
}
function bindImport(){
  async function open(file){
    if(!file||view.busy||loading)return;
    if(!/\.glb$/i.test(file.name)){notify("Choose a self-contained GLB file.");return}
    if(file.size>100*1024*1024){notify("Choose a GLB smaller than 100 MB.");return}
    loading=true;
    $("loading").textContent="Opening model…";$("loading").hidden=false;
    try{
      const data=await file.arrayBuffer();
      if(new DataView(data).getUint32(0,true)!==0x46546c67)throw new Error("Not a binary glTF file");
      const model=await loadModel(data,file.name,true);
      const previous=view.model;
      showModel(model);
      if(previous?.custom)disposeModel(previous);
    }catch(error){
      console.warn(error);
      notify("Couldn’t open that file. Try an uncompressed GLB with embedded textures.");
    }finally{
      $("loading").hidden=true;loading=false;
    }
  }
  $("open").onclick=()=>$("file").click();
  $("file").onchange=event=>{const file=event.target.files[0];event.target.value="";open(file)};
  window.addEventListener("dragover",e=>{e.preventDefault();if(!view.busy)$("drop").hidden=false});
  window.addEventListener("dragleave",e=>{if(!e.relatedTarget)$("drop").hidden=true});
  window.addEventListener("drop",event=>{event.preventDefault();$("drop").hidden=true;open(event.dataTransfer.files[0])});
}

function animate(now){
  const delta=Math.max(0,Math.min(.25,(now-lastTime)/1000));
  lastTime=now;
  if(!view.busy&&view.model&&!document.hidden&&!loading){
    if(playing){
      let t=voiceClock()??view.time+delta*(+$("speed").value);
      if(t>=view.duration){
        if(repeat){
          t%=view.duration;
          // Short recordings can finish before the light does.
          if(view.activeVoice&&t<view.time)view.signalOffset=(view.signalOffset+view.duration*view.signalSpeed)%SIGNAL_SECONDS;
        }else {t=view.duration;setPlaying(false)}
      }
      view.setPose(t);timeline();
      if(currentTab==="face")syncFace();
    }else if(view.signalSolo&&view.pulsing){
      view.signalOffset=(view.signalOffset+delta*view.signalSpeed)%SIGNAL_SECONDS;
      view.updateSignal();syncSignal();
    }
    if(view.morph){
      view.morph.elapsed+=Math.min(.085,delta);
      if(view.morph.elapsed>=MORPH_SECONDS)finishChange();
      else view.morph.update(view.morph.elapsed/MORPH_SECONDS);
    }
    if(spinning)view.rotate(delta*Math.PI/6);
    if(view.dirty)view.draw();
  }
  requestAnimationFrame(animate);
}
async function start(){
  try{
    view=new StudioScene($("surface"),cameraChanged);
    view.intros={};
    const data=JSON.parse($("data").textContent);
    $("data").remove();
    modelBytes=library(data.models);
    setTitle=bindPicker(data.portraits,chooseCharacter);
    bindView();bindImport();
    bindExport(view,{pause:()=>{finishChange();pauseVoice()},resume:()=>{if(playing&&view.activeVoice)setPlaying(true)}});
    await chooseCharacter(character);
    lastTime=performance.now();requestAnimationFrame(animate);
  }catch(error){
    console.error(error);
    $("loading").hidden=false;
    $("loading").textContent=view?"The embedded models could not load. Try a fresh copy of the studio.":"WebGL 2 is unavailable. Open this HTML file in a recent browser with hardware acceleration enabled.";
  }
}
start();
