import {
  createElement, AudioLines, Angry, Frown, Laugh, AlertCircle, Ear, MoveHorizontal, Lightbulb, Camera, Scan, Plus, Minus, ChevronDown, Download, FolderOpen, Maximize, Minimize, Repeat2, X,
  Rotate3d, Move3d, Play, Pause, SkipBack, Clapperboard, Sun, Smile, Box, RotateCcw,
  Wind, Eye, EyeClosed, ArrowUpFromLine, Hand, HandHeart, HandPlatter, HandHelping, Rabbit, Footprints,
  Music2, Heart, PartyPopper, CircleHelp, Pointer, Sparkles, Activity, Waves, ArrowBigUpDash, ScanEye, Zap,
  Cloud, ArrowDownToLine, CircleGauge, Moon, Orbit, ThumbsUp, MessageCircle, Brain
} from "lucide";

export const $ = id => document.getElementById(id);
export const all = selector => Array.from(document.querySelectorAll(selector));
export const pressed = (el, value) => el.setAttribute("aria-pressed", String(value));
export const rangeFill = el => el.style.setProperty("--percent",
  ((+el.value - +el.min)/(+el.max - +el.min || 1)*100)+"%");
export const nice = text => text.replace(/([a-z])([A-Z])/g,"$1 $2").replace(/[_|.-]+/g," ")
  .replace(/\s+/g," ").trim().replace(/^./, x=>x.toUpperCase());

export function cleanClip(name){
  return nice(name).replace(/^(?:(?:N ?Kao ?Jai|Kao ?Jai|Armature|Rig|Action|Basic|Full|Form|Loop|\d+)\s+)+/i,"")
    .replace(/\s+(?:loop|action|armature|001|rig)$/i,"") || nice(name);
}

const ui = {
  audio:AudioLines,bulb:Lightbulb,folder:FolderOpen,download:Download,camera:Camera,down:ChevronDown,minus:Minus,plus:Plus,turn:Rotate3d,
  fit:Scan,expand:Maximize,contract:Minimize,drag:Move3d,back:SkipBack,play:Play,pause:Pause,
  repeat:Repeat2,cube:Box,close:X,film:Clapperboard,smile:Smile,sun:Sun,reset:RotateCcw
};

const clips = [
  [/thai hello|thai tagline|thai help|english intro/,AudioLines],[/explain/,HandPlatter],[/listen/,Ear],[/high five/,Hand],[/shake head/,MoveHorizontal],
  [/angry/,Angry],[/fright/,AlertCircle],[/sorry/,Frown],[/euphoria/,Laugh],
  [/idle|breath|rest|calm/,Wind],[/blink|wink/,EyeClosed],[/look|peek/,ScanEye],[/curious|question/,CircleHelp],
  [/bounce|bop/,ArrowBigUpDash],[/float|hover/,Cloud],[/dance|groove|swing/,Music2],
  [/celebr|party|cheer/,PartyPopper],[/jump|hop|leap/,Rabbit],[/wai|thank|greet/,HandHeart],
  [/wave|hello|hi\b/,Hand],[/present|show|offer/,HandPlatter],[/hand/,HandHelping],
  [/walk|step|march/,Footprints],[/run|sprint/,Zap],[/love|care|hug/,Heart],[/sleep|nap|tired/,Moon],
  [/think|ponder/,Brain],[/bow|nod|down/,ArrowDownToLine],[/rise|up/,ArrowUpFromLine],[/point/,Pointer],
  [/thumb|like/,ThumbsUp],[/spin|turn|twist/,Orbit],[/talk|speak|chat/,MessageCircle],
  [/smile|happy|joy/,Smile],[/surprise|excite/,Sparkles],[/sway|tilt|lean/,Waves],[/eye/,Eye],[/speed/,CircleGauge]
];

export function icon(el, symbol){
  const svg = createElement(symbol);
  svg.setAttribute("aria-hidden","true");
  svg.setAttribute("stroke-width","1.9");
  el.replaceChildren(svg);
}

export function updateIcon(parent,name){
  const node = parent.querySelector("i");
  node.dataset.icon=name;
  icon(node,ui[name]);
}

export function initIcons(){
  for (const item of all("i[data-icon]")) {
    const name = item.dataset.icon;
    if(name==="check"){
      item.innerHTML='<svg viewBox="0 0 20 20"><path d="m4 10 4 4 8-8" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    } else icon(item,ui[name]);
  }
}

export function clipIcon(label){
  const el=document.createElement("i");
  el.dataset.icon="clip";
  icon(el,clips.find(([re])=>re.test(label.toLowerCase()))?.[1] || Activity);
  return el;
}

let timer;
export function notify(message){
  clearTimeout(timer);
  $("toast").textContent=message;
  $("toast").hidden=false;
  timer=setTimeout(()=>$("toast").hidden=true,3700);
}

export function saveBlob(blob,name){
  const a=document.createElement("a");
  const url=URL.createObjectURL(blob);
  a.download=name;
  a.href=url;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),60000);
}
