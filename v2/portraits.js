const portraitFocus=(()=>{
  const stages=[];
  let chosen=null,frame=0;
  function check(){
    frame=0;
    let max=0,winner=null;
    if(!document.hidden&&!document.querySelector('dialog[open],.mini video.now')){
      for(const item of stages){
        if(!item.eligible())continue;
        const r=item.stage.getBoundingClientRect();
        const visible=Math.max(0,Math.min(innerHeight,r.bottom)-Math.max(0,r.top));
        if(visible>max){max=visible;winner=item.stage}
      }
    }
    if(chosen===winner)return;
    chosen=winner;
    for(const item of stages)if(item.stage!==chosen)item.sync();
    for(const item of stages)if(item.stage===chosen)item.sync();
  }
  function queue(){if(!frame)frame=requestAnimationFrame(check)}
  for (const event of ['scroll','resize','pageshow'])window.addEventListener(event,queue,{passive:true});
  document.addEventListener('visibilitychange',queue);
  return {add(item){stages.push(item);queue()},has:stage=>stage===chosen,queue};
})();
/* A still is always available. Only the active animal may start a movie. */
function portraitPlayer(stage, options={}) {
  const data=matchMedia('(prefers-reduced-data: reduce)');
  const connection=navigator.connection||navigator.mozConnection||navigator.webkitConnection;
  const explicitStill=new URLSearchParams(location.search).has('still');
  const failed=new WeakSet(), prepared=new WeakSet();
  const nodes=[...stage.querySelectorAll('.shot')];
  let selected=0,requested=false,single=false,inside=false,closed=false;
  function limited(){
    const n=connection;
    return explicitStill||quiet.matches||data.matches||!!(n&&(n.saveData||
      ['slow-2g','2g','3g'].includes(n.effectiveType)||
      (Number.isFinite(n.downlink)&&n.downlink>=0&&n.downlink<(n.effectiveType==='4g'?1.25:4))));
  }
  function allowed(){
    return portraitFocus.has(stage)&&requested&&!closed&&inside&&!document.hidden&&!limited()&&
      !document.querySelector('dialog[open]')&&!head.classList.contains('open');
  }
  function sync() {
    portraitFocus.queue();const ok=allowed();
    nodes.forEach((node,i)=>{
      const video=node.querySelector('video');
      if(!ok||i!==selected||failed.has(video)){
        if(!video.paused)video.pause();
        if(limited()||failed.has(video))video.classList.remove('ready');
        return;
      }
      if(!prepared.has(video)){
        prepared.add(video);
        video.muted=true;
        video.addEventListener('playing',()=>{
          if(!allowed()||selected!==i){video.pause();return}
          video.classList.add('ready');
          options.onPlay?.();
        });
        video.addEventListener('error',()=>{failed.add(video);video.classList.remove('ready');options.onFailure?.()});
        video.addEventListener('ended',()=>{if(selected===i){requested=false;portraitFocus.queue();options.onEnd?.()}});
        const narrow=matchMedia('(max-width:800px)').matches;
        video.src=(narrow?'/v2/mobile/':'/v2/')+video.dataset.file;
      }
      video.loop=!single;
      if(video.paused)video.play().catch(e=>{
        if(e.name!=='AbortError'&&selected===i){
          video.classList.remove('ready');options.onFailure?.();
        }
      });
    });
  }
  function play(index,run,once=false,restart=false) {
    const changed=selected!==index;
    if(changed){
      const old=nodes[selected].querySelector('video');
      old.pause();
      setTimeout(()=>{if(nodes[selected].querySelector('video')!==old)old.classList.remove('ready')},580);
    }
    selected=index;requested=!!run;single=once;
    const next=nodes[index].querySelector('video');
    if(changed||restart){
      next.classList.remove('ready');
      if(next.readyState>=1)next.currentTime=0;
    }
    sync();
  }
  portraitFocus.add({stage,sync,eligible:()=>inside&&!closed&&requested});
  const ui=new MutationObserver(sync);
  ui.observe(head,{attributeFilter:['class']});
  document.querySelectorAll('dialog').forEach(d=>ui.observe(d,{attributeFilter:['open']}));
  if('IntersectionObserver' in window){
    // A lower feature waits until it occupies the reading area.
    const feature=stage.classList.contains('pan');
    let observer;
    function watch(){
      observer?.disconnect();
      const fraction=feature?Math.min(.8,.44*innerHeight/Math.max(1,stage.clientHeight)):.18;
      observer=new IntersectionObserver(entries=>{
        const entry=entries[entries.length-1];
        inside=entry.isIntersecting&&entry.intersectionRatio>=fraction;
        sync();
      },{threshold:[0,fraction]});
      observer.observe(stage);
    }
    watch();
    if(feature)window.addEventListener('resize',watch);
  }else inside=true;
  document.addEventListener('visibilitychange',sync);
  window.addEventListener('pagehide',()=>{closed=true;sync()});
  window.addEventListener('pageshow',()=>{closed=false;sync()});
  for(const target of [quiet,connection,data])target?.addEventListener?.('change',()=>{sync();options.onPolicy?.(limited())});
  return {play,limited};
}

// Keep the eyes, chin and bill in the space between the copy and the example.
function fitPortraits(stage,card,buttons) {
 const media=matchMedia('(max-width:800px)');
 const images=[...stage.querySelectorAll('.shot:not(.dog)')];
 function measure(){
   if(!media.matches){for(const frame of images)frame.classList.remove('fitted','bleed');return}
   const w=stage.clientWidth,h=stage.clientHeight;
   const available=h-card.offsetHeight-parseFloat(getComputedStyle(card).bottom);
   const controls=buttons.getBoundingClientRect().right;
   if(!w||available<=0)return;
   for(const frame of images){
     const cat=frame.classList.contains('cat'),bird=frame.classList.contains('bird');
     const side=Math.min(w*1.16,available/(cat?.695:bird?.655:.635));
     const shift=cat?.214:bird?.302:.30;
     const center=Math.min(w*.63,Math.max(w*(cat?.545:.57), controls+side*shift+13));
     const left=center-side/2;
     frame.style.setProperty('--side',side+'px');
     frame.style.setProperty('--left',left+'px');
     frame.classList.add('fitted');
     frame.classList.toggle('bleed',left+side>w+1);
   }
 }
 const ro=new ResizeObserver(measure);
 for(const el of [stage,card,buttons])ro.observe(el);
 window.addEventListener('resize',measure);
 measure();
}
