/* 클린앵커 홈페이지 동작. 다른 도구 없이 이 파일 하나로 움직입니다. */
(function () {
  'use strict';
  var root = document.documentElement;
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  function save(k, v) { try { localStorage[k] = v; } catch (e) { /* 저장이 막힌 브라우저 */ } }
  function still() { return root.classList.contains('still'); }

  /* 글자 크기 */
  function paintSize() {
    var big = root.classList.contains('big');
    $$('[data-size]').forEach(function (b) { b.setAttribute('aria-pressed', String((b.dataset.size === 'b') === big)); });
  }
  $$('[data-size]').forEach(function (b) {
    b.addEventListener('click', function () {
      root.classList.toggle('big', b.dataset.size === 'b');
      save('caBig', b.dataset.size === 'b' ? '1' : '0');
      paintSize(); fitNav();
    });
  });
  paintSize();

  /* 메뉴 */
  var nav = $('#nav'), burger = $('.burger'), sub = $('.has-sub button');
  function openNav(on) {
    nav.classList.toggle('open', on);
    burger.setAttribute('aria-expanded', String(on));
    $('span', burger).textContent = on ? '닫기' : '메뉴';
  }
  function fitNav() {
    var narrow = window.innerWidth < (root.classList.contains('big') ? 1260 : 1090);
    root.classList.toggle('nav-m', narrow);
    /* 내용 옆에 빈자리가 있을 때만 떠 있는 단추를 보인다 */
    var rem = parseFloat(getComputedStyle(root).fontSize);
    root.classList.toggle('roomy', (root.clientWidth - 68 * rem) / 2 >= 5.3 * rem);
    if (!narrow) openNav(false);
  }
  fitNav();
  window.addEventListener('resize', fitNav);
  burger.addEventListener('click', function () { openNav(!nav.classList.contains('open')); });
  sub.addEventListener('click', function () { sub.setAttribute('aria-expanded', String(sub.getAttribute('aria-expanded') !== 'true')); });
  document.addEventListener('click', function (e) {
    if (!e.target.closest('.has-sub')) sub.setAttribute('aria-expanded', 'false');
    if (!e.target.closest('.hd')) openNav(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (sub.getAttribute('aria-expanded') === 'true') { sub.setAttribute('aria-expanded', 'false'); sub.focus(); }
    if (nav.classList.contains('open')) { openNav(false); burger.focus(); }
  });

  /* 떠 있는 문의 단추는 조금 내려온 뒤에 보인다 */
  function onScroll() { root.classList.toggle('scrolled', window.scrollY > 500); }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* 짧은 반복 영상: 화면에 보일 때만 불러와 재생한다 */
  var clips = $$('.clip video');
  var save_data = navigator.connection && navigator.connection.saveData;
  function sync(v) {
    if (v._in && !still() && !save_data) {
      if (!v.getAttribute('src')) v.src = v.dataset.src;
      var p = v.play();
      if (p) p.then(function () { v.classList.add('on'); }, function () { /* 자동 재생이 막히면 사진이 그대로 보인다 */ });
    } else if (!v.paused) { v.pause(); }
  }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { e.target._in = e.isIntersecting; sync(e.target); });
    }, { rootMargin: '120px 0px' });
    clips.forEach(function (v) { v.muted = true; io.observe(v); });

    /* 닻이 보이면 한 번 흔들린다 */
    var sw = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('swing'); sw.unobserve(e.target); } });
    }, { threshold: 0.8 });
    $$('.chain-a').forEach(function (a) { sw.observe(a); });
  }

  /* 움직임 멈추기 */
  function paintMotion() {
    $$('[data-motion]').forEach(function (b) {
      $('use', b).setAttribute('href', still() ? '#i-play' : '#i-pause');
      $('span', b).textContent = still() ? '다시 움직이기' : '움직임 멈추기';
    });
  }
  $$('[data-motion]').forEach(function (b) {
    b.addEventListener('click', function () {
      root.classList.toggle('still');
      save('caStill', still() ? '1' : '0');
      $$('.mq').forEach(function (m) { m.classList.remove('hold'); m.scrollLeft = 0; });
      paintMotion(); clips.forEach(sync);
    });
  });
  paintMotion();
  /* 손가락을 대면 흐르던 사진이 그 자리에 멈추고, 그 뒤로는 손으로 밀어서 본다 */
  $$('.mq').forEach(function (m) {
    m.addEventListener('touchstart', function () {
      if (still() || m.classList.contains('hold')) return;
      var x = new DOMMatrixReadOnly(getComputedStyle($('.mq-t', m)).transform).m41;
      m.classList.add('hold');
      m.scrollLeft = -x;
    }, { passive: true });
  });

  /* 전·후 비교 손잡이 */
  $$('[data-cmp]').forEach(function (c) {
    var r = $('input', c), touched = false, down = false;
    function set(p) { p = Math.max(0, Math.min(100, p)); c.style.setProperty('--p', p); r.value = Math.round(p); }
    function at(e) { var b = c.getBoundingClientRect(); return (e.clientX - b.left) / b.width * 100; }
    r.addEventListener('input', function () { touched = true; c.style.setProperty('--p', r.value); });
    c.addEventListener('pointerdown', function (e) {
      if (e.button) return;
      touched = down = true;
      if (e.pointerType === 'mouse') { c.setPointerCapture(e.pointerId); set(at(e)); e.preventDefault(); }
    });
    c.addEventListener('pointermove', function (e) { if (down) { if (!c.hasPointerCapture(e.pointerId)) c.setPointerCapture(e.pointerId); set(at(e)); } });
    c.addEventListener('pointerup', function (e) { if (down) set(at(e)); down = false; });
    c.addEventListener('pointercancel', function () { down = false; });
    /* 처음 보일 때 손잡이가 한 번 좌우로 움직여 쓰는 법을 알려 준다 */
    if (!('IntersectionObserver' in window)) return;
    var once = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return;
      once.disconnect();
      if (still()) return;
      var t0 = performance.now();
      requestAnimationFrame(function step(t) {
        if (touched) return;
        var k = (t - t0) / 2200;
        if (k >= 1) { set(50); return; }
        set(50 + Math.sin(k * Math.PI * 2) * 16 * (1 - k * 0.4));
        requestAnimationFrame(step);
      });
    }, { threshold: 0.6 });
    once.observe(c);
  });
  $$('[data-tabs]').forEach(function (t) {
    var box = t.nextElementSibling;
    t.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      $$('button', t).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      $$('[data-panel]', box).forEach(function (p) { p.hidden = p.dataset.panel !== b.dataset.tab; });
    });
  });

  /* 눌러서 보는 영상 */
  $$('[data-film]').forEach(function (f) {
    var v = $('video', f), go = $('.film-play', f), box = $('.film-v', f);
    function play() {
      $$('[data-film] video').forEach(function (o) { if (o !== v) o.pause(); });
      go.hidden = true; v.controls = true;
      var p = v.play();
      if (p) p.catch(function () { /* 브라우저가 막으면 조절 단추로 직접 재생한다 */ });
    }
    go.addEventListener('click', function () { play(); v.focus({ preventScroll: true }); });
    v.addEventListener('ended', function () { v.controls = false; go.hidden = false; go.classList.add('again'); $('span', go).textContent = '다시 보기'; });
    $$('.film-l button', f).forEach(function (b) {
      b.addEventListener('click', function () {
        $$('.film-l button', f).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        box.style.setProperty('--ar', b.dataset.ar);
        v.poster = b.dataset.src + '.webp'; v.src = b.dataset.src + '.mp4';
        v.setAttribute('aria-label', $('strong', b).textContent);
        play();
        var top = box.getBoundingClientRect().top, bar = $('.hd').offsetHeight;
        if (top < bar || top > window.innerHeight * 0.6) window.scrollTo({ top: window.scrollY + top - bar - 16, behavior: still() ? 'auto' : 'smooth' });
      });
    });
  });

  /* 현장 사례 고르기 */
  var list = $('[data-cases]');
  if (list) {
    var STEP = 12, cards = $$('.case', list), fil = $('[data-filter]'), more = $('[data-more]'), cnt = $('[data-count]');
    var key = '', shown = STEP;
    var show = function () {
      var hit = cards.filter(function (c) { return !key || c.dataset.svc === key; });
      cards.forEach(function (c) { c.hidden = true; });
      hit.slice(0, shown).forEach(function (c) { c.hidden = false; });
      var left = Math.max(0, hit.length - shown);
      more.hidden = !left;
      more.textContent = '사례 더 보기 (' + left + '곳 남음)';
      cnt.textContent = '모두 ' + hit.length + '곳 가운데 ' + Math.min(shown, hit.length) + '곳을 보고 있습니다.';
      $$('button', fil).forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.f === key)); });
      try { sessionStorage.caCases = JSON.stringify([key, shown]); } catch (e) { /* 저장이 막힌 브라우저 */ }
    };
    var fromHash = function () {
      var h = location.hash.slice(1);
      return $$('button', fil).some(function (b) { return b.dataset.f === h; }) ? h : '';
    };
    key = fromHash();
    /* 뒤로 가기로 돌아오면 보던 만큼 그대로 펼쳐 둔다 */
    try {
      var old = JSON.parse(sessionStorage.caCases || 'null'), nv = performance.getEntriesByType('navigation')[0];
      if (old && nv && nv.type === 'back_forward' && old[0] === key) shown = old[1];
    } catch (e) { /* 무시 */ }
    fil.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      key = b.dataset.f; shown = STEP;
      history.replaceState(null, '', key ? '#' + key : location.pathname + location.search);
      show();
    });
    more.addEventListener('click', function () {
      var from = shown;
      shown += STEP; show();
      var next = cards.filter(function (c) { return !c.hidden; })[from];
      if (next) next.focus({ preventScroll: true });
    });
    window.addEventListener('hashchange', function () { key = fromHash(); shown = STEP; show(); });
    show();
  }

  /* 견적 신청서: 적은 내용을 보낼 글로 만들어 준다 (서버로 보내지 않는다) */
  var form = $('[data-form]');
  if (form) {
    var out = $('[data-out]'), pre = $('[data-text]'), tip = $('[data-tip]');
    var sms = $('[data-sms]'), mail = $('[data-mail]'), copy = $('[data-copy]'), kakao = $('[data-kakao]');
    var num = sms.getAttribute('href'), to = mail.getAttribute('href');
    var q = new URLSearchParams(location.search).get('s');
    if (q) $$('input[name=svc]', form).forEach(function (i) { if (i.dataset.k === q) i.checked = true; });
    var err = function (k, on, el) {
      $('[data-err=' + k + ']', form).hidden = !on;
      if (el) { if (on) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid'); }
      return on;
    };
    var picked = function (n) { return $$('input[name=' + n + ']:checked', form).map(function (i) { return i.value; }).join(', '); };
    var copyText = function () {
      var t = pre.textContent;
      if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(t);
      return new Promise(function (ok, no) {
        var a = document.createElement('textarea');
        a.value = t; a.style.position = 'fixed'; a.style.opacity = '0';
        document.body.appendChild(a); a.select();
        var done = document.execCommand('copy'); a.remove();
        if (done) ok(); else no();
      });
    };
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var area = form.area, tel = form.tel, digits = tel.value.replace(/\D/g, '');
      var a = err('svc', !picked('svc'));
      var b = err('area', !area.value.trim(), area);
      var c = err('tel', !!tel.value.trim() && (digits.length < 9 || digits.length > 11), tel);
      if (a || b || c) {
        out.hidden = true;
        var bad = a ? form.svc[0] : b ? area : tel;
        bad.focus({ preventScroll: true });
        bad.closest('fieldset,.fld').scrollIntoView({ block: 'center', behavior: still() ? 'auto' : 'smooth' });
        return;
      }
      var rows = [['필요한 청소', picked('svc')], ['장소', picked('place')], ['지역', area.value.trim()], ['희망 시기', picked('when')],
        ['하고 싶은 말씀', form.memo.value.trim()], ['성함', form.elements['name'].value.trim()], ['연락처', tel.value.trim()]];
      var text = '[클린앵커 견적 문의]\n' + rows.filter(function (r) { return r[1]; }).map(function (r) { return r[0] + ': ' + r[1]; }).join('\n');
      pre.textContent = text;
      var ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
      sms.href = num + (ios ? '&' : '?') + 'body=' + encodeURIComponent(text);
      mail.href = to + '?subject=' + encodeURIComponent('[견적 문의] ' + picked('svc') + ' / ' + area.value.trim()) + '&body=' + encodeURIComponent(text.replace(/\n/g, '\r\n'));
      var phone = matchMedia('(pointer:coarse)').matches;
      tip.textContent = phone ? '문자 창이 열리면 사진을 함께 붙여 보내 주세요. 보내기 단추는 직접 누르셔야 합니다.'
        : '컴퓨터에서는 문자 창이 열리지 않을 수 있습니다. 글을 복사해 카카오톡이나 이메일로 보내 주세요.';
      $('span', copy).textContent = '글 복사하기';
      out.hidden = false;
      out.focus({ preventScroll: true });
      out.scrollIntoView({ block: 'nearest', behavior: still() ? 'auto' : 'smooth' });
    });
    copy.addEventListener('click', function () {
      copyText().then(function () { $('span', copy).textContent = '복사했습니다'; tip.textContent = '카카오톡이나 문자 창에 붙여 넣어 보내 주세요.'; },
        function () { tip.textContent = '복사가 막혀 있습니다. 위 글을 길게 눌러 직접 복사해 주세요.'; });
    });
    kakao.addEventListener('click', function () {
      copyText().then(function () { tip.textContent = '글을 복사했습니다. 카카오톡 채팅창에 붙여 넣어 보내 주세요.'; },
        function () { tip.textContent = '복사가 막혀 있습니다. 위 글을 길게 눌러 직접 복사해 주세요.'; });
    });
    $$('input[name=svc]', form).forEach(function (i) { i.addEventListener('change', function () { if (picked('svc')) err('svc', false); }); });
    form.area.addEventListener('input', function () { if (form.area.value.trim()) err('area', false, form.area); });
    form.tel.addEventListener('input', function () { err('tel', false, form.tel); });
  }
})();
