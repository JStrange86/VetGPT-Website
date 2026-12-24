/* Shared controller for the three weekly photo examples. */
(() => {
'use strict';
const movie=document.querySelector('#film'),clip=movie.querySelector('video'),playDemo=document.querySelector('.watchDemo'),chapterButtons=[...movie.querySelectorAll('.jumps button')];
const parts=[
["Dachshund · 18 months","Up 1.4 lb since June.","His saved weights show the change. The photo shows how he stands today."],
["Orange tabby · 2 months","Five days after adoption.","His age and adoption date help shape the questions for his first vet visit."],
["Dachshund · 16 years","A clearer view this week.","In this side view, her coat looks much the same as it did in March."]
];
const sources=['From his record','From his adoption date','From her weekly photos'];
const excerpts=[
 ['','1.4 lb weight gain',' since June.'],
 ['kitten photographed at ','5 days post-adoption',''],
 ['Coat quality ','holds steady','']
];
const observation = movie.querySelector('.observation');
const meter = movie.querySelector('.progress-key');
const words = movie.querySelector('#filmCopy');
let part = -1, restart = false;
function syncPart(n) {
  if (n === part) return;
  part = n;
  // One DOM swap keeps the source and excerpt together at full contrast.
  const source = document.createElement('span');
  source.className = 'excerpt-source';
  source.textContent = sources[n];
  const excerpt = document.createElement('span');
  excerpt.className = 'extract';
  const [before,focus,after] = excerpts[n];
  const important = document.createElement('b');
  important.textContent = focus;
  excerpt.append(before, important, after);
  observation.replaceChildren(source, excerpt);
  chapterButtons.forEach((button,i) => button.setAttribute('aria-pressed',i === n));
  [...words.children].forEach((el,i) => el.textContent = parts[n][i]);
  movie.dataset.part = n;
  if (!quiet.matches && !paused) {
    important.animate([{backgroundSize:'0% 100%'},{backgroundSize:'100% 100%'}],
      {duration:360,easing:'ease-out'});
  }
}

const photos = Array.from(movie.querySelectorAll('[data-photo]'));
const poster = movie.querySelector('.pet-poster');
const photoStatus = movie.querySelector('.photo-status');
const toggle = movie.querySelector('.photo-toggle');
const connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
const lowData = matchMedia('(prefers-reduced-data: reduce)');
const duration = 4000;
const stallTime = 3000;
let mode = 'closed', paused = true, tick = 0, elapsed = 0;
let clockId = 0, stallId = 0, generation = 0;
let videoFailed = false;
const canFollowFrames = typeof clip.requestVideoFrameCallback === 'function';
let videoFrame;

function preferPhotos() {
  if (quiet.matches || lowData.matches || videoFailed) return true;
  if (!connection) return false;
  const rate = connection.downlink;
  // Fresh Chrome profiles can estimate about 1.6 Mbps even on fast local links.
  // Respect the slow tiers and clear low-rate signals. Catch actual stalls below.
  const slowTier = ['slow-2g', '2g', '3g'].includes(connection.effectiveType);
  const rateLimit = connection.effectiveType === '4g' ? 1.25 : 4;
  return connection.saveData || slowTier || (Number.isFinite(rate) && rate >= 0 && rate < rateLimit);
}
function resetClock() {
  if (videoFrame !== undefined) {
    clip.cancelVideoFrameCallback(videoFrame);
    videoFrame = undefined;
  }
  cancelAnimationFrame(clockId);
  clearTimeout(stallId);
  tick = 0;
}
function progress(fraction) {
  meter.style.transform = 'scaleX(' + (quiet.matches ? 0 : fraction) + ')';
}
function releaseVideo() {
  if (!clip.hasAttribute('src')) return;
  clip.pause();
  clip.removeAttribute('src');
  clip.load();
}
function correctMode(target) {
  return movie.open && mode === target;
}
function setMode(next) {
  resetClock();
  generation++;
  movie.dataset.mode = mode = next;
  clip.hidden = next !== 'video';
  toggle.hidden = next === 'closed';
  poster.hidden = photoStatus.hidden = true;
  photos.forEach(img => { img.hidden = true; });
  if (next !== 'video') releaseVideo();
  part = -1;
  progress(0);
}

// When paused, load just the selected still. During playback prepare one ahead.
function requestPhoto(n) {
  const img = photos[n];
  if (!img.hasAttribute('src')) img.src = '/v2/photos/' + img.dataset.photo + '.webp';
  return img;
}
function renderPhoto() {
  const img = photos[part];
  const loaded = img.complete && img.naturalWidth > 0;
  const failed = img.complete && !loaded;
  photos.forEach(photo => { photo.hidden = photo !== img || !loaded; });
  poster.hidden = part !== 0 || loaded;
  if (!poster.hidden && !poster.hasAttribute('src')) poster.src = (document.querySelector('.print img').getAttribute('src')||document.querySelector('.print img').dataset.load);
  photoStatus.hidden = loaded || !poster.hidden;
  photoStatus.textContent = photoStatus.hidden ? '' : failed ? 'Photo unavailable. You can still read the excerpt below.' : 'Loading photo...';
  if (!paused && img.complete) requestPhoto((part + 1) % photos.length);
}
function drawPosition() {
  const fraction = elapsed / duration;
  photos[part].style.transform = quiet.matches ? 'none' : 'scale(' + (1 + .045 * fraction) + ')';
  progress(fraction);
}
function choosePhoto(n) {
  elapsed = tick = 0;
  requestPhoto(n);
  syncPart(n);
  renderPhoto();
  drawPosition();
}
function advance(now) {
  if (!correctMode('photos') || paused) return;
  if (!document.hidden && photos[part].complete) {
    if (tick) elapsed = Math.min(duration, elapsed + now - tick);
    if (elapsed >= duration && photos[(part + 1) % photos.length].complete) {
      choosePhoto((part + 1) % photos.length);
    } else drawPosition();
    tick = now;
  } else tick = 0;
  clockId = requestAnimationFrame(advance);
}
function displayPlayback(value) {
  paused = value;
  const action = paused ? 'Play' : 'Pause';
  toggle.dataset.paused = String(paused);
  toggle.querySelector('.toggle-word').textContent = action;
  toggle.setAttribute('aria-label', action + (mode === 'video' ? ' video' : ' slideshow'));
}
function pausePhotos(value) {
  displayPlayback(value);
  resetClock();
  if (!paused) {
    renderPhoto();
    clockId = requestAnimationFrame(advance);
  }
}
function showPhotos(n, hold) {
  const hadFocus = document.activeElement === clip;
  setMode('photos');
  paused = hold;
  choosePhoto(n);
  pausePhotos(hold);
  if (hadFocus) toggle.focus({preventScroll:true});
}
photos.forEach((img, n) => {
  const done = () => {
    if (correctMode('photos') && part === n) renderPhoto();
  };
  img.addEventListener('load', done);
  img.addEventListener('error', done);
});
function togglePlayback() {
  if (correctMode('photos')) return pausePhotos(!paused);
  if (!correctMode('video')) return;
  if (clip.paused) {
    startVideo();
  } else {
    generation++;
    clip.pause();
    resetClock();
    displayPlayback(true);
  }
}
toggle.addEventListener('click', togglePlayback);
clip.addEventListener('click', togglePlayback);
document.addEventListener('visibilitychange', () => { tick = 0; });

// Browsers without a network estimate can still recover from slow or failed playback.
function videoFallback() {
  if (!correctMode('video')) return;
  videoFailed = true;
  showPhotos(Math.max(0, part), quiet.matches || paused);
}
function watchForStall() {
  if (!correctMode('video') || clip.paused) return;
  clearTimeout(stallId);
  const start = clip.currentTime;
  stallId = setTimeout(() => {
    if (correctMode('video') && !clip.paused && !document.hidden
        && Math.abs(clip.currentTime - start) < .12) videoFallback();
  }, stallTime);
}
// Select chapters from the timestamp of the frame being presented.
// A timer can lag a cut even when the soundless MP4 plays smoothly.
function syncVideo(time) {
  if (!correctMode('video')) return;
  syncPart(time >= 8 ? 2 : time >= 4 ? 1 : 0);
  progress((time % 4) / 4);
}
function followFrame(now, frame) {
  videoFrame = undefined;
  if (!correctMode('video') || clip.paused) return;
  if (!clip.seeking) syncVideo(frame.mediaTime);
  videoFrame = clip.requestVideoFrameCallback(followFrame);
}
function followClock() {
  if (!correctMode('video') || clip.paused) return;
  syncVideo(clip.currentTime);
  clockId = requestAnimationFrame(followClock);
}
function playAt(n, hold = false) {
  if (!clip.hasAttribute('src')) {
    clip.poster = (document.querySelector('.print img').getAttribute('src')||document.querySelector('.print img').dataset.load);
    clip.src = '/v2/hero-loop.mp4';
  }
  displayPlayback(hold);
  clip.currentTime = n * 4;
  syncPart(n);
  progress(0);
  if (!hold) startVideo();
}
function startVideo() {
  const attempt = ++generation;
  displayPlayback(false);
  clip.play().catch(error => {
    if (attempt !== generation || !correctMode('video')) return;
    if (error.name !== 'AbortError' || !clip.paused) videoFallback();
  });
  watchForStall();
}
clip.addEventListener('playing', () => {
  if (!correctMode('video') || clip.paused) return;
  displayPlayback(false);
  resetClock();
  if (canFollowFrames) videoFrame = clip.requestVideoFrameCallback(followFrame);
  else followClock();
});
clip.addEventListener('waiting', watchForStall);
clip.addEventListener('pause', () => {
  if (correctMode('video') && clip.paused) {
    resetClock();
    displayPlayback(true);
  }
});
clip.addEventListener('error', () => { if (clip.error) videoFallback(); });
clip.addEventListener('seeked', () => {
  if (clip.paused || !canFollowFrames) syncVideo(clip.currentTime);
});
document.addEventListener('visibilitychange', () => {
  if (!document.hidden && clip.readyState < 3) watchForStall();
});

function adapt() {
  if (!movie.open) return;
  if (correctMode('video') && preferPhotos()) showPhotos(Math.max(0, part), quiet.matches || clip.paused);
  else if (correctMode('photos') && quiet.matches) {
    pausePhotos(true);
    drawPosition();
  }
}
quiet.addEventListener('change', adapt);
lowData.addEventListener('change', adapt);
connection?.addEventListener?.('change', adapt);

function openDemo(choice) {
  if (movie.open) return;
  restart = enabled;
  setAuto(false);
  movie.showModal();
  movie.scrollTop = 0;
  if (choice === '#photos' || choice === '#slideshow' || preferPhotos()) {
    showPhotos(0, quiet.matches || choice === '#photos');
  } else {
    setMode('video');
    playAt(0);
  }
}
for (const entry of [playDemo,document.querySelector('.weekplay'),document.querySelector('.print')]) {
  entry.addEventListener('click', () => openDemo());
}
chapterButtons.forEach((button, n) => button.addEventListener('click', () => {
  if (mode === 'photos') choosePhoto(n);
  else if (mode === 'video') playAt(n, paused);
}));
movie.querySelector('.dismiss').addEventListener('click', () => movie.close());
movie.addEventListener('click', event => { if (event.target === movie) movie.close(); });
const demoLinks = ['#demo', '#photos', '#slideshow'];
movie.addEventListener('close', () => {
  if (movie.open) return;
  setMode('closed');
  if (restart && !player.limited()) setAuto(true);
  if (demoLinks.includes(location.hash)) {
    try { history.replaceState(null, '', location.pathname + location.search); } catch {}
  }
});
function destination() {
  if (demoLinks.includes(location.hash)) openDemo(location.hash);
  if (location.hash === '#compare-plans') comparison.open = true;
}
addEventListener('hashchange', destination);
destination();


})();
