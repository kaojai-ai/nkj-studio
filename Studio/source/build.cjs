// node build.cjs [Basic.glb Full.glb [out.html [Intro-TH.mp3 [Intro-EN.mp3]]]]
const fs = require("node:fs");
const path = require("node:path");
const zlib = require("node:zlib");
const esbuild = require("esbuild");

const root = path.resolve(__dirname, "../..");
const vendor = path.dirname(path.dirname(require.resolve("three")));
const modules = path.dirname(vendor);
const text = name => fs.readFileSync(path.join(__dirname, name), "utf8");
const out = process.argv[4] || path.join(__dirname, "../index.html");

const intros = {};
const voiceDir=process.argv[5]?path.dirname(process.argv[5]):path.join(root,"Voice");
for(const lang of ["TH","TH2","TH3","EN"]){
  const override=lang==="TH"?process.argv[5]:lang==="EN"?process.argv[6]:null;
  const file=override||path.join(voiceDir,"Intro-"+lang+".mp3");
  const details=file.replace(/\.mp3$/i,".json");
  const metadata=fs.existsSync(details)?JSON.parse(fs.readFileSync(details,"utf8")):{};
  const seconds=metadata.frames>0&&metadata.fps>0?metadata.frames/metadata.fps:metadata.duration;
  intros[lang]={
    audio:fs.existsSync(file)?fs.readFileSync(file).toString("base64"):"",
    duration:Number.isFinite(seconds)&&seconds>0?seconds:null,
    sentences:(metadata.sentences||[]).map(({text,start,end})=>({text,start,end}))
  };
}
// Each variant carries the base rig’s animation and most of its geometry.
// Store shared glTF buffer views once. Reconstruction is byte-exact, so
// downloading an animated GLB returns the same file as the source tree.
const {createHash}=require("node:crypto");
const payload={models:{},portraits:{}};
const pack=b=>zlib.gzipSync(b,{level:9,mtime:0}).toString("base64");
function ranges(glb){
  if (glb.subarray(0,4).toString()!=="glTF"||glb.readUInt32LE(4)!==2||glb.readUInt32LE(8)!==glb.length)
    throw new Error("Expected a complete glTF 2.0 binary in "+root);
  const size=glb.readUInt32LE(12);
  const json=JSON.parse(glb.subarray(20,20+size).toString("utf8"));
  return json.bufferViews.map(({byteOffset=0,byteLength:length})=>{
    const start=28+size+byteOffset;
    const id=createHash("sha256").update(glb.subarray(start,start+length)).digest("hex");
    return {id,start,length};
  });
}
const cast=["KaoJai","KaoOk","KaoPan","KaoPro"];
for(const id of cast){
  const portrait=path.join(__dirname,"portraits",id+".png");
  payload.portraits[id]=fs.readFileSync(portrait).toString("base64");
}
for(const [form,file] of Object.entries({Basic:process.argv[2],Mini:null,Full:process.argv[3]})){
  const base=fs.readFileSync(file||path.join(root,form,form+".glb"));
  const shared=new Map(ranges(base).map(r=>[r.id,r.start]));
  const family=payload.models[form]={KaoJai:{data:pack(base)}};
  for(const id of cast.slice(1)){
    const item=path.join(root,"Cast",id,form+".glb");
    const source=fs.readFileSync(item);
    const patch=Buffer.from(source),copies=[];
    for(const {id:hash,start,length} of ranges(source)){
      if(!shared.has(hash)||length<32)continue;
      const offset=shared.get(hash);
      patch.fill(0,start,start+length);
      const last=copies.at(-1);
      if(last&&last[0]+last[2]===start&&last[1]+last[2]===offset)last[2]+=length;
      else copies.push([start,offset,length]);
    }
    family[id]={data:pack(patch),copies};
    for(const [start,offset,length] of copies)base.copy(patch,start,offset,offset+length);
    if(!patch.equals(source))throw new Error("Studio could not reconstruct "+item);
  }
}
const font = fs.readFileSync(path.join(modules,"@fontsource-variable/manrope/files/manrope-latin-wght-normal.woff2")).toString("base64");
const outfit = fs.readFileSync(path.join(root,"Materials","Outfit.ttf")).toString("base64");
const outfitLicense = fs.readFileSync(path.join(root,"Materials","Outfit-OFL.txt"),"utf8");
const js = esbuild.buildSync({
  entryPoints:[path.join(__dirname,"studio.js")],
  bundle:true, minify:true, format:"iife", target:"es2020", write:false, nodePaths:[modules], legalComments:"inline"
}).outputFiles[0].text;
const credits = ["three","lucide","fflate","webm-muxer","mp4-muxer","@fontsource-variable/manrope"]
  .map(name => name+"\n\n"+fs.readFileSync(path.join(modules,name,"LICENSE"),"utf8")).join("\n\n")+"\n\nOutfit\n\n"+outfitLicense;
const html = text("studio.html")
  .replace("/*CSS*/",()=>text("studio.css").replace("EMBEDFONT",font).replace("EMBEDOUTFIT",outfit))
  .replace("/*DATA*/",()=>JSON.stringify(payload))
  .replace("/*INTRO*/",()=>JSON.stringify(intros).replace(/</g,"\\u003c"))
  .replace("/*BUNDLE*/",()=>js.replace(/<\/script/gi,"<\\/script"))
  .replace("/*LICENSES*/",()=>credits.replace(/-->/g,"-- >"));
fs.writeFileSync(out, html);
const available=Object.keys(intros).filter(key=>intros[key].audio);
console.log(path.basename(out)+" • "+(available.join(" + ")||"no")+" audio • "+(Buffer.byteLength(html)/1048576).toFixed(2)+" MiB");
