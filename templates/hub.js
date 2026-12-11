/* Kho Game F2P — tìm kiếm, lọc thể loại, nhãn "Mới"/"Cập nhật", danh sách "Chơi gần đây".
   Dùng chung cho trang chủ, trang thể loại và trang 404. Không cần thư viện ngoài. */
(function () {
  var DAY = 864e5, NEW_DAYS = 21, UPD_DAYS = 14, KEY = 'kgf_recent';
  var cards = [].slice.call(document.querySelectorAll('.card[data-slug]'));
  var now = Date.now();

  // ---- nhãn Mới / Cập nhật (tính theo ngày hiện tại nên không cần build lại) ----
  function age(d) { return d ? (now - new Date(d + 'T00:00:00+07:00').getTime()) / DAY : 1e9; }
  cards.forEach(function (c) {
    var b = c.querySelector('.badge');
    if (!b) return;
    if (age(c.dataset.added) <= NEW_DAYS) { b.textContent = 'MỚI'; b.hidden = false; }
    else if (age(c.dataset.updated) <= UPD_DAYS) { b.textContent = 'VỪA CẬP NHẬT'; b.className = 'badge up'; b.hidden = false; }
  });

  // ---- ghi nhớ game vừa bấm chơi ----
  function getRecent() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-slug]');
    if (!a) return;
    var r = getRecent().filter(function (s) { return s !== a.dataset.slug; });
    r.unshift(a.dataset.slug);
    try { localStorage.setItem(KEY, JSON.stringify(r.slice(0, 6))); } catch (err) {}
  });
  var box = document.getElementById('recent'), list = document.getElementById('rlist');
  if (box && list) {
    getRecent().forEach(function (slug) {
      var c = document.querySelector('#grid .card[data-slug="' + slug + '"]');
      if (!c) return;
      var a = document.createElement('a'), im = c.querySelector('img');
      a.href = c.getAttribute('href'); a.dataset.slug = slug;
      if (c.target) { a.target = c.target; a.rel = 'noopener'; }
      if (im) { var i2 = document.createElement('img'); i2.src = im.currentSrc || im.src; i2.alt = ''; i2.loading = 'lazy'; a.appendChild(i2); }
      a.appendChild(document.createTextNode(c.querySelector('h3').textContent));
      list.appendChild(a);
    });
    if (list.children.length) box.hidden = false;
  }

  // ---- tìm kiếm + lọc thể loại (chỉ trang chủ) ----
  var q = document.getElementById('q');
  if (!q) return;
  var grid = document.getElementById('grid'), soon = grid.querySelector('.soon');
  var cnt = document.getElementById('count'), empty = document.getElementById('empty');
  var chips = [].slice.call(document.querySelectorAll('.chip')), tag = '';
  function norm(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd'); }
  cards.forEach(function (c) { c._s = norm(c.dataset.s); });

  function apply(push) {
    var raw = q.value.trim(), words = norm(raw).split(/\s+/).filter(Boolean), n = 0;
    cards.forEach(function (c) {
      var ok = (!tag || c.dataset.tags.split('|').indexOf(tag) >= 0) &&
        words.every(function (w) { return c._s.indexOf(w) >= 0; });
      c.hidden = !ok; if (ok) n++;
    });
    var filtered = !!(tag || words.length);
    if (soon) soon.hidden = filtered;
    empty.hidden = n > 0;
    cnt.textContent = filtered ? n + ' game' + (tag ? ' thể loại ' + tag : '') + (words.length ? ' khớp “' + raw + '”' : '') : '';
    chips.forEach(function (b) { var on = b.dataset.tag === tag; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
    if (push !== false && window.history && history.replaceState) {
      var u = new URL(location.href);
      raw ? u.searchParams.set('q', raw) : u.searchParams.delete('q');
      tag ? u.searchParams.set('the-loai', tag) : u.searchParams.delete('the-loai');
      history.replaceState(null, '', u.pathname + u.search + u.hash);
    }
  }
  chips.forEach(function (b) { b.addEventListener('click', function () { tag = b.dataset.tag === tag ? '' : b.dataset.tag; apply(); }); });
  q.addEventListener('input', function () { apply(); });
  document.getElementById('clear').addEventListener('click', function () { q.value = ''; tag = ''; apply(); q.focus(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== q && !/INPUT|TEXTAREA/.test((document.activeElement || {}).tagName)) { e.preventDefault(); q.focus(); }
  });
  var p = new URLSearchParams(location.search);
  q.value = p.get('q') || '';
  var t = p.get('the-loai') || '';
  if (chips.some(function (b) { return b.dataset.tag === t; })) tag = t;
  if (q.value || tag) apply(false);
})();
