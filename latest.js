/* 林前基督教音乐 / 家庭教育 · 首页「最新信息」信息流：拉取 latest.json 渲染 */
(function () {
  var KIND_LABEL = { book: "新书", lecture: "讲座", album: "专辑", song: "歌曲" };
  function esc(s) {
    return (s || "").replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function row(it) {
    var tag = it.kind
      ? '<span class="lf-tag kind-' + it.kind + '">' + (KIND_LABEL[it.kind] || it.kind) + "</span>"
      : "";
    var sub = it.title_original ? esc(it.title_original) : (it.summary || "").slice(0, 70);
    return (
      '<a class="latest-row" href="' + esc(it.url) + '" target="_blank" rel="noopener">' +
      '<span class="lf-date">' + esc(it.published) + "</span>" +
      tag +
      '<span class="lf-main"><span class="lf-title">' + esc(it.title) + "</span>" +
      (sub ? '<span class="lf-sub">' + sub + "</span>" : "") +
      "</span>" +
      '<span class="lf-src">' + esc(it.source) + "</span></a>"
    );
  }
  function render(items) {
    var el = document.getElementById("latest-feed");
    if (!el) return;
    if (!items || !items.length) {
      el.innerHTML = '<p class="latest-empty">暂无新信息，每日自动采集更新。</p>';
      return;
    }
    el.innerHTML = items.slice(0, 12).map(row).join("");
  }
  fetch("latest.json")
    .then(function (r) { return r.json(); })
    .then(function (d) { render(d.items); })
    .catch(function () { render([]); });
})();
