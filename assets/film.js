/* Hareketli giriş. Kaydırma ilerlemesi (0-1) koridor filminin karesini, vizörü, çekimleri,
   imzaları ve son sahnedeki tutanağı yönetir. Kareler kademeli yüklenir: önce seyrek, sonra sık.
   Görüntü KiraTutanağım'ın kendi açılış videosundan (Gemini ile üretildi), dış kaynak yok. */
(function () {
  'use strict';

  var kok = document.documentElement;
  if (!kok.classList.contains('film-hareket')) return;

  var film = document.querySelector('.film');
  if (!film) return;

  var sahne = film.querySelector('.film__sahne');
  var tuval = film.querySelector('.film__tuval');
  var ctx = tuval.getContext('2d');
  var yikama = film.querySelector('.film__yikama');
  var flas = film.querySelector('.film__flas');
  var vizor = film.querySelector('.vizor');
  var vizorEtiket = vizor.querySelector('.vizor__etiket');
  var deste = film.querySelector('.deste');
  var kartlar = [].slice.call(film.querySelectorAll('.deste__kart'));
  var paneller = [].slice.call(film.querySelectorAll('.film__metin'));
  var imzalar = [].slice.call(film.querySelectorAll('.imza-karti path'));
  var tutanak = film.querySelector('.film__tutanak');
  var tutanakFotolari = [].slice.call(film.querySelectorAll('.film__tutanak .doc-photo'));
  var ipucu = film.querySelector('.film__ipucu');

  /* kare dizisi _uretim/film_kareleri.py ile üretilir: koridorda ön kapıya yürüyüş */
  var N = 120;
  var SETLER = {
    yatay: { ad: 'yatay', yol: 'assets/kare/yatay/', g: 1280, y: 720, kapiX: 712, kapiY: 330, hedefX: 0.6 },
    dikey: { ad: 'dikey', yol: 'assets/kare/dikey/', g: 480, y: 720, kapiX: 240, kapiY: 330, hedefX: 0.5 }
  };
  var FILM_SONU = 0.84;
  var CEKIMLER = [
    { kare: 38, ad: 'Hol' },
    { kare: 60, ad: 'Hol kapıları' },
    { kare: 81, ad: 'Giriş kapısı' }
  ];
  CEKIMLER.forEach(function (c) { c.p = c.kare / (N - 1) * FILM_SONU; });
  /* her panel için [görünmeye başlar, tam görünür, kaybolmaya başlar, kaybolur] */
  var PENCERELER = [
    [-1, 0, 0.10, 0.15],
    [0.16, 0.19, 0.60, 0.63],
    [0.64, 0.67, 0.81, 0.84],
    [0.85, 0.89, 2, 2]
  ];
  var DESTE_DUZENI = [
    { x: 0, y: 0, a: -5 },
    { x: -22, y: -18, a: 3 },
    { x: -44, y: -34, a: -2 }
  ];

  var koyuTema = window.matchMedia('(prefers-color-scheme: dark)');
  var dikeyEkran = window.matchMedia('(max-aspect-ratio: 9/10)');

  function sinirla(x, a, b) { return Math.min(b, Math.max(a, x)); }
  function aralik(p, a, b) { return sinirla((p - a) / (b - a), 0, 1); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function cikis(t) { return 1 - Math.pow(1 - t, 3); }
  function yumusak(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function pencere(p, w) { return Math.min(aralik(p, w[0], w[1]), 1 - aralik(p, w[2], w[3])); }
  function kareIndeksi(p) { return Math.round(sinirla(p / FILM_SONU, 0, 1) * (N - 1)); }

  /* Uygulamanın fotoğrafa bastığı biçim: 02.12.2026 14:32:05 */
  function damgaZamani(t) {
    return t.toLocaleString('tr-TR', {
      day: '2-digit', month: '2-digit', year: 'numeric',
      hour: '2-digit', minute: '2-digit', second: '2-digit'
    }).replace(',', '');
  }
  function bugun() {
    return new Date().toLocaleDateString('tr-TR', { day: '2-digit', month: '2-digit', year: 'numeric' });
  }

  /* ---------- Kareler ---------- */
  var set = dikeyEkran.matches ? SETLER.dikey : SETLER.yatay;
  var kareler = [];
  var yuklenen = 0;
  var yuklemeNesli = 0;

  function kareYolu(i) { return set.yol + ('00' + i).slice(-3) + '.webp'; }

  function kareleriYukle() {
    yuklemeNesli += 1;
    var nesil = yuklemeNesli;
    kareler = new Array(N);
    yuklenen = 0;
    var sira = [];
    var eklendi = {};
    function ekle(i) { if (!eklendi[i]) { eklendi[i] = true; sira.push(i); } }
    ekle(0);
    CEKIMLER.forEach(function (c) { ekle(c.kare); });
    ekle(N - 1);
    [8, 4, 2, 1].forEach(function (adim) { for (var i = 0; i < N; i += adim) ekle(i); });

    var sonraki = 0;
    function bir() {
      if (nesil !== yuklemeNesli || sonraki >= sira.length) return;
      var i = sira[sonraki++];
      var img = new Image();
      img.decoding = 'async';
      img.onload = function () {
        if (nesil !== yuklemeNesli) return;
        kareler[i] = img;
        yuklenen += 1;
        film.setAttribute('data-yuklenen', String(yuklenen));
        kareGeldi(i);
        if (yuklenen === N) tumFotolariCiz();
        bir();
      };
      img.onerror = bir;
      img.src = kareYolu(i);
    }
    for (var k = 0; k < 6; k++) bir();
  }

  function enYakin(i) {
    for (var d = 0; d < N; d++) {
      if (i - d >= 0 && kareler[i - d]) return i - d;
      if (i + d < N && kareler[i + d]) return i + d;
    }
    return -1;
  }

  /* ---------- Yerleşim ---------- */
  var L = {};

  function yerlesim() {
    var W = sahne.clientWidth;
    var H = sahne.clientHeight;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var yeniSet = dikeyEkran.matches ? SETLER.dikey : SETLER.yatay;
    var setDegisti = yeniSet !== set;
    set = yeniSet;

    tuval.width = Math.round(W * dpr);
    tuval.height = Math.round(H * dpr);

    var s = Math.max(W / set.g, H / set.y);
    var dw = set.g * s;
    var dh = set.y * s;
    var ox = sinirla(W * set.hedefX - set.kapiX * s, W - dw, 0);
    var oy = sinirla(H / 2 - (set.y / 2) * s, H - dh, 0);

    var dikey = set === SETLER.dikey;
    var ust = 76;
    var vf = {};
    var metinSag = 0;
    if (dikey) {
      vf.w = Math.min(W * 0.8, 420);
      vf.h = vf.w * 0.75;
      vf.cx = W / 2;
      vf.cy = sinirla(oy + set.kapiY * s, ust + 100 + vf.h / 2, H * 0.62 - vf.h / 2);
    } else {
      var adim = paneller[1];
      metinSag = adim.offsetLeft + adim.offsetWidth;
      vf.w = Math.min(W * 0.3, H * 0.46 * 4 / 3);
      vf.h = vf.w * 0.75;
      vf.cx = sinirla(ox + set.kapiX * s, metinSag + 32 + vf.w / 2, W - 28 - vf.w / 2);
      vf.cy = sinirla(oy + set.kapiY * s, ust + 20 + vf.h / 2, H - 24 - vf.h / 2);
    }
    vf.x = vf.cx - vf.w / 2;
    vf.y = vf.cy - vf.h / 2;

    L = { W: W, H: H, dpr: dpr, s: s, dw: dw, dh: dh, ox: ox, oy: oy, vf: vf, dikey: dikey, metinSag: metinSag };

    vizor.style.width = vf.w + 'px';
    vizor.style.height = vf.h + 'px';
    vizor.style.transform = 'translate(' + vf.x + 'px,' + vf.y + 'px)';

    L.deste = { x: deste.offsetLeft, y: deste.offsetTop, w: deste.offsetWidth, h: deste.offsetHeight };

    /* tutanak kartı: masaüstünde vizörün yerinde, telefonda üstte ortada */
    if (dikey) {
      var gen = Math.min(300, W - 32);
      tutanak.style.width = gen + 'px';
      L.tutanak = { x: (W - gen) / 2, y: ust + 4, gen: gen };
    } else {
      var genis = Math.min(360, W - metinSag - 64);
      tutanak.style.width = genis + 'px';
      var tx = sinirla(vf.cx - genis / 2, metinSag + 40, W - 28 - genis);
      L.tutanak = { x: tx, y: 0, gen: genis };
    }

    paneller.forEach(function (el) { el.dataset.taban = dikey ? '' : 'translateY(-50%) '; });
    L.tutanakH = tutanak.offsetHeight;
    L.sonPanelUst = paneller[paneller.length - 1].offsetTop;

    tumFotolariCiz();
    if (setDegisti) kareleriYukle();
    sonCizilen = -1;
    guncelle(gosterilen < 0 ? hedef : gosterilen);
  }

  /* ---------- Çekilen fotoğraflar ---------- */
  var cekimZamanlari = [];

  function fotoCiz(cnv, k) {
    if (!L.vf) return false;
    var i = CEKIMLER[k].kare;
    var j = enYakin(i);
    if (j < 0) return false;
    var img = kareler[j];
    var vf = L.vf;
    var sx = (vf.x - L.ox) / L.s;
    var sy = (vf.y - L.oy) / L.s;
    var sw = vf.w / L.s;
    var sh = vf.h / L.s;
    var g = cnv.getContext('2d');
    g.fillStyle = '#e9e4dc';
    g.fillRect(0, 0, cnv.width, cnv.height);
    g.drawImage(img, sx, sy, sw, sh, 0, 0, cnv.width, cnv.height);
    cnv.dataset.kare = String(j);
    return j === i;
  }

  function tumFotolariCiz() {
    if (!L.vf) return;
    kartlar.forEach(function (kart, k) {
      var cnv = kart.querySelector('canvas');
      cnv.width = Math.round(Math.min(L.vf.w * L.dpr, 960));
      cnv.height = Math.round(cnv.width * 0.75);
      fotoCiz(cnv, k);
    });
    tutanakFotolari.forEach(function (kutu, k) {
      var cnv = kutu.querySelector('canvas');
      cnv.width = 240;
      cnv.height = 180;
      fotoCiz(cnv, k);
    });
  }

  function kareGeldi(i) {
    CEKIMLER.forEach(function (c, k) {
      if (c.kare !== i && kartlar[k].querySelector('canvas').dataset.kare) return;
      fotoCiz(kartlar[k].querySelector('canvas'), k);
      fotoCiz(tutanakFotolari[k].querySelector('canvas'), k);
    });
    var istenen = kareIndeksi(gosterilen < 0 ? hedef : gosterilen);
    if (Math.abs(i - istenen) <= 8 || sonCizilen < 0) {
      sonCizilen = -1;
      guncelle(gosterilen < 0 ? hedef : gosterilen);
    }
  }

  function damgala(k) {
    if (cekimZamanlari[k]) return;
    var t = new Date();
    cekimZamanlari[k] = t;
    fotoCiz(kartlar[k].querySelector('canvas'), k);
    fotoCiz(tutanakFotolari[k].querySelector('canvas'), k);
    kartlar[k].querySelector('span').textContent = damgaZamani(t);
    var kucuk = tutanakFotolari[k].querySelector('span');
    if (kucuk) kucuk.textContent = damgaZamani(t).slice(0, 16);
  }

  /* ---------- Sahne güncelleme ---------- */
  var sonCizilen = -1;

  function kareCiz(fi) {
    var a = Math.floor(fi);
    var b = Math.min(N - 1, a + 1);
    var t = fi - a;
    var ia = enYakin(a);
    if (ia < 0) return;
    var ib = enYakin(b);
    var anahtar = ia * 1000 + (ib === ia ? 0 : Math.round(t * 20));
    if (anahtar === sonCizilen) return;
    sonCizilen = anahtar;
    var d = L.dpr;
    ctx.globalAlpha = 1;
    ctx.drawImage(kareler[ia], 0, 0, set.g, set.y, L.ox * d, L.oy * d, L.dw * d, L.dh * d);
    if (ib >= 0 && ib !== ia && t > 0.04) {
      ctx.globalAlpha = t;
      ctx.drawImage(kareler[ib], 0, 0, set.g, set.y, L.ox * d, L.oy * d, L.dw * d, L.dh * d);
      ctx.globalAlpha = 1;
    }
  }

  function guncelle(p) {
    if (!L.vf) return;

    kareCiz(sinirla(p / FILM_SONU, 0, 1) * (N - 1));

    /* metin panelleri */
    paneller.forEach(function (el, k) {
      var w = PENCERELER[k];
      var o = pencere(p, w);
      var kayma = p < w[1] ? (1 - o) * 28 : -(1 - o) * 28;
      el.style.opacity = o.toFixed(3);
      el.style.transform = (el.dataset.taban || '') + 'translateY(' + kayma.toFixed(1) + 'px)';
      el.style.pointerEvents = o > 0.5 ? 'auto' : 'none';
    });

    /* vizör ve sıradaki çekimin adı */
    vizor.style.opacity = pencere(p, [0.15, 0.19, 0.60, 0.64]).toFixed(3);
    var sira = CEKIMLER.length - 1;
    for (var k = 0; k < CEKIMLER.length; k++) { if (p < CEKIMLER[k].p) { sira = k; break; } }
    if (vizorEtiket.textContent !== CEKIMLER[sira].ad) vizorEtiket.textContent = CEKIMLER[sira].ad;

    /* deklanşör ışığı ve desteye uçan fotoğraflar */
    var isik = 0;
    var desteSonu = 1 - aralik(p, 0.84, 0.88);
    CEKIMLER.forEach(function (c, k) {
      isik = Math.max(isik, 1 - Math.abs(p - c.p) / 0.014);
      var kart = kartlar[k];
      if (p < c.p) {
        kart.style.opacity = '0';
        return;
      }
      damgala(k);
      var e = cikis(aralik(p, c.p, c.p + 0.06));
      var hedefK = DESTE_DUZENI[k];
      var x = lerp(L.vf.x - L.deste.x, hedefK.x, e);
      var y = lerp(L.vf.y - L.deste.y, hedefK.y, e);
      var olcek = lerp(L.vf.w / L.deste.w, 1, e);
      var aci = lerp(0, hedefK.a, e);
      kart.style.opacity = desteSonu.toFixed(3);
      kart.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px) rotate(' + aci.toFixed(2) + 'deg) scale(' + olcek.toFixed(4) + ')';
    });
    flas.style.opacity = (Math.max(0, isik) * 0.85).toFixed(3);

    /* imzalar */
    imzalar.forEach(function (yol, k) {
      var t = k === 0 ? aralik(p, 0.67, 0.74) : aralik(p, 0.75, 0.82);
      var uz = +yol.dataset.uzunluk;
      yol.style.strokeDashoffset = (uz * (1 - t)).toFixed(1);
    });

    /* son sahne: görüntü kısılır, tutanak yükselir */
    var f = yumusak(aralik(p, 0.84, 0.92));
    var taban = koyuTema.matches ? 0.16 : 0;
    yikama.style.opacity = (taban + f * (koyuTema.matches ? 0.5 : 0.42)).toFixed(3);
    tuval.style.transform = f > 0 ? 'scale(' + (1 + f * 0.06).toFixed(4) + ')' : '';
    tuval.style.filter = f > 0 && !L.dikey ? 'blur(' + (f * 5).toFixed(2) + 'px)' : '';

    var to = aralik(p, 0.85, 0.9);
    tutanak.style.opacity = to.toFixed(3);
    tutanak.style.pointerEvents = to > 0.5 ? 'auto' : 'none';
    var th = L.tutanakH;
    var ty;
    var olcekT = 1;
    if (L.dikey) {
      var bosluk = L.sonPanelUst - L.tutanak.y - 14;
      olcekT = Math.min(1, bosluk / th);
      ty = L.tutanak.y;
    } else {
      ty = sinirla(L.H / 2 - th / 2, 84, L.H - th - 24);
    }
    ty += (1 - f) * L.H * 0.35;
    tutanak.style.transformOrigin = 'top center';
    tutanak.style.transform = 'translate(' + L.tutanak.x.toFixed(1) + 'px,' + ty.toFixed(1) + 'px) scale(' + olcekT.toFixed(3) + ')';

    if (ipucu) ipucu.style.opacity = (1 - aralik(p, 0, 0.03)).toFixed(3);
  }

  /* ---------- Kaydırma döngüsü ---------- */
  var hedef = 0;
  var gosterilen = -1;
  var calisiyor = false;

  function ilerleme() {
    var r = film.getBoundingClientRect();
    var yol = film.offsetHeight - sahne.offsetHeight;
    return yol > 0 ? sinirla(-r.top / yol, 0, 1) : 0;
  }

  function dongu() {
    if (gosterilen < 0) gosterilen = hedef;
    else gosterilen += (hedef - gosterilen) * 0.16;
    if (Math.abs(hedef - gosterilen) < 0.0004) gosterilen = hedef;
    guncelle(gosterilen);
    if (gosterilen !== hedef) requestAnimationFrame(dongu);
    else calisiyor = false;
  }

  /* Sitenin aşağısına inip filme geri çıkılınca film geriye sarılmaz: sahne kısa bir an kararır,
     sayfa filmin başına alınır ve hikâye en baştan başlar. */
  var ayrildi = false;
  var donuyor = false;
  var sonY = window.pageYOffset;

  function kaydirildi() {
    var y = window.pageYOffset;
    var yukari = y < sonY;
    sonY = y;
    if (donuyor) return;
    var p = ilerleme();
    if (film.getBoundingClientRect().bottom < window.innerHeight * 0.55) ayrildi = true;
    if (ayrildi && yukari && p < 0.999) {
      basaDon();
      return;
    }
    if (p < 0.02) ayrildi = false;
    hedef = p;
    if (!calisiyor) {
      calisiyor = true;
      requestAnimationFrame(dongu);
    }
  }

  function basaDon() {
    donuyor = true;
    ayrildi = false;
    sahne.style.transition = 'opacity 0.25s ease';
    sahne.style.opacity = '0';
    window.setTimeout(function () {
      window.scrollTo(0, film.getBoundingClientRect().top + window.pageYOffset);
      sonY = window.pageYOffset;
      cekimZamanlari = [];
      hedef = 0;
      gosterilen = 0;
      sonCizilen = -1;
      guncelle(0);
      sahne.style.transition = 'opacity 0.45s ease';
      sahne.style.opacity = '1';
      window.setTimeout(function () {
        sahne.style.transition = '';
        donuyor = false;
      }, 480);
    }, 260);
  }

  /* klavyeyle gizli paneldeki bağlantıya gelinirse sahne o panele kayar */
  paneller.forEach(function (el, k) {
    el.addEventListener('focusin', function () {
      var w = PENCERELER[k];
      var orta = (Math.max(w[1], 0) + Math.min(w[2], 1)) / 2;
      var yol = film.offsetHeight - sahne.offsetHeight;
      var ust = film.getBoundingClientRect().top + window.pageYOffset;
      window.scrollTo(0, ust + orta * yol);
    });
  });

  /* ---------- Başlangıç ---------- */
  imzalar.forEach(function (yol) {
    var uz = yol.getTotalLength();
    yol.dataset.uzunluk = String(uz);
    yol.style.strokeDasharray = uz.toFixed(1);
    yol.style.strokeDashoffset = uz.toFixed(1);
  });

  [].forEach.call(film.querySelectorAll('[data-bugun]'), function (el) { el.textContent = bugun(); });
  function saatiYaz() {
    var yazi = damgaZamani(new Date());
    [].forEach.call(film.querySelectorAll('[data-saat]'), function (el) { el.textContent = yazi; });
  }
  saatiYaz();
  window.setInterval(saatiYaz, 1000);

  var bekleme = 0;
  function boyutDegisti() {
    window.clearTimeout(bekleme);
    bekleme = window.setTimeout(yerlesim, 120);
  }

  hedef = ilerleme();
  kareleriYukle();
  yerlesim();
  window.addEventListener('scroll', kaydirildi, { passive: true });
  window.addEventListener('resize', boyutDegisti);
  if (koyuTema.addEventListener) koyuTema.addEventListener('change', function () { guncelle(gosterilen); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(yerlesim);
  kaydirildi();
})();
