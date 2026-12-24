(() => {
  'use strict';
  // Prototype links use the local download layout. Production owns attribution and redirects.
  const incoming=new URLSearchParams(location.search);
  for(const a of document.querySelectorAll('a[data-placement]')){
    const dest=new URL(a.href);
    for(const field of ['ref','utm_source','utm_campaign','utm_medium','utm_content','utm_term']){
      if(incoming.get(field))dest.searchParams.set(field,incoming.get(field));
    }
    if(incoming.get('noredirect')==='1')dest.searchParams.set('noredirect','1');
    a.setAttribute('href','/download/'+dest.search);
  }
  const dialog=document.querySelector('.preview-chat');
  if(dialog){
    const log=document.querySelector('.show-log'),guide=document.querySelector('.sample-open');
    const open=(image,title,caption)=>{
      const full=dialog.querySelector('img');
      full.src=image.src;full.alt=image.alt;
      dialog.querySelector('#view-title').textContent=title;
      dialog.querySelector('p').textContent=caption;
      dialog.showModal();dialog.scrollTop=0;
    };
    if(log||guide){
      dialog.querySelector('.dial').onclick=()=>dialog.close();
      dialog.addEventListener('click',e=>{if(e.target===dialog&&e.target.getBoundingClientRect().left>e.clientX)dialog.close()});
      dialog.addEventListener('click',e=>{if(e.target===dialog){
        const r=dialog.getBoundingClientRect();
        if(e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
      }});
    }
    if(log)log.onclick=()=>open(log.querySelector('img'),document.querySelector('#logs h3').textContent,'A sample record in VetGPT. These entries describe one pet.');
    if(guide)guide.onclick=()=>open(guide.querySelector('img'),'Feeding log','An example from a bearded dragon’s record.');
    const zoom=document.createElement('button');
    zoom.type='button';zoom.className='toggle-zoom';zoom.textContent='Zoom in';
    dialog.querySelector('.dial').before(zoom);
    dialog.addEventListener('click',e=>{
      if(e.target!==zoom)return;
      e.stopImmediatePropagation();
      const big=dialog.classList.toggle('zoomed');
      zoom.innerText=big?'Zoom out':'Zoom in';
      dialog.scrollLeft=big?(dialog.scrollWidth-dialog.clientWidth)/2:0;
    },true);
    dialog.addEventListener('close',()=>{dialog.classList.remove('zoomed');zoom.innerText='Zoom in';dialog.scrollLeft=0});
  }
})();
(() => {
  const images=[...document.querySelectorAll('img[data-load]')];
  function load(img){img.loading='eager';img.src=img.dataset.load;delete img.dataset.load}
  if(!('IntersectionObserver' in window)){images.forEach(load);return}
  const observer=new IntersectionObserver(entries=>{
    for(const e of entries)if(e.isIntersecting){observer.unobserve(e.target);load(e.target)}
  },{rootMargin:'240px 0px'});
  images.forEach(img=>observer.observe(img));
})();
