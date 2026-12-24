(() => {
  const area=catalog.querySelector('.habitat');
  const frames=[...area.querySelectorAll('.shot')];
  const pick=catalog.querySelector('.species');
  const button=catalog.querySelector('[data-for="log"]');
  const bar=catalog.querySelector('.log-timeline');
  const fill=bar.firstElementChild;
  const live=catalog.querySelector('.info');
  const order=options.map((_,i)=>i);
  const duration=8000;
  let current=order[0],inView=false,revision=0,mode='auto';
  let loading=false,limit=false,pausedByFocus=false,hover=false;
  const blocked=()=>pausedByFocus||hover||!!document.querySelector('dialog[open]');
  catalog.querySelector('.pick').before(button);
  const clock=fill.animate([{transform:'scaleX(0)'},{transform:'scaleX(1)'}],
                            {duration,fill:'both'});
  clock.pause();
  const player=portraitPlayer(area,{
    onPlay:render,
    onPolicy:applyPolicy,
    onEnd:()=>{if(mode==='hold')render()},
    onFailure:render
  });
  function render(){
    const cycling=mode==='auto'&&!limit;
    button.hidden=limit;
    bar.hidden=limit;
    const label=cycling?'Pause':'Resume';
    button.querySelector('span').textContent=label;
    button.setAttribute('aria-label',label+' animal rotation');
    button.dataset.state=cycling?'Pause':'Play';
    bar.style.visibility=cycling?'visible':'hidden';
    live.setAttribute('aria-live',cycling?'off':'polite');
    if(cycling&&inView&&!document.hidden&&!head.classList.contains('open')&&!blocked()&&!loading){
      if(clock.playState!=='running')clock.play();
    }else clock.pause();
  }
  function applyPolicy(still){
    limit=still;
    if(still){clock.pause();clock.currentTime=0}
    render();
  }
  function switchPet(i,manual=false){
    const id=++revision;
    if(manual&&mode!=='paused')mode='hold';
    loading=true;
    clock.pause();clock.currentTime=0;
    render();
    const image=frames[i].querySelector('img');
    image.loading='eager';
    if(!image.hasAttribute('src'))image.src=image.dataset.src;
    const update=()=>{
      if(id!==revision)return;
      current=i;
      showLog(i);
      frames.forEach((f,n)=>f.classList.toggle('on',n===i));
      player.play(i,mode!=='paused',mode==='hold',true);
      loading=false;
      render();
    };
    const app=new Image();
    app.src=collection[i].log;
    Promise.all([image,app].map(img=>!img.decode||img.complete?Promise.resolve():img.decode().catch(()=>{}))).then(update);
  }
  clock.onfinish=()=>{
    if(mode==='auto'&&!limit&&inView&&!document.hidden&&!blocked())
      switchPet(order[(order.indexOf(current)+1)%order.length]);
  };
  for(const [i,option] of options.entries()){
    option.addEventListener('click',()=>switchPet(i,true));
  }
  const interested=e=>e&&catalog.contains(e);
  catalog.addEventListener('focusin',e=>{pausedByFocus=interested(e.target)&&e.target.matches(':focus-visible');render()});
  catalog.addEventListener('focusout',e=>{if(!interested(e.relatedTarget)){pausedByFocus=false;render()}});
  for(const block of [live,catalog.querySelector('.show-log')]){
    block.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'){hover=true;render()}});
    block.addEventListener('pointerleave',()=>{hover=false;render()});
  }
  const modal=document.querySelector('.preview-chat');
  new MutationObserver(render).observe(modal,{attributeFilter:['open']});
  button.addEventListener('click',()=>{
    pausedByFocus=false;
    if(mode==='auto'){
      mode='paused';
      player.play(current,false);
    }else{
      const held=mode==='hold';
      mode='auto';
      if(held)clock.currentTime=0;
      player.play(current,true,false,held);
    }
    render();
  });
  document.addEventListener('visibilitychange',render);
  new MutationObserver(render).observe(head,{attributeFilter:['class']});
  const visibility=new IntersectionObserver(entries=>{
    const entry=entries[entries.length-1];
    inView=entry.isIntersecting&&entry.intersectionRatio>=.35;
    render();
  },{threshold:[0,.35,.5]});
  visibility.observe(catalog);
  applyPolicy(player.limited());
  player.play(current,true);
})();
