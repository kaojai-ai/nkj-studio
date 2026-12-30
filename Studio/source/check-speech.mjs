/** Run with Node 22+. Exercise the local recording path without an audio device. */
import assert from "node:assert/strict";
import {analyzeSpeech,createSpeechDriver} from "./speech.js";
import {applyExpression} from "./expressions.js";

function recording(level){
  const sampleRate=16000,duration=3,length=sampleRate*duration;
  const samples=Float32Array.from({length},(_,i)=>{
    const t=i/sampleRate;
    return level(t)*Math.sin(2*Math.PI*190*t);
  });
  return analyzeSpeech({length,duration,sampleRate,numberOfChannels:1,getChannelData:()=>samples});
}

// Rapid syllables and a continuous tone both make three long arches in two seconds.
const sustained=recording(t=>t>=.2 && t<2.2 ? .18 : 0);
const syllables=recording(t=>t>=.2 && t<2.2 && t*12%1<.8 ? .18 : 0);
for(const track of [sustained,syllables]){
  const frames=Array.from({length:73},(_,i)=>track.softAt(i/24));
  const peaks=frames.filter((x,i)=>x>frames[i-1]&&x>=frames[i+1]);
  assert.equal(peaks.length,3);
  assert(peaks.every(x=>x>.79&&x<=.931));
  assert(frames.slice(11,48).every(x=>x>=.15));
  assert(frames.every((x,i)=>!i||Math.abs(x-frames[i-1])<.20));
  assert.equal(track.softAt(.01),0);
  assert.equal(track.softAt(2.5),0);
  for(let i=72;i>=0;i--)assert.equal(track.softAt(i/24),frames[i]);
}
const quiet=recording(t=>t>1 && t<1.02 ? .9 : .001);
for(let i=0;i<=300;i++)assert.equal(quiet.softAt(i/100),0);
const short=recording(t=>t>=1 && t<1.1 ? .3 : 0);
assert(short.softAt(1.05)>0&&short.softAt(1.05)<.4);

// A single imported recording can be sampled by either rig, in either order.
const mesh=(name,dict)=>({name,isMesh:true,morphTargetDictionary:dict,
  morphTargetInfluences:Array(Object.keys(dict).length).fill(0)});
const driver=(...nodes)=>createSpeechDriver({traverse:visit=>nodes.forEach(visit)});
const smile=mesh("Smile",{Concern:0,SpeakSoft:1}),soft=driver(smile);
const mouth=mesh("Smile",{SpeakSmall:0,SpeakDeep:1,SpeakWide:2});
const tongue=mesh("Tongue",{SpeakDeep:0,SpeakWide:1,SpeakSmall:2});
const pan=driver(mouth,tongue),take=recording(()=>.18);
const time=.3,w=take.at(time);
assert.equal(take.softAt(0),0);
assert.equal(take.softAt(take.duration),0);
assert.deepEqual(soft.apply(take,time),{SpeakSoft:take.softAt(time)});
assert.deepEqual(smile.morphTargetInfluences,[0,take.softAt(time)]);
assert.deepEqual(pan.apply(take,time),w);
assert.deepEqual(mouth.morphTargetInfluences,[w.SpeakSmall,w.SpeakDeep,w.SpeakWide]);
assert.deepEqual(tongue.morphTargetInfluences,[w.SpeakDeep,w.SpeakWide,w.SpeakSmall]);
soft.clear();
assert.deepEqual(smile.morphTargetInfluences,[0,0]);

// The expression filter must pass the baked curve only on talking actions.
const morphs=[{name:"SpeakSoft",items:[{mesh:smile,i:1,base:.7}]}];
for(const label of ["Speak","Explain","IntroThai","Wave"]){
  applyExpression({morphs,current:{label},expression:{preset:"auto"}});
  assert.equal(smile.morphTargetInfluences[1],label==="Wave"?0:.7);
}
console.log("Soft smile, phrase timing, scrubbing and KaoPan speech passed");
