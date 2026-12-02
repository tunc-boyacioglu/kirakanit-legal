#!/usr/bin/env python3
"""Ana sayfadaki hareketli girişin kare dizisini üretir: koridorda ön kapıya yürüyüş, 120 kare.
Kaynak, KiraTutanağım'ın Gemini ile üretilmiş açılış videosu. Çıktı assets/kare/{yatay,dikey}/NNN.webp,
masaüstü için 1280x720, telefon için kapıyı ortalayan 480x720 dikey kesit.
'_' ile başladığı için bu klasör siteye yayınlanmaz (GitHub Pages / Jekyll).
Kullanım: python3 _uretim/film_kareleri.py"""
import os
import shutil
import subprocess
import tempfile
from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.expanduser('~/Desktop/KiraTutanağım')
KAYNAK = {
    'hol': os.path.join(EV, 'Açılış videosu', 'kaynak - gemini_generated_video_47374249.mp4'),
}
G, Y, DG = 1280, 720, 480   # kaynak genişlik, yükseklik, dikey kesit genişliği

# (kaynak, ilk kare, son kare (dahil), adım, dikey kesit merkezi için {kaynak kare: x})
PARCALAR = [
    ('hol', 0, 238, 2, {0: 712}),
]
KALITE_YATAY, KALITE_DIKEY = '68', '66'


def merkez(tablo, k):
    noktalar = sorted(tablo.items())
    if k <= noktalar[0][0]:
        return noktalar[0][1]
    for (k0, x0), (k1, x1) in zip(noktalar, noktalar[1:]):
        if k0 <= k <= k1:
            return x0 + (x1 - x0) * (k - k0) / (k1 - k0)
    return noktalar[-1][1]


def yakinlas(im, olcek):
    if abs(olcek - 1) < 1e-3:
        return im
    w, h = int(G / olcek), int(Y / olcek)
    x, y = (G - w) // 2, (Y - h) // 2
    return im.crop((x, y, x + w, y + h)).resize((G, Y), Image.LANCZOS)


def main():
    gecici = tempfile.mkdtemp(prefix='film-kare-')
    try:
        kareler = {}
        kullanilan = {p[0] for p in PARCALAR if p[0] != 'gecis'} | {p[1][0] for p in PARCALAR if p[0] == 'gecis'}
        for ad, yol in KAYNAK.items():
            if ad not in kullanilan:
                continue
            hedef = os.path.join(gecici, ad)
            os.makedirs(hedef)
            subprocess.run(['ffmpeg', '-v', 'error', '-i', yol, '-vf', 'fps=24', '-start_number', '0',
                            os.path.join(hedef, '%03d.png')], check=True)
            kareler[ad] = lambda k, hedef=hedef: Image.open(os.path.join(hedef, '%03d.png' % k)).convert('RGB')

        dizi = []   # (görüntü üreten işlev, dikey merkez, etiket)
        for parca in PARCALAR:
            if parca[0] == 'gecis':
                (a_ad, a_k, a_x), (b_ad, b_k, b_x), adet = parca[1], parca[2], parca[3]
                # Kapıdan girerken içerinin ışığı: görüntü ileri itilerek beyaza açılır, salon beyazdan belirir.
                # İki görüntü hiç üst üste binmez (yapay zekâ videosundaki 'duvar saydamlaşıyor' görüntüsü olmasın).
                beyaz = Image.new('RGB', (G, Y), (255, 253, 249))
                for i in range(1, adet + 1):
                    t = i / (adet + 1)
                    def uret(t=t, a_ad=a_ad, a_k=a_k, b_ad=b_ad, b_k=b_k):
                        if t < 0.5:
                            u = t / 0.5
                            return Image.blend(yakinlas(kareler[a_ad](a_k), 1 + 0.12 * u), beyaz, 0.92 * u)
                        u = (t - 0.5) / 0.5
                        return Image.blend(yakinlas(kareler[b_ad](b_k), 1.08 - 0.08 * u), beyaz, 0.92 * (1 - u))
                    dizi.append((uret, a_x if t < 0.5 else b_x, 'geçiş'))
            else:
                ad, ilk, son, adim, tablo = parca
                for k in range(ilk, son + 1, adim):
                    dizi.append((lambda ad=ad, k=k: kareler[ad](k), merkez(tablo, k), f'{ad} {k}'))

        cikti = os.path.join(KOK, 'assets', 'kare')
        for alt in ('yatay', 'dikey'):
            klasor = os.path.join(cikti, alt)
            for f in os.listdir(klasor):
                if f.endswith('.webp'):
                    os.remove(os.path.join(klasor, f))
        png = os.path.join(gecici, 'k.png')
        onceki = None
        for i, (uret, cx, etiket) in enumerate(dizi):
            im = uret()
            im.save(png)
            subprocess.run(['cwebp', '-quiet', '-q', KALITE_YATAY, '-m', '6', '-sharp_yuv', png, '-o',
                            os.path.join(cikti, 'yatay', '%03d.webp' % i)], check=True)
            cx = int(round(min(max(cx, DG / 2), G - DG / 2)))
            im.crop((cx - DG // 2, 0, cx + DG // 2, Y)).save(png)
            subprocess.run(['cwebp', '-quiet', '-q', KALITE_DIKEY, '-m', '6', '-sharp_yuv', png, '-o',
                            os.path.join(cikti, 'dikey', '%03d.webp' % i)], check=True)
            ad = etiket.split()[0]
            if ad != onceki:
                print(f'{i:3d}  {etiket}')
                onceki = ad
        print('toplam', len(dizi), 'kare, son', dizi[-1][2])
    finally:
        shutil.rmtree(gecici, ignore_errors=True)


if __name__ == '__main__':
    main()
