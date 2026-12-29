import {audioCodec,muxVoice,renderVoice,asWav} from "./voice.js";
import {freezePose} from "./pose.js";
import * as MP4 from "mp4-muxer";
import * as WebM from "webm-muxer";
import {Zip,ZipPassThrough} from "fflate";
import {$,all,pressed,saveBlob,notify} from "./common.js";

const png=canvas=>new Promise((resolve,reject)=>canvas.toBlob(data=>data?resolve(data):reject(new Error("Could not encode this image. Try a smaller size.")),"image/png"));
const nextFrame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
const clean=name=>name.replace(/[^\p{L}\p{N}_-]+/gu,"-").replace(/-+$/g,"");
const abort=()=>new DOMException("Export canceled.","AbortError");

async function videoWriter({w,h,fps},samples,canceled){
  const props={
    width:w,height:h,framerate:fps,bitrate:Math.round(Math.min(24000000,Math.max(2500000,w*h*fps*.20))),
    latencyMode:"realtime",alpha:"discard"
  };
  const large=w*h>1920*1080;
  const formats=[
    {codec:large?"avc1.640033":"avc1.64002A",avc:{format:"avc"}},
    {codec:large?"avc1.420033":"avc1.42002A",avc:{format:"avc"}},
    {codec:"vp09.00.10.08"},{codec:"vp8"}
  ];
  let config,audio;
  if (window.VideoEncoder)for(const format of formats){
    const result=await VideoEncoder.isConfigSupported({...props,...format}).catch(()=>null);
    if(!result?.supported)continue;
    if(samples){
      audio=await audioCodec(format.codec.startsWith("avc"));
      if(!audio)continue;
    }
    config=result.config;break;
  }
  if(!config&&samples)throw new Error("This browser cannot encode a video with sound. Choose Frames for PNGs and a synchronized WAV.");
  if(!config)throw new Error("This browser has no compatible offline video encoder. Choose Frames to export PNGs or use a current desktop browser.");
  const mp4=config.codec.startsWith("avc");
  const mux=mp4?MP4:WebM;
  const target=new mux.ArrayBufferTarget();
  const muxer=new mux.Muxer({
    target,video:{codec:mp4?"avc":config.codec==="vp8"?"V_VP8":"V_VP9",width:w,height:h,frameRate:fps},
    ...(audio?{audio:{codec:mp4?"aac":"A_OPUS",numberOfChannels:1,sampleRate:48000},firstTimestampBehavior:"offset"}:{}),
    ...(mp4?{fastStart:"in-memory"}:{})
  });
  if(audio)await muxVoice(muxer,audio,samples,canceled);
  let failure;
  const encoder=new VideoEncoder({
    output:(chunk,meta)=>{try{muxer.addVideoChunk(chunk,meta)}catch(e){failure=e}},
    error:error=>{failure=error}
  });
  encoder.configure(config);
  return {
    ext:mp4?"mp4":"webm",
    async add(canvas,i){
      if(failure)throw failure;
      const timestamp=Math.round(i*1e6/fps);
      const frame=new VideoFrame(canvas,{timestamp,duration:Math.round((i+1)*1e6/fps)-timestamp});
      try{encoder.encode(frame,{keyFrame:i%(2*fps)===0})}finally{frame.close()}
      if (encoder.encodeQueueSize>6)await encoder.flush();
      if(failure)throw failure;
    },
    async finish(){
      await encoder.flush();
      if(failure)throw failure;
      muxer.finalize();
      return new Blob([target.buffer],{type:mp4?"video/mp4":"video/webm"});
    },
    dispose(){if(encoder.state!=="closed")encoder.close()}
  };
}

function sequenceWriter(name,samples){
  const chunks=[];
  let failure,size=0;
  const zip=new Zip((e,data)=>{
    if(e){failure=e;return}
    chunks.push(data);size+=data.byteLength;
  });
  if(samples){
    const wav=new ZipPassThrough("dialogue.wav");
    zip.add(wav);wav.push(asWav(samples),true);
  }
  return {
    ext:"zip",
    async add(canvas,i){
      const data=new Uint8Array(await (await png(canvas)).arrayBuffer());
      const file=new ZipPassThrough(name+"-"+String(i+1).padStart(5,"0")+".png");
      zip.add(file);file.push(data,true);
      if(failure)throw failure;
      if(size>600000000)throw new Error("Frame set is over 600 MB. Lower the size or frame rate.");
    },
    async finish(){
      zip.end();
      if(failure)throw failure;
      return new Blob(chunks,{type:"application/zip"});
    },
    dispose(){}
  };
}

export function bindExport(view,hooks){
  let type="png",working=false,canceled=false,previewURL=null;
  const dialog=$("output");
  const name=()=>view.model.custom?clean(view.model.label.replace(/\.glb$/i,"")):"N"+view.model.character+"-"+view.model.label;
  const label=()=>clean(view.model.current?.label||"Rest")+(view.activeSignal!=="off"?"-"+view.activeSignal:"");
  function parameters(){
    const [w,h]=$("resolution").value==="viewport"
      ?[view.w,view.h].map(n=>Math.max(2,Math.round(n/2)*2))
      :$("resolution").value.split("x").map(Number);
    const fps=+$("fps").value;
    const bg=type!=="video"&&$("transparent").checked?"clear":view.bg==="clear"?"studio":view.bg;
    const shadow=$("shadowExport").checked;
    const turn=$("orbitExport").checked;
    const hold=turn&&$("holdExport").checked;
    const solo=view.pulsing&&view.signalSolo&&!hold;
    const speed=solo?1:+$("speed").value,voice=hold||solo?null:view.activeVoice;
    const seconds=solo?view.signalPeriod:(hold?4:view.duration||4)/speed;
    const count=Math.max(1,voice?Math.ceil(seconds*fps-1e-7):Math.round(seconds*fps));
    return {w,h,bg,shadow,fps,seconds,count,turn,hold,solo,speed,voice};
  }
  function update(){
    $("problem").textContent="";
    const moving=type==="video"||type==="frames";
    $("renderSettings").hidden=type==="glb";
    $("freezeLabel").hidden=type!=="glb"||view.model.custom;
    if(view.model.custom)$("freeze").checked=false;
    $("motionSettings").hidden=!moving;
    $("clearLabel").hidden=type==="video";
    for(const btn of all("[data-type]"))pressed(btn,btn.dataset.type===type);
    const high=[...$("resolution").options].find(el=>el.value==="4096x4096");
    high.disabled=moving;
    if(moving && high.selected)$("resolution").value="1024x1024";
    if(!view.duration)$("orbitExport").checked=true;
    $("orbitExport").disabled=!view.duration;
    $("holdLabel").hidden=!$("orbitExport").checked||!view.duration;
    $("save").querySelector("span").textContent={png:"Save PNG",video:"Save video",frames:"Save frames",glb:"Save GLB"}[type];
    const p=parameters();
    if(type==="glb"){
      $("summary").textContent=$("freeze").checked
        ?"Static meshes with the current pose, expression and material. No animation rig. Plush becomes a rough material. The ball keeps its current color without a halo."
        :"Original "+view.model.label+" model with all "+view.model.clips.length+" clips. Audio, pose, material and antenna changes stay in Studio.";
      return;
    }
    const length=(p.count/p.fps).toFixed(2)+" s · "+p.count+" frames";
    const details={
      png:"Current pose at "+view.time.toFixed(2)+" s.",
      video:length+(p.voice?". Includes dialogue.":". One silent loop.")+" MP4 where supported, otherwise WebM.",
      frames:length+(p.voice?". ZIP with numbered PNGs and synchronized dialogue.wav.":". A ZIP of numbered PNGs, starting at frame one.")
    };
    $("summary").textContent=moving&&p.hold
      ?length+". One orbit around the current pose, with the light held at its current brightness."
      :moving&&p.solo?length+". One silent antenna loop over the current pose."
      :details[type]+(moving&&view.pulsing&&!p.voice?" The body and signal each complete whole cycles.":"");
    const scale=Math.min(1,650/Math.max(p.w,p.h));
    const sample=view.capture({...p,w:Math.max(2,Math.round(p.w*scale)),h:Math.max(2,Math.round(p.h*scale))});
    $("sample").src=sample.toDataURL("image/png");
    $("preview").style.width="min(100%, "+Math.round($("preview").clientHeight*p.w/p.h)+"px)";
    $("preview").style.marginInline="auto";
  }
  function open(){
    if(!view.model||view.busy)return;
    hooks.pause();
    view.draw();
    view.busy=true;
    view.controls.enabled=false;
    previewURL=view.canvas.toDataURL();
    view.surface.style.backgroundImage="url("+previewURL+")";
    view.surface.style.backgroundSize="100% 100%";
    view.canvas.style.visibility="hidden";
    $("shadowExport").checked=view.shadow&&(type==="video"||!$("transparent").checked);
    $("orbitExport").checked=!view.duration||$("spin").getAttribute("aria-pressed")==="true";
    dialog.showModal();
    update();
  }
  function afterClose(){
    if(dialog.open||!view.busy)return;
    view.busy=false;view.controls.enabled=true;
    view.resize();view.draw();hooks.resume();
    view.surface.style.backgroundImage="";
    view.surface.style.backgroundSize="";
    view.canvas.style.visibility="";
    previewURL=null;
    $("sample").removeAttribute("src");
  }
  function close(){dialog.close();afterClose()}
  $("exportBtn").onclick=open;
  $("closeDialog").onclick=()=>working?canceled=true:close();
  dialog.addEventListener("cancel",event=>{
    if(working){event.preventDefault();canceled=true}
  });
  dialog.addEventListener("close",afterClose);
  $("freeze").onchange=update;
  for(const button of all("[data-type]"))button.onclick=()=>{
    const old=type;
    type=button.dataset.type;
    if(type==="video"||old==="video")$("shadowExport").checked=view.shadow&&(type==="video"||!$("transparent").checked);
    update();
  };
  $("renderSettings").onchange=event=>{
    if(event.target.id==="transparent")$("shadowExport").checked=view.shadow&&!$("transparent").checked;
    update();
  };
  function lock(value){
    working=value;
    $("progress").hidden=!value;
    $("options").disabled=value;
    $("closeDialog").disabled=value;
    $("save").querySelector("span").textContent=value?"Cancel export":"Save";
    $("save").querySelector("i").hidden=value;
  }
  function progress(n,value){
    $("progress").querySelector("span").textContent=n;
    $("progress").querySelector("progress").value=value;
  }
  $("save").onclick=async()=>{
    if(working){canceled=true;return}
    if(type==="glb"&&!$("freeze").checked){
      saveBlob(new Blob([view.model.buffer],{type:"model/gltf-binary"}),name()+".glb");
      close();return;
    }
    canceled=false;
    const t=view.time,signalOffset=view.signalOffset;
    const p=parameters();
    const file=name()+"-"+label();
    let writer,success=false;
    $("problem").textContent="";
    lock(true);
    progress("Preparing…",0);
    try{
      if(type==="glb"){
        const blob=await freezePose(view.model);
        if(canceled)throw abort();
        saveBlob(blob,file+"-"+Math.round(t*1000)+"ms-pose.glb");
      }else if(type==="png"){
        const blob=await png(view.capture(p));
        if(canceled)throw abort();
        saveBlob(blob,file+"-"+Math.round(t*1000)+"ms.png");
      }else{
        const samples=p.voice?await renderVoice(p.voice,p.speed):null;
        if(canceled)throw abort();
        writer=type==="video"?await videoWriter(p,samples,()=>canceled):sequenceWriter(file,samples);
        if(!p.hold)view.signalOffset=0;
        for(let i=0;i<p.count;i++){
          if(canceled)throw abort();
          const u=i/p.count;
          if(p.solo){
            view.setSignal(view.activeSignal,u*view.signalPeriod*view.signalSpeed);
          }else if(!p.hold)view.setPose(p.voice?i*p.speed/p.fps:u*view.duration);
          const canvas=view.capture({...p,yaw:p.turn?u*Math.PI*2:0});
          await writer.add(canvas,i);
          progress("Rendering "+(i+1)+" of "+p.count,(i+1)/p.count);
          if(i%2===0 || type==="frames")await nextFrame();
        }
        const blob=await writer.finish();
        if(canceled)throw abort();
        saveBlob(blob,file+(p.turn?"-360":"")+"-"+p.fps+"fps."+writer.ext);
      }
      success=true;
    } catch(error){
      if(error.name!=="AbortError"){
        console.warn(error);
        $("problem").textContent=error.message || "Could not export. Try a smaller size.";
      }
    } finally{
      writer?.dispose();
      view.signalOffset=signalOffset;
      view.setPose(t);
      lock(false);
      if(success){close();notify("Export ready")}
      else {
        const problem=$("problem").textContent;
        update();$("problem").textContent=problem;
      }
    }
  };
}
