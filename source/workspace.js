/* Iteration 4: independent content stacks keep the graph and priorities intact
   while action, progress and review panels use only the space they need. */
(() => {
  'use strict';
  const UI=window.__designUI,$=s=>document.querySelector(s),root=document.documentElement;
  if(!UI)return;
  const initial=UI.get().settings;
  const widgetDefaults={today:{place:'left',order:0,collapsed:false,height:null,visible:true},
    plans:{place:'left',order:0,collapsed:false,height:null,visible:true},
    prep:{place:'right',order:0,collapsed:false,height:null,visible:true},
    waiting:{place:'right',order:1,collapsed:false,height:null,visible:true},
    needs:{place:'right',order:3,collapsed:false,height:null,visible:true},
    deck:{place:'below',order:0,collapsed:false,height:null,visible:true,span:2},
    routines:{place:'below',order:1,collapsed:false,height:null,visible:true,span:2},
    activity:{place:'left',order:3,collapsed:true,height:null,visible:true},
    gate:{place:'left',order:2,collapsed:false,height:null,visible:true},
    pulse:{place:'right',order:2,collapsed:false,height:null,visible:true}
  };
  const defaultPins=['clean-up','import-notes','backup-update'];
  // Keep the owner's typography, graph and primary panel sizing. Only migrate
  // the supporting layout that this review explicitly asks to reorganise.
  const migration=initial.layoutVersion===4?{}:{layoutVersion:4,voicePlace:'clock',chatPlace:'voice',gate:true,focus:initial.focus??true,focusCollapsed:initial.focusCollapsed??false,deckPlace:'below',routinesPlace:'below',needsPlace:'right',runHistory:false,deckStyle:initial.deckStyle||'list',widgets:{...widgetDefaults,...initial.widgets,
    needs:{...widgetDefaults.needs},deck:{...widgetDefaults.deck},
    routines:{...widgetDefaults.routines},activity:{...widgetDefaults.activity},
    gate:{...widgetDefaults.gate},pulse:{...widgetDefaults.pulse}}};
  if(!initial.pinnedSkills)migration.pinnedSkills=defaultPins;
  UI.update(migration,false);
  let arranging=false,skipClick=false,refreshFrame=0;
  const os=$('#os'),left=$('.col.left'),right=$('.col.right'),centre=$('.col.centre'),below=$('.design-below-panels'),clock=$('.w-today');
  const bottom=document.createElement('section');bottom.className='design-bottom-panels';bottom.setAttribute('aria-label','Supporting dashboard panels');$('.grid').after(bottom);
  const bar=$('.bar'),barHome=document.createComment('original system status position');bar.before(barHome);
  const footer=$('.foot'),statusLabel=document.createElement('span');statusLabel.className='design-status-label';statusLabel.textContent='SYSTEM STATUS';bar.prepend(statusLabel);
  const subtitle=$('#subline'),subWrap=document.createElement('div');subWrap.className='design-brand-sub';subtitle.before(subWrap);subWrap.append(subtitle);
  const focusButton=document.createElement('button');focusButton.className='design-focus-switch';focusButton.setAttribute('aria-label','Toggle focus strip');focusButton.onclick=()=>{const s=UI.get().settings;UI.update({focus:true,focusCollapsed:s.focus?!s.focusCollapsed:false})};subWrap.append($('.design-tools'));for(const node of [...$('.focus-kicker').childNodes])if(node.nodeType===3)node.remove();$('.focus-kicker').prepend(focusButton);
  const focusCollapse=document.createElement('button');focusCollapse.className='design-focus-collapse';focusCollapse.onclick=()=>UI.update({focusCollapsed:!UI.get().settings.focusCollapsed});$('.focus-kicker').append(focusCollapse);
  const gate=document.createElement('details');gate.className='design-gate';const gateSummary=document.createElement('summary');gateSummary.textContent='Gate review';gate.append(gateSummary);
  $('.zones').before(gate);for(const selector of ['.zones','#year','.ynote'])gate.append($(selector));
  const gateHome=document.createComment('original gate position');gate.before(gateHome);
  const gatePanel=document.createElement('section');gatePanel.className='w design-gate-panel';gatePanel.innerHTML='<h2>Gate review</h2>';gateHome.after(gatePanel);gatePanel.append(gate);
  const pulse=document.createElement('section');pulse.className='w design-pulse';pulse.innerHTML='<h2>Business Pulse<span class="meta design-pulse-week"></span></h2><div class="quota design-pulse-bars"></div><p class="small design-pulse-note">Waiting for tracker data…</p>';left.append(pulse);
  const plans=document.createElement('section');plans.className='w w-today design-plans';plans.innerHTML='<h2><span class="design-heading-label">Next 14 days</span><span class="meta design-item-count"></span></h2>';
  const plansHome=document.createComment('original next 14 days position'),subHeading=clock.querySelector('.sub');subHeading.before(plansHome);subHeading.hidden=true;
  const next=clock.querySelector('.next'),mail=clock.querySelector('.line');plans.append(next,mail);left.append(plans);
  const daily=document.createElement('div');daily.className='design-daily-progress';daily.innerHTML='<div><span>Today’s routines</span><b></b></div><div class="track"><i></i></div>';clock.append(daily);
  const needsLink=document.createElement('button');needsLink.className='design-needs-link';needsLink.hidden=true;needsLink.onclick=()=>{updateWidget('needs',{visible:true,collapsed:false});$('.w-needs').scrollIntoView({behavior:'smooth',block:'center'})};right.append(needsLink);
  const arrangeButton=document.createElement('button');arrangeButton.id='designArrange';arrangeButton.textContent='Arrange';arrangeButton.setAttribute('aria-pressed','false');$('#designOpen').before(arrangeButton);
  arrangeButton.onclick=()=>{cancelLayoutDrag();arranging=!arranging;moveMenu.hidden=true;root.classList.toggle('design-arranging',arranging);arrangeButton.setAttribute('aria-pressed',String(arranging));arrangeButton.textContent=arranging?'Done':'Arrange';UI.notify(arranging?'Drag panel grips, or click a grip to choose a destination. Resize text with the bottom handle.':'Layout saved in this browser.')};
  window.addEventListener('design-reset',()=>{cancelLayoutDrag();moveMenu.hidden=true;if(arranging)arrangeButton.click()});
  const widgets=new Map();
  const definitions=[['today',clock,'Today'],['plans',plans,'Next 14 days'],['prep',$('.w-prep'),'Next preparation session'],['waiting',$('.w-wait'),'Waiting for an update'],['needs',$('.w-needs'),'Pipeline backlog'],['deck',$('.w-deck'),'Skills deck'],['routines',$('.w-routines'),'Routines'],['activity',$('.w-pulse'),'Activity record'],['gate',gatePanel,'Gate review'],['pulse',pulse,'Business Pulse']];
  const moveMenu=document.createElement('div');moveMenu.className='design-move-menu';moveMenu.hidden=true;moveMenu.setAttribute('role','dialog');moveMenu.setAttribute('aria-label','Move panel');document.body.append(moveMenu);
  const gripSvg='<svg viewBox="0 0 12 18" aria-hidden="true"><circle cx="3" cy="4" r="1.1"/><circle cx="9" cy="4" r="1.1"/><circle cx="3" cy="9" r="1.1"/><circle cx="9" cy="9" r="1.1"/><circle cx="3" cy="14" r="1.1"/><circle cx="9" cy="14" r="1.1"/></svg>';
  function config(key){return {...widgetDefaults[key],...(UI.get().settings.widgets||{})[key]}}
  function updateWidget(key,patch){const s=UI.get().settings,widgets={...s.widgets,[key]:{...config(key),...patch}},changes={widgets};const legacy={deck:'deckPlace',routines:'routinesPlace',needs:'needsPlace'}[key];if(legacy&&patch.place)changes[legacy]=patch.place;if(key==='gate'&&'visible' in patch)changes.gate=patch.visible;UI.update(changes)}
  function openMove(key,anchor){
    moveMenu.replaceChildren();moveMenu.dataset.owner=key;for(const [place,label] of [['left','Left column'],['right','Right column'],['below','Below graph'],['bottom','Bottom panels']]){const b=document.createElement('button');b.textContent='Move to '+label;b.onclick=()=>{placeDragged(key,{place,before:null});moveMenu.hidden=true};moveMenu.append(b)}
    for(const [delta,label] of [[-1,'Move up'],[1,'Move down']]){const b=document.createElement('button');b.textContent=label;const group=[...widgets.keys()].filter(k=>config(k).place===config(key).place&&config(k).visible).sort((a,b)=>config(a).order-config(b).order);b.disabled=group.indexOf(key)+delta<0||group.indexOf(key)+delta>=group.length;b.onclick=()=>{const cfg=config(key),siblings=[...widgets.keys()].filter(k=>config(k).place===cfg.place).sort((a,b)=>config(a).order-config(b).order),i=siblings.indexOf(key),j=i+delta;if(j>=0&&j<siblings.length){const w={...UI.get().settings.widgets};[siblings[i],siblings[j]]=[siblings[j],siblings[i]];siblings.forEach((id,n)=>w[id]={...config(id),order:n});UI.update({widgets:w})}moveMenu.hidden=true};moveMenu.append(b)}
    if(['below','bottom'].includes(config(key).place)){const width=document.createElement('button');width.textContent=config(key).span===2?'Use one column':'Use two columns';width.onclick=()=>{updateWidget(key,{span:config(key).span===2?1:2});moveMenu.hidden=true};moveMenu.append(width)}
    const hide=document.createElement('button');hide.textContent='Hide panel';hide.onclick=()=>{updateWidget(key,{visible:false});moveMenu.hidden=true;UI.notify('Panel hidden. Restore it in Adjust design.')};moveMenu.append(hide);const r=anchor.getBoundingClientRect();moveMenu.style.left=Math.max(10,Math.min(innerWidth-210,r.left))+'px';moveMenu.style.top=Math.max(10,Math.min(innerHeight-320,r.bottom+6))+'px';moveMenu.hidden=false;moveMenu.querySelector('button').focus();
  }
  moveMenu.addEventListener('click',()=>{if(moveMenu.hidden)widgets.get(moveMenu.dataset.owner)?.el.querySelector('.design-grip').focus()});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!moveMenu.hidden){moveMenu.hidden=true;widgets.get(moveMenu.dataset.owner)?.el.querySelector('.design-grip').focus()}});
  document.addEventListener('pointerdown',e=>{if(!moveMenu.hidden&&!moveMenu.contains(e.target)&&!e.target.closest('.design-grip'))moveMenu.hidden=true});
  for(const [key,el,title] of definitions){
    el.classList.add('design-widget');el.dataset.widget=key;
    const heading=el.querySelector('h2');if(!heading.querySelector('.design-heading-label')){const label=document.createElement('span');label.className='design-heading-label';for(const node of [...heading.childNodes])if(!(node.nodeType===1&&node.classList.contains('meta')))label.append(node);heading.prepend(label)}
    const body=document.createElement('div');body.className='design-widget-body';for(const node of [...el.childNodes])if(node!==heading)body.append(node);el.append(body);
    const controls=document.createElement('span');controls.className='design-widget-controls';
    const grip=document.createElement('button');grip.className='design-grip';grip.innerHTML=gripSvg;grip.setAttribute('aria-label','Move '+title);grip.title='Drag, or click to choose a destination';grip.onclick=()=>{if(skipClick){skipClick=false;return}openMove(key,grip)};
    const collapse=document.createElement('button');collapse.className='design-collapse';collapse.textContent='−';collapse.onclick=()=>updateWidget(key,{collapsed:!config(key).collapsed});controls.append(grip,collapse);heading.append(controls);
    const count=document.createElement('span');count.className='design-collapsed-count';heading.append(count);
    const end=document.createElement('div');end.className='design-widget-end';const more=document.createElement('button');more.className='design-show-more';more.textContent='Show all';more.onclick=()=>updateWidget(key,{height:null});
    const resize=document.createElement('div');resize.className='design-text-resize';resize.tabIndex=0;resize.setAttribute('role','separator');resize.setAttribute('aria-label','Resize '+title+' text');resize.setAttribute('aria-orientation','horizontal');resize.setAttribute('aria-valuemin','0');resize.setAttribute('aria-valuemax','1400');resize.title='Drag to reveal more or less text';resize.innerHTML='<i></i>';end.append(more,resize);el.append(end);
    let sizing=null;resize.addEventListener('pointerdown',e=>{if(e.button!==0)return;e.preventDefault();sizing={y:e.clientY,height:body.getBoundingClientRect().height};resize.setPointerCapture(e.pointerId)});
    resize.addEventListener('pointermove',e=>{if(!sizing)return;updateWidget(key,{height:Math.max(60,Math.min(Math.max(60,body.scrollHeight),1400,Math.round(sizing.height+e.clientY-sizing.y)))})});const endSize=()=>sizing=null;resize.addEventListener('pointerup',endSize);resize.addEventListener('pointercancel',endSize);resize.addEventListener('lostpointercapture',endSize);window.addEventListener('pointerup',endSize);
    resize.addEventListener('keydown',e=>{if(!['ArrowUp','ArrowDown','Home','End'].includes(e.key))return;e.preventDefault();updateWidget(key,{height:e.key==='End'?null:e.key==='Home'?60:Math.max(60,Math.min(1400,body.getBoundingClientRect().height+(e.key==='ArrowDown'?30:-30)))})});
    widgets.set(key,{el,body,title,collapse,count,more,resize});new MutationObserver(scheduleRefresh).observe(body,{childList:true,subtree:true});
  }
  function placeDragged(key,target){const order=[...widgets.keys()].filter(k=>k!==key&&config(k).place===target.place).sort((a,b)=>config(a).order-config(b).order);const idx=target.before?order.indexOf(target.before):-1;order.splice(idx<0?order.length:idx,0,key);const w={...UI.get().settings.widgets};order.forEach((k,n)=>w[k]={...config(k),place:target.place,order:n});const patch={widgets:w};const legacy={deck:'deckPlace',routines:'routinesPlace',needs:'needsPlace'}[key];if(legacy)patch[legacy]=target.place;UI.update(patch)}
  const cancelLayoutDrag=globalThis.__installLayoutDrag({UI,widgets,zones:{left,right,below,bottom},config,move:placeDragged,isArranging:()=>arranging});
  const extra=document.createElement('fieldset');extra.innerHTML='<legend>Workspace</legend><label class="design-select">Skill style<select id="designDeckStyle" aria-label="Skill style"><option value="list">Icon rows</option><option value="grid">Square cards</option></select></label><p>Arrange reveals drag grips. A panel’s lower handle controls how much text is visible. Hidden panels can be restored here.</p>';
  for(const [key,w] of widgets){const label=document.createElement('label');label.className='design-toggle';label.textContent='Show '+w.title;const input=document.createElement('input');input.type='checkbox';input.setAttribute('aria-label','Show '+w.title);input.dataset.widgetToggle=key;input.onchange=()=>updateWidget(key,{visible:input.checked});label.append(input);extra.append(label)}$('.design-panel .design-actions').before(extra);
  $('#designDeckStyle').onchange=e=>UI.update({deckStyle:e.target.value});
  // Reset is owned by the settings host and restores its exact approved baseline.
  function scheduleRefresh(){if(refreshFrame)return;refreshFrame=requestAnimationFrame(()=>{refreshFrame=0;refreshWidgets()})}
  function planItemCount(){return [...next.querySelectorAll('li')].filter(li=>li.querySelector('details')||li.classList.contains('gate')).length}
  function refreshWidgets(){for(const [key,w] of widgets){const cfg=config(key);const size=w.body.scrollHeight;w.resize.setAttribute('aria-valuemin','60');w.resize.setAttribute('aria-valuemax',String(Math.max(60,Math.min(1400,size))));w.more.hidden=cfg.height==null||size<=cfg.height+2;w.more.textContent=key==='plans'?'Show all '+planItemCount()+' items':'Show all';w.resize.setAttribute('aria-valuenow',String(Math.round(w.body.getBoundingClientRect().height)));w.resize.setAttribute('aria-valuetext',cfg.height==null?'All content':cfg.height+' pixels, scroll for more');const label=key==='plans'?planItemCount()+' items':key==='needs'?($('.w-needs .big .n')?.textContent||'0')+' overdue':'';w.count.textContent=cfg.collapsed?label:'';w.count.classList.toggle('attention',key==='needs'&&parseInt(label)>0);plans.querySelector('.design-item-count').textContent=planItemCount()+' upcoming';}}
  const sourceDeck=$('#deck');let nativeDeck='',deckMode='native',deckObserver;
  const skillInfo={
    'clean-up':{title:'Clean up',description:'Review detached automation · Mac / Windows',icon:'<path d="M6 14l8-8m-4-1l5 5M6 13l5 5-5 3-3-3z"/>',color:'#f07a2e'},
    'import-notes':{title:'Import & refresh',description:'Read-only Markdown/text index · Manual guide',icon:'<path d="M4 4h16v16H4zM8 8h8M8 12h8"/>',color:'#7fa3cc'},
    'backup-update':{title:'Backup & update',description:'Preserve user data and keep rollback · Manual guide',icon:'<path d="M6 3h12v18H6zM9 8h6M9 12h6"/>',color:'#a874f0'},

  };
  const pins=document.createElement('details');pins.className='design-pin-options';pins.innerHTML='<summary>Choose main skills</summary><p>Pin the actions you use manually. Other skills remain in Maintenance.</p>';
  for(const [name,info] of Object.entries(skillInfo)){const label=document.createElement('label');label.className='design-toggle';label.textContent=info.title;const input=document.createElement('input');input.type='checkbox';input.dataset.pinSkill=name;input.setAttribute('aria-label','Pin '+info.title+' to main deck');input.onchange=()=>{const chosen=new Set(UI.get().settings.pinnedSkills||defaultPins);if(input.checked)chosen.add(name);else chosen.delete(name);UI.update({pinnedSkills:[...chosen]})};label.append(input);pins.append(label)}extra.append(pins);
  function decorateDeck(){
    if(!nativeDeck)return;const chosen=UI.get().settings.pinnedSkills||defaultPins,enhanced=UI.get().edited&&UI.get().settings.cards,signature=enhanced?'enhanced:'+chosen.join(','):'native';if(signature===deckMode)return;
    deckObserver?.disconnect();sourceDeck.innerHTML=nativeDeck;deckMode=signature;
    if(enhanced){const primary=document.createElement('div');primary.className='design-primary-skills';const maintenance=document.createElement('details');maintenance.className='design-maintenance';const summary=document.createElement('summary');summary.textContent='Maintenance · 3 tools';maintenance.append(summary);let tools=0;
      const cards=[...sourceDeck.querySelectorAll('.sk')];for(const card of cards){const name=card.dataset.skill,info=skillInfo[name];if(info){card.querySelector('.n').textContent=info.title;const icon=card.querySelector('.ic');icon.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true">'+info.icon+'</svg>';icon.style.setProperty('--skill-color',info.color);const description=document.createElement('div');description.className='design-skill-description';description.textContent=info.description;card.querySelector('.n').after(description);const button=card.querySelector('.run');button.setAttribute('aria-label',('Open '+info.title+' guide'));button.querySelector('svg').setAttribute('viewBox','0 0 24 24');button.querySelector('path').setAttribute('d','M8 4l10 8-10 8V4Z');card.title=info.description+(name==='calibrate'?' · Uses a model and can update system instructions':'')}
        if(chosen.includes(name))primary.append(card);else{maintenance.append(card);tools++}}
      for(const name of chosen){const card=[...primary.children].find(el=>el.dataset.skill===name);if(card)primary.append(card)}
      summary.textContent='Maintenance · '+tools+' tools';sourceDeck.append(primary);if(tools)sourceDeck.append(maintenance);
    }
    deckObserver?.observe(sourceDeck,{childList:true});
  }
  deckObserver=new MutationObserver(()=>{if(!sourceDeck.querySelector('.design-primary-skills')){nativeDeck=sourceDeck.innerHTML;deckMode='native';decorateDeck()}});deckObserver.observe(sourceDeck,{childList:true});if(sourceDeck.children.length){nativeDeck=sourceDeck.innerHTML;decorateDeck()}
  const originalOrder={left:['activity','needs'],right:['prep','waiting','deck','routines']};
  function layout(s,edited){
    root.classList.toggle('design-workspace',edited);root.classList.toggle('design-skill-list',edited&&s.deckStyle!=='grid');root.classList.toggle('design-skill-grid',edited&&s.deckStyle==='grid');root.classList.toggle('design-focus-compact',edited&&s.focusCollapsed);focusButton.textContent=s.focus&&!s.focusCollapsed?'Focus ▾':'Focus ▸';focusButton.setAttribute('aria-expanded',String(s.focus&&!s.focusCollapsed));focusCollapse.textContent=s.focusCollapsed?'+':'−';focusCollapse.setAttribute('aria-label',(s.focusCollapsed?'Expand':'Collapse')+' focus strip');focusCollapse.setAttribute('aria-expanded',String(!s.focusCollapsed));
    gate.hidden=false;gate.open=true;subHeading.hidden=edited;bottom.hidden=!edited;daily.hidden=!edited;pulse.hidden=!edited;runHistory.open=edited?!!s.runHistory:true;
    if(edited){plans.hidden=false;if(!next.closest('.design-widget-body')||next.closest('.design-widget-body')!==widgets.get('plans').body)widgets.get('plans').body.prepend(next);widgets.get('plans').body.append(mail);footer.before(bar);
      for(const [place,parent] of [['left',left],['right',right],['below',below],['bottom',bottom]]){const entries=[...widgets.entries()].filter(([key])=>({deck:s.deckPlace,routines:s.routinesPlace,needs:s.needsPlace}[key]||config(key).place)===place).sort(([a],[b])=>config(a).order-config(b).order);const ordered=entries.map(([,w])=>w.el),current=[...parent.children].filter(el=>ordered.includes(el));if(ordered.some((el,i)=>el.parentElement!==parent||current[i]!==el))for(const el of ordered)parent.append(el)}
      if(needsLink.parentElement!==right||right.lastElementChild!==needsLink)right.append(needsLink);
    }
    for(const [key,w] of widgets){const cfg=config(key);if(edited)w.el.hidden=!cfg.visible;else if(!['plans','pulse'].includes(key))w.el.hidden=false;w.el.dataset.clockFirst=String(key==='today'&&cfg.place==='left'&&cfg.order===0);w.el.style.order=String(({left:10,right:100,below:200,bottom:300}[cfg.place]||10)+cfg.order);w.el.classList.toggle('design-widget-collapsed',edited&&cfg.collapsed);w.el.classList.toggle('design-widget-wide',edited&&cfg.span===2);w.body.style.height='';w.body.style.maxHeight=edited&&cfg.height!=null?cfg.height+'px':'';w.body.style.overflow=edited&&cfg.height!=null?'auto':'';w.collapse.textContent=cfg.collapsed?'+':'−';w.collapse.setAttribute('aria-label',(cfg.collapsed?'Expand ':'Collapse ')+w.title);w.collapse.setAttribute('aria-expanded',String(!cfg.collapsed));const checkbox=extra.querySelector('[data-widget-toggle="'+key+'"]');if(checkbox)checkbox.checked=cfg.visible}
    $('#designDeckStyle').value=s.deckStyle||'list';for(const input of pins.querySelectorAll('[data-pin-skill]'))input.checked=(s.pinnedSkills||defaultPins).includes(input.dataset.pinSkill);decorateDeck();scheduleRefresh();updateNeedsLink();
  }
  function updateNeedsLink(){const n=Number($('.w-needs .big .n')?.textContent)||0;needsLink.hidden=!UI.get().edited||!n||config('needs').place==='right';needsLink.textContent='Needs review · '+n+' overdue';}
  new MutationObserver(updateNeedsLink).observe($('.w-needs .big'),{childList:true,subtree:true});
  const routineSource=$('#rt'),routineColumns=document.createElement('div');routineColumns.className='design-routine-columns';routineSource.before(routineColumns);
  const routineMeter=document.createElement('div');routineMeter.className='design-routine-progress track';routineSource.before(routineMeter);routineMeter.innerHTML='<i></i>';
  const runHistory=document.createElement('details');runHistory.className='design-run-history';const historySummary=document.createElement('summary');historySummary.textContent='Recent run log';runHistory.append(historySummary);const runFeed=$('#feed'),runFooter=$('.rt-foot');runFeed.before(runHistory);runHistory.append(runFeed,runFooter);
  runHistory.addEventListener('toggle',()=>{const current=UI.get();if(current.edited&&!!current.settings.runHistory!==runHistory.open)UI.update({runHistory:runHistory.open});scheduleRefresh()});
  function splitRoutines(){const rows=[...routineSource.querySelectorAll('tbody tr')],groups=[rows.slice(0,Math.ceil(rows.length/2)),rows.slice(Math.ceil(rows.length/2))];routineColumns.replaceChildren();for(const group of groups){const table=document.createElement('table');table.className='rt';table.append(routineSource.querySelector('thead').cloneNode(true));const body=document.createElement('tbody');group.forEach(row=>body.append(row.cloneNode(true)));table.append(body);routineColumns.append(table)}scheduleRefresh();}
  new MutationObserver(splitRoutines).observe(routineSource.querySelector('tbody'),{childList:true});splitRoutines();
  function meter(track,value,total,label,available=true){const pct=total?Math.min(100,Math.max(0,100*value/total)):0;track.querySelector('i').style.width=available?pct+'%':'0%';track.setAttribute('role','progressbar');track.setAttribute('aria-label',label);track.setAttribute('aria-valuemin','0');track.setAttribute('aria-valuemax',String(total||100));if(available)track.setAttribute('aria-valuenow',String(value));else track.removeAttribute('aria-valuenow');track.setAttribute('aria-valuetext',available?value+' of '+total:'Awaiting current entries');}
  const onPanels=e=>{
    const P=e.detail,pu=P.snapshot?.pulse,rs=P.runs?.routines||[],fired=rs.filter(r=>r.fired_today).length;
    daily.querySelector('b').textContent=rs.length?fired+' / '+rs.length:'Not connected';meter(daily.querySelector('.track'),fired,rs.length,'Today’s routines fired');meter(routineMeter,fired,rs.length,'Today’s routines fired');
    const bars=pulse.querySelector('.design-pulse-bars');bars.replaceChildren();pulse.querySelector('.design-pulse-week').textContent=pu?.week_from?'week '+pu.week_from.slice(5).split('-').reverse().join('.'):'No snapshot';
    const available=!!(pu?.last_row&&pu.last_row.date>=pu.week_from),labels={invites:'Invites',posts:'Posts',apps:'Applications',video:'Video'};
    for(const [key,pair] of Object.entries(pu?.quotas||{})){const [value,total]=pair,row=document.createElement('div');row.className='q'+(available?'':' design-metric-unknown');const name=document.createElement('span');name.className='k';name.textContent=labels[key]||key;const track=document.createElement('span');track.className='track';track.innerHTML='<i></i>';meter(track,value,total,name.textContent,available);const count=document.createElement('span');count.className='v';count.textContent=(available?value:'—')+' / '+(total??'—');row.append(name,track,count);bars.append(row)}
    pulse.querySelector('.design-pulse-note').textContent=available?'Logged activity against weekly targets.':pu?'Awaiting this week’s entries. Last entry '+(pu.last_row?.date||'unavailable')+'.':'Tracker snapshot unavailable.';
    if(!pu)bars.textContent='Connect your activity tracker to show progress.';
    scheduleRefresh();
  };
  window.addEventListener('design-panels',onPanels);if(window.__designPanelData)onPanels({detail:window.__designPanelData});
  UI.register(layout);
})();

/* These cards open packaged workflows. They never run shell commands. */
document.getElementById('deck').addEventListener('click',event=>{
  const button=event.target.closest('.run');if(!button||button.disabled)return;
  const guide=button.closest('.sk')?.dataset.skill;
  const routes={'clean-up':'cleanup','import-notes':'import','backup-update':'update'};
  if(routes[guide])window.location.assign('/guides/'+routes[guide]+'.html');
});
