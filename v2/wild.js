(() => {
  'use strict';
  for (const stage of document.querySelectorAll('[data-wild]')){
    const name=stage.dataset.wild;
    if(name==='log')continue;
    const button=document.querySelector('[data-for="'+name+'"]');
    const subject={guide:'bearded dragon',cover:'featured guide',fish:'betta',log:'animal',dragon:'bearded dragon'}[name];
    const frames=[...stage.querySelectorAll('.shot')];
    const readOnce=name==='guide'||name==='cover';
    let on=true,ended=false,currentIndex=0;
    function label(){
      const word=ended?'Replay':on?'Pause':'Play';
      button.querySelector('span').textContent=word;
      button.setAttribute('aria-label',word+' '+subject+' video');
      button.dataset.state=word;
    }
    const player=portraitPlayer(stage,{
      onPlay(){button.hidden=false;label()},
      onFailure(){button.hidden=true},
      onEnd(){on=false;ended=true;label()},
      onPolicy(still){button.hidden=still}
    });
    label();
    button.onclick=()=>{
      on=!on;
      player.play(currentIndex,on,readOnce,ended);
      ended=false;label()
    };
    player.play(0,true,readOnce);
  }
  const small=[...document.querySelectorAll('.mini video')];
  if(!small.length)return;
  const data=matchMedia('(prefers-reduced-data: reduce)');
  const link=navigator.connection||navigator.mozConnection||navigator.webkitConnection;
  const stop=()=>small.forEach(v=>{v.pause();v.classList.remove('now')});
  function preview(v) {
    if(document.hidden||quiet.matches||data.matches||new URLSearchParams(location.search).has('still')||
      link?.saveData||['slow-2g','2g','3g'].includes(link?.effectiveType)||link?.downlink<1.25)return;
    if(!v.paused)return;
    stop();
    for(const active of document.querySelectorAll('.shot video'))active.pause();
    if(!v.hasAttribute('src'))v.src=v.dataset.clip;
    v.muted=true;v.currentTime=0;
    v.play().catch(()=>v.classList.remove('now'));
  }
  const miniChange=new MutationObserver(()=>portraitFocus.queue());
  for(const v of small){
    miniChange.observe(v,{attributeFilter:['class']});
    const b=v.closest('button');
    b.addEventListener('pointerenter',e=>{if(e.pointerType!=='touch')preview(v)});
    b.addEventListener('focus',()=>{if(b.matches(':focus-visible'))preview(v)});
    b.addEventListener('click',()=>preview(v));
    b.addEventListener('pointerleave',e=>{if(e.pointerType!=='touch'){v.pause();v.classList.remove('now')}});
    b.addEventListener('blur',()=>{v.pause();v.classList.remove('now')});
    v.addEventListener('playing',()=>{if(!v.paused)v.classList.add('now')});
    v.addEventListener('ended',()=>v.classList.remove('now'));
  }
  for(const e of [quiet,data,link])e?.addEventListener?.('change',stop);
  document.addEventListener('visibilitychange',stop);
})();
