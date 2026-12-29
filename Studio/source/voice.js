import {analyzeSpeech} from "./speech.js";

// The context is created only by a voice selection. No microphone is used.
let context,source,anchor=0,offset=0,rate=1;
export function prepareAudio(){
  if(!window.AudioContext)throw new Error("This browser cannot preview local recordings.");
  if(!context)context=new AudioContext();
  return context.resume();
}

export async function readVoice(file){
  if(file.size>100*1024*1024)throw new Error("Choose a dialogue file under 100 MB.");
  await prepareAudio();
  const data=await file.arrayBuffer();
  let buffer;
  try{buffer=await context.decodeAudioData(data)}
  catch{throw new Error("This recording could not be decoded. Try a WAV or MP3 file.")}
  if(buffer.duration<.05)throw new Error("Choose a longer voice recording.");
  const speech=analyzeSpeech(buffer);
  return {name:file.name,buffer,speech,duration:buffer.duration};
}
export function pauseVoice(){
  if(!source)return;
  source.stop();source.disconnect();source=null;
}
export function startVoice(voice,time,speed,loop){
  pauseVoice();
  if(!voice||!context)return;
  if(context.state!=="running")context.resume().catch(()=>{});
  source=context.createBufferSource();
  source.buffer=voice.buffer;
  source.loop=loop;
  source.playbackRate.value=speed;
  source.connect(context.destination);
  offset=time;rate=speed;anchor=context.currentTime;
  source.start(anchor,time);
}
export function voiceClock(){
  return source?offset+Math.max(0,context.currentTime-anchor)*rate:null;
}

// Use the same speed and pitch as AudioBufferSourceNode in the preview.
// A mono track at 48 kHz is portable across video encoders and editors.
export async function renderVoice(voice,speed){
  const rate=48000;
  const length=Math.max(1,Math.round(voice.duration*rate/speed));
  const offline=new OfflineAudioContext(1,length,rate);
  const input=offline.createBufferSource();
  input.buffer=voice.buffer;input.playbackRate.value=speed;
  input.connect(offline.destination);input.start(0);
  const result=await offline.startRendering();
  return result.getChannelData(0);
}

export function asWav(samples){
  const data=new Uint8Array(44+samples.length*2);
  const view=new DataView(data.buffer);
  const text=(offset,s)=>data.set(new TextEncoder().encode(s),offset);
  const num=(offset,x)=>view.setUint32(offset,x,true);
  const word=(offset,x)=>view.setUint16(offset,x,true);
  text(0,"RIFF");num(4,data.length-8);text(8,"WAVEfmt ");
  num(16,16);word(20,1);word(22,1);num(24,48000);num(28,96000);
  word(32,2);word(34,16);text(36,"data");num(40,samples.length*2);
  for(let i=0;i<samples.length;i++){
    const x=Math.max(-1,Math.min(1,samples[i]));
    view.setInt16(44+2*i,Math.round(x*(x<0?32768:32767)),true);
  }
  return data;
}

export async function audioCodec(mp4){
  if(!window.AudioEncoder||!window.AudioData)return null;
  const request={codec:mp4?"mp4a.40.2":"opus",numberOfChannels:1,sampleRate:48000,bitrate:96000};
  try{
    const res=await AudioEncoder.isConfigSupported(request);
    return res.supported?res.config:null;
  }catch{return null}
}

export async function muxVoice(muxer,config,samples,canceled){
  let error=null,firstTimestamp;
  const encoder=new AudioEncoder({
    output:(chunk,meta)=>{
      // Some encoders timestamp their priming packet before t=0.
      firstTimestamp??=chunk.timestamp;
      try{muxer.addAudioChunk(chunk,meta,chunk.timestamp-firstTimestamp)}catch(e){error=e}
    },
    error:e=>{error=e}
  });
  const step=config.codec==="opus"?960:1024;
  try{
    encoder.configure(config);
    for(let i=0;i<samples.length;i+=step){
      if(error)throw error;
      if(canceled())throw new DOMException("Canceled","AbortError");
      const block=samples.subarray(i,i+step);
      const audio=new AudioData({
        format:"f32-planar",numberOfFrames:block.length,numberOfChannels:1,
        sampleRate:48000,timestamp:Math.round(i*1e6/48000),data:block
      });
      try{encoder.encode(audio)}finally{audio.close()}
      if(encoder.encodeQueueSize>90)await new Promise(resolve=>setTimeout(resolve,0));
    }
    await encoder.flush();
    if(error)throw error;
  }finally{if(encoder.state!=="closed")encoder.close()}
}


// Pad or trim only codec delay at the edge of each baked intro.
export async function readIntro(base64,seconds,name){
  if(!base64)return null;
  await prepareAudio();
  const bytes=Uint8Array.from(atob(base64),char=>char.charCodeAt(0));
  const decoded=await context.decodeAudioData(bytes.buffer);
  const buffer=context.createBuffer(decoded.numberOfChannels,Math.round(decoded.sampleRate*seconds),decoded.sampleRate);
  for(let i=0;i<buffer.numberOfChannels;i++)
    buffer.copyToChannel(decoded.getChannelData(i).subarray(0,buffer.length),i);
  return {name,duration:seconds,buffer,speech:null};
}
