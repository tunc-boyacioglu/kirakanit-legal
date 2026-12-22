"""Yasal metinler Sürüm 6 taslağı (iPhone ve App Store). Tarih yer tutucusu TARIH yayın günü yazılır.

Kullanım:  python3 yasal_surum6.py <kirakanit-legal dizini> [yayın tarihi, ör. "23 Aralık 2026"]
s1-s5 arşivlerine dokunulmaz. s6 (ön bilgilendirme, sözleşme) ve kullanım şartlarının s3 arşivi önceki sürümlerle
aynı yöntemle türetilir. Tarih verilirse site haritasındaki gizlilik ve kullanım şartları tarihi de o gün olur.

Apple bilgileri Apple Medya Hizmetleri Hüküm ve Koşulları'nın Türkiye sürümünden alındı
(apple.com/legal/internet-services/itunes/tr/terms.html, 21 Aralık 2026). Türkiye'deki kullanıcılar için Apple,
Apple Distribution International Ltd.'dir ve bu şirket App Store'dan alınan içeriğin kayıtlı satıcısıdır, içeriğin
lisansını uygulama sağlayıcısı verir.
"""
import os
import re
import sys

ROOT = sys.argv[1]
TARIH = sys.argv[2] if len(sys.argv) > 2 else 'GG Aralık 2026'
AYLAR = {'Ocak': 1, 'Şubat': 2, 'Mart': 3, 'Nisan': 4, 'Mayıs': 5, 'Haziran': 6, 'Temmuz': 7, 'Ağustos': 8,
         'Eylül': 9, 'Ekim': 10, 'Kasım': 11, 'Aralık': 12}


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


APPLE_IADE = """App Store ödemelerini yalnız Apple iade edebildiği için iPhone'da iadeyi <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a> adresinden Apple'dan isteyebilirsiniz."""
IPHONE_ISLENMEMIS = ("""iPhone'da App Store işlenmemiş bir ödemeyi kendiliğinden iade etmez. Ödeme, uygulamayı internete bağlıyken açtığınızda satın aldığınız tutanağa işlenir. """
                     """Ödeme işlenmeden önce o tutanağı sildiyseniz ya da tutanağın kilidi başka bir ödemeyle açıldıysa ödeme kaybolmaz, bir sonraki PDF satın almanızda kullanılır ve sizden yeniden ödeme alınmaz.""")
MAGAZA_IADESI = """Google Play kendi kurallarına göre satın almadan sonraki ilk 48 saat içinde, Apple da kendi kurallarına göre iade talebinizi değerlendirebilir. Bunlar mağazaların kendi uygulamasıdır"""
KILIT_YEDEK_ESKI = """Telefonunuzun Android yedeği açıksa kilit uygulama verileriyle birlikte yeni telefona taşınabilir, ancak bu garanti edilmez."""
KILIT_YEDEK_YENI = """Android telefonlarda Android yedeği, iPhone'da iCloud Yedekleme açıksa kilit uygulama verileriyle birlikte yeni telefona taşınabilir, ancak bu garanti edilmez."""
APPLE_SATICI = ("""Apple'ın Türkiye için geçerli şartlarına göre App Store'dan alınan içeriğin kayıtlı satıcısı Apple Distribution International Ltd.'dir, """
                """ödemeyi bu şirket alır ve ürünün lisansını satıcı verir.""")


def surum_satiri(belge):
    eski = """<p class="updated">Sürüm 5, 21 Aralık 2026 tarihinden itibaren geçerli. Önceki sürümler <a href="s4/">Sürüm 4</a>, <a href="s3/">Sürüm 3</a>, <a href="s2/">Sürüm 2</a> ve <a href="s1/">Sürüm 1</a>.</p>"""
    yeni = f"""<p class="updated">Sürüm 6, {TARIH} tarihinden itibaren geçerli. Önceki sürümler <a href="s5/">Sürüm 5</a>, <a href="s4/">Sürüm 4</a>, <a href="s3/">Sürüm 3</a>, <a href="s2/">Sürüm 2</a> ve <a href="s1/">Sürüm 1</a>.</p>"""
    return eski, yeni


def saklama(t, belge, yol):
    t = degistir(t, f"""(bu sürüm için kiratutanagim.com.tr/{belge}/s5/)""", f"""(bu sürüm için kiratutanagim.com.tr/{belge}/s6/)""", yol)
    return degistir(
        t,
        f"""Sürüm 4, 6 Aralık 2026 ile 21 Aralık 2026 arasında geçerliydi. Bu sürümler kiratutanagim.com.tr/{belge}/s1/, kiratutanagim.com.tr/{belge}/s2/, kiratutanagim.com.tr/{belge}/s3/ ve kiratutanagim.com.tr/{belge}/s4/ adreslerinde durur.""",
        f"""Sürüm 4, 6 Aralık 2026 ile 21 Aralık 2026 arasında, Sürüm 5, 21 Aralık 2026 ile {TARIH} arasında geçerliydi. Bu sürümler kiratutanagim.com.tr/{belge}/s1/, kiratutanagim.com.tr/{belge}/s2/, kiratutanagim.com.tr/{belge}/s3/, kiratutanagim.com.tr/{belge}/s4/ ve kiratutanagim.com.tr/{belge}/s5/ adreslerinde durur.""",
        yol)


# ------------------------------------------------------------------ ön bilgilendirme formu
YOL = 'on-bilgilendirme/index.html'
t = oku(YOL)
t = degistir(t, *surum_satiri('on-bilgilendirme'), YOL)
t = degistir(t, """Ödemeyi Google Play alır ve fiyat satın alma ekranında vergiler dahil gösterilir.""",
             """Ödemeyi Android telefonlarda Google Play, iPhone'da App Store alır ve fiyat satın alma ekranında vergiler dahil gösterilir.""", YOL)
# kilidin saklandığı yer
t = degistir(t, """olduğu için Google Play bu satın almayı geri yükleme imkanı sunmaz.""",
             """olduğu için Google Play ve App Store bu satın almayı geri yükleme imkanı sunmaz.""", YOL)
t = degistir(t, KILIT_YEDEK_ESKI, KILIT_YEDEK_YENI, YOL)
# uyumluluk
t = degistir(t, """<p>Uygulama Android 7.0 ve üstü sürümlerde çalışır. Satın alma için Google Play'in yüklü olduğu bir telefon ve internet bağlantısı gerekir.""",
             """<p>Uygulama Android 7.0 ve üstü sürümlerde ve iOS 16 ve üstü sürümlü iPhone'larda çalışır. Satın alma için Android'de Google Play'in yüklü olduğu bir telefon, iPhone'da App Store'a giriş yapılmış bir Apple hesabı ve internet bağlantısı gerekir.""", YOL)
# fiyat ve ödeme
t = degistir(t, """<td>Satın alma ekranında ve Google Play ödeme ekranında gösterilen tutardır.""",
             """<td>Satın alma ekranında ve Google Play ya da App Store ödeme ekranında gösterilen tutardır.""", YOL)
t = degistir(t, """<td>Tek seferlik ödeme. Google Play, hesabınızda tanımlı olan ve Google Play'in size sunduğu ödeme yöntemleriyle tahsil eder.</td>""",
             """<td>Tek seferlik ödeme. Android'de Google Play, iPhone'da App Store, hesabınızda tanımlı olan ve size sunduğu ödeme yöntemleriyle tahsil eder.</td>""", YOL)
t = degistir(t, """<td>Google Play ödeme ekranında satın almayı onayladığınızda doğar.</td>""",
             """<td>Google Play ya da App Store ödeme ekranında satın almayı onayladığınızda doğar.</td>""", YOL)
t = degistir(t, """<p>Fiyat uygulamaya sabit yazılmaz, Google Play'den alınır ve zaman içinde değişebilir.""",
             """<p>Fiyat uygulamaya sabit yazılmaz, Google Play'den ya da App Store'dan alınır ve zaman içinde değişebilir.""", YOL)
# teslim
t = degistir(t, """<p>Fiziksel bir teslimat yoktur. Google Play ödemeyi onayladığında kilit uygulama içinde açılır ve işleminiz devam eder. Bazı ödeme yöntemlerinde Google Play ödemeyi hemen onaylamaz ve ödeme onay bekler. Bu durumda ödeme onaylandıktan sonra uygulamayı açtığınızda kilit kendiliğinden açılır. Ödeme alındıktan sonra uygulama kapanırsa da kilit uygulamayı yeniden açtığınızda açılır. Ödeme onaylandıktan sonraki 3 gün""",
             """<p>Fiziksel bir teslimat yoktur. Google Play ya da App Store ödemeyi onayladığında kilit uygulama içinde açılır ve işleminiz devam eder. Bazı ödeme yöntemlerinde ya da aile onayı gereken hesaplarda ödeme hemen onaylanmaz ve onay bekler. Bu durumda ödeme onaylandıktan sonra uygulamayı açtığınızda kilit kendiliğinden açılır. Ödeme alındıktan sonra uygulama kapanırsa da kilit uygulamayı yeniden açtığınızda açılır.</p>
  <p>Android'de ödeme onaylandıktan sonraki 3 gün""", YOL)
t = degistir(t, """o ödeme tamamlanınca ya da iade edilince yeniden deneyebilirsiniz. Kilit yine açılmazsa""",
             f"""o ödeme tamamlanınca ya da iade edilince yeniden deneyebilirsiniz.</p>
  <p>{IPHONE_ISLENMEMIS} Bu durumda App Store ödeme ekranı açılmaz, kilit satın alma ekranındaki onaylarınızdan sonra açılır.</p>
  <p>Kilit yine açılmazsa""", YOL)
# cayma hakkı (mağazaların kendi iade uygulaması)
t = degistir(t, """<p>Google Play, kendi kurallarına göre satın almadan sonraki ilk 48 saat içinde iade talebinizi değerlendirebilir. Bu Google'ın kendi uygulamasıdır, satıcının tanıdığı""",
             f"""<p>{MAGAZA_IADESI}, satıcının tanıdığı""", YOL)
# ayıplı ifa ve iade
t = degistir(t, """Sözleşmeden dönmeyi ya da bedelden indirimi seçerseniz bedel Google Play üzerinden geciktirilmeden iade edilir.</p>""",
             f"""Sözleşmeden dönmeyi ya da bedelden indirimi seçerseniz bedel geciktirilmeden iade edilir. Android'de iade Google Play üzerinden yapılır. {APPLE_IADE} Apple iade etmezse ya da bu yolu kullanmak istemezseniz bedeli satıcı, bildireceğiniz banka hesabına öder. Apple'ın iade ettiği bedel ayrıca ödenmez.</p>""", YOL)
t = degistir(t, """Google Play makbuzundaki sipariş numarasını (GPA ile başlar) eklerseniz""",
             """Google Play makbuzundaki (GPA ile başlar) ya da Apple makbuzundaki sipariş numarasını eklerseniz""", YOL)
# satın alma adımları
t = degistir(t, """<li>Satın Al düğmesine dokunduğunuzda Google Play ödeme ekranı açılır.""",
             """<li>Satın Al düğmesine dokunduğunuzda Google Play ya da App Store ödeme ekranı açılır.""", YOL)
t = degistir(t, """Vazgeç düğmesiyle ya da Google Play ekranını kapatarak çıkabilirsiniz.""",
             """Vazgeç düğmesiyle ya da mağazanın ödeme ekranını kapatarak çıkabilirsiniz.""", YOL)
# saklama ve sipariş teyidi
t = saklama(t, 'on-bilgilendirme', YOL)
t = degistir(t, """Google Play ayrıca satın alma makbuzunu Google hesabınızın e-posta adresine gönderir ve satın alma, Google Play hesabınızdaki sipariş geçmişinde görünür.</p>""",
             """Ayrıca Android'de Google Play satın alma makbuzunu Google hesabınızın e-posta adresine gönderir ve satın alma, Google Play hesabınızdaki sipariş geçmişinde görünür. iPhone'da Apple makbuzu Apple hesabınızın e-posta adresine gönderir ve satın alma, Apple hesabınızın satın alma geçmişinde görünür.</p>""", YOL)
# fatura
t = degistir(t, """Satın alma kaydınız Google Play'in sipariş makbuzu ve Google Play hesabınızdaki sipariş geçmişidir.</p>""",
             """Satın alma kaydınız Google Play'in ya da Apple'ın makbuzu ve hesabınızdaki satın alma geçmişidir.</p>""", YOL)
# satışa aracılık eden platformlar
t = degistir(t, """<h2 id="platform">Satışa aracılık eden platform</h2>""", """<h2 id="platform">Satışa aracılık eden platformlar</h2>""", YOL)
t = degistir(t, """<p>Satın alma Google Play üzerinden yapılır. Google Play, satın almanın yapıldığı""",
             """<p>Android'de satın alma Google Play üzerinden yapılır. Google Play, satın almanın yapıldığı""", YOL)
t = degistir(t, """<a href="https://support.google.com/googleplay">Google Play Yardım Merkezi</a></td></tr>
  </table>""",
             f"""<a href="https://support.google.com/googleplay">Google Play Yardım Merkezi</a></td></tr>
  </table>
  <p>iPhone'da satın alma App Store üzerinden yapılır. Apple'ın Türkiye için geçerli şartlarına göre App Store'da Apple, uygulama sağlayıcılarının aracısı olarak hareket eder ve App Store'dan alınan içeriğin kayıtlı satıcısı Apple Distribution International Ltd.'dir. Ödemeyi bu şirket alır, ürünün lisansını satıcı verir. Bu belgelerdeki satıcı yükümlülükleri ve kanundan doğan haklarınız bundan etkilenmez.</p>
  <table class="info-table">
    <tr><th scope="row">App Store'u sunan şirket</th><td>Apple Distribution International Ltd.</td></tr>
    <tr><th scope="row">Adres</th><td>Hollyhill Industrial Estate, Hollyhill, Cork, İrlanda</td></tr>
    <tr><th scope="row">İletişim</th><td><a href="https://support.apple.com/tr-tr">Apple Destek</a>, Türkiye'den 00800 4488 29878</td></tr>
  </table>""", YOL)
yaz(YOL, t)
yaz('on-bilgilendirme/s6/index.html', arsiv(t, 'on-bilgilendirme', 'mesafeli-satis-sozlesmesi', 6))

# ------------------------------------------------------------------ mesafeli satış sözleşmesi
YOL = 'mesafeli-satis-sozlesmesi/index.html'
t = oku(YOL)
t = degistir(t, *surum_satiri('mesafeli-satis-sozlesmesi'), YOL)
t = degistir(t, """PDF kilidini kendi Google Play hesabıyla satın alan kişidir.""",
             """PDF kilidini kendi Google Play ya da Apple hesabıyla satın alan kişidir.""", YOL)
t = degistir(t, """<p>Satın alma, ödemenin satıcı adına tahsil edildiği Google Play üzerinden yapılır. Google Play'in bilgileri Ön Bilgilendirme Formu'nda yazılıdır.</p>""",
             f"""<p>Android'de satın alma, ödemenin satıcı adına tahsil edildiği Google Play üzerinden yapılır. iPhone'da satın alma App Store üzerinden yapılır. {APPLE_SATICI} Bu, satıcının bu sözleşmedeki yükümlülüklerini değiştirmez. Google Play'in ve App Store'un bilgileri Ön Bilgilendirme Formu'nda yazılıdır.</p>""", YOL)
# ürünün kapsamı
t = degistir(t, """kilit kaybolabilir ve Google Play bu satın almayı geri yükleyemez.""",
             """kilit kaybolabilir ve Google Play ya da App Store bu satın almayı geri yükleyemez.""", YOL)
t = degistir(t, KILIT_YEDEK_ESKI, KILIT_YEDEK_YENI, YOL)
t = degistir(t, """<li>Uygulama Android 7.0 ve üstü sürümlerde çalışır.</li>""",
             """<li>Uygulama Android 7.0 ve üstü sürümlerde ve iOS 16 ve üstü sürümlü iPhone'larda çalışır.</li>""", YOL)
# fiyat ve ödeme
t = degistir(t, """<p>Fiyat, satın alma ekranında gösterilen ve Google Play ödeme ekranında onayladığınız tutardır. Tüm vergiler dahildir ve başka bir masraf eklenmez. Ödemeyi Google Play, hesabınızda""",
             """<p>Fiyat, satın alma ekranında gösterilen ve Google Play ya da App Store ödeme ekranında onayladığınız tutardır. Tüm vergiler dahildir ve başka bir masraf eklenmez. Ödemeyi Android'de Google Play, iPhone'da App Store, hesabınızda""", YOL)
t = degistir(t, """Satın alma kaydınız Google Play'in sipariş makbuzu ve sipariş geçmişinizdir.</p>""",
             """Satın alma kaydınız Google Play'in ya da Apple'ın makbuzu ve satın alma geçmişinizdir.</p>""", YOL)
# sözleşmenin kurulması
t = degistir(t, """ve ardından Google Play ödeme ekranında ödemeyi onaylamanızla kurulur. Ödeme yükümlülüğü Google Play ödeme ekranındaki onayla doğar. Bu onaydan önce Vazgeç düğmesiyle ya da Google Play ekranını kapatarak ücret ödemeden çıkabilirsiniz.</p>""",
             """ve ardından Google Play ya da App Store ödeme ekranında ödemeyi onaylamanızla kurulur. Ödeme yükümlülüğü bu ödeme ekranındaki onayla doğar. Bu onaydan önce Vazgeç düğmesiyle ya da mağazanın ödeme ekranını kapatarak ücret ödemeden çıkabilirsiniz. iPhone'da daha önce alınıp hiçbir tutanağa işlenemeyen bir ödeme varsa (6. madde) sözleşme satın alma ekranındaki onaylarınızla kurulur, o ödeme bu satın almada kullanılır ve yeni bir ödeme alınmaz.</p>""", YOL)
# ifa
t = degistir(t, """Satıcı, Google Play ödemeyi onayladığında kilidi uygulama içinde açar.""",
             """Satıcı, Google Play ya da App Store ödemeyi onayladığında kilidi uygulama içinde açar.""", YOL)
t = degistir(t, """kendiliğinden açılır. Ödeme onaylandıktan sonraki 3 gün""", """kendiliğinden açılır. Android'de ödeme onaylandıktan sonraki 3 gün""", YOL)
t = degistir(t, """o ödeme tamamlanınca ya da iade edilince yeniden deneyebilirsiniz. Siparişiniz ödeme onaylandığında uygulama içinde teyit edilir. Google Play ayrıca makbuzu Google hesabınızın e-posta adresine gönderir.</p>""",
             f"""o ödeme tamamlanınca ya da iade edilince yeniden deneyebilirsiniz. {IPHONE_ISLENMEMIS} Siparişiniz ödeme onaylandığında uygulama içinde teyit edilir. Ayrıca Android'de Google Play makbuzu Google hesabınızın, iPhone'da Apple makbuzu Apple hesabınızın e-posta adresine gönderir.</p>""", YOL)
# ayıplı ifa ve iade
t = degistir(t, """Sözleşmeden dönmeyi ya da bedelden indirimi seçerseniz satıcı bedeli Google Play üzerinden geciktirmeden iade eder.</p>""",
             f"""Sözleşmeden dönmeyi ya da bedelden indirimi seçerseniz satıcı bedeli geciktirmeden iade eder. Android'de iade Google Play üzerinden yapılır. {APPLE_IADE} Apple iade etmezse ya da bu yolu kullanmak istemezseniz satıcı bedeli bildireceğiniz banka hesabına öder. Apple'ın iade ettiği bedel ayrıca ödenmez.</p>""", YOL)
t = degistir(t, """<p>Google Play, kendi kurallarına göre satın almadan sonraki ilk 48 saat içinde iade talebinizi değerlendirebilir. Bu Google'ın kendi uygulamasıdır, satıcının tanıdığı""",
             f"""<p>{MAGAZA_IADESI}, satıcının tanıdığı""", YOL)
# tarafların yükümlülükleri
t = degistir(t, """Siz de bedeli Google Play aracılığıyla ödemekle yükümlüsünüz.""",
             """Siz de bedeli Google Play ya da App Store aracılığıyla ödemekle yükümlüsünüz.""", YOL)
t = saklama(t, 'mesafeli-satis-sozlesmesi', YOL)
yaz(YOL, t)
yaz('mesafeli-satis-sozlesmesi/s6/index.html', arsiv(t, 'mesafeli-satis-sozlesmesi', 'on-bilgilendirme', 6))

# ------------------------------------------------------------------ kullanım şartları (Sürüm 4, eski sürümün kopyası s3)
YOL = 'kullanim-sartlari/index.html'
t = oku(YOL)
s3 = arsiv(t, 'kullanim-sartlari', '-', 3)
s3 = degistir(s3, """<p class="updated">Sürüm 3, 21 Aralık 2026 tarihinden itibaren geçerli. Önceki sürümler <a href="../s2/">Sürüm 2</a> ve <a href="../s1/">Sürüm 1</a>.</p>""",
              f"""<p class="updated">Sürüm 3. 21 Aralık 2026 ile {TARIH} arasında geçerliydi. Güncel sürüm için <a href="../">Kullanım Şartları</a>.</p>""", 'kullanim-sartlari/s3')
yaz('kullanim-sartlari/s3/index.html', s3)
t = degistir(t, """<p class="updated">Sürüm 3, 21 Aralık 2026 tarihinden itibaren geçerli. Önceki sürümler <a href="s2/">Sürüm 2</a> ve <a href="s1/">Sürüm 1</a>.</p>""",
             f"""<p class="updated">Sürüm 4, {TARIH} tarihinden itibaren geçerli. Önceki sürümler <a href="s3/">Sürüm 3</a>, <a href="s2/">Sürüm 2</a> ve <a href="s1/">Sürüm 1</a>.</p>""", YOL)
t = degistir(t, """İsterseniz Google ile giriş yapıp bulut yedeklemeyi açabilirsiniz. Bu durumda verilerinizin nasıl işlendiği <a href="../gizlilik/">Gizlilik Politikası</a>'nda açıklanmıştır.</p>""",
             """Android'de isterseniz Google ile giriş yapıp bulut yedeklemeyi açabilirsiniz. Bu durumda verilerinizin nasıl işlendiği <a href="../gizlilik/">Gizlilik Politikası</a>'nda açıklanmıştır. Google ile giriş ve bulut yedekleme iPhone'da yoktur.</p>""", YOL)
t = degistir(t, """uygulamaya sabit yazılmaz ve Google Play'den alınır. Ödeme Google Play'in kendi ödeme altyapısıyla alınır.""",
             """uygulamaya sabit yazılmaz ve Android'de Google Play'den, iPhone'da App Store'dan alınır. Ödeme Google Play'in ya da App Store'un kendi ödeme altyapısıyla alınır.""", YOL)
t = degistir(t, """Kilidin açıldığı bilgisi telefonunuzda saklanır, Google Drive yedeğine dahil edilmez ve Google Play bu satın almayı geri yükleyemez.""",
             """Kilidin açıldığı bilgisi telefonunuzda saklanır, Google Drive yedeğine dahil edilmez ve Google Play ya da App Store bu satın almayı geri yükleyemez. iPhone'da iCloud Yedekleme açıksa kilit uygulama verileriyle birlikte iCloud yedeğine girebilir.""", YOL)
t = degistir(t, """Satın alma kaydınız Google Play'in sipariş makbuzu ve Google Play hesabınızdaki sipariş geçmişidir.""",
             """Satın alma kaydınız Google Play'in ya da Apple'ın makbuzu ve hesabınızdaki satın alma geçmişidir.""", YOL)
t = degistir(t, """Sözleşmeden dönmeyi ya da bedelden indirimi seçerseniz ödemenizi Google Play üzerinden geciktirmeden iade ederiz. Google Play ayrıca kendi kurallarına göre satın almadan sonraki ilk 48 saat içinde iade talebinizi değerlendirebilir. Bu Google'ın kendi uygulamasıdır ve kanuni haklarınızı sınırlamaz.""",
             f"""Sözleşmeden dönmeyi ya da bedelden indirimi seçerseniz ödemenizi geciktirmeden iade ederiz. Android'de iade Google Play üzerinden yapılır. {APPLE_IADE} Apple iade etmezse ya da bu yolu kullanmak istemezseniz bedeli banka hesabınıza öderiz. {MAGAZA_IADESI} ve kanuni haklarınızı sınırlamaz.""", YOL)
yaz(YOL, t)

# ------------------------------------------------------------------ gizlilik politikası (sürüm yok, tarih değişir)
YOL = 'gizlilik/index.html'
t = oku(YOL)
t = degistir(t, 'Son güncelleme 21 Aralık 2026', f'Son güncelleme {TARIH}', YOL)
t = degistir(t, """İsterseniz Google ile giriş yapıp yedeklemeyi açabilirsiniz.""",
             """Android'de isterseniz Google ile giriş yapıp yedeklemeyi açabilirsiniz.""", YOL)
t = degistir(t, """Bir tutanağın PDF kilidi için yaptığınız ödemeyi Google Play alır, kart ve ödeme bilgileriniz bize iletilmez.""",
             """Bir tutanağın PDF kilidi için yaptığınız ödemeyi Android'de Google Play, iPhone'da App Store alır, kart ve ödeme bilgileriniz bize iletilmez.""", YOL)
# iPhone'da iCloud yedeği
t = degistir(t, """Android 12 ve sonrasında telefondan telefona doğrudan aktarımda fotoğraflar da yeni telefona taşınır, daha eski sürümlerde taşınmaz.</p>""",
             """Android 12 ve sonrasında telefondan telefona doğrudan aktarımda fotoğraflar da yeni telefona taşınır, daha eski sürümlerde taşınmaz.</p>
  <p>iPhone'da iCloud Yedekleme açıksa uygulama verileri, tutanak fotoğrafları ve kira sözleşmesi formuna yazdığınız bilgiler dahil, Apple hesabınızdaki iCloud yedeğine girebilir. Bu yedeği Apple yönetir, biz erişemeyiz. Bu yedekten kurulan ya da eski iPhone'dan aktarılan yeni iPhone'a tutanaklar fotoğraflarıyla birlikte taşınabilir.</p>""", YOL)
t = degistir(t, """bilgisi telefonunuzdaki harita uygulamasında (örneğin Google Haritalar) açılır.""",
             """bilgisi Google Haritalar'da (telefonunuzda uygulaması yoksa tarayıcıda) açılır.""", YOL)
# Google ile giriş yalnız Android
t = degistir(t, """<p>Uygulamaya giriş yapmak tamamen isteğe bağlıdır ve giriş yapmadan tüm özellikler çalışır.""",
             """<p>Uygulamaya giriş yapmak tamamen isteğe bağlıdır ve giriş yapmadan tüm özellikler çalışır. Google ile giriş ve Drive yedeği yalnız Android'de vardır, iPhone'da yoktur.""", YOL)
# satın almalar
t = degistir(t, """<p>Bir tutanağın PDF kilidini satın aldığınızda ödemeyi Google Play alır ve ödeme işlemi Google ile sizin aranızda gerçekleşir. Kart ve ödeme bilgileriniz bize iletilmez. Google'ın bu işlemdeki veri işlemesi Google Play ve Google Payments gizlilik bildirimlerine tabidir.</p>""",
             """<p>Bir tutanağın PDF kilidini satın aldığınızda ödemeyi Android'de Google Play, iPhone'da App Store alır ve ödeme işlemi Google ya da Apple ile sizin aranızda gerçekleşir. Kart ve ödeme bilgileriniz bize iletilmez. Google'ın bu işlemdeki veri işlemesi Google Play ve Google Payments gizlilik bildirimlerine, Apple'ınki Apple'ın gizlilik politikasına tabidir.</p>""", YOL)
t = degistir(t, """<p>Uygulama satın alma bilgisini sunucularımıza ya da Google Play dışında bir hizmete göndermez. Hangi tutanağın kilidinin açıldığı,""",
             """<p>Uygulama satın alma bilgisini sunucularımıza ya da Google Play ve App Store dışında bir hizmete göndermez. Android'de hangi tutanağın kilidinin açıldığı,""", YOL)
t = degistir(t, """Kilit, süren satın alma bilgisi ve işlem jetonu uygulama verilerinin parçası olduğu için Android'in cihaz yedeği açıksa o yedeğe girebilir.</p>""",
             """Kilit, süren satın alma bilgisi ve işlem jetonu uygulama verilerinin parçası olduğu için Android'in cihaz yedeği açıksa o yedeğe girebilir.</p>
  <p>iPhone'da hangi tutanağın kilidinin açıldığı, Apple'ın satın almaya verdiği işlem numarası ve her satın alma için rastgele üretilen bir sipariş kimliği, kimliğin hangi tutanak için üretildiğiyle birlikte telefonunuzda saklanır. Sipariş kimliği, ödemenin doğru tutanağa işlenmesi için satın alma sırasında Apple'a iletilir ve Apple'ın satın alma kaydına girer. Adınızdan, e-posta adresinizden ya da Apple hesabınızdan üretilmez. Bu bilgiler uygulama verilerinin parçası olduğu için iCloud Yedekleme açıksa yedeğe girebilir.</p>""", YOL)
t = degistir(t, """Bir sipariş hakkında bize yazdığınızda siparişinizi Google Play Console'da e-posta adresinizle bulabiliriz.</p>""",
             """Bir sipariş hakkında bize yazdığınızda siparişinizi Google Play Console'da e-posta adresinizle bulabiliriz. App Store'daki satışlar için Apple bize App Store Connect'te toplu satış raporları sunar. Bu raporlar ürün, adet, tutar, ülke ve cihaz türü gibi bilgileri içerir, adınızı, e-posta adresinizi ya da adresinizi içermez. iPhone'da yaptığınız bir satın alma hakkında bize yazdığınızda satın almanın kaydını Apple makbuzundaki sipariş numarasıyla Apple'dan sorgulayabiliriz.</p>""", YOL)
t = degistir(t, """<p>Google Play Console'dan indirdiğimiz satış kayıtlarını""", """<p>Google Play Console'dan ve App Store Connect'ten indirdiğimiz satış kayıtlarını""", YOL)
t = degistir(t, """Google Play Console'daki kayıtlar Google'ın saklama süresine tabidir.""",
             """Google Play Console'daki kayıtlar Google'ın, App Store Connect'tekiler Apple'ın saklama süresine tabidir.""", YOL)
t = degistir(t, """e-posta adresinizi ve gönderdiğiniz sipariş numarasını yalnızca talebinizi sonuçlandırmak için kullanırız.</p>""",
             """e-posta adresinizi ve gönderdiğiniz sipariş numarasını yalnızca talebinizi sonuçlandırmak için kullanırız. Apple'ın iade etmediği ya da Apple'dan istemediğiniz bir bedeli banka hesabınıza ödememiz gerekirse bildirdiğiniz ad soyad ve IBAN'ı yalnız bu ödeme için kullanırız. Ödeme kaydı satış kayıtlarıyla aynı süre saklanır.</p>""", YOL)
# silme
t = degistir(t, """Menü adları telefona göre değişebilir.""",
             """Menü adları telefona göre değişebilir. iPhone'da iCloud Yedekleme açıksa uygulama verilerinin bir kopyası iCloud yedeğinizde kalabilir. Apple hesabınızın iCloud ayarlarındaki yedekler bölümünden KiraTutanağım'ın yedeklenmesini kapatabilir ve yedekteki verilerini silebilirsiniz.""", YOL)
# veri sorumlusu, amaçlar ve hukuki sebepler
t = degistir(t, """e-posta ve Google Play Console'un sunduğu sipariş raporları aracılığıyla""",
             """e-posta, Google Play Console'un sunduğu sipariş raporları ve App Store Connect'in sunduğu satış raporları aracılığıyla""", YOL)
t = degistir(t, """<strong>Google ile giriş ve Drive yedeği.</strong>""", """<strong>Google ile giriş ve Drive yedeği (Android).</strong>""", YOL)
t = degistir(t, """Google Play Console'da ve indirdiğimiz dökümlerde saklanır.</li>""",
             """Google Play Console'da ve indirdiğimiz dökümlerde saklanır. App Store'daki satışlar için App Store Connect raporlarındaki toplu bilgiler (ürün, adet, tutar, ülke, cihaz türü) aynı amaçlarla işlenir.</li>""", YOL)
t = degistir(t, """(kilidin açıldığı tutanak, süren satın almanın tutanağı, rastgele kurulum kimliği).""",
             """(kilidin açıldığı tutanak, süren satın almanın tutanağı, Android'de rastgele kurulum kimliği, iPhone'da her satın alma için rastgele sipariş kimliği ve Apple'ın işlem numarası).""", YOL)
t = degistir(t, """Telefonunuzda tutulur, kurulum kimliği yalnız satın almayla birlikte Google Play'e iletilir.</li>""",
             """Telefonunuzda tutulur. Kurulum kimliği yalnız satın almayla birlikte Google Play'e, sipariş kimliği yalnız satın almayla birlikte Apple'a iletilir.</li>
    <li><strong>İade ödemesi bilgisi</strong> (ad soyad, IBAN). Apple'ın iade etmediği ya da Apple'dan istemediğiniz bir bedeli banka hesabınıza ödemek için sözleşmenin ifası sebebiyle (m.5/2-c), ödeme kaydını kanunda öngörülen süre boyunca saklamak için hukuki yükümlülüğümüzü yerine getirmek sebebiyle (m.5/2-ç) işlenir. Ödemeyi yaptığımız bankaya iletilir.</li>""", YOL)
t = degistir(t, """Sentry (hata kayıtları) ve Google (e-posta ve Google Play) yurt dışında yerleşik şirketlerdir""",
             """Sentry (hata kayıtları), Google (e-posta ve Google Play) ve Apple (App Store) yurt dışında yerleşik şirketlerdir""", YOL)
t = degistir(t, """e-posta yazışmaları ve satış kayıtları yurt dışına aktarılır.""",
             """e-posta yazışmaları, satış kayıtları ve satın almayla mağazaya iletilen kimlikler yurt dışına aktarılır.""", YOL)
t = degistir(t, """Google Drive yedeği ise sizin tercihinizle kendi Google hesabınıza yazılır.""",
             """Google Drive yedeği ise sizin tercihinizle kendi Google hesabınıza, iCloud yedeği de sizin tercihinizle kendi Apple hesabınıza yazılır.""", YOL)
yaz(YOL, t)

# ------------------------------------------------------------------ site haritası (yalnız gerçek tarihle)
m = re.fullmatch(r'(\d{1,2}) (\S+) (\d{4})', TARIH)
if m and m.group(2) in AYLAR:
    iso = f'{m.group(3)}-{AYLAR[m.group(2)]:02d}-{int(m.group(1)):02d}'
    YOL = 'sitemap.xml'
    t = oku(YOL)
    for sayfa in ('gizlilik', 'kullanim-sartlari'):
        t = re.sub(rf'(<loc>https://kiratutanagim\.com\.tr/{sayfa}/</loc><lastmod>)[0-9-]+(</lastmod>)', rf'\g<1>{iso}\2', t)
    yaz(YOL, t)

print('tamam, tarih:', TARIH)
