// 「中西方发展脉络」—— 西方与华人敬拜音乐各自的来路，以及它们的相遇
// 图片来自 Wikimedia Commons（公共领域 / CC0 / CC BY-SA），版权归原作者所有
window.EASTWEST = (function () {
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  // 西方脉络
  const west = [
    {
      t: "希伯来圣诗", y: "公元前 10 世纪起", img: "images/history/01-psalms.jpg",
      body: "诗篇本就是以色列的「诗歌本」：圣殿中有诗班、乐器与编定的礼仪诗章，会堂里则诵念吟唱。基督教承接这套传统，把「用诗章、颂词、灵歌彼此对说」写进信仰生活。"
    },
    {
      t: "早期教会咏唱", y: "公元 2 – 5 世纪", img: "images/history/02-early-church.jpg",
      body: "初代教会聚会以诗篇诵念与应答唱和为主。安布罗斯在米兰创立西方圣歌（Ambrosian chant），奥古斯丁则留下「我因歌声而受感动」的著名记述——音乐开始被视为感动人心的力量。"
    },
    {
      t: "中世纪格里高利圣咏", y: "6 – 13 世纪", img: "images/history/05-gregorian.jpg",
      body: "单一旋律、无伴奏、自由节奏的圣咏成为整个中世纪的公共声音；为记谱而发明的纽姆符号，最终催生了西方记谱法，音乐因此能被跨越时空地保存与传承。"
    },
    {
      t: "宗教改革与众赞歌", y: "16 世纪", img: "images/history/06-luther.jpg",
      body: "马丁·路德把拉丁圣咏译成德文会众诗歌，主张「人人开口歌唱」，让平信徒第一次用自己的语言赞美神。巴赫后来把众赞歌推向艺术高峰，被称为「 fifth gospel」。"
    },
    {
      t: "奋兴运动与福音诗歌", y: "18 – 19 世纪", img: "images/history/11-fanny.jpg",
      body: "英美的大觉醒与 camp meeting 催生了朗朗上口的福音诗歌：瓦茨、卫斯理兄弟、芬妮·克罗斯比（盲眼诗人，写逾八千首）、桑基的《圣诗》风行英语世界，圣诗第一次真正进入普通家庭。"
    },
    {
      t: "福音音乐与黑人灵歌", y: "19 – 20 世纪", img: "images/history/12-gospel.jpg",
      body: "从被奴役群体的灵歌（spirituals）到福音音乐（gospel），非裔基督徒把苦难、盼望与即兴的节奏注入赞美，深刻塑造了后来的流行音乐——爵士、摇滚、灵魂乐都从这里汲取养分。"
    },
    {
      t: "当代敬拜与 CCM", y: "1960 年代 – 今", img: "images/history/16-hillsong.jpg",
      body: "耶稣运动、现代敬拜乐队、当代基督教音乐（CCM）把电声乐器与流行编曲带进教会；Hillsong、Bethel 等把敬拜变成全球流通的声音，投影与乐队取代了诗歌本，参与感成为核心。"
    }
  ];

  // 中国脉络
  const china = [
    {
      t: "唐代景教赞经", y: "7 – 9 世纪", img: "images/history/17-chinese-church.jpg",
      body: "基督教（景教）在唐代已入中国，碑文与文献显示他们用「赞经」「法堂」礼拜，是最早用中文唱颂基督信仰的尝试，虽然后来中断，却留下先声。"
    },
    {
      t: "明末清初传教士圣诗", y: "16 – 18 世纪", img: "images/history/02-early-church.jpg",
      body: "利玛窦、马礼逊等传教士一面译介圣经，一面把西方圣诗与乐理带入中国；教会学校开始教唱圣诗，西式赞美诗与简谱、五线谱随福音一同落地。"
    },
    {
      t: "《养心神诗》与《普天颂赞》", y: "19 – 20 世纪", img: "images/history/14-chinese-hymnal.jpg",
      body: "19 世纪马礼逊等编出最早的中文圣诗集《养心神诗》；1936 年六大公会联合出版《普天颂赞》，集当时华人圣诗之大成，是中国圣诗史上一座里程碑。"
    },
    {
      t: "本土圣诗运动", y: "20 世纪上半", img: "images/history/14-chinese-hymnal.jpg",
      body: "赵紫宸、杨荫浏、刘廷芳等华人信徒开始用中文格律与民族曲调创作圣诗，谋求「基督教与中国文化相结合」，圣诗第一次有了真正的中国面孔。"
    },
    {
      t: "1949 后海外华语圣诗", y: "1950 – 1980 年代", img: "images/history/17-chinese-church.jpg",
      body: "大陆之外，海外校园团契、遍传福音等机构编印《颂主新歌》《校园诗歌》等，维系离散华人的敬拜语言，并在东南亚、北美华人教会广泛流传。"
    },
    {
      t: "1980 年代后大陆原创", y: "1980 年代 – 今", img: "images/history/17-chinese-church.jpg",
      body: "改革开放后，大陆教会涌现大量原创诗歌：小敏的《迦南诗选》、赞美之泉、溪流（Stream of Praise）等团队，用现代编曲唱出华人自己的信仰经历，进入家庭与网络。"
    }
  ];

  function column(title, sub, items) {
    const cards = items.map((it, i) => {
      const img = it.img
        ? `<img src="${esc(it.img)}" alt="${esc(it.t)}" loading="lazy">`
        : "";
      return `<article class="ew-item">
        <div class="ew-idx">${i + 1}</div>
        <div class="ew-body">
          <div class="ew-head"><span class="ew-t">${esc(it.t)}</span><span class="ew-y">${esc(it.y)}</span></div>
          <p class="ew-text">${esc(it.body)}</p>
        </div>
        ${img ? `<div class="ew-img">${img}</div>` : ""}
      </article>`;
    }).join("");
    return `<div class="ew-col">
      <div class="ew-col-head"><h3>${esc(title)}</h3><span>${esc(sub)}</span></div>
      <div class="ew-list">${cards}</div>
    </div>`;
  }

  function render() {
    return `<section class="ew-intro">
        <div class="h-kicker">CHRISTIAN MUSIC · 两条河流的相遇</div>
        <h2 class="h-h2">中西方敬拜音乐发展脉络</h2>
        <p class="h-lead">敬拜诗歌不是一条单一的路。西方从希伯来圣诗走到现代敬拜乐队，走过了近三千年；中国从唐代景教赞经，到今天华语原创，走过了另一条时断时续的路。下面把它们并排来看——同样的信仰，如何在两种文化里长出不同的声音，又如何在今天交汇。</p>
      </section>
      <div class="ew-grid">
        ${column("西方脉络", "West · 从圣诗到现代敬拜", west)}
        ${column("中国脉络", "China · 从景教赞经到华语原创", china)}
      </div>
      <section class="ew-meet">
        <h3>两条河流的相遇</h3>
        <p>今天我们在教会里唱的，往往早已分不清东西：用现代编曲（西方）唱中文填词（中国），用简谱（西方记谱法东传）唱民族曲调（中国本土）。19 世纪的《普天颂赞》第一次尝试融合，1980 年后的华语原创让融合真正落地。理解这两条脉络，不是为了分高下，而是为了知道——我们唱的每一首诗，都站在两千年的肩膀上。</p>
      </section>`;
  }

  return { render: render };
})();
