(function () {
  const A = window.ARTISTS || [];
  const view = document.getElementById('view');
  const searchEl = document.getElementById('search');
  const esc = s => (s == null ? '' : String(s));

  function avatarHTML(a, cls) {
    if (a.avatar) return `<img src="${esc(a.avatar)}" alt="${esc(a.name)}">`;
    return `<span class="${cls}">${esc((a.name || '?').charAt(0))}</span>`;
  }
  function card(a) {
    const rb = a.rank != null ? `<span class="rb">${a.rank}</span>` : '';
    return `<a class="card" href="#/a/${a.rank}" data-rank="${a.rank}">
      <div class="ava">${avatarHTML(a, 'ph')}${rb}</div>
      <div class="nm">${esc(a.name)}</div>
      <div class="gn">${esc(a.genre)}</div>
    </a>`;
  }
  function section(title, list) {
    if (!list.length) return '';
    return `<section><h2 class="st">${title}</h2><div class="grid">${list.map(card).join('')}</div></section>`;
  }
  function home(q) {
    if (q) {
      const t = q.toLowerCase();
      const list = A.filter(a => (a.name + ' ' + a.genre + ' ' + a.region + ' ' + a.affiliation).toLowerCase().includes(t));
      return `<section><h2 class="st">搜索结果 · ${list.length}</h2><div class="grid">${list.length ? list.map(card).join('') : '<p class="empty">没有匹配的音乐人</p>'}</div></section>`;
    }
    const top = A.filter(a => a.rank >= 1 && a.rank <= 10);
    const mid = A.filter(a => a.rank >= 11 && a.rank <= 50);
    const rest = A.filter(a => a.rank >= 51 && a.rank <= 100);
    return section('🏆 前十强 · Top 10', top)
         + section('🎵 中坚力量 · 11–50', mid)
         + section('🌟 更多音乐人 · 51–100', rest);
  }
  function metaItem(k, v) { return v ? `<div class="m"><div class="k">${k}</div><div class="v">${esc(v)}</div></div>` : ''; }
  function detail(rank) {
    const a = A.find(x => x.rank === rank);
    if (!a) return '<p class="empty">未找到该音乐人</p>';
    const albums = a.albums.length ? `<div class="albums">${a.albums.map(x => `<div class="album" data-album="${esc(x)}">《${esc(x)}》</div>`).join('')}</div><div class="album-songs" id="albumSongs" hidden></div>` : '<p class="empty">暂无专辑资料</p>';
    const songs = a.songs.length ? `<ul class="songs">${a.songs.map(x => `<li class="song">${esc(x)}</li>`).join('')}</ul>` : '<p class="empty">暂无歌曲资料</p>';
    const rec = a.recommend ? ` · 推荐指数 ${esc(a.recommend)}` : '';
    const src = a.url ? `<div class="src">资料来源：<a href="${esc(a.url)}" target="_blank" rel="noopener">${esc(a.url)}</a></div>` : '';
    return `<div class="detail">
      <a class="back" href="#">&larr; 返回榜单</a>
      <div class="d-head">
        <div class="d-ava">${avatarHTML(a, 'ph')}</div>
        <div>
          <div class="d-title"><h1>${esc(a.name)}</h1><span class="d-rank">No.${esc(a.rank)}</span></div>
          <div class="d-genre">${esc(a.genre) || '流派未详'}${rec}</div>
        </div>
      </div>
      <div class="meta">
        ${metaItem('地区', a.region)}
        ${metaItem('信仰派别', a.affiliation)}
        ${metaItem('创建时间', a.created)}
        ${metaItem('专辑数', a.albumCount)}
        ${metaItem('诗歌数', a.hymnCount)}
      </div>
      <div class="block"><h2>简介</h2><div class="intro">${esc(a.intro) || '暂无简介'}</div></div>
      <div class="block"><h2>专辑（${a.albums.length}）</h2>${albums}</div>
      <div class="block"><h2>代表歌曲（${a.songs.length}）</h2>${songs}</div>
      ${src}
    </div>`;
  }
  function renderDetail(rank) {
    view.innerHTML = detail(rank);
    view.className = 'detail-page';
    window.scrollTo(0, 0);
  }
  function renderHome() {
    view.className = '';
    view.innerHTML = home(searchEl.value.trim());
  }
  function router() {
    const m = location.hash.match(/^#\/a\/(\d+)$/);
    if (m) renderDetail(parseInt(m[1], 10));
    else renderHome();
  }
  view.addEventListener('click', e => {
    const card = e.target.closest('a.card');
    if (card) {
      e.preventDefault();
      const r = parseInt(card.dataset.rank, 10);
      renderDetail(r);
      if (location.hash !== '#/a/' + r) location.hash = '#/a/' + r;
      return;
    }
    const back = e.target.closest('a.back');
    if (back) {
      e.preventDefault();
      if (location.hash !== '') location.hash = '';
      else renderHome();
      return;
    }
    const al = e.target.closest('.album');
    if (al) {
      const mh = location.hash.match(/#\/a\/(\d+)/);
      const a2 = mh && A.find(x => x.rank === +mh[1]);
      if (!a2) return;
      const name = al.dataset.album;
      const panel = document.getElementById('albumSongs');
      if (panel && panel.dataset.name === name && !panel.hidden) {
        panel.hidden = true; panel.dataset.name = '';
        document.querySelectorAll('.album').forEach(x => x.classList.remove('on'));
        return;
      }
      const list = a2.songs.length ? a2.songs.map(s => `<li class="song">${esc(s)}</li>`).join('') : '<p class="empty">暂无相关歌曲</p>';
      panel.hidden = false;
      panel.dataset.name = name;
      panel.innerHTML = `<div class="as-head">《${esc(name)}》· 相关歌曲</div><ul class="songs">${list}</ul>`;
      document.querySelectorAll('.album').forEach(x => x.classList.toggle('on', x.dataset.album === name));
      panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  });
  searchEl.addEventListener('input', () => { if (!location.hash) renderHome(); });
  window.addEventListener('hashchange', router);
  router();
  document.addEventListener('click', e => {
    const s = e.target.closest('.song');
    if (s) s.classList.toggle('on');
  });
})();
