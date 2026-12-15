/* 점토 3D 모션: 히어로 기울기·시차 + 스크롤 등장 */
(function(){
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;
  // 1) 히어로 판 기울기·타일 시차 (마우스 있는 기기만)
  if (matchMedia('(hover: hover)').matches) {
    document.querySelectorAll('.hero').forEach(function(h){
      var art = h.querySelector('.art'); if (!art) return;
      var raf = 0;
      h.addEventListener('mousemove', function(e){
        var r = h.getBoundingClientRect();
        var x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        cancelAnimationFrame(raf);
        raf = requestAnimationFrame(function(){
          art.style.setProperty('--ry', (x * 18 - 4).toFixed(2) + 'deg');
          art.style.setProperty('--rx', (-y * 14 + 4).toFixed(2) + 'deg');
          h.style.setProperty('--mx', (x * 2).toFixed(3));
          h.style.setProperty('--my', (y * 2).toFixed(3));
        });
      });
      h.addEventListener('mouseleave', function(){
        art.style.removeProperty('--ry'); art.style.removeProperty('--rx');
        h.style.removeProperty('--mx'); h.style.removeProperty('--my');
      });
    });
  }
  // 2) 스크롤 등장 — 자동 점검 브라우저(navigator.webdriver)에서는 숨기지 않는다
  if (navigator.webdriver || !('IntersectionObserver' in window)) return;
  var sel = '.step,.card,.howto-card,.fl,.quiz details,.del,.lec,.cflow,.box';
  var io = new IntersectionObserver(function(es){
    es.forEach(function(en){
      if (!en.isIntersecting) return;
      var el = en.target; io.unobserve(el);
      var sib = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
      el.style.animationDelay = Math.min(sib, 5) * 70 + 'ms';
      el.classList.remove('clay-pre'); el.classList.add('clay-in');
      el.addEventListener('animationend', function f(){ el.classList.remove('clay-in'); el.style.animationDelay=''; el.removeEventListener('animationend', f); });
    });
  }, {threshold: .12, rootMargin: '0px 0px -40px 0px'});
  document.querySelectorAll(sel).forEach(function(el){
    var r = el.getBoundingClientRect();
    if (r.top < innerHeight && r.bottom > 0 && el.offsetParent) return; // 처음 화면에 보이는 것은 그대로
    el.classList.add('clay-pre'); io.observe(el);
  });
})();
