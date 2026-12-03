/* Shared layout validation. Unknown personal preferences are retained. */
(() => {
  'use strict';
  const ranges={title:[16,30],secondary:[10,20],body:[85,135],left:[14,28],right:[14,28],height:[420,900],phoneHeight:[340,650],spacing:[12,40],radius:[50,125],orb:[96,180]};
  const places=['left','right','below','bottom'];
  const object=v=>v&&typeof v==='object'&&!Array.isArray(v)?v:{};
  const number=(v,fallback,min,max)=>Number.isFinite(v)?Math.max(min,Math.min(max,v)):fallback;
  globalThis.__normalizeLayout=(baseline,value)=>{
    const saved=object(value),out={...structuredClone(baseline),...saved};
    for(const [key,[min,max]] of Object.entries(ranges))out[key]=number(saved[key],baseline[key],min,max);
    for(const [key,v] of Object.entries(baseline))if(typeof v==='boolean')out[key]=typeof saved[key]==='boolean'?saved[key]:v;
    for(const key of ['deckPlace','routinesPlace','needsPlace'])if(!places.includes(out[key]))out[key]=baseline[key];
    if(!['list','grid'].includes(out.deckStyle))out.deckStyle=baseline.deckStyle;
    out.widgets={};
    for(const [key,base] of Object.entries(baseline.widgets||{})){
      const w=object(object(saved.widgets)[key]);
      out.widgets[key]={...base,...w,place:places.includes(w.place)?w.place:base.place,
        order:number(w.order,base.order,0,999),height:w.height===null?null:number(w.height,base.height,60,1400),
        visible:typeof w.visible==='boolean'?w.visible:base.visible,collapsed:typeof w.collapsed==='boolean'?w.collapsed:base.collapsed,span:w.span===1||w.span===2?w.span:(base.span||1)};
    }
    // Explicit placement controls and the panel model must agree after an update.
    for(const [key,legacy] of Object.entries({deck:'deckPlace',routines:'routinesPlace',needs:'needsPlace'})){
      if(!out.widgets[key])continue;
      if(saved[legacy]!==undefined&&places.includes(saved[legacy]))out.widgets[key].place=saved[legacy];
      out[legacy]=out.widgets[key].place;
    }
    if(!Array.isArray(out.pinnedSkills))out.pinnedSkills=structuredClone(baseline.pinnedSkills||[]);
    return out;
  };
})();
