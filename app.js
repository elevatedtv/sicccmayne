{
  const grid = document.getElementById('grid');
  const status = document.getElementById('status');
  const countEl = document.getElementById('count');
  const more = document.getElementById('more');
  const btnAgain = document.getElementById('btn-again');
  const orderBtns = [...document.querySelectorAll('[data-order]')];
  const BATCH = 24;

  let all = [];      // every GIF from gifs.json
  let list = [];     // GIFs in the current order
  let shown = 0;     // how many are on the page now
  let cols = [];     // column elements
  let heights = [];  // column heights (in "width units")
  let order = 'newest';

  const store = {
    get(k){ try { return localStorage.getItem(k); } catch { return null; } },
    set(k,v){ try { localStorage.setItem(k,v); } catch {} }
  };

  function shuffle(a){
    a = a.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function colCount(){
    const w = grid.clientWidth || window.innerWidth;
    if (w < 480) return 2;
    if (w < 820) return 3;
    if (w < 1200) return 4;
    return 5;
  }

  function resetColumns(){
    grid.textContent = '';
    const n = colCount();
    cols = []; heights = [];
    for (let i = 0; i < n; i++) {
      const c = document.createElement('div');
      c.className = 'col';
      grid.appendChild(c);
      cols.push(c); heights.push(0);
    }
  }

  function addTile(item, index){
    // Put each GIF in the shortest column, so the wall stays even.
    let k = 0;
    for (let i = 1; i < heights.length; i++) if (heights[i] < heights[k]) k = i;
    const ratio = (item.h || 1) / (item.w || 1);
    heights[k] += ratio + 0.05;

    const b = document.createElement('a');
    b.href = item.page || item.file;
    b.className = 'tile';
    b.dataset.t = item.title || '';
    b.dataset.i = index;
    b.style.aspectRatio = (item.w || 1) + ' / ' + (item.h || 1);
    const img = document.createElement('img');
    img.loading = 'lazy';
    img.decoding = 'async';
    img.alt = item.alt || item.title || 'GIF';
    img.width = item.w || 1; img.height = item.h || 1;
    img.addEventListener('load', () => img.classList.add('in'));
    img.src = item.file;
    b.appendChild(img);
    cols[k].appendChild(b);
  }

  function showMore(){
    const end = Math.min(shown + BATCH, list.length);
    for (let i = shown; i < end; i++) addTile(list[i], i);
    shown = end;
    status.textContent = shown < list.length ? 'Loading more…' : (list.length ? 'That is all of them. For now.' : 'No GIFs yet.');
  }

  function render(){
    resetColumns();
    shown = 0;
    showMore();
    countEl.textContent = list.length + (list.length === 1 ? ' GIF' : ' GIFs');
  }

  function setOrder(o, again){
    order = o === 'newest' ? 'newest' : 'shuffle';
    if (again) store.set('sicc-order-2', order);  // only a click is a choice
    orderBtns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.order === order)));
    btnAgain.hidden = order !== 'shuffle';
    list = order === 'newest'
      ? all.slice().sort((a, b) => String(b.added).localeCompare(String(a.added)))
      : shuffle(all);
    render();
    if (again) window.scrollTo({ top: grid.getBoundingClientRect().top + window.scrollY - 80, behavior: 'smooth' });
  }

  orderBtns.forEach(b => b.addEventListener('click', () => setOrder(b.dataset.order, true)));
  btnAgain.addEventListener('click', () => setOrder('shuffle', true));

  const io = new IntersectionObserver(es => {
    if (es.some(e => e.isIntersecting) && shown < list.length) showMore();
  }, { rootMargin: '800px' });
  io.observe(more);

  let lastCols = 0;
  const ro = new ResizeObserver(() => {
    const n = colCount();
    if (lastCols && n !== lastCols) {
      const keep = shown;
      resetColumns(); shown = 0;
      for (let i = 0; i < keep; i++) addTile(list[i], i);
      shown = keep;
    }
    lastCols = n;
  });
  ro.observe(grid);

  // Big view
  const box = document.getElementById('box');
  const boxImg = document.getElementById('box-img');
  const boxTitle = document.getElementById('box-title');
  const boxCap = document.getElementById('box-cap');
  const boxDate = document.getElementById('box-date');
  const boxOpen = document.getElementById('box-open');
  const boxCopy = document.getElementById('box-copy');
  let cur = 0;

  function fmtDate(s){
    const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(s || '');
    const d = m ? new Date(+m[1], m[2] - 1, +m[3]) : new Date(s);
    return isNaN(d) ? '' : 'added ' + d.toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' });
  }
  function openBox(i){
    if (!list.length) return;
    cur = (i + list.length) % list.length;
    const it = list[cur];
    boxImg.src = it.file;
    boxImg.alt = it.alt || it.title || 'GIF';
    boxTitle.textContent = it.title || '';
    boxCap.textContent = it.caption || '';
    boxCap.hidden = !it.caption;
    boxDate.textContent = fmtDate(it.added);
    boxDate.dateTime = it.added || '';
    boxOpen.href = it.file;
    boxCopy.textContent = 'Copy link';
    if (!box.open) box.showModal();
  }
  grid.addEventListener('click', e => {
    const t = e.target.closest('.tile');
    if (!t || e.ctrlKey || e.metaKey || e.shiftKey) return;  // let the browser open a new tab
    e.preventDefault();
    openBox(+t.dataset.i);
  });
  document.getElementById('box-close').addEventListener('click', () => box.close());
  document.getElementById('box-prev').addEventListener('click', () => openBox(cur - 1));
  document.getElementById('box-next').addEventListener('click', () => openBox(cur + 1));
  box.addEventListener('click', e => { if (e.target === box) box.close(); });
  box.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft') openBox(cur - 1);
    if (e.key === 'ArrowRight') openBox(cur + 1);
  });
  boxCopy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(new URL(list[cur].page || list[cur].file, location.href).href);
      boxCopy.textContent = 'Copied';
    } catch { boxCopy.textContent = 'Copy failed'; }
  });

  // Order from the link (#newest or #shuffle), then the last choice, then newest.
  const fromHash = location.hash.slice(1);
  const start = (fromHash === 'newest' || fromHash === 'shuffle') ? fromHash : (store.get('sicc-order-2') || 'newest');

  fetch('gifs.json', { cache: 'no-cache' })
    .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(data => { all = Array.isArray(data) ? data.filter(d => d && typeof d.file === 'string') : []; setOrder(start); })
    .catch(() => { status.textContent = 'Could not load the GIF list (gifs.json).'; });
}
