import {gunzipSync} from "fflate";
import {$,all} from "./common.js";

// Text uses a deeper shade of each character's shell color against white.
// Frames at 24 fps show the intent of each greeting even with reduced motion.
// Each list follows FORMS order. Manual clip selection always starts at zero.
export const CAST={
  KaoJai:{name:"N'KaoJai",nature:"Bold and direct",ink:"#007b6e",tint:"#e5f9f5",start:["dance","wave","wave"],cue:[8,4,0]},
  KaoOk:{name:"N'KaoOk",nature:"Gentle and reassuring",ink:"#b64a4c",tint:"#fff0eb",start:["nod","bow","wai"],cue:[7,19,21]},
  KaoPan:{name:"N'KaoPan",nature:"Playful and curious",ink:"#b15400",tint:"#fff4df",start:["celebrate","celebrate","dance"],cue:[17,4,12]},
  KaoPro:{name:"N'KaoPro",nature:"Calm and precise",ink:"#203f6a",tint:"#eaf1fa",start:["think","point","present"],cue:[16,22,28]}
};
export const FORMS=["Basic","Mini","Full"];
const unpack=data=>gunzipSync(Uint8Array.from(atob(data),c=>c.charCodeAt(0)));
export function library(models){
  const bases={};
  return (id,form)=>{
    const family=models[form];
    const base=bases[form]??=unpack(family.KaoJai.data);
    if(id==="KaoJai")return base.buffer.slice(base.byteOffset,base.byteOffset+base.byteLength);
    const {data,copies}=family[id];
    const bytes=unpack(data);
    for(const [start,offset,size] of copies)bytes.set(base.subarray(offset,offset+size),start);
    return bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength);
  };
}

export function bindPicker(portraits,select){
  const picker=$("castPicker"),button=$("character"),list=$("castList");
  const avatar=id=>"data:image/png;base64,"+portraits[id];
  const colors=(element,item)=>{
    element.style.setProperty("--ink",item.ink);
    element.style.setProperty("--tint",item.tint);
  };
  function close(focus=false){
    list.hidden=true;
    button.setAttribute("aria-expanded","false");
    if(focus)button.focus({preventScroll:true});
  }
  for(const [id,item] of Object.entries(CAST)){
    const option=document.createElement("button");
    option.setAttribute("role","option");
    option.dataset.character=id;
    option.tabIndex=-1;
    option.innerHTML='<img alt=""><span><strong></strong><small></small></span>';
    option.querySelector("img").src=avatar(id);
    option.querySelector("strong").textContent=item.name;
    option.querySelector("small").textContent=item.nature;
    colors(option,item);
    option.onclick=()=>{close(true);select(id)};
    list.append(option);
  }
  const options=all("[data-character]");
  function open(){
    list.hidden=false;
    button.setAttribute("aria-expanded","true");
    options.find(el=>el.getAttribute("aria-selected")==="true")?.focus();
  }
  button.onclick=()=>list.hidden?open():close(true);
  picker.onkeydown=event=>{
    const k=event.key;
    if(k==="Escape"&&!list.hidden){
      event.preventDefault();event.stopPropagation();close(true);return;
    }
    if(["ArrowDown","ArrowUp","Home","End"].includes(k)){
      event.preventDefault();
      if(list.hidden){open();return}
      const i=options.indexOf(document.activeElement);
      const next=k==="Home"?0:k==="End"?options.length-1:(i+(k==="ArrowDown"?1:-1)+options.length)%options.length;
      options[next].focus();
    }
  };
  picker.addEventListener("focusout",e=>{if(e.relatedTarget&&!picker.contains(e.relatedTarget))close()});
  document.addEventListener("pointerdown",e=>{if(!picker.contains(e.target))close()});
  return id=>{
    const item=CAST[id];
    colors(picker,item);
    button.querySelector("strong").textContent=item.name;
    button.setAttribute("aria-label",item.name+", choose character");
    $("portrait").src=avatar(id);
    document.querySelector('link[rel="icon"]').href=avatar(id);
    document.title=item.name;
    for(const option of options)
      option.setAttribute("aria-selected",String(option.dataset.character===id));
  };
}
