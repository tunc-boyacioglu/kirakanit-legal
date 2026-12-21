"""Yasal metinler Sürüm 5 taslağı (araç kiralama tutanağı). Tarih yer tutucusu TARIH yayın günü yazılır.

Kullanım:  python3 surum5.py <kirakanit-legal dizini> [yayın tarihi, ör. "30 Aralık 2026"]
s1-s4 arşivlerine dokunulmaz. s5 (ön bilgilendirme, sözleşme) ve kullanım şartlarının s2 arşivi önceki sürümlerle
aynı yöntemle türetilir.
"""
import os
import re
import sys

ROOT = sys.argv[1]
TARIH = sys.argv[2] if len(sys.argv) > 2 else 'GG Aralık 2026'


def oku(yol):
    with open(os.path.join(ROOT, yol), encoding='utf-8') as f:
        return f.read()


def yaz(yol, metin):
    tam = os.path.join(ROOT, yol)
    os.makedirs(os.path.dirname(tam), exist_ok=True)
    with open(tam, 'w', encoding='utf-8') as f:
        f.write(metin)


def degistir(metin, eski, yeni, yol):
    n = metin.count(eski)
    if n != 1:
        sys.exit(f'{yol}: beklenen 1 eşleşme, bulunan {n}: {eski[:80]}')
    return metin.replace(eski, yeni)


def arsiv(metin, belge, es_belge, surum):
    """Güncel sayfadan kalıcı kopya: yollar bir üst dizine, ikinci noindex, eş belge bağlantısı aynı sürüme."""
    # önceki arşivlerdeki gibi noindex, sayfada robots satırı varsa onun altına (ikinci kez), yoksa canonical'ın altına
    satirlar = metin.split('\n')
    i = next((k for k, s in enumerate(satirlar) if s.startswith('<meta name="robots"')), None)
    if i is None:
        i = next(k for k, s in enumerate(satirlar) if s.startswith('<link rel="canonical"'))
    satirlar.insert(i + 1, '<meta name="robots" content="noindex">')
    m = '\n'.join(satirlar)
    m = re.sub(r'href="\.\./', 'href="../../', m)
    m = re.sub(r'src="\.\./', 'src="../../', m)
    m = re.sub(r'href="(s\d)/"', r'href="../\1/"', m)
    m = m.replace(f'href="../../{es_belge}/"', f'href="../../{es_belge}/s{surum}/"')
    return m


# ------------------------------------------------------------------ ön bilgilendirme formu
YOL = 'on-bilgilendirme/index.html'
t = oku(YOL)
t = degistir(t, '<p class="updated">Sürüm 4, 6 Aralık 2026 tarihinden itibaren geçerli. Önceki sürümler <a href="s3/">Sürüm 3</a>, <a href="s2/">Sürüm 2</a> ve <a href="s1/">Sürüm 1</a>.</p>',
             f'<p class="updated">Sürüm 5, {TARIH} tarihinden itibaren geçerli. Önceki sürümler <a href="s4/">Sürüm 4</a>, <a href="s3/">Sürüm 3</a>, <a href="s2/">Sürüm 2</a> ve <a href="s1/">Sürüm 1</a>.</p>', YOL)
t = degistir(t, 'Kilit yalnızca satın aldığınız tutanak için geçerlidir ve satın aldığınız telefonda saklanır.</p>',
             'Kilit yalnızca satın aldığınız tutanak için geçerlidir, araç kiralamada teslim tutanağı ile onunla karşılaştırılan ilk iade tutanağı birlikte açılır. Kilit satın aldığınız telefonda saklanır.</p>', YOL)
t = degistir(t, '<li>Ürün, tamamlanmış tek bir tutanağın PDF\'ini paylaşma, telefona kaydetme ve telefondaki bir PDF uygulamasında açma kilidini açar.</li>',
             '<li>Ürün, tamamlanmış tek bir tutanağın PDF\'ini paylaşma, telefona kaydetme ve telefondaki bir PDF uygulamasında açma kilidini açar. Araç kiralama tutanaklarında bu kilit, aynı kiralamanın teslim tutanağını ve onunla karşılaştırılan ilk iade tutanağını birlikte açar.</li>', YOL)
t = degistir(t, '<li>Kilit tutanak başına ayrıdır. Karşılaştırmalı çıkış tutanağı dahil her yeni tutanak ayrı bir satın alma gerektirir.</li>',
             '<li>Kilit tutanak başına ayrıdır. Ev tutanaklarında karşılaştırmalı çıkış tutanağı dahil her yeni tutanak ayrı bir satın alma gerektirir. '
             'Araç kiralama tutanaklarında teslim tutanağı ile uygulamada onunla karşılaştırılarak hazırlanan ilk iade tutanağı tek satın almayla birlikte açılır, ödemeyi hangisi için yaptığınız fark etmez. '
             'Aynı teslim tutanağıyla karşılaştırılan ikinci ve sonraki iade tutanakları ile karşılaştırma yapılmadan hazırlanan iade tutanakları ayrı satın almadır. '
             'Satın alma ekranındaki Geçerlilik satırı, kilidin hangi tutanakları açacağını gösterir.</li>', YOL)
SILINEN_ESKI = '<li>Karşılaştırıldığı giriş tutanağını sildiğiniz bir çıkış tutanağının PDF\'i karşılaştırma olmadan oluşur'
SILINEN_YENI = '<li>Karşılaştırıldığı giriş tutanağını sildiğiniz bir çıkış tutanağının ya da karşılaştırıldığı teslim tutanağını sildiğiniz bir araç iade tutanağının PDF\'i karşılaştırma olmadan oluşur'
t = degistir(t, SILINEN_ESKI, SILINEN_YENI, YOL)
t = degistir(t, '(bu sürüm için kiratutanagim.com.tr/on-bilgilendirme/s4/)', '(bu sürüm için kiratutanagim.com.tr/on-bilgilendirme/s5/)', YOL)
t = degistir(t, 'Sürüm 3, 1 Aralık 2026 ile 6 Aralık 2026 arasında geçerliydi. Bu sürümler kiratutanagim.com.tr/on-bilgilendirme/s1/, kiratutanagim.com.tr/on-bilgilendirme/s2/ ve kiratutanagim.com.tr/on-bilgilendirme/s3/ adreslerinde durur.',
             f'Sürüm 3, 1 Aralık 2026 ile 6 Aralık 2026 arasında, Sürüm 4, 6 Aralık 2026 ile {TARIH} arasında geçerliydi. Bu sürümler kiratutanagim.com.tr/on-bilgilendirme/s1/, kiratutanagim.com.tr/on-bilgilendirme/s2/, kiratutanagim.com.tr/on-bilgilendirme/s3/ ve kiratutanagim.com.tr/on-bilgilendirme/s4/ adreslerinde durur.', YOL)
yaz(YOL, t)
yaz('on-bilgilendirme/s5/index.html', arsiv(t, 'on-bilgilendirme', 'mesafeli-satis-sozlesmesi', 5))

# ------------------------------------------------------------------ mesafeli satış sözleşmesi
YOL = 'mesafeli-satis-sozlesmesi/index.html'
t = oku(YOL)
t = degistir(t, '<p class="updated">Sürüm 4, 6 Aralık 2026 tarihinden itibaren geçerli. Önceki sürümler <a href="s3/">Sürüm 3</a>, <a href="s2/">Sürüm 2</a> ve <a href="s1/">Sürüm 1</a>.</p>',
             f'<p class="updated">Sürüm 5, {TARIH} tarihinden itibaren geçerli. Önceki sürümler <a href="s4/">Sürüm 4</a>, <a href="s3/">Sürüm 3</a>, <a href="s2/">Sürüm 2</a> ve <a href="s1/">Sürüm 1</a>.</p>', YOL)
t = degistir(t, 'kilidinin, bedeli karşılığında açılmasıdır.</p>',
             'kilidinin, bedeli karşılığında açılmasıdır. Araç kiralama tutanaklarında konu, aynı kiralamanın teslim tutanağı ile onunla karşılaştırılan ilk iade tutanağının kilidinin birlikte açılmasıdır.</p>', YOL)
t = degistir(t, '<li>Kilit, satın alma ekranını açtığınız tutanak için açılır. Her tutanak, karşılaştırmalı çıkış tutanağı dahil, ayrı bir satın almadır.</li>',
             '<li>Kilit, satın alma ekranını açtığınız tutanak için açılır. Ev tutanaklarında her tutanak, karşılaştırmalı çıkış tutanağı dahil, ayrı bir satın almadır. '
             'Araç kiralama tutanaklarında teslim tutanağı ile uygulamada onunla karşılaştırılarak hazırlanan ilk iade tutanağı tek satın almayla birlikte açılır, ödemeyi hangisi için yaptığınız fark etmez. '
             'Aynı teslim tutanağıyla karşılaştırılan ikinci ve sonraki iade tutanakları ile karşılaştırma yapılmadan hazırlanan iade tutanakları ayrı satın almadır.</li>', YOL)
t = degistir(t, SILINEN_ESKI, SILINEN_YENI, YOL)
t = degistir(t, '(bu sürüm için kiratutanagim.com.tr/mesafeli-satis-sozlesmesi/s4/)', '(bu sürüm için kiratutanagim.com.tr/mesafeli-satis-sozlesmesi/s5/)', YOL)
t = degistir(t, 'Sürüm 3, 1 Aralık 2026 ile 6 Aralık 2026 arasında geçerliydi. Bu sürümler kiratutanagim.com.tr/mesafeli-satis-sozlesmesi/s1/, kiratutanagim.com.tr/mesafeli-satis-sozlesmesi/s2/ ve kiratutanagim.com.tr/mesafeli-satis-sozlesmesi/s3/ adreslerinde durur.',
             f'Sürüm 3, 1 Aralık 2026 ile 6 Aralık 2026 arasında, Sürüm 4, 6 Aralık 2026 ile {TARIH} arasında geçerliydi. Bu sürümler kiratutanagim.com.tr/mesafeli-satis-sozlesmesi/s1/, kiratutanagim.com.tr/mesafeli-satis-sozlesmesi/s2/, kiratutanagim.com.tr/mesafeli-satis-sozlesmesi/s3/ ve kiratutanagim.com.tr/mesafeli-satis-sozlesmesi/s4/ adreslerinde durur.', YOL)
yaz(YOL, t)
yaz('mesafeli-satis-sozlesmesi/s5/index.html', arsiv(t, 'mesafeli-satis-sozlesmesi', 'on-bilgilendirme', 5))

# ------------------------------------------------------------------ kullanım şartları (Sürüm 3, eski sürümün kopyası s2)
YOL = 'kullanim-sartlari/index.html'
t = oku(YOL)
eski = t
s2 = arsiv(eski, 'kullanim-sartlari', '-', 2)
s2 = degistir(s2, '<p class="updated">Sürüm 2, 24 Kasım 2026 tarihinden itibaren geçerli. Önceki sürüm <a href="../s1/">Sürüm 1</a>.</p>',
              f'<p class="updated">Sürüm 2. 24 Kasım 2026 ile {TARIH} arasında geçerliydi. Güncel sürüm için <a href="../">Kullanım Şartları</a>.</p>', 'kullanim-sartlari/s2')
yaz('kullanim-sartlari/s2/index.html', s2)
t = degistir(t, '<p class="updated">Sürüm 2, 24 Kasım 2026 tarihinden itibaren geçerli. Önceki sürüm <a href="s1/">Sürüm 1</a>.</p>',
             f'<p class="updated">Sürüm 3, {TARIH} tarihinden itibaren geçerli. Önceki sürümler <a href="s2/">Sürüm 2</a> ve <a href="s1/">Sürüm 1</a>.</p>', YOL)
t = degistir(t, 'Uygulama, taşınma anında evin durumunu fotoğraf ve bilgilerle belgeleyip bir PDF tutanak üretmenizi sağlar.',
             'Uygulama, taşınırken evin, araç kiralarken aracın durumunu fotoğraf ve bilgilerle belgeleyip bir PDF tutanak üretmenizi sağlar.', YOL)
t = degistir(t, 'Ciddi bir anlaşmazlıkta bir avukata danışmanızı öneririz.',
             'Ciddi bir anlaşmazlıkta bir avukata danışmanızı öneririz. Araç kiralama tutanağı, kiralama şirketinin mevzuat gereği düzenlemesi gereken teslim ve iade belgelerinin yerine geçtiği ya da bu belgelerde aranan şartları karşıladığı konusunda bir güvence vermez.', YOL)
t = degistir(t, 'ev sahibi, kiracı, kefil ya da tanık gibi başka kişilere ait bilgiler', 'ev sahibi, kiracı, kiralama şirketi yetkilisi, kefil ya da tanık gibi başka kişilere ait bilgiler', YOL)
t = degistir(t, 'o tutanağa özel, tek seferlik bir ödeme gerekir.',
             'o tutanağa özel, tek seferlik bir ödeme gerekir. Araç kiralamada teslim tutanağı ile onunla karşılaştırılan ilk iade tutanağı tek ödemeyle birlikte açılır.', YOL)
t = degistir(t, '<p>Kilit yalnızca satın aldığınız tutanak için geçerlidir ve satın aldığınız telefonda saklanır.',
             '<p>Kilit yalnızca satın aldığınız tutanak için geçerlidir (araç kiralamada teslim tutanağı ile onunla karşılaştırılan ilk iade tutanağı birlikte açılır) ve satın aldığınız telefonda saklanır.', YOL)
yaz(YOL, t)

# ------------------------------------------------------------------ gizlilik politikası (sürüm yok, tarih değişir)
YOL = 'gizlilik/index.html'
t = oku(YOL)
t = degistir(t, 'Son güncelleme 24 Kasım 2026', f'Son güncelleme {TARIH}', YOL)
t = degistir(t, 'KiraTutanağım, kiracı ve ev sahiplerinin taşınma tutanağı hazırlamasına yarayan bir mobil uygulamadır',
             'KiraTutanağım, taşınırken evin, araç kiralarken aracın durumunu fotoğraflı bir tutanakla kayda geçirmeye yarayan bir mobil uygulamadır', YOL)
t = degistir(t, 'Tutanaklarınız (fotoğraf, adres, imza, oda bilgileri) cihazınızda saklanır',
             'Tutanaklarınız (fotoğraf, adres ya da plaka, imza, oda ya da bölüm bilgileri) cihazınızda saklanır', YOL)
t = degistir(t, 'dosyaların dijital parmak izleri, oda adları, çekim ve kayıt zamanları saklanır',
             'dosyaların dijital parmak izleri, oda ya da bölüm adları, çekim ve kayıt zamanları saklanır', YOL)
t = degistir(t, 'Fotoğraflar, oda bilgileri, adres, imzalar ve tutanağa girdiğiniz diğer tüm bilgiler cihazınızın yerel depolama alanında tutulur.',
             'Fotoğraflar, oda bilgileri, adres, imzalar, araç tutanaklarında plaka, kiralama şirketi, sözleşme numarası, kilometre, yakıt ve ekipman bilgileri ve tutanağa girdiğiniz diğer tüm bilgiler cihazınızın yerel depolama alanında tutulur.', YOL)
t = degistir(t, 'eklediğiniz ev sahibi, kiracı, kefil ya da tanık gibi başka kişilere ait bilgiler',
             'eklediğiniz ev sahibi, kiracı, kiralama şirketi yetkilisi, kefil ya da tanık gibi başka kişilere ait bilgiler', YOL)
t = degistir(t, 'Fotoğrafın ait olduğu odanın adı, çekim zamanı ve dosyaların kayda alındığı an.',
             'Fotoğrafın ait olduğu odanın ya da araçtaki bölümün adı (örneğin Salon ya da Sol ön köşe), çekim zamanı ve dosyaların kayda alındığı an. Araç tutanağında eklediğiniz hasar kayıtları da hasarın yeri ve türüyle birlikte bölüm adı olarak kaydedilir.', YOL)
t = degistir(t, 'PDF\'in ya da fotoğrafların kendisi, adres, isim, imza veya konum bilgisi gönderilmez. Kaydedilen parmak izleri, oda adları ve zamanlar',
             'PDF\'in ya da fotoğrafların kendisi, adres, plaka, isim, imza veya konum bilgisi gönderilmez. Kaydedilen parmak izleri, oda ya da bölüm adları ve zamanlar', YOL)
t = degistir(t, 'Bu nedenle oda adlarına kişi adı ya da adres gibi bilgiler yazmamanızı öneririz.',
             'Bu nedenle oda ya da bölüm adlarına kişi adı, adres ya da plaka gibi bilgiler yazmamanızı öneririz.', YOL)
t = degistir(t, 'depozito ve anahtar bilgileri, çekinceler,',
             'depozito ve anahtar bilgileri, araç tutanaklarında plaka, kiralama şirketi, sözleşme numarası, kilometre, yakıt ve ekipman bilgileri, çekinceler,', YOL)
t = degistir(t, '(dosyaların parmak izleri, oda adları, zamanlar, tutanak numarası)',
             '(dosyaların parmak izleri, oda ya da bölüm adları, zamanlar, tutanak numarası)', YOL)
yaz(YOL, t)

print('tamam, tarih:', TARIH)
