// 모바일 메뉴
(function(){
  var t=document.querySelector('.nav-toggle'),n=document.querySelector('.nav');
  if(t&&n){t.addEventListener('click',function(){var o=n.classList.toggle('open');t.setAttribute('aria-expanded',o)})}
})();

// 사진이 아직 없을 때 자리 표시
document.querySelectorAll('img[data-photo]').forEach(function(img){
  img.addEventListener('error',function(){
    var d=document.createElement('div');d.className='missing';d.textContent='사진 준비 중';
    if(img.className)d.className+=' '+img.className;
    img.replaceWith(d);
  },{once:true});
});

// 사진 크게 보기
(function(){
  var imgs=document.querySelectorAll('.article figure img');
  if(!imgs.length||!window.HTMLDialogElement)return;
  var dlg=document.createElement('dialog');dlg.className='lightbox';
  dlg.innerHTML='<button type="button">닫기</button><img alt="">';
  document.body.appendChild(dlg);
  var big=dlg.querySelector('img');
  dlg.querySelector('button').onclick=function(){dlg.close()};
  dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.close()});
  imgs.forEach(function(i){i.addEventListener('click',function(){big.src=i.src;big.alt=i.alt;dlg.showModal()})});
})();

// 소식 필터
(function(){
  var bar=document.querySelector('.filters');if(!bar)return;
  var items=document.querySelectorAll('.post-list li, .albums .album');
  bar.addEventListener('click',function(e){
    var b=e.target.closest('button');if(!b)return;
    bar.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});
    var f=b.dataset.filter;
    items.forEach(function(li){li.hidden=!(f==='all'||li.dataset.year===f||li.dataset.cat===f)});
  });
})();

// 첫 화면 슬라이드
(function(){
  var slides=document.querySelectorAll('[data-slide]');if(slides.length<2)return;
  var dots=document.querySelectorAll('.hero .dots button'),pause=document.querySelector('.hero .pause');
  var i=0,timer=null,reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function show(n){
    slides[i].classList.remove('is-on');slides[i].setAttribute('aria-hidden','true');
    slides[i].querySelectorAll('a').forEach(function(a){a.tabIndex=-1});dots[i].removeAttribute('aria-current');
    i=(n+slides.length)%slides.length;
    var s=slides[i],im=s.querySelector('img[loading=lazy]');if(im)im.loading='eager';
    s.classList.add('is-on');s.removeAttribute('aria-hidden');s.querySelectorAll('a').forEach(function(a){a.tabIndex=0});
    dots[i].setAttribute('aria-current','true');
  }
  function play(){timer=setInterval(function(){show(i+1)},6500);pause.textContent='멈춤';pause.setAttribute('aria-label','자동 넘김 멈추기')}
  function stop(){clearInterval(timer);timer=null;pause.textContent='재생';pause.setAttribute('aria-label','자동 넘김 다시 시작')}
  dots.forEach(function(d){d.addEventListener('click',function(){show(+d.dataset.go);if(timer){stop();play()}})});
  pause.addEventListener('click',function(){timer?stop():play()});
  if(reduce)stop();else play();
})();
