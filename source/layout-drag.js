/* Pointer layout editing. The captured grip stays attached until release. */
globalThis.__installLayoutDrag=({UI,widgets,zones,config,move,isArranging})=>{
  const root=document.documentElement,placeholder=document.createElement('div'),ghost=document.createElement('div');
  placeholder.className='design-drop-slot';placeholder.setAttribute('aria-hidden','true');
  ghost.className='design-drag-ghost';ghost.hidden=true;document.body.append(ghost);
  let drag=null,suppress=null,frame=0;
  const reduced=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
  const rects=()=>new Map([...widgets.values()].filter(w=>!w.el.hidden).map(w=>[w.el,w.el.getBoundingClientRect()]));
  function animateFrom(before,except){
    if(reduced())return;
    for(const [el,r] of before){if(el===except||el.hidden)continue;const n=el.getBoundingClientRect(),dx=r.x-n.x,dy=r.y-n.y;if(Math.abs(dx)+Math.abs(dy)>1){el.getAnimations().forEach(a=>a.cancel());el.animate([{transform:`translate(${dx}px,${dy}px)`},{transform:'none'}],{duration:170,easing:'cubic-bezier(.2,.8,.2,1)'})}}
  }
  function targetAt(x,y){
    const hit=document.elementFromPoint(x,y);let place=Object.keys(zones).find(k=>zones[k].contains(hit));
    if(!place)place=Object.keys(zones).find(k=>{const r=zones[k].getBoundingClientRect();return r.width&&x>=r.left-10&&x<=r.right+10&&y>=r.top-10&&y<=r.bottom+20});
    if(!place)return null;
    const children=[...zones[place].children].filter(el=>el.dataset.widget&&el.dataset.widget!==drag.key&&!el.hidden);
    // Rows use their vertical midpoint; side-by-side cards also use x.
    const before=children.find(el=>{const r=el.getBoundingClientRect();return y<r.top||y<r.bottom&&(y<r.top+r.height/2&&(x<r.right||y<r.top)||x<r.left)});
    return {place,before:before?.dataset.widget||null};
  }
  function preview(target){
    if(!target)return;const signature=target.place+':'+target.before;
    if(drag.signature===signature)return;
    const before=rects();drag.signature=signature;drag.target=target;
    for(const el of Object.values(zones))el.classList.remove('design-drop-target');
    const parent=zones[target.place];parent.classList.add('design-drop-target');
    placeholder.classList.toggle('design-widget-wide',config(drag.key).span===2);
    placeholder.style.order=String(({left:10,right:100,below:200,bottom:300}[target.place])+ (target.before?config(target.before).order-.5:999));
    parent.insertBefore(placeholder,target.before?widgets.get(target.before).el:null);animateFrom(before,drag.el);
  }
  function track(){
    if(!drag?.active)return;
    const y=drag.y,speed=y<55?-Math.ceil((55-y)/4):y>innerHeight-60?Math.ceil((y-innerHeight+60)/4):0;
    if(speed){window.scrollBy(0,Math.max(-22,Math.min(22,speed)));preview(targetAt(drag.x,y))}
    frame=requestAnimationFrame(track);
  }
  function finish(commit){
    if(!drag)return;const d=drag;drag=null;cancelAnimationFrame(frame);
    if(d.grip.hasPointerCapture(d.id))d.grip.releasePointerCapture(d.id);
    const before=rects();placeholder.remove();ghost.hidden=true;root.classList.remove('design-dragging');
    d.el.classList.remove('design-drag-source');d.el.style.removeProperty('--drag-width');d.el.style.removeProperty('--drag-left');d.el.style.removeProperty('--drag-top');
    for(const el of Object.values(zones))el.classList.remove('design-drop-target');
    if(d.active){suppress=d.grip;setTimeout(()=>{if(suppress===d.grip)suppress=null},300)}
    if(commit&&d.active&&d.target){move(d.key,d.target);animateFrom(before,d.el);if(!reduced())d.el.animate([{opacity:.5,transform:'scale(.985)'},{opacity:1,transform:'none'}],{duration:190,easing:'cubic-bezier(.2,.8,.2,1)'});UI.notify(widgets.get(d.key).title+' moved. Saved in this browser.')}
  }
  for(const [key,w] of widgets){
    const grip=w.el.querySelector('.design-grip');
    grip.addEventListener('click',e=>{if(suppress===grip){suppress=null;e.preventDefault();e.stopImmediatePropagation()}},true);
    grip.addEventListener('pointerdown',e=>{if(!isArranging()||e.button!==0)return;e.preventDefault();finish(false);drag={key,el:w.el,grip,id:e.pointerId,startX:e.clientX,startY:e.clientY,x:e.clientX,y:e.clientY,active:false,target:null};grip.setPointerCapture(e.pointerId)});
    grip.addEventListener('pointermove',e=>{
      if(!drag||drag.key!==key||drag.id!==e.pointerId)return;
      // Capture, pointerup/cancel and blur own the lifecycle. Safari can report
      // buttons=0 for a captured mouse move from accessibility input.
      drag.x=e.clientX;drag.y=e.clientY;
      if(!drag.active&&Math.hypot(e.clientX-drag.startX,e.clientY-drag.startY)<6)return;
      if(!drag.active){const r=w.el.getBoundingClientRect();drag.active=true;root.classList.add('design-dragging');placeholder.style.height=Math.max(60,r.height)+'px';placeholder.textContent='Place '+w.title+' here';w.el.style.setProperty('--drag-width',r.width+'px');w.el.style.setProperty('--drag-left',r.left+'px');w.el.style.setProperty('--drag-top',r.top+'px');w.el.classList.add('design-drag-source');ghost.textContent=w.title;ghost.hidden=false;track()}
      ghost.style.transform=`translate(${Math.min(innerWidth-160,Math.max(8,e.clientX+14))}px,${Math.min(innerHeight-45,Math.max(8,e.clientY+14))}px)`;
      const target=targetAt(e.clientX,e.clientY);if(target)preview(target);else{drag.target=null;drag.signature=null;placeholder.remove();for(const el of Object.values(zones))el.classList.remove('design-drop-target')}
    });
    grip.addEventListener('pointerup',()=>finish(true));
    grip.addEventListener('pointercancel',()=>finish(false));grip.addEventListener('lostpointercapture',()=>finish(false));
  }
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&drag){e.preventDefault();finish(false)}});
  window.addEventListener('blur',()=>finish(false));
  return ()=>finish(false);
};
