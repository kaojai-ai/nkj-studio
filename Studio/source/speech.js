/**
 * Dialogue to the character’s mouth controls. Accepts a decoded Web Audio AudioBuffer.
 * The analysis runs once, entirely in memory, and can be sampled in any order.
 * A single recording drives either a soft smile or KaoPan’s mouth and tongue.
 */
const clamp=(v,lo=0,hi=1)=>Math.max(lo,Math.min(hi,v));
const smooth=x=>clamp(x)**2*(3-2*clamp(x));
const key=name=>String(name).toLowerCase().replace(/[^a-z]/g,"");
const strokeNames=["SpeakSoft"],openNames=["SpeakWide","SpeakSmall","SpeakDeep"];
const zero=()=>({SpeakWide:0,SpeakSmall:0,SpeakDeep:0});

// A stroke moves in long arcs. Use sound only to locate phrases, so individual
// vowels, loud consonants and the playback frame rate cannot jerk the smile.
function smileCurve(rms,gate,fps){
  const samples=new Float32Array(rms.length+1);
  function phrase(first,last){
    const start=Math.max(0,first-2),end=Math.min(rms.length,last+4);
    const seconds=(end-start)/fps;
    const cycles=Math.max(1,Math.round(seconds/.71));
    const strength=Math.min(1,seconds/(cycles*.58))**1.5;
    for(let i=start;i<end;i++){
      const t=(i-start)*cycles/(end-start);
      // Only return all the way to neutral at the ends of a phrase.
      const floor=t>.5 && t<cycles-.5 ? .17 : 0;
      const peak=.87+.06*Math.sin(4*i/fps);
      samples[i]=strength*(floor+(peak-floor)*Math.sin(Math.PI*t)**2);
    }
  }
  // Require six voiced hops in a 90 ms window. Bridge short gaps between words.
  const threshold=Math.max(.006,gate);
  let active=0,first=-1,last=0;
  for(let i=0;i<rms.length;i++){
    if(rms[i]>=threshold)active++;
    if(i>=9&&rms[i-9]>=threshold)active--;
    if(active<6)continue;
    if(first<0||i-8-last>22){
      if(first>=0)phrase(first,last);
      first=Math.max(0,i-8);
    }
    last=i+1;
  }
  if(first>=0)phrase(first,last);
  return samples;
}

export function analyzeSpeech(buffer){
  const hz=buffer.sampleRate, channels=[],fps=100;
  for(let i=0;i<buffer.numberOfChannels;i++)channels.push(buffer.getChannelData(i));
  const n=Math.ceil(buffer.duration*fps);
  if(!n||!channels.length)throw new Error("Empty recording.");
  const rms=new Float32Array(n),low=new Float32Array(n),high=new Float32Array(n);
  const amount=f=>1-Math.exp(-2*Math.PI*f/hz);
  const hp=amount(82),lo=amount(520),hi=amount(2450);
  let dc=0,bass=0,mid=0,index=0;
  // 10 ms hops, with a low cut to avoid false motion from offset and rumble.
  for(let i=0;i<n;i++){
    const end=Math.min(buffer.length,Math.round((i+1)*hz/fps));
    const count=Math.max(1,end-index);
    let total=0,s1=0,s2=0;
    for(;index<end;index++){
      let x=0;
      for(const channel of channels)x+=channel[index];
      x/=channels.length;
      dc+=(x-dc)*hp;
      x-=dc;
      bass+=(x-bass)*lo;
      mid+=(x-mid)*hi;
      total+=x*x;
      s1+=bass*bass;
      s2+=(x-mid)**2;
    }
    rms[i]=Math.sqrt(total/count);
    low[i]=s1/Math.max(1e-10,total);
    high[i]=s2/Math.max(1e-10,total);
  }
  const levels=rms.slice().sort();
  const top=Math.max(.0002,levels[Math.floor((n-1)*.98)],levels[n-1]*.24);
  const gate=Math.max(.0001,Math.min(top*.18,Math.max(top*.035,levels[Math.floor(n*.14)]*1.9)));
  const smile=smileCurve(rms,gate,fps);
  function softAt(seconds){
    if(seconds<=0||seconds>=buffer.duration||!Number.isFinite(seconds))return 0;
    const f=seconds*n/buffer.duration, i=Math.min(n-1,Math.floor(f)), u=f-i;
    return smile[i]*(1-u)+smile[i+1]*u;
  }
  // Keep KaoPan’s quicker three-shape performance on its own curve.
  const frames=new Float32Array((n+1)*3);
  const curve=new Float32Array(n);
  let env=0,body=0,air=0;
  const sample=(array,i)=>array[clamp(i,0,n-1)];
  const avg=(a,i)=>(sample(a,i-1)+sample(a,i)+sample(a,i+1)*2+sample(a,i+2))/5;
  for(let i=0;i<n;i++){
    const power=clamp((avg(rms,i)-gate)/Math.max(.0001,top-gate));
    const target=Math.sqrt(power)*smooth(power/.12);
    env+=(target-env)*(target>env?.47:.235);
    body+=(clamp(avg(low,i))-body)*.27;
    air+=(clamp(avg(high,i)*2.1)-air)*.34;
    const amount=env*.96*smooth((i+1)/2.5)*smooth((n-i)/4);
    // Convex weights prevent self-intersection. Silence returns to the smile.
    const deep=clamp(.06+.68*body+.24*env-.32*air,.04,.86);
    const small=clamp(.44*(1-env)+.76*air,.025,.9);
    const wide=Math.max(.08,1-deep-small);
    const scale=amount/(deep+small+wide);
    frames[i*3]=wide*scale;
    frames[i*3+1]=small*scale;
    frames[i*3+2]=deep*scale;
    curve[i]=env;
  }
  function at(seconds){
    if(seconds<=0||seconds>=buffer.duration||!Number.isFinite(seconds))return zero();
    const f=seconds*fps, i=Math.floor(f), u=f-i;
    const get=k=>frames[i*3+k]*(1-u)+frames[(i+1)*3+k]*u;
    return {SpeakWide:get(0),SpeakSmall:get(1),SpeakDeep:get(2)};
  }
  return {duration:buffer.duration,fps,curve,at,softAt};
}

/**
 * Call apply(track, seconds) after mixer.update(delta), with a track returned
 * by analyzeSpeech(). Animate all mouth layers together, including KaoPan’s tongue.
 */
export function createSpeechDriver(root){
  const layers=[];
  root.traverse(node=>{
    if(!node.isMesh||!node.morphTargetDictionary||!node.morphTargetInfluences)return;
    const lookup=new Map(Object.entries(node.morphTargetDictionary).map(([name,i])=>[key(name),i]));
    const names=lookup.has("speaksoft")?strokeNames:openNames;
    const indices=names.map(name=>lookup.get(key(name)));
    if(indices.every(Number.isInteger))layers.push({node,names,indices});
  });
  if(!layers.length)return null;
  const hasStroke=layers.some(l=>l.names===strokeNames);
  const hasOpen=layers.some(l=>l.names===openNames);
  const clear=()=>layers.forEach(({node})=>node.morphTargetInfluences.fill(0));
  function apply(track,seconds){
    const w=hasOpen?track.at(seconds):{};
    if(hasStroke)w.SpeakSoft=track.softAt(seconds);
    clear();
    for(const {node,names,indices} of layers){
      const out=node.morphTargetInfluences;
      for(let i=0;i<indices.length;i++)out[indices[i]]=w[names[i]];
    }
    return w;
  }
  return {mesh:layers[0].node,apply,clear};
}
