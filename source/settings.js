/* Browser layout preferences. No content writes or connected integrations. */
(() => {
  'use strict';
  const $=s=>document.querySelector(s),root=document.documentElement;
  const KEY='aios-current-layout-v1.1',defaults={"title":23,"secondary":17,"body":100,"left":20,"right":20,"height":490,"phoneHeight":440,"radius":85,"orb":124,"spacing":20,"focus":true,"status":true,"cards":true,"naturalFeed":false,"voice":false,"voicePlace":"clock","motion":true,"chat":false,"deckPlace":"below","routinesPlace":"below","needsPlace":"right","layoutVersion":4,"chatPlace":"voice","gate":true,"deckStyle":"list","widgets":{"plans":{"place":"left","order":1,"collapsed":false,"height":300,"visible":true},"prep":{"place":"right","order":0,"collapsed":false,"height":null,"visible":true},"waiting":{"place":"right","order":1,"collapsed":false,"height":300,"visible":true},"needs":{"place":"right","order":3,"collapsed":false,"height":null,"visible":true},"deck":{"place":"below","order":0,"collapsed":false,"height":null,"visible":true,"span":2},"routines":{"place":"below","order":1,"collapsed":false,"height":null,"visible":false,"span":2},"activity":{"place":"left","order":3,"collapsed":true,"height":null,"visible":true},"gate":{"place":"left","order":2,"collapsed":false,"height":null,"visible":true},"pulse":{"place":"right","order":2,"collapsed":false,"height":null,"visible":true},"today":{"place":"left","order":0,"collapsed":false,"height":null,"visible":true}},"pinnedSkills":["clean-up","import-notes","backup-update"],"focusCollapsed":true,"runHistory":false,"customerLayoutRevision":3};
  let settings=structuredClone(defaults),layoutHook=null,lastBridge=null,lastGeometry='',radiusBridge=null,lastRadius=NaN,lastPhoneHeight=null;
  try{const saved=JSON.parse(localStorage.getItem(KEY));if(saved?.version===4){settings=globalThis.__normalizeLayout(defaults,saved.settings);if(saved.settings?.customerLayoutRevision!==3){settings.focus=true;settings.focusCollapsed=true;settings.customerLayoutRevision=3;settings.widgets.routines.visible=false;settings.pinnedSkills=structuredClone(defaults.pinnedSkills)}}}catch{}
  const tools=document.createElement('nav');tools.className='design-tools';tools.setAttribute('aria-label','Dashboard layout');
  tools.innerHTML='<span class="design-tag">CURRENT · 1.1</span><button class="design-open" id="designOpen">Adjust design</button>';
  document.body.prepend(tools);
  const panel=document.createElement('dialog');panel.className='design-panel';panel.setAttribute('aria-label','Adjust dashboard design');
  const range=(key,label,min,max,step=1,unit='')=>`<label class="design-range">${label}<output id="out-${key}"></output><input type="range" data-key="${key}" aria-label="${label}" min="${min}" max="${max}" step="${step}" data-unit="${unit}"></label>`;
  const toggle=(key,label)=>`<label class="design-toggle">${label}<input type="checkbox" data-key="${key}" aria-label="${label}"></label>`;
  const select=(key,label,options)=>`<label class="design-select">${label}<select data-key="${key}" aria-label="${label}">${options.map(([v,l])=>`<option value="${v}">${l}</option>`).join('')}</select></label>`;
  const places=[['left','Left column'],['right','Right column'],['below','Below graph'],['bottom','Bottom panels']];
  panel.innerHTML=`<header><h2>ADJUST DESIGN</h2><button id="designClose" aria-label="Minimize design settings">×</button></header><p>Arrange, resize or hide panels. Preferences stay in this browser. Export them to keep a copy.</p>
    <fieldset><legend>Typography</legend>${range('title','AI OS title',16,30,1,'px')}${range('secondary','Agentic OS title',10,20,1,'px')}${range('body','Panel text',85,135,5,'%')}</fieldset>
    <fieldset><legend>Layout</legend>${range('left','Left column',14,28,1,'%')}${range('right','Right column',14,28,1,'%')}${range('height','Graph height',420,900,10,'px')}${range('phoneHeight','Phone graph height',340,650,10,'px')}${range('spacing','Panel spacing',12,40,2,'px')}${toggle('focus','Show focus strip')}${toggle('status','Show system status')}</fieldset>
    <fieldset><legend>Map</legend>${range('radius','Map dot size',50,125,5,'%')}</fieldset>
    <fieldset><legend>Panels</legend>${toggle('cards','Filled skill cards')}${select('deckPlace','Skills deck',places)}${select('routinesPlace','Routines',places)}${select('needsPlace','Pipeline backlog',places)}</fieldset>
    <div class="design-actions"><button class="design-primary" id="designExport">Export settings</button><button id="designReset">Reset layout</button></div><p>Settings are local to this browser and address. Export a backup before changing ports or browsers. Dashboard files are unchanged by Reset.</p>`;
  tools.after(panel);
  const toast=document.createElement('div');toast.className='design-toast';toast.hidden=true;toast.setAttribute('role','status');document.body.append(toast);let toastTimer;
  function notify(text){toast.textContent=text;toast.hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>toast.hidden=true,4000)}
  const below=document.createElement('div');below.className='design-below-panels';below.setAttribute('aria-label','Dashboard panels below graph');$('.col.centre').append(below);
  function save(){try{localStorage.setItem(KEY,JSON.stringify({version:4,settings}))}catch{notify('Storage unavailable. Export your layout to keep it.')}}
  function sync(){for(const el of panel.querySelectorAll('[data-key]')){const k=el.dataset.key;if(el.type==='checkbox')el.checked=settings[k];else el.value=settings[k];const out=$('#out-'+k);if(out)out.textContent=(typeof settings[k]==='number'?Math.round(settings[k]*100)/100:settings[k])+el.dataset.unit}}
  function syncHeightControls(){
    const phone=matchMedia('(max-width:760px)').matches,full=$('#os').classList.contains('full');if(full&&panel.open)closeSettings();
    for(const [key,active,hint] of [['phoneHeight',phone,'Used at 760px or narrower.'],['height',!phone,'Used above 760px.']]){
      const input=panel.querySelector('[data-key="'+key+'"]');input.disabled=!active||full;
      let note=input.parentElement.querySelector('.design-height-hint');if(!note){note=document.createElement('small');note.className='design-height-hint';input.after(note)}note.textContent=full?'Exit full screen to change graph height.':hint;
    }
  }
  function scaleMapDots(){const bridge=window.__designBridge;if(!bridge)return;const phone=innerWidth<=760?Math.max(.5,Math.min(.8,$('#core').clientWidth/600)):1;const scale=settings.radius/100*phone;if(radiusBridge!==bridge||scale!==lastRadius){bridge.radius(scale);radiusBridge=bridge;lastRadius=scale}}
  function apply(){
    root.classList.add('design-edited');
    for(const [name,on] of Object.entries({'cards':settings.cards,'hide-focus':!settings.focus,'hide-status':!settings.status}))root.classList.toggle('design-'+name,!!on);
    for(const [name,value] of Object.entries({title:settings.title+'px',secondary:settings.secondary+'px',body:settings.body/100,orb:settings.orb+'px',spacing:settings.spacing+'px','phone-height':settings.phoneHeight+'px'}))root.style.setProperty('--design-'+name,String(value));
    const bridge=window.__designBridge,geometry={left:settings.left/100,right:settings.right/100,height:settings.height},signature=JSON.stringify(geometry);
    if(bridge&&(bridge!==lastBridge||signature!==lastGeometry)){bridge.set(geometry);lastBridge=bridge;lastGeometry=signature}
    scaleMapDots();
    if(layoutHook)layoutHook(settings,true);
    if(innerWidth<=760&&lastPhoneHeight!==settings.phoneHeight)window.dispatchEvent(new Event('resize'));lastPhoneHeight=settings.phoneHeight;sync();syncHeightControls();save();
  }
  function update(patch){
    settings=globalThis.__normalizeLayout(defaults,{...settings,...patch});apply();
  }
  function closeSettings(){panel.close();root.classList.remove('design-settings-open');$('#designOpen').setAttribute('aria-expanded','false');$('#designOpen').focus();window.dispatchEvent(new Event('resize'))}
  $('#designOpen').setAttribute('aria-expanded','false');panel.id='designSettings';$('#designOpen').setAttribute('aria-controls',panel.id);
  $('#designOpen').onclick=()=>{if(panel.open){closeSettings();return}sync();panel.show();root.classList.add('design-settings-open');$('#designOpen').setAttribute('aria-expanded','true');panel.scrollTop=0;$('#designClose').focus();window.dispatchEvent(new Event('resize'))};$('#designClose').onclick=closeSettings;
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&panel.open){e.preventDefault();closeSettings()}});
  // Keep the existing sliders, with compact groups instead of one long form.
  queueMicrotask(()=>{for(const field of panel.querySelectorAll(':scope > fieldset')){const group=document.createElement('details'),summary=document.createElement('summary');summary.textContent=field.querySelector('legend').textContent;group.className='design-setting-group';group.open=summary.textContent==='Layout';field.before(group);group.append(summary,field)}});
  $('#resetLayout').addEventListener('click',e=>{e.stopImmediatePropagation();$('#designReset').click()},true);
  panel.addEventListener('input',e=>{const key=e.target.dataset.key;if(key)update({[key]:e.target.type==='checkbox'?e.target.checked:e.target.type==='range'?Number(e.target.value):e.target.value})});
  const syncHandles=e=>{if(!e.target.closest?.('#resizeLeft,#resizeRight,#resizeHeight'))return;const p=window.__designBridge?.get();if(!p)return;settings.left=p.left*100;settings.right=p.right*100;settings.height=Math.round(p.height);sync();save()};document.addEventListener('pointerup',syncHandles);document.addEventListener('keydown',syncHandles);
  $('#designReset').onclick=()=>{settings=structuredClone(defaults);apply();window.dispatchEvent(new Event('design-reset'));notify('Approved layout restored. Dashboard data is unchanged.')};
  $('#designExport').onclick=()=>{const json=JSON.stringify({version:4,settings},null,2)+'\n',url=URL.createObjectURL(new Blob([json],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download='ai-os-layout.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
  window.addEventListener('design-ready',apply);window.addEventListener('resize',scaleMapDots);window.addEventListener('resize',syncHeightControls);new MutationObserver(syncHeightControls).observe($('#os'),{attributes:true,attributeFilter:['class']});
  window.__designUI={get:()=>({settings,edited:true,state:'idle'}),update,register:hook=>{layoutHook=hook;apply()},apply,notify,renderOrb:()=>{},resetLayoutDefaults:null};apply();
})();
