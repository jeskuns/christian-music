/* 林前基督教音乐 / 家庭教育 · 首页「最新信息」块：拉取 latest.json 渲染 */
(function () {
  var KIND_LABEL = { book: "新书", lecture: "讲座", album: "专辑", song: "歌曲" };
  function esc(s) {
    return (s || "").replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function card(it) {
    var img = it.image
      ? '<a class="latest-cover" href="' + it.url + '" target="_blank" rel="noopener"><img src="' +
        esc(it.image) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.style.display=\'none\'"></a>'
      : "";
    var tag = it.kind
      ? '<span class="latest-tag kind-' + it.kind + '">' + (KIND_LABEL[it.kind] || it.kind) + "</span>"
      : "";
    var text = it.content || it.summary || "";
    if (text.length > 200) text = text.slice(0, 200) + "…";
    return (
      '<article class="latest-card kind-' + it.kind + '">' + img +
      '<div class="latest-body">' +
      '<div class="latest-meta">' + tag +
      '<span class="latest-src">' + esc(it.source) + "</span>" +
      '<span class="latest-date">' + esc(it.published) + "</span></div>" +
      '<h3><a href="' + it.url + '" target="_blank" rel="noopener">' + esc(it.title) + "</a></h3>" +
      (it.title_original ? '<div class="latest-orig">' + esc(it.title_original) + "</div>" : "") +
      (text ? '<p class="latest-text">' + esc(text) + "</p>" : "") +
      '<a class="latest-more" href="' + it.url + '" target="_blank" rel="noopener">查看详情 →</a>' +
      "</div></article>"
    );
  }
  function render(items) {
    var el = document.getElementById("latest-feed");
    if (!el) return;
    if (!items || !items.length) {
      el.innerHTML = '<p class="latest-empty">暂无新信息，每日自动采集更新。</p>';
      return;
    }
    el.innerHTML = items.slice(0, 8).map(card).join("");
  }
  fetch("latest.json")
    .then(function (r) { return r.json(); })
    .then(function (d) { render(d.items); })
    .catch(function () { render([]); });
})();
