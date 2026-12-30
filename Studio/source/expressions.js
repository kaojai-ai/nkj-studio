// Only these four performances depart from the standard face.
// Speech shapes follow the active character’s mouth.
export const extremes={
  sorry:{label:"Sorry",targets:["sorryr","sorryl","concern","teardrop"]},
  euphoria:{label:"Euphoria",targets:["joyr","joyl","grin"]},
  angry:{label:"Angry",targets:["angryr","angryl","firm"]},
  frightened:{label:"Frightened",targets:["wider","widel","gasp"]}
};
const speechNames=["speaksoft","speakwide","speaksmall","speakdeep"];
export const canonical=value=>String(value||"").toLowerCase().replace(/[^a-z]/g,"");
export const actionKey=entry=>canonical(entry?.label);
export const canTalk=entry=>["speak","explain"].includes(actionKey(entry));
export const introductions={
  introthai:{code:"TH",name:"Thai hello"},
  taglinethai:{code:"TH2",name:"Thai tagline"},
  helpthai:{code:"TH3",name:"Thai help"},
  introenglish:{code:"EN",name:"English intro"}
};
export const introCode=entry=>introductions[actionKey(entry)]?.code;
export const isTalking=entry=>Boolean(introCode(entry))||canTalk(entry);

export function applyExpression(model){
  if(model.custom)return;
  const {preset,strength}=model.expression;
  const auto=preset==="auto";
  const action=actionKey(model.current);
  const allowed=auto&&isTalking(model.current)?speechNames:extremes[auto?action:preset]?.targets;
  for(const morph of model.morphs.values()){
    const name=canonical(morph.name);
    for(const item of morph.items){
      const mesh=canonical(item.mesh.name);
      if(!/^(?:eye|smile|tear|mouth|tongue)/.test(mesh))continue;
      // This runs after animation evaluation. item.base is restored before
      // each mixer update, so temporary overrides cannot leak into other clips.
      const weight=allowed?.includes(name)?(auto?item.base:strength):0;
      item.mesh.morphTargetInfluences[item.i]=weight;
      // A parked tear sits just below the face. Hide the entire mesh at zero
      // to prevent stray pixels at grazing angles and in small previews.
      if(name==="teardrop"&&mesh.startsWith("tear"))item.mesh.visible=weight>.0001;
    }
  }
}
