from ursina import *
from pathlib import Path
from PIL import Image as PILImage
import random
import math
from time import perf_counter

app = Ursina()
# Do not require a separate font file to launch the game.
_font = Path(__file__).resolve().parent / 'DejaVuSans.ttf'
if _font.is_file():
    Text.default_font = str(_font)
window.title = 'TROY'
window.color = color.black


# ===============================================================
#  RENK YARDIMCILARI: r, g, b degerlerini 0-255 olarak yaz
# ===============================================================
def renk(r, g, b, a=255):
    r = max(0, min(255, r))
    g = max(0, min(255, g))
    b = max(0, min(255, b))
    return color.Color(r / 255, g / 255, b / 255, a / 255)


# ===============================================================
#  AYARLAR (istedigin gibi degistirebilirsin)
# ===============================================================
BOYUT = 296                # dunya 296x296 (eski dunyanin yaklasik 55 kati alan)
ADIM = 2.0                 # arazi ucgenlerinin buyuklugu (kucuk = daha detayli ama yavas)
SU_SEVIYESI = 2.0          # bu yuksekligin altinda su olur
KOY_SAYISI = 6
EV_SAYISI = 7              # her koyde 7 ev
KOYLU_SAYISI = 4           # her koyde 4 koylu
KOY_IC = 38                # koyun tamamen duz oldugu yaricap
KOY_DIS = 50               # koyun etrafinda arazinin yumusadigi yaricap

AGAC_SAYISI = 650
KAYA_SAYISI = 300
KRISTAL_SAYISI = 30
KASA_SAYISI = 70
CICEK_SAYISI = 220
CALI_SAYISI = 110
BULUT_SAYISI = 40
HAYVAN_SAYILARI = {'inek': 25, 'koyun': 30, 'domuz': 20, 'at': 15}
SIS_RENGI = (154, 181, 193)

NESNE_MESAFELERI = [35, 50, 70]    # bu mesafeden yakin nesneler gorunur
COZUNURLUKLER = [(1280, 720), (1600, 900), (1920, 1080)]
FOV_DEGERLERI = [70, 80, 90, 100, 110]
HASSASIYET = [20, 40, 60, 80]

# Karakter secenekleri
TEN_RENKLERI = [(255, 224, 189), (241, 194, 125), (224, 172, 105),
                (198, 134, 66), (141, 85, 36), (100, 60, 30)]
TISORT_RENKLERI = [(200, 50, 50), (50, 110, 200), (60, 170, 80), (230, 200, 60),
                   (240, 240, 240), (40, 40, 40), (170, 80, 190), (230, 130, 40)]
PANTOLON_RENKLERI = [(50, 70, 120), (40, 40, 50), (110, 85, 60),
                     (80, 100, 70), (140, 140, 150), (130, 50, 50)]
# (ad, renk, arkada sac var mi)
SAC_STILLERI = [('Yok', None, False), ('Siyah Sac', (30, 25, 25), True),
                ('Kahve Sac', (110, 70, 40), True), ('Sari Sac', (230, 200, 90), True),
                ('Kirmizi Bere', (200, 40, 50), False), ('Mavi Kask', (60, 110, 200), False)]

# Alet, esya ve zirh
ARAC_SIRASI = ['el', 'balta', 'kazma', 'kilic', 'mizrak', 'olta']
ARAC_ADLARI = {'el': 'El', 'balta': 'Balta', 'kazma': 'Kazma', 'kilic': 'Kilic',
               'mizrak': 'Mizrak', 'olta': 'Olta'}
HASAR = {'el': 1, 'balta': 2, 'kazma': 2, 'kilic': 4, 'mizrak': 5, 'olta': 1}   # hayvan ve yaratiklara
MENZIL = {'mizrak': 6.5}
KASK_MAX = 40.0
ZIRH_MAX = 80.0

ESYA_ADLARI = {
    'odun': 'Odun', 'tas': 'Tas', 'komur': 'Komur', 'linyit': 'Linyit', 'bor': 'Bor',
    'cakmaktasi': 'Cakmaktasi', 'demir': 'Demir', 'elmas': 'Elmas', 'zumrut': 'Zumrut',
    'kum': 'Kum', 'et': 'Cig Et', 'balik': 'Balik', 'pismis_et': 'Pismis Et',
    'pismis_balik': 'Pismis Balik', 'kemik': 'Kemik', 'kumas': 'Kumas', 'tahta': 'Tahta',
    'kagit': 'Kagit', 'kitap': 'Kitap', 'cam': 'Cam', 'sise': 'Sise', 'civi': 'Civi',
    'ocak': 'Ocak', 'masa': 'Masa', 'sandalye': 'Sandalye', 'koltuk': 'Koltuk',
    'yatak': 'Yatak', 'sandik': 'Sandik', 'perde': 'Perde', 'hali': 'Hali',
    'mesale': 'Mesale', 'oda_lambasi': 'Oda Lambasi', 'lamba_anahtari': 'Lamba Anahtari',
    'satranc': 'Satranc', 'ev_susu': 'Ev Susu', 'tabela': 'Tabela', 'top': 'Top',
    'orumcek_agi': 'Orumcek Agi', 'diken': 'Diken', 'muzik_diski': 'Muzik Diski',
}
YERLESTIRILEBILIR = ['ocak', 'masa', 'sandalye', 'koltuk', 'yatak', 'sandik', 'perde', 'hali',
                     'mesale', 'oda_lambasi', 'lamba_anahtari', 'satranc', 'ev_susu', 'tabela',
                     'top', 'orumcek_agi', 'diken', 'kitap']
YERLESIM_YARICAPI = {'ocak': 0.65, 'masa': 0.8, 'sandalye': 0.35, 'koltuk': 0.9, 'yatak': 1.0,
                     'sandik': 0.5, 'mesale': 0.15, 'oda_lambasi': 0.2, 'lamba_anahtari': 0.15,
                     'tabela': 0.15, 'ev_susu': 0.2, 'satranc': 0.0, 'hali': 0.0, 'perde': 0.2,
                     'top': 0.0, 'orumcek_agi': 0.0, 'diken': 0.0, 'kitap': 0.0}

# (kategori, esya, malzemeler, adet, aciklama)
KATEGORILER = ['Alet', 'Zirh', 'Malzeme', 'Mobilya', 'Isik', 'Esya', 'Diger']
TARIFLER = [
    ('Alet', 'balta', {'odun': 3, 'tas': 2}, 1, 'Agaclari 2 kat hizli keser'),
    ('Alet', 'kazma', {'odun': 3, 'tas': 3}, 1, 'Madenleri 2 kat hizli cikarir'),
    ('Alet', 'kilic', {'odun': 2, 'tas': 4, 'cakmaktasi': 1}, 1, 'Yaratiklara 4 hasar'),
    ('Alet', 'mizrak', {'odun': 3, 'cakmaktasi': 2}, 1, 'Uzun menzil, 5 hasar'),
    ('Alet', 'olta', {'odun': 3, 'kumas': 2, 'civi': 1}, 1, 'Suya bak ve sol tikla'),
    ('Zirh', 'kask', {'demir': 4}, 1, 'Kafani korur (40 dayaniklilik)'),
    ('Zirh', 'zirh', {'demir': 8, 'kumas': 3}, 1, 'Govdeni korur (80 dayaniklilik)'),
    ('Zirh', 'canta', {'kumas': 6, 'civi': 2}, 1, 'Esya limiti 60 -> 150'),
    ('Malzeme', 'tahta', {'odun': 1}, 2, 'Mobilya icin'),
    ('Malzeme', 'kagit', {'odun': 1}, 2, 'Kitap ve ev susu icin'),
    ('Malzeme', 'kitap', {'kagit': 3, 'kumas': 1}, 1, 'Dekor olarak yerlestirilir'),
    ('Malzeme', 'sise', {'cam': 2}, 1, 'Dekor ve malzeme'),
    ('Malzeme', 'civi', {'demir': 1}, 4, 'Mobilya ve aletler icin'),
    ('Mobilya', 'masa', {'tahta': 4}, 1, 'Ev dekoru'),
    ('Mobilya', 'sandalye', {'tahta': 2}, 1, 'E ile otur'),
    ('Mobilya', 'koltuk', {'tahta': 4, 'kumas': 4}, 1, 'E ile otur'),
    ('Mobilya', 'yatak', {'tahta': 3, 'kumas': 4}, 1, 'Geceleri uyu, dogma noktasi'),
    ('Mobilya', 'sandik', {'tahta': 6, 'civi': 2}, 1, 'Esya saklar'),
    ('Mobilya', 'perde', {'kumas': 3, 'tahta': 1}, 1, 'Ev dekoru'),
    ('Mobilya', 'hali', {'kumas': 4}, 1, 'Ev dekoru'),
    ('Isik', 'mesale', {'odun': 1, 'komur': 1}, 1, 'Isik ve sicaklik verir'),
    ('Isik', 'oda_lambasi', {'cam': 1, 'civi': 1, 'linyit': 1}, 1, 'E ile ac/kapat'),
    ('Isik', 'lamba_anahtari', {'civi': 2, 'demir': 1}, 1, 'Yakin lambalari ac/kapatir'),
    ('Esya', 'ocak', {'tas': 8, 'komur': 2}, 1, 'Pisirir ve eritir'),
    ('Esya', 'satranc', {'tahta': 4, 'tas': 2}, 1, 'Ev dekoru'),
    ('Esya', 'ev_susu', {'kagit': 2, 'odun': 1}, 1, 'Ev dekoru'),
    ('Esya', 'tabela', {'tahta': 2, 'civi': 1}, 1, 'E ile yazisini degistir'),
    ('Esya', 'top', {'kumas': 4}, 1, 'Ona vur, tekmele'),
    ('Diger', 'orumcek_agi', {'kumas': 2}, 1, 'Yaratiklari yavaslatir'),
    ('Diger', 'diken', {'civi': 4, 'odun': 2}, 1, 'Yaratiklara hasar verir'),
    ('Diger', 'muzik_diski', {'bor': 1, 'linyit': 2, 'kagit': 1}, 1, 'Envanterden cal'),
]
OCAK_TARIFLERI = {'et': ('pismis_et', 6), 'balik': ('pismis_balik', 6), 'kum': ('cam', 8)}
OCAK_YAKITLARI = {'odun': 10, 'komur': 25, 'linyit': 18}
TABELA_YAZILARI = ['EV', 'TEHLIKE!', 'KOY', 'ATOLYE', 'DUKKAN', 'HOS GELDIN']

# Gun ve gece
GUN_SURESI = 300.0          # bir gunun (gunduz + gece) saniye olarak uzunlugu
BASLANGIC_SAATI = 0.08      # 0 = gun dogumu
BOSS_GECESI = 5             # bu gece buyuk golem gelir
YARATIK_LIMIT = 8           # ayni anda en fazla (gun sayisi kadar artar)

# Koylu isimleri
KADIN_ISIMLERI = ['Ayse', 'Fatma', 'Zeynep', 'Elif', 'Emine', 'Hatice', 'Meryem', 'Havva', 'Sevgi', 'Gul']
ERKEK_ISIMLERI = ['Ahmet', 'Mehmet', 'Ali', 'Mustafa', 'Hasan', 'Huseyin', 'Yusuf', 'Omer', 'Kemal', 'Can']
KIZ_ISIMLERI = ['Defne', 'Ecrin', 'Asya', 'Nehir', 'Ela', 'Mina']
OGLAN_ISIMLERI = ['Emir', 'Arda', 'Kerem', 'Baran', 'Efe', 'Kaan']

# ===============================================================
#  OYUN DURUMU
# ===============================================================
durum = 'menu'       # menu / karakter / sunucu / ayarlar / yukleniyor / oyun / duraklat / uretim
ayar_donus = 'ana'
oyuncu = None
oyuncu_pivot = None
oyuncu_vy = 0.0
oyuncu_yerde = True
baslangic = (BOYUT / 2, 10, BOYUT / 2)
dunya_ogeleri = []         # arazi parcalari, su, bulutlar vb.
arazi_parcalari = []
koyler = []
H = []                     # yukseklik tablosu
nesneler = []              # dunyadaki tum nesnelerin verisi
hucreler = {}              # nesneleri bolgelere ayirir (hizli arama icin)
aktifler = []              # su an gercekten olusturulmus nesneler
engeller = {}              # carpisma kutulari ve daireleri
doluluk = {}
bulutlar = []
gunes = None
su_ent = None
ekranlar = {}
envanter = {'odun': 0, 'tas': 0, 'et': 0, 'kristal': 0}
sahip = {'el'}
elde = 'el'
salla = 0.0
kol_kok = None
arac_kok = None
bildirim_sure = 0.0
zaman = 0.0
kol_sallanma = 0.0
onceki_poz = Vec3(0, 0, 0)
akis_zamani = 0.0
hud_zamani = 0.0
yukleme_kare = 0

NH = int(BOYUT / ADIM)     # her yonde kac arazi karesi var
HUCRE = 32
ENGEL_HUCRE = 8
PARCA = 16                 # bir arazi parcasi 16x16 kare

coz_i = -1
fov_i = 2
has_i = 1
ten_i = 1
tisort_i = 1
pant_i = 0
sac_i = 1
mesafe_i = 1
nesne_mesafe = NESNE_MESAFELERI[mesafe_i]

# --- yeni durum degiskenleri
oyuncu_can = 100.0
oyuncu_aclik = 100.0
oyuncu_isi = 36.6
kask_can = 0.0
zirh_can = 0.0
canta_var = False
gun_zamani = GUN_SURESI * BASLANGIC_SAATI
gece_onceki = False
gok_zamani = 0.0
yaratiklar = []
mermiler = []
toplar = []
ocaklar = []
tuzaklar = []
isik_nesneleri = []
secili_esya = None
yer_donus = 0
oyuncu_mod = 'yuru'            # yuru / otur / yat
oturulan = None
uyku_zamani = 0.0
kamera_3b = False
kamera_3b_onceki = False
oyuncu_modeli = None
poz_faz = 0.0
oyuncu_hizi = 0.0
oyuncu_suda = False
aktif_ocak = None
aktif_sandik = None
olta_durumu = None
spawn_zamani = 5.0
boss = None
boss_cikti = False
boss_yenildi = False
kirmizi_flas = 0.0
kol_modu = 'normal'            # normal / craft / ocak
uretim_kategori = 'Alet'
muzik_caliyor = False
istatistik_zamani = 0.0
moon = None
tabela_indeksi = 0
vsync_acik = True
golge_kalite = 2               # 0 kapali, 1 dusuk, 2 yuksek
dusuk_sistem = False
ses_acik = True
sesler = {}
ses_son = {}


# ===============================================================
#  GURULTU (arazi sekli icin) VE YUKSEKLIK
# ===============================================================
SEED = 12345


def _hash(ix, iz):
    n = (ix * 374761393 + iz * 668265263 + SEED * 982451653) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise(x, z):
    ix = math.floor(x)
    iz = math.floor(z)
    fx = x - ix
    fz = z - iz
    fx = fx * fx * (3 - 2 * fx)
    fz = fz * fz * (3 - 2 * fz)
    a = _hash(ix, iz)
    b = _hash(ix + 1, iz)
    c = _hash(ix, iz + 1)
    d = _hash(ix + 1, iz + 1)
    return a + (b - a) * fx + (c - a) * fz + (a - b - c + d) * fx * fz


def fbm(x, z, oktav=3):
    toplam = 0.0
    genlik = 0.5
    norm = 0.0
    frek = 1.0
    for _ in range(oktav):
        toplam += vnoise(x * frek, z * frek) * genlik
        norm += genlik
        genlik *= 0.5
        frek *= 2.0
    return toplam / norm


def ada_orani(x, z):
    # 0 = dunyanin merkezi, 1 = denizin kenari
    c = BOYUT / 2
    return math.sqrt((x - c) ** 2 + (z - c) ** 2) / c


def ham_yukseklik(x, z):
    d = ada_orani(x, z)
    if d >= 1.0:
        return -3.0
    ada = 1 - d ** 2.4
    tepe = fbm(x * 0.012, z * 0.012, 3)
    detay = fbm(x * 0.07 + 50, z * 0.07 + 50, 2)
    dag = max(0.0, fbm(x * 0.02 + 200, z * 0.02 + 200, 3) - 0.47) * 2.4
    return -3 + (4.0 + tepe * 7 + detay * 2.5 + dag * dag * 16) * ada


def yukseklik_hesapla(x, z):
    h = ham_yukseklik(x, z)
    for k in koyler:
        d = math.hypot(x - k['x'], z - k['z'])
        if d < KOY_DIS:
            t = min(1.0, max(0.0, (d - KOY_IC) / (KOY_DIS - KOY_IC)))
            s = 1 - t * t * (3 - 2 * t)
            h = h + (k['h'] - h) * s
    return h


def koyleri_sec_adimli():
    # Adim adim calisir (yukleme ekrani donmasin): her 250 denemede bir ilerleme bildirir
    rnd = random.Random(99)
    sonuc = []
    for deneme in range(8000):
        if deneme % 250 == 0:
            yield 0.03 + 0.05 * deneme / 8000, 'Koyler seciliyor...'
        if len(sonuc) >= KOY_SAYISI:
            break
        x = rnd.uniform(BOYUT * 0.15, BOYUT * 0.85)
        z = rnd.uniform(BOYUT * 0.15, BOYUT * 0.85)
        if ada_orani(x, z) > 0.68:
            continue
        h = ham_yukseklik(x, z)
        if not (SU_SEVIYESI + 1.2 <= h <= SU_SEVIYESI + 5.5):
            continue
        uygun = True
        for a in range(8):
            aci = a * math.pi / 4
            hh = ham_yukseklik(x + 26 * math.cos(aci), z + 26 * math.sin(aci))
            if hh < SU_SEVIYESI + 0.6 or abs(hh - h) > 5.5:
                uygun = False
                break
        if not uygun:
            continue
        if any(math.hypot(x - k['x'], z - k['z']) < 92 for k in sonuc):
            continue
        sonuc.append({'x': x, 'z': z, 'h': h})
    return sonuc


def koyleri_sec():
    gen = koyleri_sec_adimli()
    while True:
        try:
            next(gen)
        except StopIteration as son:
            return son.value



def arazi_hesapla():
    global H
    H = [[yukseklik_hesapla(ix * ADIM, iz * ADIM) for iz in range(NH + 1)]
         for ix in range(NH + 1)]


def zemin_yuksekligi(x, z):
    gx = min(max(x / ADIM, 0.0), NH - 0.001)
    gz = min(max(z / ADIM, 0.0), NH - 0.001)
    ix = int(gx)
    iz = int(gz)
    fx = gx - ix
    fz = gz - iz
    h00 = H[ix][iz]
    h10 = H[ix + 1][iz]
    h01 = H[ix][iz + 1]
    h11 = H[ix + 1][iz + 1]
    if fx >= fz:
        return h00 + (h10 - h00) * fx + (h11 - h10) * fz
    return h00 + (h11 - h01) * fx + (h01 - h00) * fz


# ===============================================================
#  ARAZI RENKLERI VE PARCALARI (Muck gibi dusuk poligonlu arazi)
# ===============================================================
def arazi_rengi(x, z, h, ny):
    # Su altinda ve kiyida
    if h < SU_SEVIYESI - 0.3:
        t = min(1.0, (SU_SEVIYESI - h) / 4)
        return (170 - 60 * t, 155 - 50 * t, 110 - 20 * t)
    if h < SU_SEVIYESI + 0.9 and ny > 0.7:
        return (236, 214, 150)
    # Koy meydani
    for k in koyler:
        d = math.hypot(x - k['x'], z - k['z'])
        if d < 8:
            return (158, 138, 108) if vnoise(x * 0.5, z * 0.5) > 0.45 else (140, 122, 96)
        if d < 24 and vnoise(x * 0.35 + 3, z * 0.35) > 0.72 and ny > 0.9:
            return (136, 104, 72)
    if h > 12.5:
        return (239, 245, 252)
    if ny < 0.8 or h > 10.0:
        v = vnoise(x * 0.2, z * 0.2)
        return (112 + 25 * v, 121 + 23 * v, 135 + 24 * v)
    # Cim: genis yamalar halinde acik ve koyu
    v = vnoise(x * 0.06, z * 0.06)
    if vnoise(x * 0.04 + 9, z * 0.04 + 4) > 0.8:
        return (132, 102, 71)                                    # toprak yamasi
    yuk = min(1.0, max(0.0, (h - 3) / 7))
    return (55 + 38 * v - 13 * yuk, 157 + 48 * v - 22 * yuk, 57 + 24 * v - 6 * yuk)


def arazi_parcasi_yap(cx, cz):
    verts = []
    cols = []
    for ix in range(cx * PARCA, min((cx + 1) * PARCA, NH)):
        for iz in range(cz * PARCA, min((cz + 1) * PARCA, NH)):
            x0, x1 = ix * ADIM, (ix + 1) * ADIM
            z0, z1 = iz * ADIM, (iz + 1) * ADIM
            h00, h10, h01, h11 = H[ix][iz], H[ix + 1][iz], H[ix][iz + 1], H[ix + 1][iz + 1]
            ucgenler = (((x0, h00, z0), (x1, h10, z0), (x1, h11, z1)),
                        ((x0, h00, z0), (x1, h11, z1), (x0, h01, z1)))
            for k, (a, b, c) in enumerate(ucgenler):
                ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
                vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
                nx = uy * vz - uz * vy
                ny = uz * vx - ux * vz
                nz = ux * vy - uy * vx
                if ny < 0:
                    nx, ny, nz = -nx, -ny, -nz
                uz_ = math.sqrt(nx * nx + ny * ny + nz * nz)
                nx, ny, nz = nx / uz_, ny / uz_, nz / uz_
                ort_x = (a[0] + b[0] + c[0]) / 3
                ort_z = (a[2] + b[2] + c[2]) / 3
                ort_h = (a[1] + b[1] + c[1]) / 3
                r, g, bl = arazi_rengi(ort_x, ort_z, ort_h, ny)
                isik = max(0.0, nx * 0.45 + ny * 0.8 + nz * 0.4)
                f = (0.50 + 0.62 * isik) * (1 + (_hash(ix * 2 + k, iz) - 0.5) * 0.15)
                col = color.Color(min(1.0, r / 255 * f), min(1.0, g / 255 * f),
                                  min(1.0, bl / 255 * f), 1)
                verts.extend((a, b, c))
                cols.extend((col, col, col))
    e = Entity(model=Mesh(vertices=verts, colors=cols), double_sided=True)
    arazi_parcalari.append(e)
    dunya_ogeleri.append(e)


# ===============================================================
#  CARPISMA (agaclar, kayalar, evler...)
# ===============================================================
def _engel_kaydet(n, e, xa, xb, za, zb):
    n['engeller'].append(e)
    for cx in range(int(xa // ENGEL_HUCRE), int(xb // ENGEL_HUCRE) + 1):
        for cz in range(int(za // ENGEL_HUCRE), int(zb // ENGEL_HUCRE) + 1):
            engeller.setdefault((cx, cz), []).append(e)


def engel_daire(n, x, z, r):
    _engel_kaydet(n, ('c', x, z, r), x - r, x + r, z - r, z + r)


def engel_kutu(n, x0, x1, z0, z1):
    _engel_kaydet(n, ('b', x0, x1, z0, z1), x0, x1, z0, z1)


def engelleri_sil(n):
    for e in n['engeller']:
        if e[0] == 'c':
            xa, xb, za, zb = e[1] - e[3], e[1] + e[3], e[2] - e[3], e[2] + e[3]
        else:
            xa, xb, za, zb = e[1], e[2], e[3], e[4]
        for cx in range(int(xa // ENGEL_HUCRE), int(xb // ENGEL_HUCRE) + 1):
            for cz in range(int(za // ENGEL_HUCRE), int(zb // ENGEL_HUCRE) + 1):
                lst = engeller.get((cx, cz))
                if lst and e in lst:
                    lst.remove(e)
    n['engeller'] = []


def cozumle(x, z, r):
    # (x, z) noktasini r yaricapli bir cisim olarak engellerin disina iter
    for _ in range(2):
        cx = int(x // ENGEL_HUCRE)
        cz = int(z // ENGEL_HUCRE)
        for gx in (cx - 1, cx, cx + 1):
            for gz in (cz - 1, cz, cz + 1):
                for e in engeller.get((gx, gz), ()):
                    if e[0] == 'c':
                        dx = x - e[1]
                        dz = z - e[2]
                        mn = r + e[3]
                        d2 = dx * dx + dz * dz
                        if d2 < mn * mn:
                            if d2 > 1e-9:
                                d = math.sqrt(d2)
                            else:
                                dx, dz, d = 1.0, 0.0, 1.0
                            x = e[1] + dx / d * mn
                            z = e[2] + dz / d * mn
                    else:
                        px = min(max(x, e[1]), e[2])
                        pz = min(max(z, e[3]), e[4])
                        dx = x - px
                        dz = z - pz
                        d2 = dx * dx + dz * dz
                        if d2 < r * r:
                            if d2 > 1e-9:
                                d = math.sqrt(d2)
                                x = px + dx / d * r
                                z = pz + dz / d * r
                            else:
                                sol, sag = x - e[1], e[2] - x
                                alt, ust = z - e[3], e[4] - z
                                m = min(sol, sag, alt, ust)
                                if m == sol:
                                    x = e[1] - r
                                elif m == sag:
                                    x = e[2] + r
                                elif m == alt:
                                    z = e[3] - r
                                else:
                                    z = e[4] + r
    return x, z


# ===============================================================
#  NESNE KAYDI (veri) VE YUKLEME (sadece yakindakiler olusturulur)
# ===============================================================
def nesne_ekle(tur, x, z, **veri):
    n = {'tur': tur, 'x': x, 'z': z, 'y': zemin_yuksekligi(x, z), 'rot': random.randint(0, 359),
         'ent': None, 'engeller': [], 'mesafe_ek': 0, 'id': yeni_id()}
    n.update(veri)
    n['hucre'] = (int(x // HUCRE), int(z // HUCRE))
    nesneler.append(n)
    hucreler.setdefault(n['hucre'], []).append(n)
    nesne_idleri[n['id']] = n
    return n


def nesne_sil(n):
    ag_sil_bildir(n)
    nesne_idleri.pop(n.get('id'), None)
    engelleri_sil(n)
    if n['ent'] is not None:
        destroy(n['ent'])
        n['ent'] = None
    if n in aktifler:
        aktifler.remove(n)
    lst = hucreler.get(n['hucre'])
    if lst and n in lst:
        lst.remove(n)
    if n in nesneler:
        nesneler.remove(n)


def parcacik(poz, rgb, adet=6):
    # Vurunca ucusan kucuk parcalar
    for _ in range(adet):
        p = Entity(model='cube', color=renk(*rgb), scale=random.uniform(0.07, 0.14),
                   position=poz + Vec3(random.uniform(-0.2, 0.2), random.uniform(0, 0.3),
                                       random.uniform(-0.2, 0.2)))
        hedef = p.position + Vec3(random.uniform(-0.8, 0.8), random.uniform(0.4, 1.0),
                                  random.uniform(-0.8, 0.8))
        try:
            p.animate_position(hedef, duration=0.5, curve=curve.out_quad)
            p.animate_scale(0.001, duration=0.5, delay=0.1)
            destroy(p, delay=0.6)
        except Exception:
            destroy(p)


# ---------------- agac, kaya, kasa, cicek, cali ----------------
# ---------------- ev ve kuyu ----------------
# ---------------- hayvanlar ----------------
# ---------------- koyluler ----------------
# ---------------- yukleme / bosaltma ----------------
def nesne_olustur(n):
    n['ent'] = YAPICILAR[n['tur']](n)
    aktifler.append(n)


def nesne_yok_et(n):
    if n['ent'] is not None:
        destroy(n['ent'])
        n['ent'] = None
    if n in aktifler:
        aktifler.remove(n)
    if n['tur'] in ('hayvan', 'koylu'):
        # Gezen nesnelerin bolgesini guncelle
        yeni = (int(n['x'] // HUCRE), int(n['z'] // HUCRE))
        if yeni != n['hucre']:
            lst = hucreler.get(n['hucre'])
            if lst and n in lst:
                lst.remove(n)
            n['hucre'] = yeni
            hucreler.setdefault(yeni, []).append(n)


# ===============================================================
#  DUNYAYA NESNE YERLESTIRME
# ===============================================================
def yer_dolu(x, z, aralik):
    cx, cz = int(x // 4), int(z // 4)
    for gx in (cx - 1, cx, cx + 1):
        for gz in (cz - 1, cz, cz + 1):
            for (a, b, ar) in doluluk.get((gx, gz), ()):
                m = max(aralik, ar)
                if (x - a) ** 2 + (z - b) ** 2 < m * m:
                    return True
    return False


def yer_isaretle(x, z, aralik):
    doluluk.setdefault((int(x // 4), int(z // 4)), []).append((x, z, aralik))


def yer_sec(rnd, min_h, max_h, aralik, koyden_uzak=KOY_IC + 6):
    for _ in range(80):
        x = rnd.uniform(4, BOYUT - 4)
        z = rnd.uniform(4, BOYUT - 4)
        if ada_orani(x, z) > 0.8:
            continue
        h = zemin_yuksekligi(x, z)
        if not (min_h <= h <= max_h):
            continue
        if any(math.hypot(x - k['x'], z - k['z']) < koyden_uzak for k in koyler):
            continue
        if yer_dolu(x, z, aralik):
            continue
        if abs(zemin_yuksekligi(x + 1.5, z) - h) > 1.6 or abs(zemin_yuksekligi(x, z + 1.5) - h) > 1.6:
            continue
        yer_isaretle(x, z, aralik)
        return x, z
    return None




# ===============================================================
#  MODELLER: golge, maden, binalar, insanlar, yaratiklar, hayvanlar, esyalar
# ===============================================================
def golge(ebeveyn, boy, onem=2, y=0.05):
    # Zemine dusen sahte golge. onem 1 = canlilar, 2 = agac/kaya (kalite ayarina gore)
    if golge_kalite < onem:
        return None
    return Entity(parent=ebeveyn, model='quad', rotation_x=90, scale=boy, y=y,
                  color=renk(0, 0, 0, 70))


def isildar(e):
    # Gece karanligindan etkilenmeyen parlak parca
    try:
        e.setColorScaleOff(1)
    except Exception:
        pass


def isildama_kapat(e):
    try:
        e.clearColorScale()
    except Exception:
        pass


def isik_ayarla(n):
    kok = n.get('ent')
    if kok is None:
        return
    for c in getattr(kok, 'isik_kutu', []):
        if n.get('yanik'):
            c.color = renk(*c.parlak)
            isildar(c)
        else:
            c.color = renk(70, 66, 56)
            isildama_kapat(c)


def yaklas(deger, hedef, k):
    return deger + (hedef - deger) * min(1.0, k)


# ---------------- madenler ----------------
MADEN_RENKLERI = {
    'tas': ((112, 114, 124), (95, 97, 108)),
    'komur': ((58, 58, 66), (32, 32, 38)),
    'linyit': ((100, 70, 48), (72, 50, 34)),
    'cakmaktasi': ((120, 130, 118), (92, 102, 94)),
    'demir': ((150, 114, 94), (122, 90, 72)),
    'bor': ((236, 222, 228), (212, 198, 206)),
    'zumrut': ((92, 120, 100), (70, 96, 80)),
    'elmas': ((104, 120, 130), (84, 100, 110)),
}
MADEN_ISARET = {'komur': (20, 20, 24), 'linyit': (50, 34, 24), 'cakmaktasi': (60, 70, 62),
                'demir': (220, 140, 70), 'bor': (255, 255, 255), 'zumrut': (60, 220, 120),
                'elmas': (110, 225, 255)}


def kaya_olustur(n):
    cins = n.get('cins', 'tas')
    ana, koyu = MADEN_RENKLERI[cins]
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    acik = tuple(min(255, c + 14) for c in ana)
    kutu_yap(kok, (1.5, 0.7, 1.25), (0, 0.33, 0), ana)
    kutu_yap(kok, (1.05, 0.85, 0.95), (-0.22, 0.6, -0.1), acik, (0, 25, 0))
    kutu_yap(kok, (0.75, 0.6, 0.75), (0.5, 0.35, 0.42), koyu, (0, -22, 0))
    kutu_yap(kok, (0.6, 0.4, 0.55), (0.05, 1.0, 0.05), ana, (0, 40, 0))
    if cins == 'tas':
        kutu_yap(kok, (0.8, 0.08, 0.6), (0.0, 1.22, 0.05), (80, 130, 70), (0, 40, 0))
    else:
        isaret = MADEN_ISARET[cins]
        if cins in ('zumrut', 'elmas'):
            for dx, dy, dz, b in ((0, 1.2, 0, 0.45), (0.45, 0.8, 0.5, 0.3), (-0.5, 0.95, 0.2, 0.28)):
                isildar(kutu_yap(kok, (b, b, b), (dx, dy, dz), isaret, (45, 45, 0), ayri=True))
        else:
            for dx, dy, dz in ((0.35, 0.62, 0.66), (-0.4, 0.5, 0.62), (0.0, 1.0, 0.35),
                               (0.78, 0.45, 0.2), (-0.82, 0.7, -0.1), (0.2, 0.45, -0.64)):
                kutu_yap(kok, (0.24, 0.24, 0.12), (dx, dy, dz), isaret, (0, 30 * dx, 0))
    golge(kok, (2.2, 2.0))
    bitir(kok, n['rot'])
    return kok


def kum_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    kutu_yap(kok, (1.4, 0.35, 1.1), (0, 0.17, 0), (214, 198, 140))
    kutu_yap(kok, (0.8, 0.3, 0.7), (0.1, 0.45, 0), (222, 206, 150))
    bitir(kok, n.get('rot', 0))
    return kok


# ---------------- binalar ----------------
BINA_KAPI = {'ev': 1.6, 'okul': 2.0, 'kisla': 1.8, 'ahir': 3.2}


def bina_olustur(n):
    tur = n['tur']
    W, D = n['w'], n['d']
    WH = 3.4 if tur == 'ahir' else 3.0
    DOOR = BINA_KAPI[tur]
    DH, T = 2.2, 0.3
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    kok.pencereler = []
    duvar, cati = n['duvar'], n['cati']
    koyu = (95, 66, 38)
    kutu_yap(kok, (W, 0.1, D), (0, 0.05, 0), (150, 110, 70) if tur != 'ahir' else (190, 165, 100))
    kutu_yap(kok, (W, WH, T), (0, WH / 2, -D / 2), duvar)
    kutu_yap(kok, (T, WH, D), (-W / 2, WH / 2, 0), duvar)
    kutu_yap(kok, (T, WH, D), (W / 2, WH / 2, 0), duvar)
    yan = W / 2 - DOOR / 2
    for sx in (-1, 1):
        kutu_yap(kok, (yan, WH, T), (sx * (W / 2 + DOOR / 2) / 2, WH / 2, D / 2), duvar)
        kutu_yap(kok, (0.14, DH, 0.22), (sx * DOOR / 2, DH / 2, D / 2), koyu)
    kutu_yap(kok, (DOOR, WH - DH, T), (0, DH + (WH - DH) / 2, D / 2), duvar)
    for sx in (-1, 1):
        for sz in (-1, 1):
            kutu_yap(kok, (0.4, WH + 0.05, 0.4), (sx * W / 2, WH / 2, sz * D / 2), koyu)
    if tur != 'ahir':
        for sx in (-1, 1):
            kutu_yap(kok, (T + 0.04, 1.0, 1.1), (sx * W / 2, 1.7, 0), koyu)
            kok.pencereler.append((kutu_yap(kok, (T + 0.08, 0.8, 0.9), (sx * W / 2, 1.7, 0), (170, 210, 235), ayri=True),
                                   (255, 220, 120), (170, 210, 235)))
            for z in (-0.65, 0.65):
                kutu_yap(kok, (T + 0.12, 0.95, 0.12), (sx * W / 2, 1.7, z), (120, 82, 50))
            kutu_yap(kok, (0.5, 0.2, 1.1), (sx * (W / 2 + 0.3), 1.05, 0), (110, 76, 46))
            for z in (-0.35, 0, 0.35):
                kutu_yap(kok, (0.28, 0.16, 0.2), (sx * (W / 2 + 0.3), 1.22, z), (60, 150, 70))
                kutu_yap(kok, (0.1, 0.1, 0.1), (sx * (W / 2 + 0.3), 1.34, z), (230, 70, 80))
    kutu_yap(kok, (0.1, 2.1, 0.9), (DOOR / 2 + 0.05, 1.05, D / 2 + 0.45), (115, 80, 48), (0, 70, 0))
    kutu_yap(kok, (0.1, 2.6, 0.1), (DOOR / 2 + 0.9, 1.3, D / 2 + 0.45), koyu)
    kok.pencereler.append((kutu_yap(kok, (0.22, 0.28, 0.22), (DOOR / 2 + 0.9, 2.55, D / 2 + 0.45), (90, 80, 60), ayri=True),
                           (255, 200, 90), (90, 80, 60)))
    for sx in (-1, 1):
        kutu_yap(kok, (W + 1.4, 0.1, 0.16), (0, WH + 0.05, sx * (D / 2 + 0.55)), (88, 62, 40))
    katman = 5
    for i in range(katman):
        genis = (W + 1.2) * (1 - i / katman)
        ton = i * 4
        kutu_yap(kok, (genis, 0.55, D + 1.0), (0, WH + 0.275 + i * 0.55, 0),
                 (cati[0] + ton, cati[1] + ton, cati[2] + ton))
    kutu_yap(kok, (0.3, 0.2, D + 1.1), (0, WH + 0.1 + katman * 0.55, 0), (70, 50, 40))
    kutu_yap(kok, (DOOR + 0.8, 0.15, 0.7), (0, 0.07, D / 2 + 0.4), (140, 140, 148))
    if tur == 'ev':
        kutu_yap(kok, (0.6, 1.6, 0.6), (W / 4, WH + 1.2, -D / 4), (125, 125, 130))
        kutu_yap(kok, (1.0, 0.35, 2.0), (-W / 2 + 0.9, 0.3, -D / 2 + 1.3), (130, 90, 55))
        kutu_yap(kok, (1.0, 0.15, 1.3), (-W / 2 + 0.9, 0.52, -D / 2 + 1.65), n['battaniye'])
        kutu_yap(kok, (0.8, 0.12, 0.4), (-W / 2 + 0.9, 0.55, -D / 2 + 0.6), (240, 240, 235))
        kutu_yap(kok, (1.0, 0.08, 0.8), (W / 2 - 1.0, 0.8, -0.2), (140, 100, 60))
        kutu_yap(kok, (0.12, 0.75, 0.12), (W / 2 - 1.0, 0.4, -0.2), (110, 78, 48))
        isildar(kutu_yap(kok, (0.2, 0.3, 0.2), (W / 2 - 1.0, 1.0, -0.2), (255, 220, 120), ayri=True))
        kutu_yap(kok, (2.0, 0.02, 1.5), (0, 0.11, 0.3), n['battaniye'])
    elif tur == 'okul':
        kutu_yap(kok, (0.1, 5.0, 0.1), (W / 2 + 1.0, 2.5, D / 2 + 1.0), (200, 200, 205))
        kutu_yap(kok, (1.0, 0.6, 0.05), (W / 2 + 1.5, 4.6, D / 2 + 1.0), (210, 50, 50))
        kutu_yap(kok, (DOOR + 1.0, 0.5, 0.06), (0, WH - 0.1, D / 2 + 0.2), (60, 90, 170))
        kutu_yap(kok, (W - 2.0, 1.2, 0.06), (0, 1.8, -D / 2 + 0.2), (40, 70, 55))
        kutu_yap(kok, (1.6, 0.7, 0.7), (0, 0.4, -D / 2 + 1.0), (140, 100, 60))
        for r in range(2):
            for c in (-1, 1):
                kutu_yap(kok, (1.0, 0.7, 0.5), (c * 1.6, 0.4, -0.4 + r * 1.6), (170, 125, 75))
                kutu_yap(kok, (0.5, 0.45, 0.4), (c * 1.6, 0.25, -0.4 + r * 1.6 + 0.6), (120, 85, 50))
    elif tur == 'kisla':
        kutu_yap(kok, (0.1, 5.0, 0.1), (-W / 2 - 1.0, 2.5, D / 2 + 1.0), (200, 200, 205))
        kutu_yap(kok, (1.0, 0.6, 0.05), (-W / 2 - 0.5, 4.6, D / 2 + 1.0), (80, 100, 60))
        for sx in (-1, 1):
            kutu_yap(kok, (1.0, 0.35, 2.0), (sx * (W / 2 - 0.9), 0.3, -D / 2 + 1.3), (110, 80, 50))
            kutu_yap(kok, (1.0, 0.35, 2.0), (sx * (W / 2 - 0.9), 1.1, -D / 2 + 1.3), (110, 80, 50))
            kutu_yap(kok, (0.9, 0.15, 1.8), (sx * (W / 2 - 0.9), 0.55, -D / 2 + 1.3), (90, 110, 80))
        kutu_yap(kok, (1.6, 1.2, 0.2), (0, 0.7, -D / 2 + 0.3), (100, 70, 45))
        for i in range(-2, 3):
            kutu_yap(kok, (0.05, 1.5, 0.05), (i * 0.3, 0.9, -D / 2 + 0.45), (150, 150, 158))
        for i in range(4):
            kutu_yap(kok, (0.9, 0.4, 0.45), (-1.8 + i * 1.2, 0.2, D / 2 + 1.4), (200, 180, 130))
    else:   # ahir
        for sx in (-1, 1):
            kutu_yap(kok, (0.5, 0.5, 1.6), (sx * (W / 2 - 0.8), 0.25, -0.5), (130, 90, 55))
            kutu_yap(kok, (0.9, 0.7, 0.9), (sx * (W / 2 - 1.0), 0.35, -D / 2 + 1.0), (214, 184, 90))
        kutu_yap(kok, (0.9, 0.7, 0.9), (0.3, 0.35, -D / 2 + 1.0), (214, 184, 90))
    golge(kok, (W + 1.5, D + 1.5), 2, 0.04)
    pencereleri_ayarla(kok)
    bitir(kok, n.get('rot', 0))
    return kok


def bina_engelleri(n):
    tur, W, D, T = n['tur'], n['w'], n['d'], 0.3
    DOOR = BINA_KAPI[tur]
    k = int(round(n['rot'] / 90)) % 4
    c = (1, 0, -1, 0)[k]
    s = (0, 1, 0, -1)[k]
    yan = W / 2 - DOOR / 2

    def kutu(lx, lz, sx, sz):
        wx = n['x'] + lx * c + lz * s
        wz = n['z'] - lx * s + lz * c
        if k % 2 == 1:
            sx, sz = sz, sx
        engel_kutu(n, wx - sx / 2, wx + sx / 2, wz - sz / 2, wz + sz / 2)

    kutu(0, -D / 2, W, T)
    kutu(-W / 2, 0, T, D)
    kutu(W / 2, 0, T, D)
    for sx in (-1, 1):
        kutu(sx * (W / 2 + DOOR / 2) / 2, D / 2, yan, T)
    if tur == 'ev':
        kutu(-W / 2 + 0.9, -D / 2 + 1.3, 1.0, 2.0)
        kutu(W / 2 - 1.0, -0.2, 1.0, 0.8)
    elif tur == 'kisla':
        for sx in (-1, 1):
            kutu(sx * (W / 2 - 0.9), -D / 2 + 1.3, 1.0, 2.0)
    elif tur == 'ahir':
        for sx in (-1, 1):
            kutu(sx * (W / 2 - 0.8), -0.5, 0.5, 1.6)


def kuyu_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']))
    toplu(kok)
    tas = (130, 130, 138)
    for sx in (-1, 1):
        kutu_yap(kok, (0.35, 0.8, 1.5), (sx * 0.85, 0.4, 0), tas)
        kutu_yap(kok, (1.5, 0.8, 0.35), (0, 0.4, sx * 0.85), tas)
    kutu_yap(kok, (1.3, 0.05, 1.3), (0, 0.5, 0), (50, 110, 190))
    for sx in (-1, 1):
        kutu_yap(kok, (0.15, 2.0, 0.15), (sx * 0.85, 1.4, 0), (100, 70, 42))
    kutu_yap(kok, (2.0, 0.15, 0.15), (0, 2.4, 0), (100, 70, 42))
    kutu_yap(kok, (2.0, 0.12, 1.2), (0, 2.55, 0), (150, 70, 55))
    bitir(kok, n.get('rot', 0))
    return kok


def halisaha_olustur(n):
    W, D = n['w'], n['d']
    kok = Entity(position=(n['x'], n['y'], n['z']))
    toplu(kok)
    seritler = 8
    for i in range(seritler):
        ton = 0 if i % 2 == 0 else 12
        kutu_yap(kok, (W / seritler, 0.06, D), (-W / 2 + (i + 0.5) * W / seritler, 0.03, 0),
                 (70 + ton, 150 + ton, 60 + ton))
    beyaz = (240, 240, 240)
    for sz in (-1, 1):
        kutu_yap(kok, (W, 0.07, 0.12), (0, 0.04, sz * D / 2), beyaz)
    for x in (-W / 2, 0, W / 2):
        kutu_yap(kok, (0.12, 0.07, D), (x, 0.04, 0), beyaz)
    kutu_yap(kok, (1.8, 0.07, 1.8), (0, 0.045, 0), beyaz)
    kutu_yap(kok, (1.5, 0.08, 1.5), (0, 0.05, 0), (82, 162, 72))
    for sx in (-1, 1):
        x = sx * W / 2
        for sz in (-1, 1):
            kutu_yap(kok, (0.14, 2.2, 0.14), (x, 1.1, sz * 1.8), beyaz)
        kutu_yap(kok, (0.14, 0.14, 3.7), (x, 2.2, 0), beyaz)
        kutu_yap(kok, (0.05, 2.0, 3.5), (x + sx * 0.9, 1.0, 0), (235, 235, 240, 90), ayri=True)
    bitir(kok, n.get('rot', 0))
    return kok


def tarla_olustur(n):
    W, D = n['w'], n['d']
    kok = Entity(position=(n['x'], n['y'], n['z']))
    toplu(kok)
    kutu_yap(kok, (W + 0.6, 0.1, D + 0.6), (0, 0.05, 0), (95, 70, 45))
    sira = 5
    for i in range(sira):
        z = -D / 2 + (i + 0.5) * D / sira
        kutu_yap(kok, (W, 0.14, 0.5), (0, 0.15, z), (80, 56, 36))
        urun = n['urun'] if i % 2 == 0 else (90, 160, 60)
        kutu_yap(kok, (W - 0.4, 0.55, 0.35), (0, 0.45, z), urun)
    for sx in (-1, 1):
        kutu_yap(kok, (0.1, 0.7, D + 0.8), (sx * (W / 2 + 0.4), 0.35, 0), (120, 85, 50))
    for sz in (-1, 1):
        kutu_yap(kok, (W + 0.8, 0.1, 0.1), (0, 0.6, sz * (D / 2 + 0.4)), (120, 85, 50))
    bitir(kok, n.get('rot', 0))
    return kok


def agil_olustur(n):
    W, D = n['w'], n['d']
    kok = Entity(position=(n['x'], n['y'], n['z']))
    toplu(kok)
    ahsap = (125, 88, 52)
    for yy in (0.5, 0.95):
        kutu_yap(kok, (W, 0.1, 0.1), (0, yy, -D / 2), ahsap)
        kutu_yap(kok, (0.1, 0.1, D), (-W / 2, yy, 0), ahsap)
        kutu_yap(kok, (0.1, 0.1, D), (W / 2, yy, 0), ahsap)
        yan = W / 2 - 1.2
        for sx in (-1, 1):
            kutu_yap(kok, (yan, 0.1, 0.1), (sx * (W / 2 + 1.2) / 2, yy, D / 2), ahsap)
    for x in range(int(-W / 2), int(W / 2) + 1, 2):
        kutu_yap(kok, (0.14, 1.1, 0.14), (x, 0.55, -D / 2), ahsap)
    for z in range(int(-D / 2), int(D / 2) + 1, 2):
        for sx in (-1, 1):
            kutu_yap(kok, (0.14, 1.1, 0.14), (sx * W / 2, 0.55, z), ahsap)
    bitir(kok, n.get('rot', 0))
    return kok


def agil_engelleri(n):
    W, D = n['w'], n['d']
    x, z = n['x'], n['z']
    engel_kutu(n, x - W / 2, x + W / 2, z - D / 2 - 0.1, z - D / 2 + 0.1)
    engel_kutu(n, x - W / 2 - 0.1, x - W / 2 + 0.1, z - D / 2, z + D / 2)
    engel_kutu(n, x + W / 2 - 0.1, x + W / 2 + 0.1, z - D / 2, z + D / 2)
    for sx in (-1, 1):
        a, b = sorted((x + sx * 1.2, x + sx * W / 2))
        engel_kutu(n, a, b, z + D / 2 - 0.1, z + D / 2 + 0.1)


# ---------------- insan modeli (koylu, oyuncu, zombi, iskelet) ----------------
SAC_RENKLERI = [(35, 28, 24), (95, 62, 38), (160, 110, 55), (205, 170, 90), (120, 40, 30)]
SAPKALAR = {
    'hasir': [((0.75, 0.05, 0.75), (0, 1.15, 0), (205, 175, 95)), ((0.44, 0.15, 0.44), (0, 1.24, 0), (212, 184, 104))],
    'demir': [((0.48, 0.22, 0.48), (0, 1.2, 0), (150, 155, 165)), ((0.1, 0.1, 0.5), (0, 1.3, 0), (190, 60, 60))],
    'bere': [((0.44, 0.2, 0.44), (0, 1.19, 0), (190, 50, 50))],
    'yesil': [((0.44, 0.14, 0.44), (0, 1.17, 0), (45, 100, 55)), ((0.44, 0.04, 0.2), (0, 1.13, 0.27), (45, 100, 55))],
    'mor': [((0.42, 0.3, 0.42), (0, 1.29, 0), (110, 60, 150)), ((0.44, 0.05, 0.44), (0, 1.15, 0), (230, 190, 70))],
    'mavi': [((0.48, 0.22, 0.48), (0, 1.2, 0), (60, 110, 200))],
}


def insan_modeli(kok, v):
    # Muck'a hafif benzeyen tombul oranlar: buyuk kafa, kalin uzuvlar, buyuk eller, botlar
    kok.parcalar = []
    kok.bacaklar = []
    kok.kollar = []
    ince = 0.72 if v.get('iskelet') else 1.0
    t = 0.86 if ince < 1 else 1.0
    gov = Entity(parent=kok, scale=0.72 if v.get('cocuk') else 1.0)
    kok.govde_k = gov
    toplu(gov)
    ten, gomlek, pant = v['ten'], v['gomlek'], v['pantolon']
    bot = v.get('bot', (68, 50, 36))
    koyu_ten = tuple(int(c * 0.86) for c in ten)
    kemer = tuple(int(c * 0.72) for c in pant)
    for sx in (-1, 1):
        p = parca_koku(gov, (sx * 0.17, 0.62, 0))
        kutu_yap(p, (0.28 * ince, 0.5, 0.28 * ince), (0, -0.25, 0), pant)
        kutu_yap(p, (0.32 * ince, 0.16, 0.44 * ince), (0, -0.54, 0.06), bot)
        p.isaret = sx
        p.sabit = None
        kok.bacaklar.append(p)
    kalca = parca_koku(gov, (0, 0.62, 0))
    kok.kalca = kalca
    kutu_yap(kalca, (0.66 * t, 0.72, 0.4 * t), (0, 0.36, 0), gomlek)
    kutu_yap(kalca, (0.68 * t, 0.1, 0.42 * t), (0, 0.05, 0), kemer)
    if v.get('iskelet'):
        for yy in (0.2, 0.34, 0.48, 0.62):
            kutu_yap(kalca, (0.5 * t, 0.05, 0.03), (0, yy, 0.21 * t), (96, 96, 90))
        kutu_yap(kalca, (0.05, 0.6, 0.04), (0, 0.4, 0.21 * t), (96, 96, 90))
    if v.get('yirtik'):
        kutu_yap(kalca, (0.22, 0.26, 0.02), (0.12, 0.45, 0.205), ten)
        kutu_yap(kalca, (0.18, 0.14, 0.02), (-0.15, 0.22, 0.205), ten)
        kutu_yap(kalca, (0.3, 0.1, 0.02), (-0.1, 0.68, 0.205), tuple(int(c * 0.7) for c in gomlek))
    if v.get('kadin') and not v.get('iskelet'):
        kutu_yap(gov, (0.76, 0.4, 0.48), (0, 0.5, 0), v.get('etek', gomlek))
    for sx in (-1, 1):
        p = parca_koku(kalca, (sx * 0.47 * t, 0.62, 0))
        kutu_yap(p, (0.24 * ince, 0.42, 0.24 * ince), (0, -0.2, 0), gomlek)
        kutu_yap(p, (0.27 * ince, 0.26, 0.27 * ince), (0, -0.52, 0), ten)
        p.isaret = -sx
        p.sabit = None
        kok.kollar.append(p)
    # Kafa: buyuk, burunlu, beyaz gozlu
    kutu_yap(kalca, (0.58, 0.54, 0.54), (0, 1.0, 0), ten)
    kutu_yap(kalca, (0.12, 0.12, 0.12), (0, 0.93, 0.31), koyu_ten)
    for sx in (-1, 1):
        if v.get('goz'):
            isildar(kutu_yap(kalca, (0.12, 0.1, 0.04), (sx * 0.14, 1.03, 0.28), v['goz'], ayri=True))
        else:
            kutu_yap(kalca, (0.13, 0.13, 0.03), (sx * 0.14, 1.03, 0.275), (245, 245, 245))
            kutu_yap(kalca, (0.07, 0.09, 0.035), (sx * 0.14, 1.03, 0.287), (20, 20, 28))
    # Stilize, sade yuz: dogal boyutlu kaslar ve kucuk kulaklar.
    if not v.get('iskelet'):
        for sx in (-1, 1):
            kutu_yap(kalca, (0.08, 0.14, 0.11), (sx * 0.31, 1.0, 0), ten)
            kutu_yap(kalca, (0.12, 0.035, 0.03), (sx * 0.14, 1.145, 0.29), koyu_ten)
        kutu_yap(kalca, (0.12, 0.022, 0.025), (0, 0.82, 0.288), (120, 77, 72))
    stil = v.get('sac')
    sc = v.get('sac_rengi', (40, 30, 25))
    if stil:
        kutu_yap(kalca, (0.62, 0.14, 0.58), (0, 1.31, 0), sc)
        kutu_yap(kalca, (0.62, 0.3, 0.1), (0, 1.14, -0.3), sc)
        for sx in (-1, 1):
            kutu_yap(kalca, (0.06, 0.24, 0.5), (sx * 0.31, 1.18, 0), sc)
    if stil == 'uzun':
        kutu_yap(kalca, (0.6, 0.95, 0.12), (0, 0.78, -0.31), sc)
        for sx in (-1, 1):
            kutu_yap(kalca, (0.07, 0.55, 0.36), (sx * 0.32, 0.98, -0.04), sc)
    for olcu, konum, rgb in SAPKALAR.get(v.get('sapka'), []):
        kutu_yap(kalca, (olcu[0] * 1.15, olcu[1], olcu[2] * 1.15), (konum[0] * 1.1, konum[1] + 0.15, konum[2] * 1.1), rgb)
    if v.get('zirh'):
        kutu_yap(kalca, (0.72, 0.55, 0.46), (0, 0.42, 0), (150, 155, 165))
        for sx in (-1, 1):
            kutu_yap(kalca, (0.32, 0.14, 0.34), (sx * 0.47, 0.7, 0), (140, 145, 155))
    if v.get('onluk'):
        kutu_yap(kalca, (0.62, 0.55, 0.03), (0, 0.3, 0.22), (60, 50, 45))
    elde = v.get('elde')
    sag = kok.kollar[1]
    sol = kok.kollar[0]
    if elde == 'bebek':
        sag.sabit = -50
        kutu_yap(sag, (0.15, 0.27, 0.09), (0, -0.52, 0.2), (220, 120, 150))
        kutu_yap(sag, (0.14, 0.14, 0.14), (0, -0.35, 0.2), (245, 210, 180))
    elif elde == 'mizrak':
        kutu_yap(sag, (0.06, 0.06, 1.8), (0, -0.52, 0.75), (110, 80, 50))
        kutu_yap(sag, (0.12, 0.09, 0.26), (0, -0.52, 1.7), (190, 195, 205))
    elif elde == 'yay':
        sol.sabit = -75
        kutu_yap(sol, (0.06, 0.75, 0.06), (0, -0.52, 0.32), (100, 70, 40))
        kutu_yap(sol, (0.02, 0.75, 0.02), (0, -0.52, 0.23), (230, 230, 220))
    if v.get('kol_sabit') is not None:
        for p in kok.kollar:
            p.sabit = v['kol_sabit']
    bitir(gov, 0, kok.parcalar)
    bitir(kalca, 0, kok.parcalar)
    for p in kok.bacaklar + kok.kollar:
        bitir(p, 0, kok.parcalar)
    return kok


def insan_poz_uygula(kok, poz, faz, dt):
    k = dt * 12
    sal = math.sin(faz)
    bac = [28 * sal, -28 * sal]
    kol = None
    kalca_h = 0.0
    govde_y = 0.0
    if poz == 'yuru':
        pass
    elif poz == 'calis':
        bac = [0, 0]
        kalca_h = 38
        kol = [30 * sal, -30 * sal]
    elif poz == 'otur':
        bac = [-85, -85]
        kol = [-20, -20]
        govde_y = -0.42
    elif poz == 'yat':
        bac = [0, 0]
        kol = [0, 0]
    else:
        bac = [0, 0]
        kol = [0, 0]
    for i, p in enumerate(kok.bacaklar):
        p.rotation_x = yaklas(p.rotation_x, bac[i], k)
    for i, p in enumerate(kok.kollar):
        if p.sabit is not None:
            hedef = p.sabit
        elif kol is not None:
            hedef = kol[i]
        else:
            hedef = -22 * sal if i == 0 else 22 * sal
        p.rotation_x = yaklas(p.rotation_x, hedef, k)
    kok.kalca.rotation_x = yaklas(kok.kalca.rotation_x, kalca_h, k)
    kok.govde_k.y = yaklas(kok.govde_k.y, govde_y, k)


def koylu_olustur(n):
    v = n['veri']
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    insan_modeli(kok, v)
    golge(kok, (0.9, 0.9), 1)
    return kok


# ---------------- yaratiklar ----------------
def zombi_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    insan_modeli(kok, {'ten': (95, 155, 95), 'gomlek': (70, 90, 150), 'pantolon': (60, 60, 110),
                       'goz': (235, 50, 50), 'kol_sabit': -80, 'yirtik': True})
    golge(kok, (0.9, 0.9), 1)
    return kok


def iskelet_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    insan_modeli(kok, {'ten': (232, 232, 222), 'gomlek': (222, 222, 212), 'pantolon': (226, 226, 216),
                       'iskelet': True, 'elde': 'yay', 'goz': (255, 120, 40)})
    golge(kok, (0.9, 0.9), 1)
    return kok


def golem_olustur(n):
    s = n.get('olcek', 1.0)
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    gov = Entity(parent=kok, scale=s)
    kok.govde_k = gov
    kok.parcalar = []
    kok.bacaklar = []
    kok.kollar = []
    toplu(gov)
    tas, koyu, yosun = (118, 114, 106), (86, 83, 79), (70, 110, 60)
    acik = (140, 136, 126)
    for sx in (-1, 1):
        p = parca_koku(gov, (sx * 0.45, 1.0, 0))
        kutu_yap(p, (0.55, 1.0, 0.55), (0, -0.5, 0), koyu)
        kutu_yap(p, (0.7, 0.2, 0.8), (0, -0.95, 0.06), tas)
        p.isaret = sx
        p.sabit = None
        kok.bacaklar.append(p)
    kutu_yap(gov, (1.4, 1.5, 0.9), (0, 1.75, 0), tas)
    kutu_yap(gov, (1.5, 0.3, 1.0), (0, 1.1, 0), koyu)
    kutu_yap(gov, (1.1, 0.6, 0.1), (0, 2.05, 0.48), acik)
    kutu_yap(gov, (0.5, 0.3, 0.1), (0.3, 2.0, 0.5), yosun)
    kutu_yap(gov, (0.3, 0.5, 0.1), (-0.3, 1.6, 0.5), yosun)
    for sx in (-1, 1):
        kutu_yap(gov, (0.8, 0.65, 0.8), (sx * 0.98, 2.6, 0), acik)
        kutu_yap(gov, (0.2, 0.5, 0.2), (sx * 1.1, 3.0, 0), koyu, (0, 0, sx * -20))
    for i in range(3):
        kutu_yap(gov, (0.25, 0.5, 0.25), (0, 2.3 + i * 0.35, -0.55), koyu, (30, 0, 0))
    kutu_yap(gov, (0.78, 0.7, 0.72), (0, 2.85, 0.05), tas)
    kutu_yap(gov, (0.85, 0.14, 0.2), (0, 3.08, 0.4), koyu)
    kutu_yap(gov, (0.5, 0.2, 0.3), (0, 2.55, 0.35), koyu)
    goz = (255, 90, 40) if s > 1.5 else (255, 160, 40)
    for sx in (-1, 1):
        isildar(kutu_yap(gov, (0.15, 0.1, 0.06), (sx * 0.2, 2.9, 0.44), goz, ayri=True))
    for dx, dy in ((-0.3, 1.9), (0.35, 1.5), (0.0, 2.3)):
        isildar(kutu_yap(gov, (0.08, 0.3, 0.05), (dx, dy, 0.5), (255, 150, 40), (0, 0, 20), ayri=True))
    for sx in (-1, 1):
        p = parca_koku(gov, (sx * 1.05, 2.35, 0))
        kutu_yap(p, (0.5, 1.5, 0.5), (0, -0.75, 0), koyu)
        kutu_yap(p, (0.78, 0.78, 0.78), (0, -1.65, 0), tas)
        kutu_yap(p, (0.84, 0.2, 0.84), (0, -1.35, 0), acik)
        p.isaret = -sx
        p.sabit = None
        kok.kollar.append(p)
    if s > 1.5:
        for sx in (-1, 1):
            isildar(kutu_yap(gov, (0.3, 0.7, 0.3), (sx * 0.4, 2.8, -0.6), (255, 60, 60), (20, 0, 0), ayri=True))
    bitir(gov, 0, kok.parcalar)
    for p in kok.bacaklar + kok.kollar:
        bitir(p, 0, kok.parcalar)
    golge(kok, (2.0 * s, 2.0 * s), 1)
    return kok


def ejderha_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    kok.parcalar = []
    kok.kanatlar = []
    toplu(kok)
    yesil, koyu, acik = (60, 150, 80), (40, 110, 60), (90, 180, 100)
    kutu_yap(kok, (0.62, 0.52, 1.2), (0, 0, 0), yesil)
    kutu_yap(kok, (0.5, 0.1, 1.0), (0, -0.26, 0), (225, 205, 125))
    kutu_yap(kok, (0.44, 0.44, 0.5), (0, 0.15, 0.8), yesil)
    kutu_yap(kok, (0.28, 0.2, 0.32), (0, 0.08, 1.12), koyu)
    kutu_yap(kok, (0.26, 0.08, 0.3), (0, -0.04, 1.08), (210, 90, 90))
    for sx in (-1, 1):
        kutu_yap(kok, (0.08, 0.24, 0.08), (sx * 0.15, 0.42, 0.7), (235, 225, 185), (-25, 0, 0))
    for i in range(5):
        kutu_yap(kok, (0.08, 0.14, 0.14), (0, 0.33 - i * 0.02, 0.5 - i * 0.25), acik)
    for i, b in enumerate((0.42, 0.32, 0.22, 0.14)):
        kutu_yap(kok, (b, b, 0.42), (0, -0.05 - i * 0.04, -0.75 - i * 0.38), yesil)
    for sx in (-1, 1):
        for z in (0.35, -0.35):
            kutu_yap(kok, (0.12, 0.22, 0.14), (sx * 0.22, -0.34, z), koyu)
        isildar(kutu_yap(kok, (0.08, 0.08, 0.04), (sx * 0.13, 0.2, 1.04), (255, 80, 40), ayri=True))
    for sx in (-1, 1):
        p = parca_koku(kok, (sx * 0.3, 0.25, 0))
        kutu_yap(p, (1.4, 0.07, 0.12), (sx * 0.7, 0, 0.1), koyu)
        kutu_yap(p, (1.25, 0.03, 0.8), (sx * 0.65, -0.01, -0.25), (70, 130, 80))
        kutu_yap(p, (0.5, 0.03, 0.55), (sx * 1.2, -0.01, -0.1), (60, 120, 72))
        p.isaret = sx
        kok.kanatlar.append(p)
    bitir(kok, 0, kok.parcalar)
    for p in kok.kanatlar:
        bitir(p, 0, kok.parcalar)
    golge(kok, (1.0, 1.4), 1)
    return kok


# ---------------- hayvanlar ----------------
def bacak4(olcu, rgb, x, z):
    return [(olcu, (sx * x, olcu[1], sz * z), rgb) for sx in (-1, 1) for sz in (-1, 1)]


def bacak2(olcu, rgb, x):
    return [(olcu, (sx * x, olcu[1], 0), rgb) for sx in (-1, 1)]


def goz_cifti(y, z, x):
    # Dengeli blok goz: hafif krem goz aklari ve koyu kare bebekler.
    parts = []
    for sx in (-1, 1):
        parts.append(((0.13, 0.12, 0.035), (sx * x, y, z + 0.028), (235, 232, 224)))
        parts.append(((0.065, 0.075, 0.04), (sx * x + 0.009, y - 0.007, z + 0.057), (31, 34, 39)))
    return parts


HAYVAN_OZELLIKLERI = {
    'inek': {
        'can': 6, 'hiz': 1.2, 'et': 2, 'golge': (1.6, 2.5), 'boy': 1.0, 'ortam': 'kara', 'ai': 'kac',
        'parcalar': [
            ((0.9, 0.8, 1.5), (0, 1.0, 0), (238, 238, 238)),
            ((0.92, 0.45, 0.5), (0, 1.15, 0.3), (45, 45, 45)),
            ((0.6, 0.3, 0.5), (0.3, 1.3, -0.4), (45, 45, 45)),
            ((0.55, 0.55, 0.6), (0, 1.3, 0.95), (238, 238, 238)),
            ((0.4, 0.25, 0.15), (0, 1.2, 1.32), (230, 170, 170)),
            ((0.18, 0.1, 0.08), (0.34, 1.5, 0.8), (45, 45, 45)),
            ((0.18, 0.1, 0.08), (-0.34, 1.5, 0.8), (45, 45, 45)),
            ((0.1, 0.2, 0.1), (0.22, 1.65, 0.9), (230, 220, 180)),
            ((0.1, 0.2, 0.1), (-0.22, 1.65, 0.9), (230, 220, 180)),
            ((0.3, 0.15, 0.3), (0, 0.6, -0.35), (235, 160, 165)),
            ((0.07, 0.6, 0.07), (0, 1.0, -0.8), (45, 45, 45)),
        ] + goz_cifti(1.38, 1.26, 0.2),
        'bacaklar': bacak4((0.2, 0.6, 0.2), (60, 60, 60), 0.3, 0.5),
    },
    'koyun': {
        'can': 4, 'hiz': 1.0, 'et': 1, 'golge': (1.3, 1.9), 'boy': 0.8, 'ortam': 'kara', 'ai': 'kac',
        'parcalar': [
            ((1.0, 0.85, 1.3), (0, 0.95, 0), (245, 245, 240)),
            ((0.85, 0.35, 1.0), (0, 1.45, 0), (250, 250, 246)),
            ((0.45, 0.45, 0.5), (0, 1.15, 0.85), (70, 65, 65)),
            ((0.2, 0.1, 0.1), (0.28, 1.25, 0.78), (60, 55, 55)),
            ((0.2, 0.1, 0.1), (-0.28, 1.25, 0.78), (60, 55, 55)),
            ((0.28, 0.28, 0.28), (0, 1.1, -0.7), (250, 250, 246)),
        ] + goz_cifti(1.2, 1.11, 0.12),
        'bacaklar': bacak4((0.15, 0.5, 0.15), (70, 65, 65), 0.25, 0.4),
    },
    'domuz': {
        'can': 5, 'hiz': 1.1, 'et': 2, 'golge': (1.1, 1.7), 'boy': 0.7, 'ortam': 'kara', 'ai': 'kac',
        'parcalar': [
            ((0.85, 0.7, 1.2), (0, 0.7, 0), (245, 170, 175)),
            ((0.55, 0.5, 0.5), (0, 0.8, 0.75), (245, 170, 175)),
            ((0.3, 0.22, 0.12), (0, 0.72, 1.05), (230, 130, 140)),
            ((0.15, 0.15, 0.06), (0.2, 1.1, 0.65), (225, 140, 150)),
            ((0.15, 0.15, 0.06), (-0.2, 1.1, 0.65), (225, 140, 150)),
            ((0.06, 0.06, 0.2), (0, 0.85, -0.68), (230, 130, 140)),
        ] + goz_cifti(0.9, 1.01, 0.18),
        'bacaklar': bacak4((0.18, 0.35, 0.18), (235, 150, 160), 0.25, 0.4),
    },
    'at': {
        'can': 8, 'hiz': 2.0, 'et': 3, 'golge': (1.4, 2.9), 'boy': 1.5, 'ortam': 'kara', 'ai': 'kac',
        'parcalar': [
            ((0.8, 0.9, 1.9), (0, 1.4, 0), (130, 85, 50)),
            ((0.82, 0.1, 0.6), (0, 1.9, 0.05), (150, 40, 40)),
            ((0.35, 0.9, 0.4), (0, 2.0, 1.0), (130, 85, 50), (25, 0, 0)),
            ((0.4, 0.45, 0.8), (0, 2.45, 1.45), (130, 85, 50), (15, 0, 0)),
            ((0.3, 0.3, 0.15), (0, 2.35, 1.88), (160, 120, 90)),
            ((0.1, 0.2, 0.08), (0.13, 2.75, 1.2), (110, 70, 40)),
            ((0.1, 0.2, 0.08), (-0.13, 2.75, 1.2), (110, 70, 40)),
            ((0.1, 0.95, 0.15), (0, 2.1, 0.8), (40, 25, 15), (25, 0, 0)),
            ((0.12, 0.9, 0.12), (0, 1.3, -1.05), (40, 25, 15), (-15, 0, 0)),
        ] + goz_cifti(2.5, 1.55, 0.21),
        'bacaklar': bacak4((0.2, 1.0, 0.2), (110, 70, 40), 0.28, 0.7),
    },
    'tavuk': {
        'can': 2, 'hiz': 0.9, 'et': 1, 'golge': (0.6, 0.8), 'boy': 0.4, 'ortam': 'kara', 'ai': 'kac',
        'parcalar': [
            ((0.4, 0.4, 0.55), (0, 0.5, 0), (245, 245, 240)),
            ((0.3, 0.3, 0.12), (0, 0.62, -0.33), (235, 235, 230)),
            ((0.2, 0.22, 0.2), (0, 0.8, 0.28), (245, 245, 240)),
            ((0.06, 0.1, 0.14), (0, 0.95, 0.28), (210, 40, 40)),
            ((0.1, 0.06, 0.12), (0, 0.78, 0.42), (240, 170, 40)),
            ((0.05, 0.08, 0.05), (0, 0.7, 0.38), (210, 40, 40)),
            ((0.06, 0.25, 0.35), (0.22, 0.52, 0), (230, 230, 225)),
            ((0.06, 0.25, 0.35), (-0.22, 0.52, 0), (230, 230, 225)),
        ] + goz_cifti(0.84, 0.39, 0.08),
        'bacaklar': bacak2((0.06, 0.3, 0.06), (240, 170, 40), 0.1),
    },
    'kopek': {
        'can': 6, 'hiz': 2.2, 'et': 1, 'golge': (0.9, 1.5), 'boy': 0.7, 'ortam': 'kara', 'ai': 'takip',
        'parcalar': [
            ((0.5, 0.45, 0.9), (0, 0.65, 0), (190, 140, 80)),
            ((0.35, 0.35, 0.4), (0, 0.8, 0.6), (190, 140, 80)),
            ((0.2, 0.15, 0.2), (0, 0.72, 0.85), (160, 110, 60)),
            ((0.07, 0.06, 0.04), (0, 0.76, 0.96), (25, 25, 25)),
            ((0.1, 0.2, 0.08), (0.15, 0.95, 0.55), (120, 80, 45)),
            ((0.1, 0.2, 0.08), (-0.15, 0.95, 0.55), (120, 80, 45)),
            ((0.08, 0.08, 0.4), (0, 0.8, -0.6), (190, 140, 80), (-35, 0, 0)),
        ] + goz_cifti(0.86, 0.81, 0.1),
        'bacaklar': bacak4((0.12, 0.4, 0.12), (160, 110, 60), 0.15, 0.3),
    },
    'kedi': {
        'can': 3, 'hiz': 1.8, 'et': 1, 'golge': (0.6, 1.0), 'boy': 0.5, 'ortam': 'kara', 'ai': 'kac',
        'parcalar': [
            ((0.28, 0.28, 0.6), (0, 0.4, 0), (110, 110, 120)),
            ((0.24, 0.22, 0.22), (0, 0.55, 0.38), (110, 110, 120)),
            ((0.07, 0.1, 0.05), (0.08, 0.7, 0.36), (90, 90, 100)),
            ((0.07, 0.1, 0.05), (-0.08, 0.7, 0.36), (90, 90, 100)),
            ((0.06, 0.06, 0.5), (0, 0.5, -0.5), (110, 110, 120), (35, 0, 0)),
        ] + goz_cifti(0.58, 0.5, 0.07),
        'bacaklar': bacak4((0.07, 0.25, 0.07), (95, 95, 105), 0.1, 0.2),
    },
    'ayi': {
        'can': 28, 'hiz': 1.7, 'et': 4, 'golge': (1.6, 2.3), 'boy': 1.0, 'ortam': 'kara', 'ai': 'saldir',
        'hasar': 10,
        'parcalar': [
            ((1.0, 0.9, 1.5), (0, 1.0, 0), (95, 62, 38)),
            ((0.8, 0.4, 0.6), (0, 1.5, 0.3), (95, 62, 38)),
            ((0.6, 0.55, 0.6), (0, 1.2, 1.0), (95, 62, 38)),
            ((0.3, 0.25, 0.25), (0, 1.1, 1.35), (140, 100, 70)),
            ((0.1, 0.08, 0.05), (0, 1.18, 1.5), (20, 20, 20)),
            ((0.18, 0.18, 0.1), (0.27, 1.55, 0.9), (80, 52, 32)),
            ((0.18, 0.18, 0.1), (-0.27, 1.55, 0.9), (80, 52, 32)),
        ] + goz_cifti(1.3, 1.31, 0.18),
        'bacaklar': bacak4((0.3, 0.55, 0.3), (75, 48, 30), 0.35, 0.5),
    },
    'ordek': {
        'can': 2, 'hiz': 1.0, 'et': 1, 'golge': (0.6, 0.8), 'boy': 0.4, 'ortam': 'kiyi', 'ai': 'kac',
        'parcalar': [
            ((0.35, 0.3, 0.5), (0, 0.3, 0), (140, 110, 70)),
            ((0.25, 0.2, 0.15), (0, 0.4, -0.3), (140, 110, 70)),
            ((0.2, 0.2, 0.2), (0, 0.55, 0.3), (40, 120, 80)),
            ((0.12, 0.05, 0.15), (0, 0.5, 0.45), (240, 190, 40)),
        ] + goz_cifti(0.6, 0.41, 0.07),
        'bacaklar': bacak2((0.05, 0.15, 0.05), (240, 150, 40), 0.08),
    },
    'kus': {
        'can': 1, 'hiz': 3.0, 'et': 0, 'golge': (0.4, 0.4), 'boy': 0.3, 'ortam': 'hava', 'ai': 'kac',
        'parcalar': [
            ((0.18, 0.15, 0.3), (0, 0, 0), (80, 120, 200)),
            ((0.12, 0.12, 0.12), (0, 0.04, 0.18), (90, 130, 210)),
            ((0.05, 0.04, 0.08), (0, 0.02, 0.27), (240, 180, 40)),
            ((0.1, 0.03, 0.2), (0, 0, -0.25), (60, 90, 170)),
        ],
        'bacaklar': [],
        'kanatlar': [((0.4, 0.03, 0.2), (0.1, 0.03, 0), (60, 100, 190)),
                     ((0.4, 0.03, 0.2), (-0.1, 0.03, 0), (60, 100, 190))],
    },
    'balik': {
        'can': 1, 'hiz': 1.2, 'et': 0, 'golge': (0.1, 0.1), 'boy': 0.2, 'ortam': 'su', 'ai': 'kac',
        'parcalar': [
            ((0.12, 0.18, 0.45), (0, 0, 0), (230, 130, 40)),
            ((0.03, 0.2, 0.15), (0, 0, -0.3), (240, 150, 60)),
            ((0.03, 0.1, 0.12), (0, 0.12, 0), (240, 150, 60)),
            ((0.04, 0.04, 0.02), (0.07, 0.03, 0.2), (15, 15, 20)),
            ((0.04, 0.04, 0.02), (-0.07, 0.03, 0.2), (15, 15, 20)),
        ],
        'bacaklar': [],
    },
}


HAYVAN_YUZ_DETAYI = {
    'inek': [((0.20, 0.07, 0.035), (0, 1.13, 1.405), (167, 101, 108))],
    'koyun': [((0.20, 0.09, 0.055), (0, 1.02, 1.14), (110, 85, 80))],
    'domuz': [((0.07, 0.07, 0.035), (-0.09, 0.73, 1.12), (162, 92, 103)),
              ((0.07, 0.07, 0.035), (0.09, 0.73, 1.12), (162, 92, 103))],
    'at': [((0.16, 0.05, 0.035), (0, 2.34, 1.9), (95, 64, 47))],
    'kopek': [((0.09, 0.065, 0.055), (0, 0.73, 0.97), (46, 36, 31))],
    'kedi': [((0.07, 0.045, 0.035), (0, 0.54, 0.51), (213, 146, 150))],
}

def hayvan_olustur(n):
    oz = HAYVAN_OZELLIKLERI[n['cins']]
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    kok.parcalar = []
    kok.bacaklar = []
    kok.kanatlar = []
    toplu(kok)
    for parca in oz['parcalar']:
        rot = parca[3] if len(parca) > 3 else (0, 0, 0)
        kutu_yap(kok, parca[0], parca[1], parca[2], rot)
    for olcu, konum, rgb in HAYVAN_YUZ_DETAYI.get(n['cins'], ()):
        kutu_yap(kok, olcu, konum, rgb)
    for olcu, kalca, rgb in oz['bacaklar']:
        pivot = parca_koku(kok, kalca)
        kutu_yap(pivot, olcu, (0, -olcu[1] / 2, 0), rgb)
        kutu_yap(pivot, (olcu[0] * 1.1, 0.08, olcu[2] * 1.3), (0, -olcu[1] + 0.04, olcu[2] * 0.2),
                 tuple(int(c * 0.6) for c in rgb))
        pivot.isaret = 1 if (kalca[0] > 0) == (kalca[2] > 0) else -1
        kok.bacaklar.append(pivot)
    for olcu, konum, rgb in oz.get('kanatlar', []):
        pivot = parca_koku(kok, konum)
        sx = 1 if konum[0] > 0 else -1
        kutu_yap(pivot, olcu, (sx * olcu[0] / 2, 0, 0), rgb)
        pivot.isaret = sx
        kok.kanatlar.append(pivot)
    bitir(kok, 0, kok.parcalar)
    for p in kok.bacaklar + kok.kanatlar:
        bitir(p, 0, kok.parcalar)
    if oz['ortam'] in ('kara', 'kiyi'):
        golge(kok, oz['golge'], 1)
    return kok


# ---------------- yerlestirilebilir esyalar ----------------
def yerlesim_olustur(n):
    e = n['esya']
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    kok.isik_kutu = []

    def K(olcu, konum, rgb, rot=(0, 0, 0), ayri=False):
        return kutu_yap(kok, olcu, konum, rgb, rot, ayri)

    if e == 'ocak':
        K((1.0, 1.0, 1.0), (0, 0.5, 0), (125, 125, 132))
        K((1.1, 0.1, 1.1), (0, 1.02, 0), (95, 95, 102))
        K((0.5, 0.4, 0.05), (0, 0.4, 0.51), (30, 30, 34))
        kok.ates = K((0.3, 0.25, 0.05), (0, 0.3, 0.53), (255, 140, 40), ayri=True)
        kok.ates.enabled = False
        K((0.3, 0.5, 0.3), (0.25, 1.3, -0.25), (100, 100, 108))
    elif e == 'masa':
        K((1.4, 0.1, 0.9), (0, 0.8, 0), (150, 108, 65))
        for sx in (-1, 1):
            for sz in (-1, 1):
                K((0.1, 0.75, 0.1), (sx * 0.6, 0.38, sz * 0.35), (120, 84, 50))
    elif e == 'sandalye':
        K((0.5, 0.08, 0.5), (0, 0.45, 0), (150, 108, 65))
        K((0.5, 0.55, 0.08), (0, 0.75, -0.22), (140, 100, 60))
        for sx in (-1, 1):
            for sz in (-1, 1):
                K((0.06, 0.42, 0.06), (sx * 0.2, 0.21, sz * 0.2), (120, 84, 50))
    elif e == 'koltuk':
        K((1.7, 0.45, 0.85), (0, 0.23, 0), (160, 70, 70))
        K((1.7, 0.65, 0.2), (0, 0.65, -0.33), (145, 60, 60))
        for sx in (-1, 1):
            K((0.2, 0.55, 0.85), (sx * 0.85, 0.4, 0), (135, 55, 55))
    elif e == 'yatak':
        K((1.0, 0.35, 2.0), (0, 0.18, 0), (130, 90, 55))
        K((0.95, 0.18, 1.9), (0, 0.42, 0), (200, 85, 85))
        K((0.7, 0.12, 0.4), (0, 0.55, -0.7), (245, 245, 240))
    elif e == 'sandik':
        K((0.9, 0.55, 0.6), (0, 0.28, 0), (140, 95, 55))
        K((0.95, 0.18, 0.65), (0, 0.62, 0), (120, 80, 45))
        K((0.12, 0.14, 0.05), (0, 0.5, 0.32), (220, 200, 90))
        for sx in (-1, 1):
            K((0.08, 0.6, 0.64), (sx * 0.3, 0.3, 0), (80, 56, 34))
    elif e == 'perde':
        K((1.7, 0.08, 0.08), (0, 1.9, 0), (90, 70, 50))
        for sx in (-1, 1):
            K((0.7, 1.8, 0.08), (sx * 0.42, 0.95, 0), (165, 55, 95))
            K((0.08, 1.95, 0.08), (sx * 0.86, 0.97, 0), (90, 70, 50))
    elif e == 'hali':
        K((1.8, 0.04, 1.2), (0, 0.02, 0), (170, 60, 60))
        K((1.4, 0.05, 0.8), (0, 0.03, 0), (230, 200, 120))
    elif e == 'mesale':
        K((0.1, 0.9, 0.1), (0, 0.45, 0), (110, 75, 45))
        c = K((0.18, 0.24, 0.18), (0, 1.0, 0), (255, 170, 40), ayri=True)
        c.parlak = (255, 170, 40)
        kok.isik_kutu.append(c)
    elif e == 'oda_lambasi':
        K((0.08, 1.7, 0.08), (0, 0.85, 0), (80, 80, 90))
        K((0.4, 0.06, 0.4), (0, 0.03, 0), (70, 70, 80))
        c = K((0.5, 0.4, 0.5), (0, 1.85, 0), (255, 235, 150), ayri=True)
        c.parlak = (255, 235, 150)
        kok.isik_kutu.append(c)
    elif e == 'lamba_anahtari':
        K((0.1, 1.0, 0.1), (0, 0.5, 0), (100, 100, 110))
        K((0.2, 0.3, 0.08), (0, 1.0, 0), (230, 230, 235))
        K((0.06, 0.1, 0.04), (0, 1.05, 0.05), (200, 40, 40))
    elif e == 'satranc':
        K((0.9, 0.06, 0.9), (0, 0.03, 0), (240, 225, 190))
        K((0.45, 0.07, 0.45), (-0.225, 0.035, -0.225), (100, 70, 45))
        K((0.45, 0.07, 0.45), (0.225, 0.035, 0.225), (100, 70, 45))
        for x, z, c in ((-0.3, 0.3, (30, 30, 30)), (0.3, -0.3, (245, 245, 245)), (0.1, 0.0, (30, 30, 30))):
            K((0.1, 0.22, 0.1), (x, 0.17, z), c)
    elif e == 'ev_susu':
        K((0.28, 0.4, 0.28), (0, 0.2, 0), (80, 120, 190))
        K((0.4, 0.3, 0.4), (0, 0.55, 0), (60, 150, 70))
        K((0.12, 0.12, 0.12), (0.1, 0.78, 0), (230, 60, 70))
    elif e == 'tabela':
        K((0.1, 1.1, 0.1), (0, 0.55, 0), (110, 75, 45))
        K((0.9, 0.5, 0.08), (0, 1.2, 0), (190, 150, 95))
        K((0.6, 0.06, 0.09), (0, 1.25, 0.01), (60, 40, 25))
        K((0.4, 0.06, 0.09), (0, 1.1, 0.01), (60, 40, 25))
    elif e == 'top':
        Entity(parent=kok, model='sphere', scale=0.5, y=0.25, color=renk(245, 245, 245))
        for dx, dy, dz in ((0.2, 0.3, 0.1), (-0.15, 0.4, 0.15), (0.0, 0.2, -0.22)):
            K((0.13, 0.13, 0.13), (dx, dy, dz), (30, 30, 30))
    elif e == 'orumcek_agi':
        K((1.6, 0.03, 1.6), (0, 0.05, 0), (240, 240, 245, 110), ayri=True)
        K((1.6, 0.04, 0.04), (0, 0.07, 0), (255, 255, 255))
        K((0.04, 0.04, 1.6), (0, 0.07, 0), (255, 255, 255))
        K((1.8, 0.04, 0.04), (0, 0.07, 0), (255, 255, 255), (0, 45, 0))
        K((1.8, 0.04, 0.04), (0, 0.07, 0), (255, 255, 255), (0, -45, 0))
    elif e == 'diken':
        K((1.0, 0.08, 1.0), (0, 0.04, 0), (90, 70, 50))
        for x in (-0.3, 0.0, 0.3):
            for z in (-0.3, 0.0, 0.3):
                K((0.1, 0.45, 0.1), (x, 0.28, z), (130, 130, 140))
    elif e == 'kitap':
        K((0.35, 0.1, 0.45), (0, 0.05, 0), (60, 90, 160))
        K((0.3, 0.08, 0.4), (0.02, 0.05, 0), (245, 240, 225))
    if e in ('mesale', 'oda_lambasi'):
        n['yanik'] = n.get('yanik', True)
        n['ent'] = kok
        isik_ayarla(n)
    bitir(kok, n.get('rot', 0))
    return kok


# ===============================================================
#  YENI: TEK PARCA SEKILLER (yuz golgeli), AYRINTILI AGAC, MANTAR, KUTUK, PATIKA
# ===============================================================
KUP_YUZLER = [
    ((0, 1, 0), [(-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)]),
    ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
    ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]),
    ((0, 0, -1), [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)]),
    ((1, 0, 0), [(1, -1, -1), (1, -1, 1), (1, 1, 1), (1, 1, -1)]),
    ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]),
]
ISIK_YONU = (0.45, 0.8, 0.4)


def _don(x, y, z, rot):
    # rot = (x, y, z) derece: once z (yuvarlanma), sonra x (egilme), sonra y (donme)
    rx, ry, rz = (math.radians(a) for a in rot)
    x1 = x * math.cos(rz) - y * math.sin(rz)
    y1 = x * math.sin(rz) + y * math.cos(rz)
    y2 = y1 * math.cos(rx) - z * math.sin(rx)
    z2 = y1 * math.sin(rx) + z * math.cos(rx)
    x3 = x1 * math.cos(ry) + z2 * math.sin(ry)
    z3 = -x1 * math.sin(ry) + z2 * math.cos(ry)
    return x3, y2, z3


def kutu_mesh(kutular, yaw=0.0):
    # Bircok kutuyu tek sekil yapar; her yuze isiga gore golge verir
    verts = []
    cols = []
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for item in kutular:
        olcu, konum, rgb = item[0], item[1], item[2]
        rot = item[3] if len(item) > 3 else (0, 0, 0)
        dondur = any(rot)
        hx, hy, hz = olcu[0] / 2, olcu[1] / 2, olcu[2] / 2
        for (nx, ny, nz), koseler in KUP_YUZLER:
            if dondur:
                nx, ny, nz = _don(nx, ny, nz, rot)
            wx = nx * cy + nz * sy
            wz = -nx * sy + nz * cy
            if ny < -0.5:
                f = 0.5
            else:
                f = 0.48 + 0.60 * max(0.0, wx * ISIK_YONU[0] + ny * ISIK_YONU[1] + wz * ISIK_YONU[2])
            c = color.Color(max(0.0, min(1.0, rgb[0] / 255 * f)), max(0.0, min(1.0, rgb[1] / 255 * f)),
                            max(0.0, min(1.0, rgb[2] / 255 * f)), 1)
            pts = []
            for ax, ay, az in koseler:
                x, y, z = ax * hx, ay * hy, az * hz
                if dondur:
                    x, y, z = _don(x, y, z, rot)
                pts.append((x + konum[0], y + konum[1], z + konum[2]))
            verts.extend((pts[0], pts[1], pts[2], pts[0], pts[2], pts[3]))
            cols.extend((c, c, c, c, c, c))
    return Mesh(vertices=verts, colors=cols)


def toplu(e):
    e.kutular = []
    return e


def parca_koku(ebeveyn, konum=(0, 0, 0), rot=(0, 0, 0)):
    e = Entity(parent=ebeveyn, position=konum, rotation=rot)
    e.kutular = []
    return e


def bitir(e, yaw=0.0, liste=None):
    kutular = getattr(e, 'kutular', None)
    e.kutular = None
    if kutular:
        m = Entity(parent=e, model=kutu_mesh(kutular, yaw), double_sided=True)
        if liste is not None:
            liste.append(m)
        return m
    return None


def kutu_yap(ebeveyn, olcu, konum, rgb, rot=(0, 0, 0), ayri=False):
    # ayri=False: kutu, ebeveynin tek parca sekline eklenir (hizli ve golgeli)
    # ayri=True : ayri bir nesne olur (parlayan parcalar icin)
    if not ayri and getattr(ebeveyn, 'kutular', None) is not None:
        ebeveyn.kutular.append((olcu, konum, rgb, rot))
        return None
    return Entity(parent=ebeveyn, model='cube', scale=olcu, position=konum, rotation=rot,
                  color=renk(*rgb))


def pencereleri_ayarla(kok, gece=None):
    if gece is None:
        gece = gece_mi()
    for e, parlak, sonuk in getattr(kok, 'pencereler', []):
        if gece:
            e.color = renk(*parlak)
            isildar(e)
        else:
            e.color = renk(*sonuk)
            isildama_kapat(e)


def pencereleri_guncelle():
    for n in aktifler:
        if n['tur'] in BINA_KAPI and n['ent'] is not None:
            pencereleri_ayarla(n['ent'])



def agac_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    t = n['ton']
    tip = n['tip']
    kar = n['y'] > 9.5
    if tip == 0:      # cam
        kutu_yap(kok, (0.62, 3.4, 0.62), (0, 1.7, 0), (92, 62, 38))
        kutu_yap(kok, (0.95, 0.25, 0.95), (0, 0.12, 0), (78, 52, 32))
        katlar = ((3.2, 1.0, 1.9), (2.6, 1.0, 2.8), (2.0, 1.0, 3.7), (1.4, 1.0, 4.6), (0.8, 0.9, 5.4))
        for i, (boy, yuk, yy) in enumerate(katlar):
            r = i * 7
            renk_ = (235, 241, 248) if (kar and i >= 3) else (27 + r + t, 118 + r + t, 44 + t)
            kutu_yap(kok, (boy, yuk, boy), (0.05 * (i % 2), yy, -0.05 * (i % 2)), renk_)
            kutu_yap(kok, (boy * 0.7, 0.2, boy * 0.7), (0, yy - 0.55, 0),
                     (renk_[0] - 15, renk_[1] - 15, renk_[2] - 15))
    elif tip == 1:    # mese
        kutu_yap(kok, (0.8, 3.3, 0.8), (0, 1.65, 0), (105, 72, 42))
        for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            kutu_yap(kok, (0.35, 0.4, 0.35), (sx * 0.5, 0.15, sz * 0.5), (88, 60, 36))
        kutu_yap(kok, (0.3, 1.4, 0.3), (0.7, 3.1, 0.1), (100, 68, 40), (0, 0, -40))
        kutu_yap(kok, (0.3, 1.4, 0.3), (-0.7, 3.3, -0.1), (100, 68, 40), (0, 0, 40))
        for dx, dy, dz, b, r in ((0, 4.3, 0, 3.4, 0), (1.5, 3.9, 0.8, 2.0, 12), (-1.5, 4.0, -0.7, 2.1, 6),
                                 (0.4, 5.5, 0.2, 2.3, 18), (-0.3, 4.2, 1.5, 1.8, 10)):
            kutu_yap(kok, (b, b * 0.6, b), (dx, dy, dz), (48 + r + t, 166 + r + t, 53))
    elif tip == 2:    # kayin
        kutu_yap(kok, (0.46, 3.7, 0.46), (0, 1.85, 0), (228, 224, 214))
        for yy in (0.8, 1.7, 2.6, 3.3):
            kutu_yap(kok, (0.48, 0.1, 0.22), (0, yy, -0.12), (60, 55, 50))
        for dx, dy, dz, b, r in ((0, 4.3, 0, 2.3, 0), (0.8, 5.2, 0.3, 1.6, 14), (-0.8, 4.9, -0.4, 1.7, 8),
                                 (0.2, 3.9, 1.0, 1.4, 10)):
            kutu_yap(kok, (b, b * 0.7, b), (dx, dy, dz), (128 + r + t, 188 + r + t, 70))
    else:             # sonbahar agaci
        kutu_yap(kok, (0.7, 3.2, 0.7), (0, 1.6, 0), (98, 66, 40))
        for dx, dy, dz, b, c in ((0, 4.2, 0, 3.0, (214, 120, 40)), (1.3, 3.8, 0.6, 1.9, (196, 70, 36)),
                                 (-1.2, 4.0, -0.5, 2.0, (226, 160, 50)), (0.2, 5.3, 0.1, 2.0, (200, 96, 36))):
            kutu_yap(kok, (b, b * 0.6, b), (dx, dy, dz), (c[0] + t, c[1] + t, c[2]))
    # Iki kucuk tac katmani, tek birlestirilmis mesh: ekstra draw call yok.
    if tip == 0:
        kutu_yap(kok, (1.35, 0.42, 1.35), (0, 5.82, 0), (42 + t, 132 + t, 55))
    elif tip == 1:
        kutu_yap(kok, (1.5, 0.6, 1.5), (0.3, 5.8, 0.2), (78 + t, 170 + t, 61))
    elif tip == 2:
        kutu_yap(kok, (1.2, 0.45, 1.2), (-0.3, 5.9, 0), (145 + t, 204 + t, 82))
    else:
        kutu_yap(kok, (1.3, 0.5, 1.3), (0.1, 5.8, 0), (228, 158, 58))
    golge(kok, (2.8, 2.8))
    bitir(kok, n['rot'])
    return kok


def kasa_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    kutu_yap(kok, (0.9, 0.7, 0.9), (0, 0.35, 0), (155, 108, 62))
    for yy in (0.15, 0.55):
        kutu_yap(kok, (0.95, 0.12, 0.95), (0, yy, 0), (95, 65, 35))
    kutu_yap(kok, (0.98, 0.1, 0.98), (0, 0.74, 0), (125, 85, 48))
    for sx in (-1, 1):
        for sz in (-1, 1):
            kutu_yap(kok, (0.1, 0.78, 0.1), (sx * 0.46, 0.39, sz * 0.46), (72, 50, 30))
    kutu_yap(kok, (0.14, 0.14, 0.04), (0, 0.55, -0.48), (200, 200, 210))
    golge(kok, (1.5, 1.5))
    bitir(kok, n['rot'])
    return kok


def cicek_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    kutu_yap(kok, (0.05, 0.35, 0.05), (0, 0.17, 0), (60, 140, 55))
    kutu_yap(kok, (0.14, 0.04, 0.3), (0.05, 0.14, 0), (70, 150, 60), (0, 0, 20))
    kutu_yap(kok, (0.17, 0.12, 0.17), (0, 0.38, 0), n['renk'])
    kutu_yap(kok, (0.07, 0.07, 0.07), (0, 0.41, 0), (250, 220, 90))
    bitir(kok, n['rot'])
    return kok


def cali_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    kutu_yap(kok, (0.9, 0.63, 0.9), (0, 0.3, 0), (45, 110, 50))
    kutu_yap(kok, (0.6, 0.42, 0.6), (0.35, 0.55, 0.2), (55, 125, 55))
    kutu_yap(kok, (0.5, 0.35, 0.5), (-0.3, 0.45, -0.25), (50, 118, 52))
    for dx, dy, dz in ((0.2, 0.45, 0.45), (-0.3, 0.35, 0.3), (0.35, 0.7, -0.1)):
        kutu_yap(kok, (0.09, 0.09, 0.09), (dx, dy, dz), (200, 40, 50))
    golge(kok, (1.2, 1.2))
    bitir(kok, n['rot'])
    return kok


def cim_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    tc = n.get('ton', 0)
    for i, (dx, dz, h) in enumerate(((0, 0, 0.5), (0.12, 0.08, 0.38), (-0.1, 0.1, 0.42), (0.04, -0.12, 0.34))):
        kutu_yap(kok, (0.07, h, 0.07), (dx, h / 2, dz), (84 + tc + i * 6, 170 + tc, 62), (8 * (i - 1), 0, 10 * (i - 2)))
    bitir(kok, n['rot'])
    return kok


def mantar_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    for dx, dz, b in ((0, 0, 1.0), (0.3, 0.15, 0.6), (-0.25, 0.2, 0.7)):
        kutu_yap(kok, (0.12 * b, 0.3 * b, 0.12 * b), (dx, 0.15 * b, dz), (235, 225, 205))
        kutu_yap(kok, (0.4 * b, 0.14 * b, 0.4 * b), (dx, 0.34 * b, dz), (200, 45, 45))
        kutu_yap(kok, (0.1 * b, 0.04, 0.1 * b), (dx + 0.08 * b, 0.42 * b, dz), (245, 245, 240))
    bitir(kok, n['rot'])
    return kok


def kutuk_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    kutu_yap(kok, (2.4, 0.55, 0.55), (0, 0.28, 0), (100, 68, 42))
    kutu_yap(kok, (0.06, 0.45, 0.45), (1.2, 0.28, 0), (190, 150, 100))
    kutu_yap(kok, (0.06, 0.45, 0.45), (-1.2, 0.28, 0), (190, 150, 100))
    kutu_yap(kok, (1.0, 0.1, 0.4), (0.3, 0.58, 0), (80, 130, 70))
    golge(kok, (2.6, 0.9))
    bitir(kok, n['rot'])
    return kok


def govde_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']), rotation_y=n['rot'])
    toplu(kok)
    kutu_yap(kok, (0.85, 0.5, 0.85), (0, 0.25, 0), (104, 70, 44))
    kutu_yap(kok, (0.72, 0.06, 0.72), (0, 0.51, 0), (196, 156, 106))
    kutu_yap(kok, (0.5, 0.04, 0.5), (0, 0.54, 0), (176, 136, 90))
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        kutu_yap(kok, (0.3, 0.2, 0.3), (sx * 0.5, 0.1, sz * 0.5), (90, 60, 38))
    golge(kok, (1.4, 1.4))
    bitir(kok, n['rot'])
    return kok


def patika_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']))
    toplu(kok)
    for dx, dz, r in n['taslar']:
        ton = int(_hash(int(dx * 10), int(dz * 10)) * 24)
        kutu_yap(kok, (0.95, 0.07, 0.75), (dx, 0.04, dz), (132 + ton, 128 + ton, 120 + ton), (0, r, 0))
    bitir(kok, 0)
    return kok



YAPICILAR = {'agac': agac_olustur, 'kaya': kaya_olustur, 'kum': kum_olustur,
             'kasa': kasa_olustur, 'cicek': cicek_olustur, 'cali': cali_olustur,
             'ev': bina_olustur, 'okul': bina_olustur, 'kisla': bina_olustur, 'ahir': bina_olustur,
             'kuyu': kuyu_olustur, 'halisaha': halisaha_olustur, 'tarla': tarla_olustur,
             'agil': agil_olustur, 'hayvan': hayvan_olustur, 'koylu': koylu_olustur,
             'yerlesim': yerlesim_olustur,
             'cim': cim_olustur, 'mantar': mantar_olustur, 'kutuk': kutuk_olustur,
             'govde': govde_olustur, 'patika': patika_olustur}


# ===============================================================
#  DUNYAYA NESNE YERLESTIRME: koyler, binalar, madenler, hayvanlar
# ===============================================================
HAYVAN_SAYILARI = {'inek': 14, 'koyun': 18, 'domuz': 12, 'at': 10, 'ayi': 8, 'tavuk': 8,
                   'ordek': 20, 'kus': 30, 'balik': 60}
DEKOR_TURLERI = ('cicek', 'cali', 'cim', 'mantar')


def yerel_dunya(n, lx, lz):
    k = int(round(n['rot'] / 90)) % 4
    c = (1, 0, -1, 0)[k]
    s = (0, 1, 0, -1)[k]
    return n['x'] + lx * c + lz * s, n['z'] - lx * s + lz * c


def maden_sec(rnd, h):
    r = rnd.random()
    if r < 0.03:
        return 'elmas' if h > 6 else 'tas'
    if r < 0.055:
        return 'zumrut' if h > 5 else 'tas'
    if r < 0.08:
        return 'bor'
    if r < 0.16:
        return 'demir'
    if r < 0.25:
        return 'cakmaktasi'
    if r < 0.35:
        return 'linyit'
    if r < 0.55:
        return 'komur'
    return 'tas'


def koylu_verisi(rnd, cins, rol):
    v = {'ten': rnd.choice(TEN_RENKLERI), 'rol': rol, 'cinsiyet': cins,
         'sac_rengi': rnd.choice(SAC_RENKLERI)}
    if cins == 'kadin':
        v.update(isim=rnd.choice(KADIN_ISIMLERI), kadin=True, sac='uzun',
                 gomlek=rnd.choice(TISORT_RENKLERI), etek=rnd.choice(PANTOLON_RENKLERI),
                 pantolon=rnd.choice(PANTOLON_RENKLERI), sapka='hasir' if rol == 'Tarla' else None)
    elif cins == 'erkek':
        v.update(isim=rnd.choice(ERKEK_ISIMLERI), sac='kisa', gomlek=rnd.choice(TISORT_RENKLERI),
                 pantolon=rnd.choice(PANTOLON_RENKLERI))
        if rol == 'Tarla':
            v['sapka'] = 'hasir'
        elif rol == 'Halisaha':
            v.update(sapka='yesil', gomlek=(240, 240, 90))
        elif rol == 'Asker':
            v.update(sapka='demir', zirh=True, elde='mizrak', gomlek=(80, 100, 70), pantolon=(70, 80, 60))
    elif cins == 'kiz':
        v.update(isim=rnd.choice(KIZ_ISIMLERI), kadin=True, cocuk=True, sac='uzun', elde='bebek',
                 gomlek=rnd.choice(TISORT_RENKLERI), etek=rnd.choice(TISORT_RENKLERI),
                 pantolon=rnd.choice(PANTOLON_RENKLERI))
    else:
        v.update(isim=rnd.choice(OGLAN_ISIMLERI), cocuk=True, sac='kisa',
                 gomlek=rnd.choice(TISORT_RENKLERI), pantolon=(60, 80, 120))
    return v


KOYLU_TIPLERI = [('kadin', 'Tarla'), ('kadin', 'Tarla'), ('kadin', 'EvIsi'), ('kadin', 'EvIsi'),
                 ('erkek', 'Tarla'), ('erkek', 'Tarla'), ('erkek', 'Halisaha'),
                 ('erkek', 'Asker'), ('erkek', 'Asker'),
                 ('kiz', 'Oyuncakli'), ('kiz', 'Oyuncakli'), ('kiz', 'Oyuncakli'),
                 ('oglan', 'Futbolcu'), ('oglan', 'Futbolcu'), ('oglan', 'Futbolcu')]


def hayvan_ekle(cins, x, z, **ek):
    oz = HAYVAN_OZELLIKLERI[cins]
    return nesne_ekle('hayvan', x, z, cins=cins, can=oz['can'], zamanlayici=random.uniform(0, 3),
                      yuruyor=False, kac=0.0, faz=random.uniform(0, 6), vur_bekle=0.0,
                      mesafe_ek=10, **ek)


def top_olustur(n):
    kok = Entity(position=(n['x'], n['y'], n['z']))
    Entity(parent=kok, model='sphere', scale=0.5, y=0.25, color=renk(245, 245, 245))
    for dx, dy, dz in ((0.2, 0.3, 0.1), (-0.15, 0.4, 0.15), (0.0, 0.2, -0.22)):
        kutu_yap(kok, (0.13, 0.13, 0.13), (dx, dy, dz), (30, 30, 30))
    return kok


YAPICILAR['top'] = top_olustur


def top_ekle(x, z, **ek):
    n = nesne_ekle('top', x, z, vx=0.0, vz=0.0, can=1, mesafe_ek=20, **ek)
    toplar.append(n)
    return n


def koyleri_kur(rnd):
    duvar_renkleri = [(170, 125, 80), (225, 215, 195), (150, 150, 155), (190, 150, 105)]
    cati_renkleri = [(165, 60, 50), (120, 80, 55), (85, 105, 130), (185, 155, 80)]
    battaniye = [(190, 60, 60), (60, 100, 180), (70, 150, 90), (200, 170, 70)]
    urunler = [(212, 182, 72), (95, 165, 62), (190, 80, 60)]
    for ki, k in enumerate(koyler):
        kx, kz = k['x'], k['z']
        k['tarlalar'] = []
        k['evler'] = []
        k['top'] = None
        kuyu = nesne_ekle('kuyu', kx, kz, mesafe_ek=40)
        engel_daire(kuyu, kx, kz, 1.5)
        yer_isaretle(kx, kz, 4)
        a0 = rnd.uniform(0, math.pi * 2)
        for i in range(EV_SAYISI):
            aci = a0 + i * math.pi * 2 / EV_SAYISI + rnd.uniform(-0.08, 0.08)
            yar = 12.5 + rnd.uniform(-0.6, 1.0)
            hx, hz = kx + yar * math.cos(aci), kz + yar * math.sin(aci)
            bakis = math.degrees(math.atan2(kx - hx, kz - hz))
            ev = nesne_ekle('ev', hx, hz, y=k['h'], rot=(round(bakis / 90) * 90) % 360,
                            w=rnd.choice([5, 6]), d=rnd.choice([5, 6]),
                            duvar=rnd.choice(duvar_renkleri), cati=rnd.choice(cati_renkleri),
                            battaniye=rnd.choice(battaniye), mesafe_ek=40)
            bina_engelleri(ev)
            yer_isaretle(hx, hz, 5)
            k['evler'].append(ev)
            px, pz = yerel_dunya(ev, 0, ev['d'] / 2 + 1.8)
            uzak = max(1.0, math.hypot(kx - px, kz - pz))
            ux, uz = (kx - px) / uzak, (kz - pz) / uzak
            taslar = [(ux * i * 1.5 + rnd.uniform(-0.2, 0.2), uz * i * 1.5 + rnd.uniform(-0.2, 0.2), rnd.randint(0, 90))
                      for i in range(int(min(uzak - 3, 9) / 1.5))]
            if taslar:
                nesne_ekle('patika', px, pz, y=k['h'], rot=0, taslar=taslar, mesafe_ek=40)
        # Dis halka: okul, halisaha, kisla, ahir, 2 tarla
        sira = ['okul', 'halisaha', 'kisla', 'ahir', 'tarla', 'tarla']
        rnd.shuffle(sira)
        a1 = a0 + math.pi / 7
        for i, tip in enumerate(sira):
            aci = a1 + i * math.pi / 3
            bx, bz = kx + 27 * math.cos(aci), kz + 27 * math.sin(aci)
            bakis = math.degrees(math.atan2(kx - bx, kz - bz))
            rot = (round(bakis / 90) * 90) % 360
            if tip in ('okul', 'kisla', 'ahir'):
                w, d = {'okul': (10, 8), 'kisla': (8, 6), 'ahir': (10, 7)}[tip]
                renkler = {'okul': ((232, 212, 150), (80, 100, 140)),
                           'kisla': ((110, 90, 65), (70, 80, 60)),
                           'ahir': ((150, 90, 60), (160, 55, 45))}[tip]
                b = nesne_ekle(tip, bx, bz, y=k['h'], rot=rot, w=w, d=d, duvar=renkler[0],
                               cati=renkler[1], battaniye=(90, 110, 80), mesafe_ek=40)
                bina_engelleri(b)
                if tip == 'ahir':
                    tx, tz = -math.sin(aci), math.cos(aci)
                    px, pz = bx + tx * (w / 2 + 6.5), bz + tz * (w / 2 + 6.5)
                    agil = nesne_ekle('agil', px, pz, y=k['h'], w=10, d=8, mesafe_ek=40)
                    agil_engelleri(agil)
                    for cins in ('inek', 'inek', 'koyun', 'koyun', 'tavuk', 'tavuk', 'tavuk'):
                        hayvan_ekle(cins, px + rnd.uniform(-3, 3), pz + rnd.uniform(-2.5, 2.5),
                                    bagli=(px, pz, 3.8))
            elif tip == 'halisaha':
                saha = nesne_ekle('halisaha', bx, bz, y=k['h'], w=16, d=10, rot=0, mesafe_ek=40)
                for sx in (-1, 1):
                    for sz in (-1, 1):
                        engel_daire(saha, bx + sx * 8, bz + sz * 1.8, 0.2)
                k['saha'] = saha
                k['top'] = top_ekle(bx, bz, kalici=True, saha=saha)
            else:
                w, d = 10, 8
                nesne_ekle('tarla', bx, bz, y=k['h'], w=w, d=d, rot=0, urun=rnd.choice(urunler),
                           mesafe_ek=40)
                k['tarlalar'].append((bx - w / 2, bx + w / 2, bz - d / 2, bz + d / 2))
        # Koyluler
        evler = list(k['evler'])
        rnd.shuffle(evler)
        ev_i = 0
        tarla_i = 0
        for cins, rol in KOYLU_TIPLERI:
            ek = {}
            if rol == 'Tarla' and k['tarlalar']:
                ek['alan'] = k['tarlalar'][tarla_i % len(k['tarlalar'])]
                tarla_i += 1
                sx, sz = (ek['alan'][0] + ek['alan'][1]) / 2, (ek['alan'][2] + ek['alan'][3]) / 2
            elif rol == 'EvIsi':
                ev = evler[ev_i % len(evler)]
                ev_i += 1
                W, D = ev['w'], ev['d']
                yol = [(1.5, D / 2 + 2.5, True), (0, D / 2 + 1.2, False), (0, D / 2, False),
                       (0, 0.3, False), (0, -0.8, True), (0, 0.3, False), (0, D / 2, False),
                       (0, D / 2 + 1.2, False)]
                ek['yol'] = [yerel_dunya(ev, a, b) + (c,) for a, b, c in yol]
                ek['yol_i'] = 0
                sx, sz = ek['yol'][0][0], ek['yol'][0][1]
            elif rol in ('Halisaha', 'Futbolcu') and k.get('saha'):
                s = k['saha']
                sx, sz = s['x'] + rnd.uniform(-5, 5), s['z'] + rnd.uniform(-3, 3)
                ek['yol_i'] = 0
            else:
                aci = rnd.uniform(0, math.pi * 2)
                yar = rnd.uniform(4, 10)
                sx, sz = kx + yar * math.cos(aci), kz + yar * math.sin(aci)
            nesne_ekle('koylu', sx, sz, veri=koylu_verisi(rnd, cins, rol), koy=k,
                       zamanlayici=rnd.uniform(0, 3), yuruyor=False, konus=0.0, faz=rnd.uniform(0, 6),
                       hedef=None, bekle=0.0, calis=False, poz='dur', takildi=0.0, can=30,
                       max_can=30, vur_bekle=0.0, bekle_sonra=(0, 0, False), mesafe_ek=25, **ek)
        # Koy hayvanlari: kopek ve kedi
        for cins in ('kopek', 'kopek', 'kedi', 'kedi'):
            aci = rnd.uniform(0, math.pi * 2)
            yar = rnd.uniform(5, 20)
            hayvan_ekle(cins, kx + yar * math.cos(aci), kz + yar * math.sin(aci))
        # Koy yakininda kasalar
        for _ in range(3):
            aci = rnd.uniform(0, math.pi * 2)
            yar = rnd.uniform(18, 24)
            x, z = kx + yar * math.cos(aci), kz + yar * math.sin(aci)
            if not yer_dolu(x, z, 3):
                yer_isaretle(x, z, 3)
                kasa = nesne_ekle('kasa', x, z, can=2)
                engel_daire(kasa, x, z, 0.6)
        yield 0.4 * (ki + 1) / max(1, len(koyler)), 'Koyler kuruluyor...'


def nesneleri_yerlestir_adimli():
    rnd = random.Random(11)
    random.seed(11)
    yield 0.0, 'Koyler kuruluyor...'
    yield from koyleri_kur(rnd)
    yield 0.4, 'Hayvanlar yerlesiyor...'

    for cins, adet in HAYVAN_SAYILARI.items():
        oz = HAYVAN_OZELLIKLERI[cins]
        for _ in range(adet):
            if oz['ortam'] == 'su':
                p = yer_sec(rnd, -4.0, SU_SEVIYESI - 1.5, 0.5, koyden_uzak=0)
            elif oz['ortam'] == 'kiyi':
                p = yer_sec(rnd, SU_SEVIYESI - 0.7, SU_SEVIYESI + 0.7, 2.0, koyden_uzak=0)
            elif oz['ortam'] == 'hava':
                p = yer_sec(rnd, SU_SEVIYESI, 12.0, 0.5, koyden_uzak=0)
            elif cins == 'ayi':
                p = yer_sec(rnd, 4.0, 12.0, 4.0)
            else:
                p = yer_sec(rnd, SU_SEVIYESI + 1.2, 7.0, 3.0)
            if p:
                hayvan_ekle(cins, p[0], p[1])

    yield 0.5, 'Agaclar dikiliyor...'
    sayac = 0
    for _ in range(AGAC_SAYISI * 3):
        if sayac >= AGAC_SAYISI:
            break
        p = yer_sec(rnd, SU_SEVIYESI + 1.2, 11.0, 3.0)
        if not p:
            continue
        if vnoise(p[0] * 0.03 + 7, p[1] * 0.03) < 0.45 and rnd.random() < 0.7:
            doluluk[(int(p[0] // 4), int(p[1] // 4))].pop()
            continue
        n = nesne_ekle('agac', p[0], p[1], tip=rnd.choice([0, 0, 1, 2, 3]), ton=rnd.randint(-10, 10),
                       can=6, sallan=rnd.uniform(0, 6), mesafe_ek=10)
        engel_daire(n, p[0], p[1], 0.8)
        sayac += 1
    yield 0.7, 'Madenler yerlesiyor...'
    for _ in range(KAYA_SAYISI):
        p = yer_sec(rnd, SU_SEVIYESI + 1.0, 14.0, 3.0)
        if p:
            n = nesne_ekle('kaya', p[0], p[1], cins=maden_sec(rnd, zemin_yuksekligi(*p)), can=5)
            engel_daire(n, p[0], p[1], 1.0)
    for _ in range(70):
        p = yer_sec(rnd, SU_SEVIYESI + 0.1, SU_SEVIYESI + 0.9, 2.5, koyden_uzak=0)
        if p:
            nesne_ekle('kum', p[0], p[1], can=3)
    yield 0.82, 'Kasalar yerlestiriliyor...'
    for _ in range(KASA_SAYISI):
        p = yer_sec(rnd, SU_SEVIYESI + 1.0, 9.0, 3.0)
        if p:
            n = nesne_ekle('kasa', p[0], p[1], can=2)
            engel_daire(n, p[0], p[1], 0.6)
    yield 0.9, 'Cicekler ekiliyor...'
    cicek_renkleri = [(230, 60, 70), (250, 215, 60), (245, 245, 245), (170, 90, 210), (240, 140, 60)]
    for _ in range(CICEK_SAYISI):
        p = yer_sec(rnd, SU_SEVIYESI + 1.2, 8.0, 1.0, koyden_uzak=8)
        if p:
            nesne_ekle('cicek', p[0], p[1], renk=rnd.choice(cicek_renkleri))
    for _ in range(CALI_SAYISI):
        p = yer_sec(rnd, SU_SEVIYESI + 1.2, 8.0, 2.0)
        if p:
            nesne_ekle('cali', p[0], p[1])
    for _ in range(500):
        p = yer_sec(rnd, SU_SEVIYESI + 1.2, 9.0, 0.9, koyden_uzak=6)
        if p:
            nesne_ekle('cim', p[0], p[1], ton=rnd.randint(-14, 14))
    for _ in range(45):
        p = yer_sec(rnd, SU_SEVIYESI + 1.2, 8.0, 2.0, koyden_uzak=20)
        if p:
            nesne_ekle('mantar', p[0], p[1])
    for _ in range(24):
        p = yer_sec(rnd, SU_SEVIYESI + 1.2, 9.0, 3.0, koyden_uzak=20)
        if p:
            nesne_ekle('kutuk', p[0], p[1])
    for _ in range(30):
        p = yer_sec(rnd, SU_SEVIYESI + 1.2, 9.0, 2.5, koyden_uzak=20)
        if p:
            n = nesne_ekle('govde', p[0], p[1])
            engel_daire(n, p[0], p[1], 0.5)



def nesneleri_yerlestir():
    for _ in nesneleri_yerlestir_adimli():
        pass


# ---------------- nesne yukleme (yakindakiler olusturulur) ----------------
def nesne_akisi(hepsi=False, butce_sn=0.006):
    # Yakindaki nesneleri olusturur (sure butcesiyle: oyun takilmaz), uzaktakileri kaldirir.
    # Doner: True ise olusturulacak daha nesne var.
    px, pz = oyuncu.x, oyuncu.z
    hx, hz = int(px // HUCRE), int(pz // HUCRE)
    r = int((nesne_mesafe + 60) // HUCRE) + 1
    t0 = perf_counter()
    bekleyen = False
    dur = False
    for cx in range(hx - r, hx + r + 1):
        if dur:
            break
        for cz in range(hz - r, hz + r + 1):
            if dur:
                break
            for n in hucreler.get((cx, cz), ()):
                if n['ent'] is not None:
                    continue
                if dusuk_sistem and n['tur'] in DEKOR_TURLERI:
                    continue
                lim = nesne_mesafe + n['mesafe_ek']
                if (n['x'] - px) ** 2 + (n['z'] - pz) ** 2 < lim * lim:
                    if not hepsi and perf_counter() - t0 > butce_sn:
                        bekleyen = True
                        dur = True
                        break
                    nesne_olustur(n)
    for n in list(aktifler):
        lim = nesne_mesafe + n['mesafe_ek'] + 12
        if (n['x'] - px) ** 2 + (n['z'] - pz) ** 2 > lim * lim:
            nesne_yok_et(n)
    return bekleyen


# ===============================================================
#  CANLILAR: hayvanlar, koyluler, toplar
# ===============================================================
def zemin_tipi_gecerli(ortam, x, z):
    d = ada_orani(x, z)
    if d > 0.95:
        return False
    h = zemin_yuksekligi(x, z)
    if ortam == 'kara':
        return d < 0.9 and h >= SU_SEVIYESI + 0.6
    if ortam == 'su':
        return h <= SU_SEVIYESI - 1.2
    if ortam == 'kiyi':
        return h >= SU_SEVIYESI - 0.8
    return True


def canli_gecerli_mi(x, z):
    return zemin_tipi_gecerli('kara', x, z)


def hareket_dene(n, hiz, yaricap, ortam='kara'):
    r = math.radians(n['rot'])
    nx = n['x'] + math.sin(r) * hiz * time.dt
    nz = n['z'] + math.cos(r) * hiz * time.dt
    if not zemin_tipi_gecerli(ortam, nx, nz):
        return False
    if ortam != 'hava' and ortam != 'su':
        cx, cz = cozumle(nx, nz, yaricap)
        if abs(cx - nx) > 0.05 or abs(cz - nz) > 0.05:
            return False
    n['x'], n['z'] = nx, nz
    return True


def yone_don(n, hx, hz):
    n['rot'] = math.degrees(math.atan2(hx - n['x'], hz - n['z']))


def hayvan_guncelle(n):
    oz = HAYVAN_OZELLIKLERI[n['cins']]
    kok = n['ent']
    dt = time.dt
    ortam, ai = oz['ortam'], oz['ai']
    n['zamanlayici'] -= dt
    n['vur_bekle'] -= dt
    if n['kac'] > 0:
        n['kac'] -= dt
    dx, dz = oyuncu.x - n['x'], oyuncu.z - n['z']
    d = math.hypot(dx, dz)
    hiz = 0.0
    if n['zamanlayici'] <= 0:
        n['zamanlayici'] = random.uniform(2, 5)
        n['yuruyor'] = ortam in ('su', 'hava') or random.random() < 0.65
        n['rot'] = random.randint(0, 359)
    if ai == 'saldir' and (n['kac'] > 0 or (gece_mi() and d < 18)) and oyuncu_can > 0:
        yone_don(n, oyuncu.x, oyuncu.z)
        hiz = oz['hiz'] * 1.6
        if d < 2.3 and n['vur_bekle'] <= 0:
            n['vur_bekle'] = 1.5
            hasar_al(oz['hasar'], 'ayi')
    elif ai == 'takip' and 3 < d < 16:
        yone_don(n, oyuncu.x, oyuncu.z)
        hiz = oz['hiz']
    elif ai == 'kac' and n['kac'] > 0:
        n['rot'] = math.degrees(math.atan2(-dx, -dz))
        hiz = oz['hiz'] * 2.2
    elif n['yuruyor']:
        hiz = oz['hiz']
    bagli = n.get('bagli')
    if bagli and math.hypot(n['x'] - bagli[0], n['z'] - bagli[1]) > bagli[2]:
        yone_don(n, bagli[0], bagli[1])
        hiz = max(hiz, oz['hiz'] * 0.8)
    if hiz > 0:
        if hareket_dene(n, hiz, 0.7, ortam):
            n['faz'] += dt * (hiz * 3 + 3)
        else:
            n['rot'] = (n['rot'] + random.randint(120, 240)) % 360
            n['zamanlayici'] = 1.0
            hiz = 0.0
    zy = zemin_yuksekligi(n['x'], n['z'])
    if ortam == 'kara':
        n['y'] = zy
    elif ortam == 'kiyi':
        n['y'] = max(zy, SU_SEVIYESI - 0.05)
    elif ortam == 'su':
        n['y'] = SU_SEVIYESI - 0.6
    else:
        n['y'] = max(zy, SU_SEVIYESI) + 5.5 + math.sin(zaman * 1.3 + n['faz']) * 1.0
    kok.position = Vec3(n['x'], n['y'], n['z'])
    kok.rotation_y = n['rot']
    for p in kok.bacaklar:
        hedef = 28 * math.sin(n['faz']) * p.isaret if hiz > 0 else 0
        p.rotation_x = yaklas(p.rotation_x, hedef, dt * 12)
    for p in kok.kanatlar:
        p.rotation_z = -p.isaret * 35 * math.sin(zaman * 14 + n['faz'])


def en_yakin_yaratik(x, z, r):
    en, en_d = None, r
    for m in yaratiklar:
        d = math.hypot(m['x'] - x, m['z'] - z)
        if d < en_d:
            en, en_d = m, d
    return en


def koylu_git(n, hx, hz, hiz):
    dx, dz = hx - n['x'], hz - n['z']
    if math.hypot(dx, dz) < 0.6:
        return True
    fark = (math.degrees(math.atan2(dx, dz)) - n['rot'] + 180) % 360 - 180
    n['rot'] += fark * min(1.0, time.dt * 8)
    if hareket_dene(n, hiz, 0.45, 'kara'):
        n['faz'] += time.dt * (hiz * 3 + 3)
        n['poz'] = 'yuru'
        n['takildi'] = 0.0
    else:
        n['takildi'] += time.dt
        n['poz'] = 'dur'
        if n['takildi'] > 1.2:
            n['hedef'] = None
            n['takildi'] = 0.0
    return False


def topa_vur(top, hx, hz, guc):
    dx, dz = hx - top['x'], hz - top['z']
    d = max(0.01, math.hypot(dx, dz))
    top['vx'] += dx / d * guc
    top['vz'] += dz / d * guc


def koylu_hedef_sec(n):
    rol = n['veri']['rol']
    k = n['koy']
    n['bekle_sonra'] = (0, 0, False)
    if rol == 'Tarla' and n.get('alan'):
        a = n['alan']
        n['hedef'] = (random.uniform(a[0] + 1, a[1] - 1), random.uniform(a[2] + 1, a[3] - 1))
        n['bekle_sonra'] = (5, 9, True)
    elif rol == 'EvIsi' and n.get('yol'):
        n['yol_i'] = (n['yol_i'] + 1) % len(n['yol'])
        x, z, calis = n['yol'][n['yol_i']]
        n['hedef'] = (x, z)
        n['bekle_sonra'] = (5, 8, True) if calis else (0, 0, False)
    elif rol == 'Halisaha' and k.get('saha'):
        s = k['saha']
        n['yol_i'] = 1 - n.get('yol_i', 0)
        sx = -1 if n['yol_i'] else 1
        n['hedef'] = (s['x'] + sx * (s['w'] / 2 - 1), s['z'] - s['d'] / 2 - 1.8)
        n['bekle_sonra'] = (3, 5, False)
    elif rol == 'Asker':
        aci = random.uniform(0, math.pi * 2)
        yar = random.uniform(4, 12)
        n['hedef'] = (k['x'] + yar * math.cos(aci), k['z'] + yar * math.sin(aci))
        n['bekle_sonra'] = (4, 9, False)
    else:
        aci = random.uniform(0, math.pi * 2)
        yar = random.uniform(6, 24)
        n['hedef'] = (k['x'] + yar * math.cos(aci), k['z'] + yar * math.sin(aci))
        n['bekle_sonra'] = (2, 6, False)


def koylu_guncelle(n):
    v = n['veri']
    rol = v['rol']
    k = n['koy']
    dt = time.dt
    n['vur_bekle'] -= dt
    n['poz'] = 'dur'
    if n['konus'] > 0:
        n['konus'] -= dt
        n['rot'] = math.degrees(math.atan2(oyuncu.x - n['x'], oyuncu.z - n['z']))
    elif n['bekle'] > 0:
        n['bekle'] -= dt
        if n['calis']:
            n['poz'] = 'calis'
            n['faz'] += dt * 4
        if n['bekle'] <= 0:
            n['calis'] = False
            n['hedef'] = None
    else:
        mesgul = False
        if rol == 'Asker':
            m = en_yakin_yaratik(n['x'], n['z'], 18)
            if m:
                mesgul = True
                if math.hypot(m['x'] - n['x'], m['z'] - n['z']) > 1.9:
                    koylu_git(n, m['x'], m['z'], 3.2)
                else:
                    n['poz'] = 'calis'
                    n['faz'] += dt * 8
                    if n['vur_bekle'] <= 0:
                        n['vur_bekle'] = 1.0
                        yaratik_hasar(m, 4, None)
        elif rol == 'Futbolcu' and k.get('top'):
            mesgul = True
            top = k['top']
            if math.hypot(top['x'] - n['x'], top['z'] - n['z']) < 1.3:
                if n['vur_bekle'] <= 0:
                    n['vur_bekle'] = 1.2
                    s = k['saha']
                    gx = s['x'] + (s['w'] / 2 if top['x'] < s['x'] else -s['w'] / 2)
                    topa_vur(top, gx + random.uniform(-1, 1), s['z'] + random.uniform(-1.5, 1.5), 7.0)
                    ses_cal('vur')
            else:
                koylu_git(n, top['x'], top['z'], 2.6)
        if not mesgul:
            if n['hedef'] is None:
                koylu_hedef_sec(n)
            if n['hedef'] is not None:
                hiz = 2.0 if v.get('cocuk') else 1.4
                if koylu_git(n, n['hedef'][0], n['hedef'][1], hiz):
                    a, b, c = n['bekle_sonra']
                    if b > 0:
                        n['bekle'] = random.uniform(a, b)
                        n['calis'] = c
                    else:
                        n['hedef'] = None
    if n['can'] < n['max_can']:
        n['can'] = min(n['max_can'], n['can'] + 0.5 * dt)
    n['y'] = zemin_yuksekligi(n['x'], n['z'])
    kok = n['ent']
    kok.position = Vec3(n['x'], n['y'], n['z'])
    kok.rotation_y = n['rot']
    insan_poz_uygula(kok, n['poz'], n['faz'], dt)


def canlilari_guncelle():
    for n in list(aktifler):
        if n['ent'] is None:
            continue
        if (n['x'] - oyuncu.x) ** 2 + (n['z'] - oyuncu.z) ** 2 > 3600:
            continue
        if n['tur'] == 'hayvan':
            hayvan_guncelle(n)
        elif n['tur'] == 'koylu':
            koylu_guncelle(n)


def toplari_guncelle(dt):
    for t in toplar:
        if math.hypot(t['x'] - oyuncu.x, t['z'] - oyuncu.z) > 120:
            continue
        t['x'] += t['vx'] * dt
        t['z'] += t['vz'] * dt
        sur = math.exp(-1.4 * dt)
        t['vx'] *= sur
        t['vz'] *= sur
        cx, cz = cozumle(t['x'], t['z'], 0.25)
        if abs(cx - t['x']) > 0.01 or abs(cz - t['z']) > 0.01:
            t['x'], t['z'] = cx, cz
            t['vx'] *= -0.5
            t['vz'] *= -0.5
        s = t.get('saha')
        if s:
            if abs(t['x'] - s['x']) > s['w'] / 2 + 2.5:
                t['vx'] *= -0.8
                t['x'] = s['x'] + math.copysign(s['w'] / 2 + 2.5, t['x'] - s['x'])
            if abs(t['z'] - s['z']) > s['d'] / 2 + 2.5:
                t['vz'] *= -0.8
                t['z'] = s['z'] + math.copysign(s['d'] / 2 + 2.5, t['z'] - s['z'])
        t['y'] = zemin_yuksekligi(t['x'], t['z'])
        if t['ent'] is not None:
            t['ent'].position = Vec3(t['x'], t['y'], t['z'])
            t['ent'].rotation_x += (t['vz'] * 40) * dt
            t['ent'].rotation_z -= (t['vx'] * 40) * dt


# ===============================================================
#  YARATIKLAR (gece gelir): zombi, iskelet, golem, mini ejderha, buyuk golem
# ===============================================================
YARATIK_OZ = {
    'zombi': {'can': 14, 'hiz': 2.3, 'hasar': 6, 'menzil': 1.5, 'yuk': 1.0, 'yari': 0.65, 'ses': 'zombi'},
    'iskelet': {'can': 10, 'hiz': 2.0, 'hasar': 5, 'menzil': 20, 'yuk': 1.0, 'yari': 0.6, 'ses': 'iskelet'},
    'golem': {'can': 60, 'hiz': 1.5, 'hasar': 12, 'menzil': 2.5, 'yuk': 1.6, 'yari': 1.1, 'ses': 'golem'},
    'ejderha': {'can': 24, 'hiz': 3.4, 'hasar': 7, 'menzil': 24, 'yuk': 0.0, 'yari': 0.9, 'ses': 'ejder'},
    'boss': {'can': 260, 'hiz': 1.9, 'hasar': 25, 'menzil': 4.6, 'yuk': 3.2, 'yari': 2.4, 'ses': 'boss'},
}


def yaratik_ekle(tur, x, z):
    oz = YARATIK_OZ[tur]
    n = {'tur': tur, 'x': x, 'z': z, 'y': zemin_yuksekligi(x, z), 'rot': random.randint(0, 359),
         'can': oz['can'], 'max': oz['can'], 'vur_bekle': random.uniform(0.5, 1.5), 'faz': random.uniform(0, 6),
         'ent': None, 'slam': 6.0, 'yan': 1, 'ates': 0.0, 'yardim': False, 'ses_z': random.uniform(2, 6),
         'olcek': 2.8 if tur == 'boss' else 1.0}
    if tur == 'zombi':
        n['ent'] = zombi_olustur(n)
    elif tur == 'iskelet':
        n['ent'] = iskelet_olustur(n)
    elif tur == 'ejderha':
        n['ent'] = ejderha_olustur(n)
    else:
        n['ent'] = golem_olustur(n)
    yaratiklar.append(n)
    return n


YARATIK_DUSER = {
    'zombi': [('kumas', 1, 2, 1.0), ('kemik', 0, 1, 0.5), ('et', 1, 1, 0.25)],
    'iskelet': [('kemik', 1, 2, 1.0), ('civi', 2, 3, 0.25)],
    'golem': [('tas', 3, 5, 1.0), ('demir', 1, 3, 0.8), ('elmas', 1, 1, 0.25)],
    'ejderha': [('zumrut', 1, 1, 1.0), ('elmas', 1, 1, 0.4)],
    'boss': [('elmas', 5, 5, 1.0), ('zumrut', 5, 5, 1.0), ('demir', 12, 12, 1.0)],
}


def yaratik_oldu(m):
    global boss, boss_yenildi
    if m in yaratiklar:
        yaratiklar.remove(m)
    nokta = Vec3(m['x'], m['y'] + 1.0, m['z'])
    parcacik(nokta, (200, 200, 200), 8)
    if m['ent'] is not None:
        destroy(m['ent'])
        m['ent'] = None
    for esya, a, b, ihtimal in YARATIK_DUSER[m['tur']]:
        if random.random() < ihtimal:
            esya_ekle(esya, random.randint(a, b))
    if m['tur'] == 'boss':
        boss = None
        boss_yenildi = True
        zafer()


def yaratik_hasar(m, miktar, nokta):
    m['can'] -= miktar
    if m['ent'] is not None:
        for p in getattr(m['ent'], 'parcalar', [])[:6]:
            try:
                p.blink(color.red, duration=0.12)
            except Exception:
                pass
    if nokta is not None:
        parcacik(nokta, (190, 190, 190), 4)
    if m['can'] <= 0:
        yaratik_oldu(m)


def mermi_ekle(tur, x, y, z, hx, hy, hz, hiz, hasar):
    dx, dy, dz = hx - x, hy - y, hz - z
    d = max(0.01, math.sqrt(dx * dx + dy * dy + dz * dz))
    if tur == 'ok':
        e = Entity(model='cube', scale=(0.06, 0.06, 0.6), color=renk(160, 120, 80), position=(x, y, z))
        try:
            e.look_at(Vec3(hx, hy, hz))
        except Exception:
            pass
    else:
        e = Entity(model='sphere', scale=0.5, color=renk(255, 120, 30), position=(x, y, z))
        isildar(e)
    mermiler.append({'ent': e, 'x': x, 'y': y, 'z': z, 'vx': dx / d * hiz, 'vy': dy / d * hiz,
                     'vz': dz / d * hiz, 'omur': 4.0, 'hasar': hasar, 'tur': tur})


def mermileri_guncelle(dt):
    for m in list(mermiler):
        m['x'] += m['vx'] * dt
        m['y'] += m['vy'] * dt
        m['z'] += m['vz'] * dt
        m['omur'] -= dt
        m['ent'].position = Vec3(m['x'], m['y'], m['z'])
        sil_mi = m['omur'] <= 0 or m['y'] < zemin_yuksekligi(m['x'], m['z'])
        if not sil_mi and oyuncu_can > 0:
            if math.sqrt((m['x'] - oyuncu.x) ** 2 + (m['y'] - (oyuncu.y + 1.1)) ** 2 + (m['z'] - oyuncu.z) ** 2) < 0.9:
                hasar_al(m['hasar'], m['tur'])
                sil_mi = True
        if sil_mi:
            if m['tur'] == 'ates':
                parcacik(Vec3(m['x'], m['y'], m['z']), (255, 140, 40), 5)
            destroy(m['ent'])
            mermiler.remove(m)


def yaratik_spawn(dt):
    global spawn_zamani
    if not gece_mi() or oyuncu_can <= 0:
        return
    if len(yaratiklar) >= YARATIK_LIMIT + gun_no():
        return
    spawn_zamani -= dt
    if spawn_zamani > 0:
        return
    spawn_zamani = random.uniform(3, 7)
    gun = gun_no()
    secenekler = [('zombi', 45), ('iskelet', 30)]
    if gun >= 2:
        secenekler += [('ejderha', 10), ('golem', 12)]
    toplam = sum(a for _, a in secenekler)
    r = random.uniform(0, toplam)
    tur = secenekler[0][0]
    for ad, a in secenekler:
        r -= a
        if r <= 0:
            tur = ad
            break
    for _ in range(14):
        aci = random.uniform(0, math.pi * 2)
        uz = random.uniform(26, 42)
        x, z = oyuncu.x + math.cos(aci) * uz, oyuncu.z + math.sin(aci) * uz
        if not zemin_tipi_gecerli('kara', x, z) or isik_var_mi(x, z, 12):
            continue
        if any(math.hypot(x - k['x'], z - k['z']) < 20 for k in koyler):
            continue
        yaratik_ekle(tur, x, z)
        return


def boss_cikar():
    global boss, boss_cikti
    boss_cikti = True
    for _ in range(80):
        aci = random.uniform(0, math.pi * 2)
        uz = random.uniform(28, 45)
        x, z = oyuncu.x + math.cos(aci) * uz, oyuncu.z + math.sin(aci) * uz
        if zemin_tipi_gecerli('kara', x, z):
            boss = yaratik_ekle('boss', x, z)
            ses_cal('boss')
            bildirim('BUYUK GOLEM GELDI!  Hazirlan!', 5.0)
            return


def en_yakin_asker(x, z, r):
    en, en_d = None, r
    for n in aktifler:
        if n['tur'] == 'koylu' and n['veri']['rol'] == 'Asker':
            d = math.hypot(n['x'] - x, n['z'] - z)
            if d < en_d:
                en, en_d = n, d
    return en


def yaratik_guncelle(dt):
    for m in list(yaratiklar):
        if m not in yaratiklar:
            continue
        tur = m['tur']
        oz = YARATIK_OZ[tur]
        kok = m['ent']
        dx, dz = oyuncu.x - m['x'], oyuncu.z - m['z']
        d = math.hypot(dx, dz)
        if d > 110 and tur != 'boss':
            yaratiklar.remove(m)
            destroy(kok)
            continue
        # Gunduz yanma
        if not gece_mi() and tur != 'boss':
            m['can'] -= 3.0 * dt
            if random.random() < 0.05:
                parcacik(Vec3(m['x'], m['y'] + 1.2, m['z']), (255, 150, 40), 2)
            if m['can'] <= 0:
                yaratik_oldu(m)
                continue
        m['vur_bekle'] -= dt
        m['ses_z'] -= dt
        if m['ses_z'] <= 0:
            m['ses_z'] = random.uniform(4, 9)
            if d < 30:
                ses_cal(oz['ses'])
        # Hedef: oyuncu veya asker
        hx, hz, hd = oyuncu.x, oyuncu.z, d
        asker = None
        a = en_yakin_asker(m['x'], m['z'], 20)
        if a is not None:
            ad = math.hypot(a['x'] - m['x'], a['z'] - m['z'])
            if ad < d or d > 45 or oyuncu_can <= 0:
                asker, hx, hz, hd = a, a['x'], a['z'], ad
        aktif_hedef = (hd < 45) and (asker is not None or oyuncu_can > 0)
        carpan = 1.0
        for t in tuzaklar:
            td = math.hypot(t['x'] - m['x'], t['z'] - m['z'])
            if td < 1.1:
                if t['esya'] == 'orumcek_agi':
                    carpan = 0.4
                else:
                    m['can'] -= 4 * dt
                    if m['can'] <= 0:
                        yaratik_oldu(m)
                        break
        if m not in yaratiklar:
            continue
        hiz = 0.0
        faz_hiz = 0.0
        if aktif_hedef:
            if tur in ('zombi', 'golem', 'boss'):
                yone_don(m, hx, hz)
                if hd > oz['menzil'] * 0.8:
                    hiz = oz['hiz']
                elif m['vur_bekle'] <= 0:
                    m['vur_bekle'] = 1.3 if tur != 'boss' else 2.0
                    if asker is not None:
                        asker['can'] -= oz['hasar']
                        if asker['can'] <= 0:
                            bildirim('Bir asker dustu!')
                            nesne_sil(asker)
                    else:
                        hasar_al(oz['hasar'], tur)
                    if tur == 'golem':
                        ses_cal('golem')
                if tur == 'boss':
                    m['slam'] -= dt
                    if m['slam'] <= 0 and hd < 10:
                        m['slam'] = 8.0
                        ses_cal('boss')
                        for i in range(10):
                            aci = i * math.pi / 5
                            parcacik(Vec3(m['x'] + math.cos(aci) * 5, m['y'] + 0.3, m['z'] + math.sin(aci) * 5),
                                     (130, 120, 105), 3)
                        if hd < 8 and asker is None:
                            hasar_al(15, 'boss')
                    if not m['yardim'] and m['can'] < m['max'] / 2:
                        m['yardim'] = True
                        for _ in range(2):
                            yaratik_ekle('zombi', m['x'] + random.uniform(-4, 4), m['z'] + random.uniform(-4, 4))
                        bildirim('Golem yardim cagirdi!')
            elif tur == 'iskelet':
                yone_don(m, hx, hz)
                if hd > 13:
                    hiz = oz['hiz']
                elif hd < 7:
                    m['rot'] = (m['rot'] + 180) % 360
                    hiz = oz['hiz']
                else:
                    m['rot'] = (m['rot'] + 90 * m['yan']) % 360
                    hiz = oz['hiz'] * 0.6
                    if random.random() < 0.01:
                        m['yan'] *= -1
                if hd < 22 and m['vur_bekle'] <= 0:
                    m['vur_bekle'] = 2.2
                    mermi_ekle('ok', m['x'], m['y'] + 1.3, m['z'], hx, (oyuncu.y + 1.2) if asker is None else m['y'] + 1.0,
                               hz, 14.0, oz['hasar'])
                    ses_cal('iskelet')
            else:   # ejderha
                aci = math.atan2(m['z'] - hz, m['x'] - hx) + 0.6
                tx, tz = hx + math.cos(aci) * 9, hz + math.sin(aci) * 9
                yone_don(m, tx, tz)
                hiz = oz['hiz']
                if hd < 22 and m['ates'] <= 0:
                    m['ates'] = 3.2
                    mermi_ekle('ates', m['x'], m['y'] + 0.2, m['z'], hx,
                               (oyuncu.y + 1.1) if asker is None else m['y'] - 2.0, hz, 12.0, oz['hasar'])
                    ses_cal('ejder')
                m['ates'] -= dt
        else:
            if random.random() < 0.01:
                m['rot'] = random.randint(0, 359)
            hiz = oz['hiz'] * 0.4
        # Hareket
        if hiz > 0:
            hiz *= carpan
            ortam = 'hava' if tur == 'ejderha' else 'kara'
            if not hareket_dene(m, hiz, oz['yari'], ortam):
                m['rot'] = (m['rot'] + random.randint(90, 270)) % 360
            faz_hiz = hiz
        m['faz'] += dt * (faz_hiz * 3 + 2)
        zy = zemin_yuksekligi(m['x'], m['z'])
        m['y'] = zy if tur != 'ejderha' else max(zy, SU_SEVIYESI) + 4.5 + math.sin(zaman * 2 + m['faz']) * 0.6
        kok.position = Vec3(m['x'], m['y'], m['z'])
        kok.rotation_y = m['rot']
        if tur in ('zombi', 'iskelet'):
            insan_poz_uygula(kok, 'yuru' if faz_hiz > 0 else 'dur', m['faz'], dt)
        elif tur in ('golem', 'boss'):
            for p in kok.bacaklar:
                p.rotation_x = yaklas(p.rotation_x, 25 * math.sin(m['faz']) * p.isaret if faz_hiz > 0 else 0, dt * 10)
            for p in kok.kollar:
                p.rotation_x = yaklas(p.rotation_x, -20 * math.sin(m['faz']) * p.isaret if faz_hiz > 0 else 0, dt * 10)
        else:
            for p in kok.kanatlar:
                p.rotation_z = -p.isaret * 35 * math.sin(zaman * 10)


# ===============================================================
#  SESLER (ilk calistirmada kendisi uretir, ek dosya gerekmez)
# ===============================================================
import os
import wave
import struct

try:
    _KLASOR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _KLASOR = os.getcwd()
SES_KLASORU = os.path.join(_KLASOR, 'sesler')
SR = 22050
muzik_ses = None


def _yumusat(o, k):
    cikis = []
    toplam = 0.0
    for i, v in enumerate(o):
        toplam += v
        if i >= k:
            toplam -= o[i - k]
        cikis.append(toplam / k)
    return cikis


def _gurultu(sure, bozulma, ton=0.0, hz=0.0):
    out = []
    for i in range(int(SR * sure)):
        t = i / SR
        e = math.exp(-t * bozulma)
        s = random.uniform(-1, 1) * e
        if ton:
            s += ton * math.sin(2 * math.pi * hz * t) * e
        out.append(s * 0.6)
    return out


def _ton(sure, f0, f1, bozulma=3.0, harm=0.0):
    out = []
    faz = 0.0
    for i in range(int(SR * sure)):
        t = i / SR
        faz += 2 * math.pi * (f0 + (f1 - f0) * t / sure) / SR
        e = math.exp(-t * bozulma)
        out.append((math.sin(faz) + harm * math.sin(2 * faz)) * e * 0.6)
    return out


def _sessizlik(sure):
    return [0.0] * int(SR * sure)


def _ates_sesi():
    out = [0.0] * int(SR * 0.6)
    for _ in range(30):
        p = random.randint(0, len(out) - 400)
        for j in range(random.randint(40, 250)):
            out[p + j] += random.uniform(-1, 1) * math.exp(-j / 60) * 0.5
    return out


def _muzik():
    notalar = [262, 294, 330, 392, 440, 392, 330, 294, 262, 330, 392, 523, 440, 392, 330, 294]
    out = []
    for f in notalar:
        for i in range(int(SR * 0.32)):
            t = i / SR
            e = math.exp(-t * 3.5)
            out.append((math.sin(2 * math.pi * f * t) + 0.4 * math.sin(4 * math.pi * f * t)) * e * 0.35)
    return out


def sesleri_hazirla():
    try:
        os.makedirs(SES_KLASORU, exist_ok=True)
        uretim_listesi = {
            'vur': lambda: _gurultu(0.12, 35),
            'kir': lambda: _gurultu(0.25, 12, 0.5, 140),
            'hasar': lambda: _ton(0.3, 200, 90, 6),
            'ates': _ates_sesi,
            'su': lambda: _yumusat(_gurultu(0.45, 5), 4),
            'yerlestir': lambda: _ton(0.1, 300, 500, 12),
            'craft': lambda: _gurultu(0.12, 30, 0.6, 400) + _sessizlik(0.08) + _gurultu(0.12, 30, 0.6, 520),
            'zombi': lambda: _ton(0.8, 90, 60, 1.5, 0.8),
            'iskelet': lambda: _gurultu(0.05, 80, 0.5, 1500) + _sessizlik(0.07) + _gurultu(0.05, 80, 0.5, 1700),
            'ejder': lambda: _yumusat(_gurultu(0.7, 2.5), 3),
            'golem': lambda: _ton(0.5, 70, 40, 5, 0.5),
            'boss': lambda: _ton(1.4, 70, 110, 1.2, 0.9),
            'muzik': _muzik,
        }
        for ad, uret in uretim_listesi.items():
            yol = os.path.join(SES_KLASORU, ad + '.wav')
            if os.path.exists(yol):
                continue
            ornekler = uret()
            with wave.open(yol, 'wb') as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, o)) * 30000)) for o in ornekler))
    except Exception as hata:
        print('Sesler hazirlanamadi:', hata)


def ses_cal(ad, ses=1.0):
    if not ses_acik:
        return
    if zaman - ses_son.get(ad, -9.0) < 0.08:
        return
    ses_son[ad] = zaman
    try:
        Audio(os.path.join(SES_KLASORU, ad + '.wav'), autoplay=True, volume=ses, auto_destroy=True)
    except Exception:
        pass


def muzik_degistir():
    global muzik_ses, muzik_caliyor
    if muzik_caliyor:
        if muzik_ses is not None:
            destroy(muzik_ses)
        muzik_ses = None
        muzik_caliyor = False
        bildirim('Muzik durdu')
    elif envanter.get('muzik_diski', 0) > 0 and ses_acik:
        try:
            muzik_ses = Audio(os.path.join(SES_KLASORU, 'muzik.wav'), loop=True, autoplay=True, volume=0.5)
            muzik_caliyor = True
            bildirim('Muzik caliyor')
        except Exception:
            bildirim('Muzik acilamadi')
    else:
        bildirim('Muzik diski yok')


# ===============================================================
#  GUN / GECE VE GOKYUZU
# ===============================================================
def gun_fazi():
    return (gun_zamani % GUN_SURESI) / GUN_SURESI


def gun_no():
    return int(gun_zamani // GUN_SURESI) + 1


def gece_mi():
    return 0.60 <= gun_fazi() < 0.95


SKY_ANAHTARLAR = [
    (0.00, (175, 145, 130), 0.65), (0.08, SIS_RENGI, 1.00), (0.52, SIS_RENGI, 1.00),
    (0.60, (200, 125, 90), 0.75), (0.68, (14, 18, 32), 0.30), (0.90, (14, 18, 32), 0.30),
    (0.97, (175, 145, 130), 0.65), (1.00, (175, 145, 130), 0.65),
]


def gok_rengi(p):
    for i in range(len(SKY_ANAHTARLAR) - 1):
        a, b = SKY_ANAHTARLAR[i], SKY_ANAHTARLAR[i + 1]
        if a[0] <= p <= b[0]:
            t = (p - a[0]) / max(1e-6, b[0] - a[0])
            rgb = tuple(a[1][k] + (b[1][k] - a[1][k]) * t for k in range(3))
            return rgb, a[2] + (b[2] - a[2]) * t
    return SIS_RENGI, 1.0


# Optional visual effects. Disabled by default for low-end integrated GPUs.
grafik_efektleri = False
post_filtre = None

def efektleri_degistir():
    global grafik_efektleri, post_filtre
    if grafik_efektleri:
        grafik_efektleri = False
        if post_filtre is not None:
            try:
                post_filtre.cleanup()
            except Exception:
                pass
            post_filtre = None
    else:
        try:
            from direct.filter.CommonFilters import CommonFilters
            filtre = CommonFilters(base.win, base.cam)
            if not filtre.setBloom(blend=(0, 0, 0, 1), mintrigger=0.75,
                                   maxtrigger=1.0, desat=0.25, intensity=0.22, size='small'):
                filtre.cleanup()
                raise RuntimeError('Bloom desteklenmiyor')
            post_filtre = filtre
            grafik_efektleri = True
        except Exception as hata:
            print('Ek grafik efektleri kullanilamadi:', hata)
            grafik_efektleri = False
    try:
        efekt_buton.text = 'Bloom: ACIK' if grafik_efektleri else 'Bloom: KAPALI'
    except NameError:
        pass

def gok_guncelle():
    p = gun_fazi()
    rgb, olcek = gok_rengi(p)
    # Horizon scattering approximation: warmer horizon near sunrise/sunset.
    ufuk = max(0.0, 1.0 - abs(math.sin(p * 2 * math.pi)) * 3.0)
    rgb = (min(255, rgb[0] + 20 * ufuk),
           max(0, rgb[1] - 5 * ufuk),
           max(0, rgb[2] - 17 * ufuk))
    # Low-cost color grading: warmer highlights, slightly cooler shadows.
    rgb = (min(255, rgb[0] * 1.035), min(255, rgb[1] * 1.005),
           min(255, rgb[2] * 0.985))
    r = renk(int(rgb[0]), int(rgb[1]), int(rgb[2]))
    window.color = r
    try:
        scene.fog_color = r
        scene.setColorScale(olcek, olcek, olcek, 1)
    except Exception:
        pass
    a = p * 2 * math.pi
    ox, oy = math.cos(a) * 70, math.sin(a) * 70
    if gunes:
        gunes.position = oyuncu.position + Vec3(ox, oy, 30)
        gunes.enabled = oy > -3
    if moon:
        moon.position = oyuncu.position + Vec3(-ox, -oy, 30)
        moon.enabled = -oy > -3


def saat_yazisi():
    saat = (6 + gun_fazi() * 24) % 24
    return f'Gun {gun_no()}   {int(saat):02d}:{int((saat % 1) * 60):02d}' + ('   (GECE)' if gece_mi() else '')


def isik_var_mi(x, z, r):
    for n in isik_nesneleri:
        if n.get('yanik') and math.hypot(n['x'] - x, n['z'] - z) < r:
            return True
    return False


def bina_icinde_mi(x, z):
    cx, cz = int(x // HUCRE), int(z // HUCRE)
    for gx in (cx - 1, cx, cx + 1):
        for gz in (cz - 1, cz, cz + 1):
            for n in hucreler.get((gx, gz), ()):
                if n['tur'] in BINA_KAPI:
                    k = int(round(n['rot'] / 90)) % 4
                    c = (1, 0, -1, 0)[k]
                    s = (0, 1, 0, -1)[k]
                    dx, dz = x - n['x'], z - n['z']
                    if abs(dx * c - dz * s) < n['w'] / 2 and abs(dx * s + dz * c) < n['d'] / 2:
                        return True
    return False


# ===============================================================
#  ESYALAR VE ENVANTER
# ===============================================================
def esya_limiti():
    return 150 if canta_var else 60


def esya_ekle(ad, adet=1):
    eski = envanter.get(ad, 0)
    yeni = min(esya_limiti(), eski + adet)
    envanter[ad] = yeni
    return yeni - eski


def esya_al(ad, adet=1):
    envanter[ad] = max(0, envanter.get(ad, 0) - adet)


# ===============================================================
#  OYUNCU ISTATISTIKLERI: can, aclik, zirh, vucut isisi
# ===============================================================
def hasar_al(miktar, kaynak=''):
    global oyuncu_can, kask_can, zirh_can, kirmizi_flas
    if oyuncu_can <= 0 or durum not in ('oyun', 'uretim', 'envanter', 'ocak', 'sandik', 'ticaret'):
        return
    k = 1.0
    if kask_can > 0:
        k -= 0.15
        kask_can = max(0.0, kask_can - miktar * 0.4)
    if zirh_can > 0:
        k -= 0.35
        zirh_can = max(0.0, zirh_can - miktar * 0.6)
    oyuncu_can -= miktar * k
    kirmizi_flas = 0.35
    ses_cal('hasar')
    if oyuncu_can <= 0:
        olum(kaynak)


def olum(kaynak=''):
    global durum, oyuncu_can, oyuncu_mod
    oyuncu_can = 0.0
    oyuncu_mod = 'yuru'
    durum = 'oldu'
    mouse.locked = False
    ekran_goster('oldu', 'karartma')


def yeniden_dogul():
    global oyuncu_can, oyuncu_aclik, oyuncu_isi, durum, oyuncu_vy
    oyuncu_can = 100.0
    oyuncu_aclik = 70.0
    oyuncu_isi = 36.6
    yatak = None
    for n in nesneler:
        if n['tur'] == 'yerlesim' and n.get('esya') == 'yatak':
            yatak = n
            break
    if yatak:
        oyuncu.position = Vec3(yatak['x'] + 1.5, zemin_yuksekligi(yatak['x'] + 1.5, yatak['z']) + 0.5, yatak['z'])
    else:
        oyuncu.position = Vec3(*baslangic)
    oyuncu_vy = 0.0
    for m in list(yaratiklar):
        if math.hypot(m['x'] - oyuncu.x, m['z'] - oyuncu.z) < 35 and m['tur'] != 'boss':
            yaratiklar.remove(m)
            destroy(m['ent'])
    durum = 'oyun'
    ekran_goster(None)
    mouse.locked = True
    bildirim('Yeniden dogdun', 2.5)


def sicaklik_hedefi():
    h = zemin_yuksekligi(oyuncu.x, oyuncu.z)
    hedef = 36.8
    if gece_mi():
        hedef -= 2.0
    if h > 12:
        hedef -= 4.0
    elif h > 9:
        hedef -= 2.0
    if oyuncu_suda:
        hedef -= 3.0
    if isik_var_mi(oyuncu.x, oyuncu.z, 6):
        hedef += 2.5
    if bina_icinde_mi(oyuncu.x, oyuncu.z):
        hedef += 1.0
    return hedef


def istatistik_guncelle(dt):
    global oyuncu_can, oyuncu_aclik, oyuncu_isi
    oyuncu_aclik = max(0.0, oyuncu_aclik - 0.10 * dt)
    if oyuncu_aclik <= 0:
        oyuncu_can -= 0.6 * dt
    elif oyuncu_aclik > 70 and oyuncu_can < 100:
        oyuncu_can = min(100.0, oyuncu_can + 0.7 * dt)
    oyuncu_isi += (sicaklik_hedefi() - oyuncu_isi) * 0.05 * dt
    oyuncu_isi = min(40.0, max(28.0, oyuncu_isi))
    if oyuncu_isi < 32:
        oyuncu_can -= 1.5 * dt
    elif oyuncu_isi < 34:
        oyuncu_can -= 0.5 * dt
    if oyuncu_can <= 0:
        olum('aclik/soguk')


def ye():
    for ad, aclik, can_ek in (('pismis_et', 35, 8), ('pismis_balik', 25, 6), ('balik', 8, -1), ('et', 8, -3)):
        if envanter.get(ad, 0) > 0:
            esya_al(ad)
            global oyuncu_aclik, oyuncu_can
            oyuncu_aclik = min(100.0, oyuncu_aclik + aclik)
            oyuncu_can = min(100.0, oyuncu_can + can_ek)
            bildirim(f'{ESYA_ADLARI[ad]} yedin  (+{aclik} tokluk)')
            ses_cal('vur')
            if oyuncu_can <= 0:
                olum('zehirlenme')
            return
    bildirim('Yiyecek yok! Et ve baligi ocakta pisir.')


# ===============================================================
#  URETIM MASASI
# ===============================================================
def tarif_yazisi(ad, malz, adet):
    ad_yazi = ARAC_ADLARI.get(ad) or ESYA_ADLARI.get(ad) or {'kask': 'Kask', 'zirh': 'Zirh', 'canta': 'Canta'}.get(ad, ad)
    parca = ', '.join(f'{n} {ESYA_ADLARI[k]}' for k, n in malz.items())
    son = ''
    if ad in ARAC_ADLARI and ad in sahip:
        son = '   [VAR]'
    elif ad == 'canta' and canta_var:
        son = '   [VAR]'
    return f'{ad_yazi}{" x" + str(adet) if adet > 1 else ""}  -  {parca}{son}'


def uretim_yenile():
    uretim_env.text = (f"Odun {envanter.get('odun', 0)}   Tas {envanter.get('tas', 0)}   "
                       f"Komur {envanter.get('komur', 0)}   Demir {envanter.get('demir', 0)}   "
                       f"Kumas {envanter.get('kumas', 0)}   Civi {envanter.get('civi', 0)}")
    liste = [t for t in TARIFLER if t[0] == uretim_kategori]
    for i, (b, yazi) in enumerate(zip(uretim_butonlari, uretim_aciklamalari)):
        if i < len(liste):
            kat, ad, malz, adet, acik = liste[i]
            b.text = tarif_yazisi(ad, malz, adet)
            yazi.text = acik
            b.enabled = True
            yazi.enabled = True
        else:
            b.enabled = False
            yazi.enabled = False
    for kat, b in uretim_kat_butonlari.items():
        b.color = renk(150, 160, 215) if kat == uretim_kategori else renk(118, 118, 124)


def uretim_kategori_sec(kat):
    global uretim_kategori
    uretim_kategori = kat
    uretim_yenile()


def tarif_uygula(ad, adet):
    global elde, kask_can, zirh_can, canta_var
    if ad in ARAC_ADLARI:
        sahip.add(ad)
        elde = ad
        arac_goster()
    elif ad == 'kask':
        kask_can = KASK_MAX
    elif ad == 'zirh':
        zirh_can = ZIRH_MAX
    elif ad == 'canta':
        canta_var = True
    else:
        esya_ekle(ad, adet)


def uret(sira):
    liste = [t for t in TARIFLER if t[0] == uretim_kategori]
    if sira >= len(liste):
        return
    kat, ad, malz, adet, acik = liste[sira]
    if (ad in ARAC_ADLARI and ad in sahip) or (ad == 'canta' and canta_var):
        bildirim('Bu zaten var')
        return
    eksik = [ESYA_ADLARI[k] for k, n in malz.items() if envanter.get(k, 0) < n]
    if eksik:
        bildirim('Malzeme yetersiz: ' + ', '.join(eksik))
        return
    for k, n in malz.items():
        esya_al(k, n)
    tarif_uygula(ad, adet)
    ses_cal('craft')
    hud_yenile()
    uretim_yenile()
    bildirim('Yapildi!')


def ust_ekran_ac(ad, durum_adi, kol='normal'):
    global durum, kol_modu
    durum = durum_adi
    kol_modu = kol
    mouse.locked = False
    ekran_goster(ad, 'karartma')


def ust_ekran_kapat():
    global durum, kol_modu
    durum = 'oyun'
    kol_modu = 'normal'
    ekran_goster(None)
    mouse.locked = True


def uretim_ac():
    uretim_yenile()
    ust_ekran_ac('uretim', 'uretim', 'craft')


# ===============================================================
#  ENVANTER VE YERLESTIRME
# ===============================================================
def envanter_yenile():
    satirlar = [f'{ESYA_ADLARI[k]}: {v}' for k, v in envanter.items() if v > 0 and k in ESYA_ADLARI]
    satirlar.append(f'Limit: {esya_limiti()}')
    sol = satirlar[:14]
    env_metin.text = '\n'.join(sol)
    env_metin2.text = '\n'.join(satirlar[14:28])
    sahipler = [k for k in YERLESTIRILEBILIR if envanter.get(k, 0) > 0]
    for i, b in enumerate(env_butonlari):
        if i < len(sahipler):
            k = sahipler[i]
            b.text = f'{ESYA_ADLARI.get(k, k.title())} x{envanter[k]}'
            b.esya = k
            b.enabled = True
            b.color = renk(150, 160, 215) if k == secili_esya else renk(118, 118, 124)
        else:
            b.enabled = False
    muzik_buton.text = 'Muzigi durdur' if muzik_caliyor else 'Muzik diski cal'
    muzik_buton.enabled = envanter.get('muzik_diski', 0) > 0


def esya_sec(ad):
    global secili_esya
    secili_esya = ad
    hud_yer_yenile()
    envanter_yenile()
    bildirim(f'{ESYA_ADLARI.get(ad, ad)} secildi: sag tikla yerlestir')


def hud_yer_yenile():
    if secili_esya and envanter.get(secili_esya, 0) > 0:
        metin_ayarla(hud_yer, f'Yerlestir: {ESYA_ADLARI.get(secili_esya, secili_esya)} x{envanter[secili_esya]}   (Sag tik, R dondur)')
    else:
        metin_ayarla(hud_yer, '')


def envanter_ac():
    envanter_yenile()
    ust_ekran_ac('envanter', 'envanter')


def zemin_noktasi(menzil=8.0):
    o = camera.world_position
    d = camera.forward
    t = 0.5
    while t < menzil:
        p = o + d * t
        if p.y <= zemin_yuksekligi(p.x, p.z):
            return p.x, p.z
        t += 0.25
    return None


def yerlesim_kaydet(n):
    e = n['esya']
    r = YERLESIM_YARICAPI.get(e, 0.0)
    if r > 0:
        engel_daire(n, n['x'], n['z'], r)
    if e == 'ocak':
        n.update(yakit=0.0, kuyruk=[], cikti={}, ilerleme=0.0, yanik=False, sure=0.0)
        ocaklar.append(n)
        isik_nesneleri.append(n)
    elif e in ('mesale', 'oda_lambasi'):
        n['yanik'] = True
        isik_nesneleri.append(n)
    elif e == 'sandik':
        n['icerik'] = {}
    elif e in ('orumcek_agi', 'diken'):
        tuzaklar.append(n)


def yerlestir():
    global secili_esya
    if not secili_esya or envanter.get(secili_esya, 0) <= 0:
        bildirim('Once envanterden (I) bir esya sec')
        return
    nokta = zemin_noktasi()
    if nokta is None:
        return
    x, z = nokta
    if zemin_yuksekligi(x, z) < SU_SEVIYESI + 0.1:
        bildirim('Suya yerlestirilmez')
        return
    esya = secili_esya
    esya_al(esya)
    rot = (round(oyuncu.rotation_y / 90) * 90 + 180 + yer_donus) % 360
    nid = f'u{ag_id}-{yeni_id()}'
    if esya == 'top':
        n = top_ekle(x, z, id=nid)
    else:
        n = nesne_ekle('yerlesim', x, z, id=nid, esya=esya, can=1, rot=rot, mesafe_ek=30)
        yerlesim_kaydet(n)
    nesne_olustur(n)
    ag_koy_bildir(n, esya, rot)
    ses_cal('yerlestir')
    if envanter.get(esya, 0) <= 0:
        secili_esya = None
    hud_yer_yenile()


def yerlesim_kaldir(n):
    e = n['esya']
    if n in ocaklar:
        ocaklar.remove(n)
        for k, v in n['cikti'].items():
            esya_ekle(k, v)
        for k in n['kuyruk']:
            esya_ekle(k)
    if n in isik_nesneleri:
        isik_nesneleri.remove(n)
    if n in tuzaklar:
        tuzaklar.remove(n)
    if e == 'sandik':
        for k, v in n['icerik'].items():
            esya_ekle(k, v)
    esya_ekle(e)
    nesne_sil(n)
    ses_cal('kir')
    bildirim(f'{ESYA_ADLARI.get(e, e)} alindi')


# ===============================================================
#  OCAK (pisirme, eritme) VE SANDIK
# ===============================================================
def ocak_guncelle(dt):
    for n in list(ocaklar):
        if n not in nesneler:
            ocaklar.remove(n)
            continue
        if n['kuyruk'] and n['yakit'] > 0:
            n['yakit'] -= dt
            n['ilerleme'] += dt
            cikti, sure = OCAK_TARIFLERI[n['kuyruk'][0]]
            if n['ilerleme'] >= sure:
                n['ilerleme'] = 0.0
                n['kuyruk'].pop(0)
                n['cikti'][cikti] = n['cikti'].get(cikti, 0) + 1
            n['yanik'] = True
        else:
            n['yanik'] = False
        if n['ent'] is not None:
            ates = n['ent'].ates
            ates.enabled = n['yanik']
            if n['yanik']:
                isildar(ates)
                ates.scale = (0.3 + random.uniform(-0.04, 0.04), 0.25 + random.uniform(-0.05, 0.08), 0.05)
        if n['yanik'] and math.hypot(n['x'] - oyuncu.x, n['z'] - oyuncu.z) < 14:
            n['sure'] -= dt
            if n['sure'] <= 0:
                n['sure'] = 2.5
                ses_cal('ates', 0.6)
            if random.random() < 0.05 and n['ent'] is not None:
                parcacik(Vec3(n['x'], n['y'] + 1.6, n['z']), (150, 150, 150), 1)


def ocak_yenile():
    n = aktif_ocak
    if n is None:
        return
    kuyruk = ', '.join(ESYA_ADLARI[k] for k in n['kuyruk']) or '-'
    cikti = ', '.join(f'{v} {ESYA_ADLARI[k]}' for k, v in n['cikti'].items()) or '-'
    ocak_metin.text = (f"Yakit: {int(n['yakit'])} sn\nSirada: {kuyruk}\nHazir: {cikti}")
    for ad, b in ocak_yakit_butonlari.items():
        b.text = f'Yakit ekle: {ESYA_ADLARI[ad]} (+{OCAK_YAKITLARI[ad]} sn)  [{envanter.get(ad, 0)}]'
    for ad, b in ocak_pisir_butonlari.items():
        sonuc = OCAK_TARIFLERI[ad][0]
        b.text = f'Koy: {ESYA_ADLARI[ad]} -> {ESYA_ADLARI[sonuc]}  [{envanter.get(ad, 0)}]'


def ocak_ac(n):
    global aktif_ocak
    aktif_ocak = n
    ocak_yenile()
    ust_ekran_ac('ocak', 'ocak', 'ocak')


def ocak_yakit_ekle(ad):
    n = aktif_ocak
    if n is None or envanter.get(ad, 0) <= 0:
        bildirim('Yakit yok')
        return
    esya_al(ad)
    n['yakit'] += OCAK_YAKITLARI[ad]
    ses_cal('yerlestir')
    ocak_yenile()


def ocak_pisir(ad):
    n = aktif_ocak
    if n is None or envanter.get(ad, 0) <= 0:
        bildirim('Malzeme yok')
        return
    if len(n['kuyruk']) >= 8:
        bildirim('Ocak dolu')
        return
    esya_al(ad)
    n['kuyruk'].append(ad)
    ocak_yenile()


def ocak_al():
    n = aktif_ocak
    if n is None:
        return
    for k, v in list(n['cikti'].items()):
        eklenen = esya_ekle(k, v)
        n['cikti'][k] -= eklenen
        if n['cikti'][k] <= 0:
            del n['cikti'][k]
    ses_cal('craft')
    ocak_yenile()
    hud_yenile()


def sandik_yenile():
    n = aktif_sandik
    if n is None:
        return
    satirlar = [f'{ESYA_ADLARI[k]}: {v}' for k, v in n['icerik'].items() if v > 0]
    sandik_metin.text = 'Sandik icinde:\n' + ('\n'.join(satirlar[:12]) or '(bos)')


def sandik_ac(n):
    global aktif_sandik
    aktif_sandik = n
    sandik_yenile()
    ust_ekran_ac('sandik', 'sandik')


def sandik_koy():
    n = aktif_sandik
    for k in list(ESYA_ADLARI):
        v = envanter.get(k, 0)
        if v > 0:
            n['icerik'][k] = n['icerik'].get(k, 0) + v
            envanter[k] = 0
    sandik_yenile()
    hud_yenile()


def sandik_al():
    n = aktif_sandik
    for k, v in list(n['icerik'].items()):
        eklenen = esya_ekle(k, v)
        n['icerik'][k] -= eklenen
        if n['icerik'][k] <= 0:
            del n['icerik'][k]
    sandik_yenile()
    hud_yenile()


# ===============================================================
#  OYUNCU: hareket, oturma, uyuma, kamera ve modeli
# ===============================================================
def oyuncu_verisi():
    ad, rgb, arka = SAC_STILLERI[sac_i]
    v = {'ten': TEN_RENKLERI[ten_i], 'gomlek': TISORT_RENKLERI[tisort_i], 'pantolon': PANTOLON_RENKLERI[pant_i]}
    if rgb is not None:
        if 'Sac' in ad:
            v['sac'] = 'kisa'
            v['sac_rengi'] = rgb
        elif 'Bere' in ad:
            v['sapka'] = 'bere'
        else:
            v['sapka'] = 'mavi'
    return v


def oyuncu_olustur():
    global oyuncu, oyuncu_pivot, oyuncu_vy, oyuncu_yerde, oyuncu_modeli, oyuncu_mod
    oyuncu = Entity(position=baslangic)
    oyuncu_pivot = Entity(parent=oyuncu, y=1.7)
    camera.parent = oyuncu_pivot
    camera.position = (0, 0, 0)
    camera.rotation = (0, 0, 0)
    oyuncu_vy = 0.0
    oyuncu_yerde = True
    oyuncu_mod = 'yuru'
    oyuncu_modeli = Entity(parent=oyuncu)
    insan_modeli(oyuncu_modeli, oyuncu_verisi())
    oyuncu_modeli.enabled = False


def uc_kisi_mi():
    return kamera_3b or oyuncu_mod != 'yuru'


def kamera_degistir():
    global kamera_3b
    kamera_3b = not kamera_3b
    bildirim('Ucuncu sahis kamera' if kamera_3b else 'Birinci sahis kamera')


def otur(n):
    global oyuncu_mod, oturulan
    if oyuncu_mod != 'yuru':
        return
    oyuncu_mod = 'otur'
    oturulan = n
    oyuncu.position = Vec3(n['x'], zemin_yuksekligi(n['x'], n['z']), n['z'])
    oyuncu.rotation_y = n['rot']
    bildirim('Oturdun. Kalkmak icin W A S D veya Bosluk')


def kalk():
    global oyuncu_mod, oturulan
    oyuncu_mod = 'yuru'
    oturulan = None
    r = math.radians(oyuncu.rotation_y)
    oyuncu.x += math.sin(r) * 0.9
    oyuncu.z += math.cos(r) * 0.9


def uyu(n):
    global oyuncu_mod, uyku_zamani, uyku_yatagi
    if oyuncu_mod != 'yuru':
        return
    if not (0.52 <= gun_fazi() < 0.97):
        bildirim('Sadece aksam ve gece uyuyabilirsin.')
        return
    if en_yakin_yaratik(oyuncu.x, oyuncu.z, 25):
        bildirim('Yakinda yaratiklar var!')
        return
    oyuncu_mod = 'yat'
    uyku_zamani = 4.0
    uyku_yatagi = n
    oyuncu.position = Vec3(n['x'], zemin_yuksekligi(n['x'], n['z']), n['z'])
    oyuncu.rotation_y = n['rot']


uyku_yatagi = None


def uyku_guncelle(dt):
    global uyku_zamani, oyuncu_mod, gun_zamani, oyuncu_can, oyuncu_aclik, gece_onceki
    uyku_zamani -= dt
    gecen = 4.0 - uyku_zamani
    alfa = min(1.0, gecen / 1.5) if uyku_zamani > 1.0 else max(0.0, uyku_zamani)
    uyku_ekran.color = renk(0, 0, 0, int(255 * alfa))
    if uyku_zamani <= 2.0 and gece_mi() or (uyku_zamani <= 2.0 and gun_fazi() > 0.5):
        gun_zamani = (int(gun_zamani // GUN_SURESI) + 1) * GUN_SURESI + 0.02 * GUN_SURESI
        gece_onceki = False
        oyuncu_can = min(100.0, oyuncu_can + 40)
        oyuncu_aclik = max(10.0, oyuncu_aclik - 10)
        ses_cal('yerlestir')
    if uyku_zamani <= 0:
        oyuncu_mod = 'yuru'
        uyku_ekran.color = renk(0, 0, 0, 0)
        oyuncu.x += 1.3
        bildirim(f'Gun {gun_no()} basladi. Iyi uyudun!', 3.0)


def oyuncu_guncelle(dt):
    global oyuncu_vy, oyuncu_yerde, oyuncu_hizi, oyuncu_suda, oyuncu_mod
    oyuncu.rotation_y += mouse.velocity[0] * HASSASIYET[has_i]
    oyuncu_pivot.rotation_x = min(88, max(-88, oyuncu_pivot.rotation_x - mouse.velocity[1] * HASSASIYET[has_i]))
    hedef_y = {'yuru': 1.7, 'otur': 1.25, 'yat': 0.55}[oyuncu_mod]
    oyuncu_pivot.y = yaklas(oyuncu_pivot.y, hedef_y, dt * 6)
    if oyuncu_mod != 'yuru':
        oyuncu_hizi = 0.0
        if oyuncu_mod == 'otur' and (held_keys['w'] or held_keys['s'] or held_keys['a']
                                      or held_keys['d'] or held_keys['space']):
            kalk()
        return
    ileri = held_keys['w'] - held_keys['s']
    yan = held_keys['d'] - held_keys['a']
    ry = math.radians(oyuncu.rotation_y)
    dx = math.sin(ry) * ileri + math.cos(ry) * yan
    dz = math.cos(ry) * ileri - math.sin(ry) * yan
    uzun = math.hypot(dx, dz)
    oyuncu_suda = zemin_yuksekligi(oyuncu.x, oyuncu.z) < SU_SEVIYESI - 0.3
    hiz = 5.0 * (1.6 if held_keys['left shift'] else 1.0) * (0.6 if oyuncu_suda else 1.0)
    ox, oz = oyuncu.x, oyuncu.z
    nx, nz = ox, oz
    if uzun > 0:
        nx += dx / uzun * hiz * dt
        nz += dz / uzun * hiz * dt
    nx, nz = cozumle(nx, nz, 0.4)
    d = ada_orani(nx, nz)
    if d > 0.93:
        c = BOYUT / 2
        nx = c + (nx - c) * 0.93 / d
        nz = c + (nz - c) * 0.93 / d
    oyuncu.x, oyuncu.z = nx, nz
    oyuncu_hizi = math.hypot(nx - ox, nz - oz) / max(dt, 1e-4)
    zy = zemin_yuksekligi(nx, nz)
    if oyuncu_yerde and held_keys['space']:
        oyuncu_vy = 7.5
        oyuncu_yerde = False
    oyuncu_vy -= 22 * dt
    ny = oyuncu.y + oyuncu_vy * dt
    if ny <= zy:
        ny = zy
        oyuncu_vy = 0.0
        oyuncu_yerde = True
    else:
        oyuncu_yerde = ny - zy < 0.05
    oyuncu.y = ny
    # Topa tekme
    for t in toplar:
        td = math.hypot(t['x'] - nx, t['z'] - nz)
        if td < 0.9:
            ux, uz = (t['x'] - nx) / max(td, 0.01), (t['z'] - nz) / max(td, 0.01)
            guc = 3.0 + oyuncu_hizi * 0.9
            t['vx'], t['vz'] = ux * guc, uz * guc
            ses_cal('vur', 0.5)


def oyuncu_modeli_guncelle(dt):
    global poz_faz
    if oyuncu_modeli is None:
        return
    goster = uc_kisi_mi()
    oyuncu_modeli.enabled = goster
    camera.position = (0, 0.4, -3.8) if goster else (0, 0, 0)
    if kol_kok:
        kol_kok.enabled = not goster
    if not goster:
        return
    hareket = oyuncu_hizi > 0.5
    if oyuncu_mod == 'otur':
        poz = 'otur'
    elif oyuncu_mod == 'yat':
        poz = 'yat'
    elif kol_modu in ('craft', 'ocak'):
        poz = 'calis'
    else:
        poz = 'yuru' if hareket else 'dur'
    if hareket or poz == 'calis':
        poz_faz += dt * (oyuncu_hizi * 2 + 2 if hareket else 6)
    insan_poz_uygula(oyuncu_modeli, poz, poz_faz, dt)
    k = dt * 8
    oyuncu_modeli.rotation_x = yaklas(oyuncu_modeli.rotation_x, -90 if poz == 'yat' else 0, k)
    oyuncu_modeli.y = yaklas(oyuncu_modeli.y, 0.55 if poz == 'yat' else 0, k)


# ===============================================================
#  BALIK TUTMA
# ===============================================================
def su_noktasi(menzil=14.0):
    o = camera.world_position
    d = camera.forward
    t = 1.0
    while t < menzil:
        p = o + d * t
        if p.y <= SU_SEVIYESI:
            if zemin_yuksekligi(p.x, p.z) < SU_SEVIYESI - 0.2:
                return p.x, p.z
            return None
        t += 0.3
    return None


def olta_bitir():
    global olta_durumu
    if olta_durumu is not None:
        destroy(olta_durumu['ent'])
        olta_durumu = None


def olta_at():
    global olta_durumu
    if olta_durumu is not None:
        if olta_durumu['durum'] == 'isirdi':
            esya_ekle('balik')
            b = olta_durumu['balik']
            if b is not None and b in nesneler:
                nesne_sil(b)
            ses_cal('su')
            bildirim('Balik tuttun!')
        else:
            bildirim('Cok erken cektin.')
        olta_bitir()
        return
    nokta = su_noktasi()
    if nokta is None:
        bildirim('Suya bak ve tekrar dene.')
        return
    en, en_d = None, 9.0
    for n in nesneler:
        if n['tur'] == 'hayvan' and n['cins'] == 'balik':
            d = math.hypot(n['x'] - nokta[0], n['z'] - nokta[1])
            if d < en_d:
                en, en_d = n, d
    e = Entity(model='sphere', scale=0.2, color=renk(230, 50, 50), position=(nokta[0], SU_SEVIYESI + 0.05, nokta[1]))
    olta_durumu = {'ent': e, 'durum': 'bekle', 'balik': en, 'sure': random.uniform(2.5, 6.0) if en else 7.0,
                   'isirdi_sure': 1.6}
    ses_cal('su')


def olta_guncelle(dt):
    global olta_durumu
    if olta_durumu is None:
        return
    o = olta_durumu
    e = o['ent']
    e.y = SU_SEVIYESI + 0.05 + 0.04 * math.sin(zaman * 4)
    if o['durum'] == 'bekle':
        o['sure'] -= dt
        if o['sure'] <= 0:
            if o['balik'] is not None and o['balik'] in nesneler:
                o['durum'] = 'isirdi'
                bildirim('Balik yakaladi! Hemen tikla!', 1.6)
                ses_cal('su')
            else:
                bildirim('Burada balik yok.')
                olta_bitir()
    elif o['durum'] == 'isirdi':
        e.y = SU_SEVIYESI - 0.05
        o['isirdi_sure'] -= dt
        if o['isirdi_sure'] <= 0:
            bildirim('Balik kacti...')
            olta_bitir()
    if olta_durumu is not None and math.hypot(oyuncu.x - e.x, oyuncu.z - e.z) > 20:
        olta_bitir()


# ===============================================================
#  HEDEF BULMA, VURMA VE ETKILESIM
# ===============================================================
def sinif(n):
    return 'yaratik' if n['tur'] in YARATIK_OZ else n['tur']


def hedef_olcusu(n):
    t = n['tur']
    if t in YARATIK_OZ:
        oz = YARATIK_OZ[t]
        return oz['yari'] + 0.2, oz['yuk'] + 0.6 * n.get('olcek', 1.0)
    if t == 'agac':
        return 0.9, 2.0
    if t == 'kaya':
        return 1.0, 0.5
    if t == 'kum':
        return 0.9, 0.2
    if t == 'kasa':
        return 0.7, 0.4
    if t == 'koylu':
        return 0.6, 0.7 if n['veri'].get('cocuk') else 1.0
    if t == 'hayvan':
        oz = HAYVAN_OZELLIKLERI[n['cins']]
        if oz['ortam'] in ('hava', 'su'):
            return 0.8, 0.0
        return 0.9, 0.5 + 0.5 * oz['boy']
    if t == 'yerlesim':
        return 0.8, 0.5
    if t == 'top':
        return 0.4, 0.25
    return None


def hedef_bul(menzil=5.0, turler=None):
    o = camera.world_position
    d = camera.forward
    en_iyi, en_t = None, menzil
    for n in list(aktifler) + yaratiklar:
        if n['ent'] is None:
            continue
        olcu = hedef_olcusu(n)
        if olcu is None:
            continue
        if turler is not None and sinif(n) not in turler:
            continue
        yar, yuk = olcu
        vx, vy, vz = n['x'] - o.x, n['y'] + yuk - o.y, n['z'] - o.z
        t = vx * d.x + vy * d.y + vz * d.z
        if t <= 0 or t > en_t:
            continue
        px, py, pz = vx - d.x * t, vy - d.y * t, vz - d.z * t
        if px * px + py * py + pz * pz < yar * yar:
            en_iyi, en_t = n, t
    if en_iyi is None:
        return None, None
    return en_iyi, o + d * en_t


def vur():
    global salla
    salla = 1.0
    ses_cal('vur', 0.6)
    if elde == 'olta':
        olta_at()
        return
    n, nokta = hedef_bul(MENZIL.get(elde, 5.0))
    if n is None:
        return
    s = sinif(n)
    if s == 'agac':
        agaca_vur(n, nokta)
    elif s == 'kaya':
        kayaya_vur(n, nokta)
    elif s == 'kum':
        kuma_vur(n, nokta)
    elif s == 'kasa':
        kasayi_kir(n, nokta)
    elif s == 'hayvan':
        hayvana_vur(n, nokta)
    elif s == 'yaratik':
        yaratiga_vur(n, nokta)
    elif s == 'koylu':
        bildirim(f"{n['veri']['isim']}: Hey! Bana vurma!")
    elif s == 'yerlesim':
        yerlesim_kaldir(n)
    elif s == 'top':
        topa_vur(n, n['x'] + camera.forward.x * 3, n['z'] + camera.forward.z * 3, 8.0)
    hud_yenile()


def sallat(n):
    try:
        n['ent'].shake(duration=0.2, magnitude=0.4)
    except Exception:
        pass


def agaca_vur(n, nokta):
    guc = 2 if elde == 'balta' else 1
    n['can'] -= guc
    esya_ekle('odun', guc)
    bildirim(f'+{guc} Odun')
    parcacik(nokta, (110, 75, 40), 4)
    parcacik(nokta, (60, 140, 60), 3)
    sallat(n)
    if n['can'] <= 0:
        esya_ekle('odun', 3)
        bildirim('Agac devrildi!  +3 Odun')
        parcacik(nokta, (60, 140, 60), 8)
        ses_cal('kir')
        nesne_sil(n)


def kayaya_vur(n, nokta):
    guc = 2 if elde == 'kazma' else 1
    n['can'] -= guc
    cins = n['cins']
    esya_ekle(cins, guc)
    bildirim(f'+{guc} {ESYA_ADLARI[cins]}')
    parcacik(nokta, MADEN_ISARET.get(cins, (125, 128, 138)), 5)
    sallat(n)
    if n['can'] <= 0:
        esya_ekle(cins, 1)
        if cins != 'tas':
            esya_ekle('tas', 2)
        bildirim(f'Maden tukendi!  +{ESYA_ADLARI[cins]}')
        ses_cal('kir')
        nesne_sil(n)


def kuma_vur(n, nokta):
    n['can'] -= 1
    esya_ekle('kum', 2)
    bildirim('+2 Kum')
    parcacik(nokta, (214, 198, 140), 4)
    if n['can'] <= 0:
        nesne_sil(n)


def kasayi_kir(n, nokta):
    n['can'] -= 1
    parcacik(nokta, (160, 112, 65), 5)
    sallat(n)
    if n['can'] <= 0:
        yazi = 'Kasa kirildi!'
        for esya, a, b, ihtimal in (('odun', 1, 3, 1.0), ('tas', 1, 2, 1.0), ('kumas', 1, 2, 0.5),
                                    ('civi', 1, 3, 0.35), ('demir', 1, 2, 0.25), ('komur', 1, 2, 0.3),
                                    ('elmas', 1, 1, 0.05)):
            if random.random() < ihtimal:
                adet = random.randint(a, b)
                esya_ekle(esya, adet)
                yazi += f'  +{adet} {ESYA_ADLARI[esya]}'
        bildirim(yazi, 2.5)
        parcacik(nokta, (160, 112, 65), 8)
        ses_cal('kir')
        nesne_sil(n)


HAYVAN_ESYASI = {'balik': 'balik', 'kus': None}


def hayvana_vur(n, nokta):
    n['can'] -= HASAR[elde]
    n['kac'] = 3.0
    parcacik(nokta, (200, 40, 40), 5)
    for p in n['ent'].parcalar:
        try:
            p.blink(color.red, duration=0.15)
        except Exception:
            pass
    gx = n['x'] + camera.forward.x * 0.6
    gz = n['z'] + camera.forward.z * 0.6
    if zemin_tipi_gecerli(HAYVAN_OZELLIKLERI[n['cins']]['ortam'], gx, gz):
        n['x'], n['z'] = gx, gz
    if n['can'] <= 0:
        oz = HAYVAN_OZELLIKLERI[n['cins']]
        esya = HAYVAN_ESYASI.get(n['cins'], 'et')
        if esya and oz['et'] > 0:
            esya_ekle(esya, oz['et'])
            bildirim(f"+{oz['et']} {ESYA_ADLARI[esya]}")
        elif n['cins'] == 'balik':
            esya_ekle('balik')
            bildirim('+1 Balik')
        if n['cins'] == 'tavuk':
            esya_ekle('kumas', 0)
        nesne_sil(n)


def yaratiga_vur(m, nokta):
    yaratik_hasar(m, HASAR[elde], nokta)
    ses_cal('vur')
    if m in yaratiklar and m['tur'] != 'boss':
        gx = m['x'] + camera.forward.x * 0.8
        gz = m['z'] + camera.forward.z * 0.8
        if zemin_tipi_gecerli('kara', gx, gz):
            m['x'], m['z'] = gx, gz


TABELA_YAZILARI_GOSTER = TABELA_YAZILARI


def etkilesim():
    global tabela_indeksi
    n, nokta = hedef_bul(4.5, ('yerlesim', 'koylu', 'top'))
    if n is None:
        bildirim('Etkilesecek bir sey yok')
        return
    if n['tur'] == 'koylu':
        ticaret_ac(n)
        return
    if n['tur'] == 'top':
        if n.get('kalici'):
            bildirim('Bu koyun topu, ona vurabilirsin.')
        else:
            toplar.remove(n)
            esya_ekle('top')
            nesne_sil(n)
        return
    e = n['esya']
    if e == 'ocak':
        ocak_ac(n)
    elif e == 'sandik':
        sandik_ac(n)
    elif e == 'yatak':
        uyu(n)
    elif e in ('sandalye', 'koltuk'):
        otur(n)
    elif e == 'oda_lambasi':
        n['yanik'] = not n['yanik']
        isik_ayarla(n)
    elif e == 'lamba_anahtari':
        lambalar = [m for m in isik_nesneleri if m.get('esya') == 'oda_lambasi'
                    and math.hypot(m['x'] - n['x'], m['z'] - n['z']) < 20]
        if lambalar:
            yeni = not lambalar[0]['yanik']
            for m in lambalar:
                m['yanik'] = yeni
                isik_ayarla(m)
            bildirim('Lambalar acildi' if yeni else 'Lambalar kapandi')
        else:
            bildirim('Yakinda lamba yok')
    elif e == 'tabela':
        tabela_indeksi = (tabela_indeksi + 1) % len(TABELA_YAZILARI)
        bildirim(f'Tabela: {TABELA_YAZILARI[tabela_indeksi]}')
    elif e == 'satranc':
        bildirim('Satranc oynadin... Hamle: At e4!')
    elif e == 'mesale':
        n['yanik'] = not n['yanik']
        isik_ayarla(n)
    else:
        bildirim(ESYA_ADLARI.get(e, e))


# Koylu sohbeti yerine dogrudan takas menusu.
TICARET_TARIFLERI = {
    'Tarla': [('odun', 5, 'et', 2), ('tas', 6, 'kumas', 2)],
    'EvIsi': [('odun', 4, 'kumas', 2), ('kumas', 3, 'pismis_et', 2)],
    'Halisaha': [('odun', 5, 'top', 1), ('tas', 4, 'et', 2)],
    'Asker': [('demir', 3, 'kilic', 1), ('demir', 5, 'kumas', 6)],
    'Futbolcu': [('kumas', 4, 'top', 1), ('top', 1, 'et', 3)],
    'Oyuncakli': [('odun', 3, 'kagit', 3), ('kagit', 3, 'kumas', 2)],
}
aktif_tuccar = None

def tuccar_oyuncuya_bak():
    # Ticaret menusu acikken koylunun yuzunu oyuncuya cevir.
    if aktif_tuccar is None or oyuncu is None:
        return
    n = aktif_tuccar
    dx = oyuncu.x - n['x']
    dz = oyuncu.z - n['z']
    if dx * dx + dz * dz < 0.0001:
        return
    hedef = math.degrees(math.atan2(dx, dz))
    fark = (hedef - n['rot'] + 180) % 360 - 180
    n['rot'] = (n['rot'] + fark * min(1.0, time.dt * 9)) % 360
    if n.get('ent') is not None:
        n['ent'].rotation_y = n['rot']


def ticaret_ac(n):
    global aktif_tuccar
    aktif_tuccar = n
    ticaret_yenile()
    ust_ekran_ac('ticaret', 'ticaret')

def ticaret_yenile():
    if aktif_tuccar is None:
        return
    v = aktif_tuccar['veri']
    ticaret_baslik.text = f"{v['isim']} - TICARET"
    tarifler = TICARET_TARIFLERI.get(v['rol'], TICARET_TARIFLERI['Tarla'])
    for i, b in enumerate(ticaret_butonlari):
        if i >= len(tarifler):
            b.enabled = False
            continue
        b.enabled = True
        a, adet, urun, miktar = tarifler[i]
        b.text = f"{ESYA_ADLARI.get(a, a)} x{adet}  >  {ESYA_ADLARI.get(urun, urun)} x{miktar}  [{envanter.get(a, 0)}]"

def ticaret_yap(i):
    if aktif_tuccar is None or durum != 'ticaret':
        return
    tarifler = TICARET_TARIFLERI.get(aktif_tuccar['veri']['rol'], TICARET_TARIFLERI['Tarla'])
    if i >= len(tarifler):
        return
    a, adet, urun, miktar = tarifler[i]
    if envanter.get(a, 0) < adet:
        bildirim('Ticaret icin yeterli esyan yok!')
        return
    if envanter.get(urun, 0) + miktar > esya_limiti():
        bildirim('Envanter dolu!')
        return
    esya_al(a, adet)
    esya_ekle(urun, miktar)
    if urun in ARAC_SIRASI:
        sahip.add(urun)
    bildirim('Ticaret tamamlandi!')
    hud_yenile()
    ticaret_yenile()


def ocak_ve_diger_guncelle(dt):
    ocak_guncelle(dt)
    olta_guncelle(dt)


# ===============================================================
#  OYUN SONU: ZAFER
# ===============================================================
def zafer():
    global durum
    durum = 'zafer'
    mouse.locked = False
    ekran_goster('zafer', 'karartma')
    ses_cal('craft')


def zaferden_devam():
    global durum
    durum = 'oyun'
    ekran_goster(None)
    mouse.locked = True


# ===============================================================
#  DUNYA KURMA, BILDIRIM VE HUD FONKSIYONLARI
# ===============================================================
def dunya_durumunu_sifirla():
    global boss
    for lst in (nesneler, aktifler, toplar, ocaklar, tuzaklar, isik_nesneleri, yaratiklar, mermiler, bulutlar):
        lst.clear()
    for d in (hucreler, engeller, doluluk, nesne_idleri):
        d.clear()
    _id_sayac[0] = 0
    boss = None


su_ent2 = None
yildizlar = None
# Lightweight Gerstner surface near the player. Far water stays a flat plane.
DALGA_BOYUT = 12
DALGA_ADIM = 3.0
dalga_ent = None
dalga_sure = 0.0

def gerstner_y(x, z, t):
    y = 0.0
    for dx, dz, genlik, uzunluk, hiz in ((0.8, 0.6, 0.13, 15.0, 1.2),
                                          (-0.5, 0.86, 0.08, 9.0, 1.6)):
        k = 2 * math.pi / uzunluk
        y += genlik * math.sin(k * (dx * x + dz * z) - hiz * t)
    return y

def dalga_guncelle(dt):
    global dalga_sure
    if dalga_ent is None or oyuncu is None:
        return
    dalga_ent.enabled = not dusuk_sistem
    if dusuk_sistem:
        return
    dalga_sure += dt
    if dalga_sure < 0.09:
        return
    dalga_sure = 0.0
    cx = round(oyuncu.x / DALGA_ADIM) * DALGA_ADIM
    cz = round(oyuncu.z / DALGA_ADIM) * DALGA_ADIM
    dalga_ent.position = (cx, SU_SEVIYESI + 0.12, cz)
    half = DALGA_BOYUT // 2
    verts = []
    for iz in range(DALGA_BOYUT + 1):
        for ix in range(DALGA_BOYUT + 1):
            x = (ix - half) * DALGA_ADIM
            z = (iz - half) * DALGA_ADIM
            verts.append((x, gerstner_y(cx + x, cz + z, zaman), z))
    # Rebuild only the small near-water mesh, no extra shaders or render cameras.
    dalga_ent.model.vertices = verts
    dalga_ent.model.generate()



def su_ve_gok_yap():
    global su_ent, su_ent2, gunes, moon, yildizlar
    c = BOYUT / 2
    su_ent = Entity(model='plane', scale=(BOYUT + 400, 1, BOYUT + 400),
                    position=(c, SU_SEVIYESI, c), color=renk(43, 125, 172, 155))
    su_ent2 = Entity(model='plane', scale=(BOYUT + 400, 1, BOYUT + 400),
                     position=(c, SU_SEVIYESI + 0.1, c), color=renk(153, 213, 231, 65))
    dunya_ogeleri.extend([su_ent, su_ent2])
    global dalga_ent
    vertices = [(0, 0, 0)] * ((DALGA_BOYUT + 1) ** 2)
    tris = []
    for iz in range(DALGA_BOYUT):
        for ix in range(DALGA_BOYUT):
            a = iz * (DALGA_BOYUT + 1) + ix
            tris.extend((a, a + DALGA_BOYUT + 1, a + 1,
                         a + 1, a + DALGA_BOYUT + 1, a + DALGA_BOYUT + 2))
    dalga_ent = Entity(model=Mesh(vertices=vertices, triangles=tris, mode='triangle', static=False),
                       double_sided=True, color=renk(157, 218, 237, 110))
    dunya_ogeleri.append(dalga_ent)
    gunes = Entity(model='sphere', color=renk(255, 241, 177), scale=14)
    Entity(parent=gunes, model='sphere', scale=1.9, color=renk(255, 219, 139, 45))
    moon = Entity(model='sphere', color=renk(225, 234, 249), scale=9)
    Entity(parent=moon, model='sphere', scale=1.7, color=renk(190, 213, 250, 38))
    isildar(gunes)
    isildar(moon)
    dunya_ogeleri.extend([gunes, moon])
    # Geceleri gorunen yildizlar (tek parca)
    yildiz_kutulari = []
    for _ in range(170):
        yon = Vec3(random.gauss(0, 1), abs(random.gauss(0, 1)) + 0.15, random.gauss(0, 1))
        uz = max(0.1, yon.length())
        b = random.uniform(0.5, 1.1)
        yildiz_kutulari.append(((b, b, b), (yon.x / uz * 115, yon.y / uz * 115, yon.z / uz * 115), (255, 255, 235)))
    yildizlar = Entity(model=kutu_mesh(yildiz_kutulari), double_sided=True, enabled=False)
    isildar(yildizlar)
    dunya_ogeleri.append(yildizlar)
    for _ in range(BULUT_SAYISI):
        kok = Entity(position=(random.uniform(-40, BOYUT + 40), random.randint(28, 40),
                               random.uniform(-40, BOYUT + 40)))
        toplu(kok)
        for _ in range(random.randint(4, 7)):
            kutu_yap(kok, (random.uniform(4, 9), random.uniform(1.2, 2.2), random.uniform(3, 6)),
                     (random.uniform(-5, 5), random.uniform(-0.5, 0.6), random.uniform(-3, 3)), (255, 255, 255))
        bitir(kok, 0)
        kok.enabled = not dusuk_sistem
        bulutlar.append(kok)
        dunya_ogeleri.append(kok)


BAR_X = -0.69
BAR_G = 0.30


# ===============================================================
#  BIRINCI SAHIS KOL VE ALETLER
# ===============================================================
def arac_goster():
    global arac_kok
    if arac_kok:
        destroy(arac_kok)
        arac_kok = None
    if not kol_kok:
        return
    arac_kok = Entity(parent=kol_kok, position=(0, 0.02, 0.32), rotation=(25, 0, 0))
    sap = renk(120, 85, 50)
    gri = renk(175, 180, 190)
    koyu = renk(95, 66, 38)

    def K(olcu, konum, c):
        Entity(parent=arac_kok, model='cube', color=c, scale=olcu, position=konum)

    if elde == 'balta':
        K((0.05, 0.8, 0.05), (0, 0.35, 0), sap)
        K((0.06, 0.1, 0.06), (0, 0.02, 0), koyu)
        K((0.04, 0.22, 0.3), (0, 0.68, 0.1), gri)
        K((0.045, 0.2, 0.05), (0, 0.68, 0.26), renk(215, 220, 230))
    elif elde == 'kazma':
        K((0.05, 0.8, 0.05), (0, 0.35, 0), sap)
        K((0.06, 0.1, 0.06), (0, 0.02, 0), koyu)
        K((0.04, 0.08, 0.55), (0, 0.74, 0), gri)
        K((0.04, 0.2, 0.06), (0, 0.68, 0.28), gri)
        K((0.04, 0.2, 0.06), (0, 0.68, -0.28), gri)
    elif elde == 'kilic':
        K((0.04, 0.85, 0.12), (0, 0.5, 0), renk(215, 225, 240))
        K((0.045, 0.8, 0.03), (0, 0.5, 0), renk(240, 245, 255))
        K((0.05, 0.06, 0.3), (0, 0.1, 0), renk(190, 150, 60))
        K((0.05, 0.2, 0.05), (0, -0.05, 0), sap)
        K((0.07, 0.05, 0.07), (0, -0.17, 0), renk(190, 150, 60))
    elif elde == 'mizrak':
        K((0.05, 1.5, 0.05), (0, 0.6, 0), sap)
        K((0.1, 0.3, 0.04), (0, 1.45, 0), gri)
        K((0.06, 0.06, 0.2), (0, 1.25, 0), koyu)
    elif elde == 'olta':
        K((0.04, 1.3, 0.04), (0, 0.55, 0), sap)
        K((0.1, 0.1, 0.1), (0, 0.12, 0.05), renk(60, 60, 70))
        K((0.015, 0.7, 0.015), (0, 1.15, 0.05), renk(230, 230, 230))


def kol_yap():
    global kol_kok
    ten = renk(*TEN_RENKLERI[ten_i])
    tisort = renk(*TISORT_RENKLERI[tisort_i])
    kol_kok = Entity(parent=camera, position=(0.45, -0.42, 0.85), rotation=(8, -12, 0))
    Entity(parent=kol_kok, model='cube', color=tisort, scale=(0.24, 0.24, 0.7), position=(0, 0, -0.25))
    Entity(parent=kol_kok, model='cube', color=renk(*[int(v * 0.8) for v in TISORT_RENKLERI[tisort_i]]),
           scale=(0.21, 0.04, 0.12), position=(0, 0, 0.08))
    Entity(parent=kol_kok, model='cube', color=ten, scale=(0.22, 0.22, 0.3), position=(0, 0, 0.22))
    arac_goster()


def sec_arac(i):
    global elde
    ad = ARAC_SIRASI[i]
    if ad in sahip:
        elde = ad
        arac_goster()
        hud_yenile()
        if olta_durumu is not None and ad != 'olta':
            olta_bitir()
    else:
        bildirim('Henuz yok! Uretim masasinda yap (C)')


def yer_donus_degistir():
    global yer_donus
    yer_donus = (yer_donus + 90) % 360
    bildirim(f'Yerlestirme yonu: {yer_donus}')


# ===============================================================
#  EKRAN GECISLERI
# ===============================================================
def ekran_goster(ad, arka='menu'):
    for k, e in ekranlar.items():
        e.enabled = (k == ad)
    arkaplan.enabled = (ad is not None and arka == 'menu')
    karartma.enabled = (ad is not None and arka == 'karartma')
    onizleme.enabled = (ad == 'karakter')


def ana_ekrana():
    global durum
    durum = 'menu'
    window.color = color.black
    ekran_goster('ana')


def karakter_ac():
    global durum
    durum = 'karakter'
    window.color = renk(70, 58, 50)
    karakteri_guncelle()
    ekran_goster('karakter', 'yok')


def ayarlar_ac(nereden):
    global durum, ayar_donus
    ayar_donus = nereden
    durum = 'ayarlar'
    ekran_goster('ayarlar', 'karartma' if nereden == 'duraklat' else 'menu')


def ayarlardan_geri():
    if ayar_donus == 'duraklat':
        duraklat()
    else:
        ana_ekrana()


def duraklat():
    global durum
    durum = 'duraklat'
    mouse.locked = False
    ekran_goster('duraklat', 'karartma')


def devam_et():
    global durum
    durum = 'oyun'
    ekran_goster(None)
    mouse.locked = True


def ana_menuye_don():
    global oyuncu, oyuncu_pivot, oyuncu_modeli, kol_kok, arac_kok, su_ent, su_ent2, gunes, moon, koyler, yildizlar
    global olta_durumu, muzik_ses, muzik_caliyor
    ag_kapat()
    if kol_kok:
        destroy(kol_kok)
        kol_kok = None
        arac_kok = None
    olta_bitir()
    camera.parent = scene
    camera.position = (0, 0, -20)
    camera.rotation = (0, 0, 0)
    camera.fov = 40
    if oyuncu:
        destroy(oyuncu)
        oyuncu = None
        oyuncu_pivot = None
        oyuncu_modeli = None
    for n in list(aktifler):
        if n['ent'] is not None:
            destroy(n['ent'])
    for m in list(yaratiklar):
        if m['ent'] is not None:
            destroy(m['ent'])
    for m in list(mermiler):
        destroy(m['ent'])
    for e in list(dunya_ogeleri):
        destroy(e)
    dunya_ogeleri.clear()
    arazi_parcalari.clear()
    dunya_durumunu_sifirla()
    koyler = []
    su_ent = su_ent2 = gunes = moon = yildizlar = None
    globals()["dalga_ent"] = None
    if muzik_ses is not None:
        destroy(muzik_ses)
        muzik_ses = None
    muzik_caliyor = False
    hud.enabled = False
    try:
        scene.fog_density = 0
        scene.setColorScale(1, 1, 1, 1)
    except Exception:
        pass
    mouse.locked = False
    ana_ekrana()


# ===============================================================
#  AYAR DUGMELERI
# ===============================================================
def cozunurluk_degistir():
    global coz_i
    coz_i = (coz_i + 1) % len(COZUNURLUKLER)
    w, h = COZUNURLUKLER[coz_i]
    try:
        window.size = Vec2(w, h)
    except Exception as hata:
        print('Cozunurluk degistirilemedi:', hata)
    coz_buton.text = f'Cozunurluk: {w}x{h}'


def tam_ekran_degistir():
    try:
        window.fullscreen = not window.fullscreen
    except Exception as hata:
        print('Tam ekran degistirilemedi:', hata)
    tam_buton.text = 'Tam Ekran: ACIK' if window.fullscreen else 'Tam Ekran: KAPALI'


def fov_degistir():
    global fov_i
    fov_i = (fov_i + 1) % len(FOV_DEGERLERI)
    fov_buton.text = f'Gorus Acisi: {FOV_DEGERLERI[fov_i]}'
    if oyuncu:
        camera.fov = FOV_DEGERLERI[fov_i]


def hassasiyet_degistir():
    global has_i
    has_i = (has_i + 1) % len(HASSASIYET)
    has_buton.text = f'Fare Hassasiyeti: {HASSASIYET[has_i]}'


def mesafe_degistir():
    global mesafe_i, nesne_mesafe
    mesafe_i = (mesafe_i + 1) % len(NESNE_MESAFELERI)
    nesne_mesafe = NESNE_MESAFELERI[mesafe_i]
    mesafe_buton.text = f'Nesne Mesafesi: {nesne_mesafe}'


def yenile_nesneler():
    if oyuncu:
        for n in list(aktifler):
            nesne_yok_et(n)


def vsync_degistir():
    global vsync_acik
    vsync_acik = not vsync_acik
    try:
        window.vsync = vsync_acik
    except Exception as hata:
        print('VSync degistirilemedi:', hata)
    vsync_buton.text = 'VSync: ACIK' if vsync_acik else 'VSync: KAPALI'


GOLGE_ADLARI = {2: 'Yuksek', 1: 'Dusuk', 0: 'Kapali'}


def golge_degistir():
    global golge_kalite
    golge_kalite = {2: 1, 1: 0, 0: 2}[golge_kalite]
    golge_buton.text = f'Golgeler: {GOLGE_ADLARI[golge_kalite]}'
    yenile_nesneler()


def dusuk_sistem_degistir():
    global dusuk_sistem, nesne_mesafe, mesafe_i, golge_kalite
    dusuk_sistem = not dusuk_sistem
    if dusuk_sistem:
        mesafe_i, golge_kalite = 0, 0
    else:
        mesafe_i, golge_kalite = 1, 2
    nesne_mesafe = NESNE_MESAFELERI[mesafe_i]
    for b in bulutlar:
        b.enabled = not dusuk_sistem
    dusuk_buton.text = 'Dusuk Sistem Modu: ACIK' if dusuk_sistem else 'Dusuk Sistem Modu: KAPALI'
    mesafe_buton.text = f'Nesne Mesafesi: {nesne_mesafe}'
    golge_buton.text = f'Golgeler: {GOLGE_ADLARI[golge_kalite]}'
    yenile_nesneler()


def ses_degistir():
    global ses_acik, muzik_ses, muzik_caliyor
    ses_acik = not ses_acik
    if not ses_acik and muzik_ses is not None:
        destroy(muzik_ses)
        muzik_ses = None
        muzik_caliyor = False
    ses_buton.text = 'Ses: ACIK' if ses_acik else 'Ses: KAPALI'


# Panda3D saatini sinirlayarak FPS ust siniri uygula.
FPS_SECENEKLERI = (30, 40, 60, 120, 0)
fps_secim = 2

def fps_sinirini_uygula():
    from panda3d.core import ClockObject
    saat = ClockObject.getGlobalClock()
    hedef = FPS_SECENEKLERI[fps_secim]
    if hedef:
        saat.setMode(ClockObject.MLimited)
        saat.setFrameRate(hedef)
    else:
        saat.setMode(ClockObject.MNormal)
    fps_buton.text = 'FPS Siniri: ' + (str(hedef) if hedef else 'Sinirsiz')

def fps_sinirini_degistir():
    global fps_secim
    fps_secim = (fps_secim + 1) % len(FPS_SECENEKLERI)
    try:
        fps_sinirini_uygula()
    except Exception as hata:
        print('FPS siniri uygulanamadi:', hata)


def ayarlari_kaydet():
    # Yalnizca mevcut secenekleri dosyaya yaz; acilista yeni kod calistirma.
    try:
        import json as _json
        veri = {
            'cozunurluk': coz_i, 'tam_ekran': bool(window.fullscreen),
            'vsync': bool(vsync_acik), 'gorus_acisi': fov_i,
            'fare_hassasiyeti': has_i, 'nesne_mesafesi': mesafe_i,
            'golge': golge_kalite, 'dusuk_sistem': bool(dusuk_sistem),
            'ses': bool(ses_acik), 'dil': lang_index, 'fps_siniri': FPS_SECENEKLERI[fps_secim],
        }
        hedef = Path(__file__).resolve().parent / 'TROY_AYARLAR.json'
        hedef.write_text(_json.dumps(veri, ensure_ascii=False, indent=2), encoding='utf-8')
        ayar_bilgi.text = 'Ayarlar kaydedildi.'
    except Exception as hata:
        print('Ayar kaydi hatasi:', hata)
        ayar_bilgi.text = 'Ayarlar kaydedilemedi.'


def dlss_bilgi():
    ayar_bilgi.text = 'DLSS bir NVIDIA teknolojisidir; Python/Ursina ile acilip kapatilamaz.'


# ===============================================================
#  METIN ONBELLEGI (yazi degismediyse yeniden olusturma: oyunu hizlandirir)
# ===============================================================
import json
import socket
import threading
import queue


def metin_ayarla(e, yazi):
    if getattr(e, '_son_yazi', None) != yazi:
        e._son_yazi = yazi
        e.text = yazi


_id_sayac = [0]
nesne_idleri = {}


def yeni_id():
    _id_sayac[0] += 1
    return _id_sayac[0]


# ---------------- HUD (yavas olan yazi guncellemeleri onbellekli) ----------------
def bildirim(yazi, sure=1.8):
    global bildirim_sure
    metin_ayarla(bildirim_metin, yazi)
    bildirim_sure = sure


def hud_yenile():
    e = envanter
    metin_ayarla(hud_env, (f"Odun {e.get('odun', 0)}  Tas {e.get('tas', 0)}  Komur {e.get('komur', 0)}  "
                           f"Demir {e.get('demir', 0)}  Et {e.get('et', 0)}/{e.get('pismis_et', 0)}  "
                           f"Balik {e.get('balik', 0)}/{e.get('pismis_balik', 0)}"))
    metin_ayarla(hud_elde, f'Elde: {ARAC_ADLARI[elde]}')
    for ad, kutu, isim in slotlar:
        var = ad in sahip
        kutu.color = renk(255, 230, 120, 190) if ad == elde else renk(0, 0, 0, 130)
        isim.color = renk(255, 255, 255) if var else renk(130, 130, 130)
        metin_ayarla(isim, ARAC_ADLARI[ad] if var else '-')
    hud_yer_yenile()


def bar_ayarla(ad, oran, yazi, rgb=None):
    dolgu, yz = barlar[ad]
    oran = round(min(1.0, max(0.0, oran)), 3)
    if getattr(dolgu, '_oran', None) != oran:
        dolgu._oran = oran
        dolgu.scale_x = max(0.0001, BAR_G * oran)
        dolgu.x = BAR_X - BAR_G / 2 + BAR_G * oran / 2
    metin_ayarla(yz, yazi)
    if rgb and getattr(dolgu, '_rgb', None) != rgb:
        dolgu._rgb = rgb
        dolgu.color = renk(*rgb)


def hud_istatistik_yenile():
    bar_ayarla('can', oyuncu_can / 100, f'Can {int(oyuncu_can)}')
    bar_ayarla('aclik', oyuncu_aclik / 100, f'Tokluk {int(oyuncu_aclik)}')
    bar_ayarla('zirh', (kask_can + zirh_can) / (KASK_MAX + ZIRH_MAX),
               f'Kask {int(kask_can)}/{int(KASK_MAX)}  Zirh {int(zirh_can)}/{int(ZIRH_MAX)}')
    rgb = (90, 150, 255) if oyuncu_isi < 34 else ((90, 200, 110) if oyuncu_isi < 38.2 else (255, 140, 60))
    bar_ayarla('isi', (oyuncu_isi - 30) / 10, f'Isi {oyuncu_isi:.1f} C', rgb)
    metin_ayarla(hud_saat, saat_yazisi())
    if boss is not None:
        boss_hud.enabled = True
        oran = round(max(0.0, boss['can'] / boss['max']), 3)
        if getattr(boss_dolgu, '_oran', None) != oran:
            boss_dolgu._oran = oran
            boss_dolgu.scale_x = max(0.0001, 0.6 * oran)
            boss_dolgu.x = -0.3 + 0.3 * oran
    else:
        boss_hud.enabled = False
    if ag is not None and ag_hosgeldin is not None:
        metin_ayarla(hud_ag, f'Cevrimici: {len(ag_uzak) + 1} oyuncu')
    else:
        metin_ayarla(hud_ag, '')
    metin_ayarla(sohbet_metin, '\n'.join(sohbet_satirlari[-5:]))
    pusula_yenile()


def pusula_yenile():
    if not koyler or not oyuncu:
        metin_ayarla(hud_koy, '')
        return
    k = min(koyler, key=lambda a: math.hypot(a['x'] - oyuncu.x, a['z'] - oyuncu.z))
    dx, dz = k['x'] - oyuncu.x, k['z'] - oyuncu.z
    mesafe = int(math.hypot(dx, dz))
    aci = math.degrees(math.atan2(dx, dz)) % 360
    yon = ['K', 'KD', 'D', 'GD', 'G', 'GB', 'B', 'KB'][int((aci + 22.5) // 45) % 8]
    metin_ayarla(hud_koy, 'Koydesin' if mesafe < 36 else f'En yakin koy: {mesafe} m  ({yon})')


# ===============================================================
#  YUKLEME EKRANI (logolu, adim adim: oyun donmaz)
# ===============================================================
YUKLEME_IPUCLARI = [
    'Ipucu: Geceleri yaratiklar gelir. Yatakta uyuyarak sabahi bekleyebilirsin.',
    'Ipucu: Kilic ve zirh icin demir madeni ara. Daglarda daha cok maden var.',
    'Ipucu: Koylulerle konusmak icin E tusuna bas.',
    'Ipucu: Ocakta cig et ve baligi pisirebilir, kumdan cam yapabilirsin.',
    'Ipucu: Mesale ve ocak yaninda vucut isin yukselir.',
    'Ipucu: Besinci geceden sonra Buyuk Golem gelir. Hazirlikli ol!',
    'Ipucu: V tusuyla ucuncu sahis kameraya gecebilirsin.',
]
yukleme_gen = None


def yukleme_ilerle(oran, yazi):
    oran = min(1.0, max(0.0, oran))
    yukleme_dolgu.scale_x = max(0.0001, 0.6 * oran)
    yukleme_dolgu.x = -0.3 + 0.3 * oran
    metin_ayarla(yukleme_yazi, f'{yazi}  %{int(oran * 100)}')


# --- Kayit sistemi: adlandirilmis dunya ve oyuncu ilerlemesi ---
KAYIT_DOSYASI = Path(__file__).resolve().parent / 'TROY_KAYIT.json'
kayit_yuklenecek = None

def kayit_adi():
    return alan_oku(gl_dunya_adi, 'Benim Dunyam')[:40] if 'gl_dunya_adi' in globals() else 'Benim Dunyam'

def oyunu_kaydet():
    if oyuncu is None or durum not in ('oyun', 'duraklat', 'ayarlar'):
        print('Kaydetmek icin once bir dunya ac.')
        return
    try:
        veri = {
            'surum': 1, 'dunya_adi': kayit_adi(), 'seed': SEED,
            'konum': [float(oyuncu.x), float(oyuncu.y), float(oyuncu.z)],
            'envanter': {str(k): int(v) for k, v in envanter.items() if isinstance(v, (int, float))},
            'sahip': list(sahip), 'elde': elde,
            'can': oyuncu_can, 'aclik': oyuncu_aclik, 'isi': oyuncu_isi,
            'gun_zamani': gun_zamani,
            'karakter': [ten_i, tisort_i, pant_i, sac_i]
        }
        import json as _save_json
        tmp = KAYIT_DOSYASI.with_suffix('.tmp')
        tmp.write_text(_save_json.dumps(veri, ensure_ascii=False, indent=2), encoding='utf-8')
        tmp.replace(KAYIT_DOSYASI)
        bildirim('Dunya kaydedildi: ' + veri['dunya_adi'], 3.0)
    except Exception as hata:
        print('Kayit hatasi:', hata)
        bildirim('Kayit basarisiz!', 3.0)

def dunyalar_menusunu_ac():
    global durum
    durum = 'menu'
    try:
        import json as _json
        if KAYIT_DOSYASI.exists():
            veri = _json.loads(KAYIT_DOSYASI.read_text(encoding='utf-8'))
            ad = str(veri.get('dunya_adi', 'Kayitli Dunya'))[:30]
            dunya_kayit_buton.text = 'DUNYAM: ' + ad
            dunya_kayit_buton.enabled = True
            dunya_bilgi.text = 'Kayitli dunyani sec veya yeni dunya olustur.'
        else:
            dunya_kayit_buton.enabled = False
            dunya_bilgi.text = 'Henuz kayitli dunyan yok.'
    except Exception as hata:
        print('Dunya listesi okunamadi:', hata)
        dunya_kayit_buton.enabled = False
        dunya_bilgi.text = 'Kayitli dunya okunamadi.'
    ekran_goster('dunyalar')


def kaydi_ac():
    global kayit_yuklenecek
    try:
        import json as _save_json
        veri = _save_json.loads(KAYIT_DOSYASI.read_text(encoding='utf-8'))
        if veri.get('surum') != 1 or not isinstance(veri.get('konum'), list) or len(veri['konum']) != 3:
            raise ValueError('Gecersiz kayit')
        kayit_yuklenecek = veri
        oyunu_baslat()
    except Exception as hata:
        print('Kayit yuklenemedi:', hata)

def kaydi_uygula():
    global kayit_yuklenecek, oyuncu_can, oyuncu_aclik, oyuncu_isi, gun_zamani, elde
    global ten_i, tisort_i, pant_i, sac_i, onceki_poz
    veri = kayit_yuklenecek
    if not veri:
        return
    kayit_yuklenecek = None
    try:
        pos = [float(x) for x in veri['konum']]
        if all(math.isfinite(x) for x in pos) and 0 <= pos[0] <= BOYUT and 0 <= pos[2] <= BOYUT:
            oyuncu.position = Vec3(*pos)
            onceki_poz = Vec3(oyuncu.position)
        envanter.update({k: max(0, int(v)) for k, v in veri.get('envanter', {}).items() if k in ESYA_ADLARI})
        sahip.update(x for x in veri.get('sahip', []) if x in ARAC_SIRASI)
        elde = veri.get('elde', 'el') if veri.get('elde') in ARAC_SIRASI else 'el'
        oyuncu_can = max(1.0, min(100.0, float(veri.get('can', 100))))
        oyuncu_aclik = max(0.0, min(100.0, float(veri.get('aclik', 100))))
        oyuncu_isi = float(veri.get('isi', 36.6))
        gun_zamani = max(0.0, float(veri.get('gun_zamani', 0)))
        if 'gl_dunya_adi' in globals() and gl_dunya_adi is not None:
            gl_dunya_adi.text = str(veri.get('dunya_adi', 'Benim Dunyam'))[:40]
        hud_yenile()
        bildirim('Kayit yuklendi!', 3.0)
    except Exception as hata:
        print('Kayit uygulanamadi:', hata)

def oyunu_baslat():
    global durum, yukleme_kare, yukleme_gen
    durum = 'yukleniyor'
    yukleme_kare = 0
    yukleme_gen = None
    ekran_goster(None)
    arkaplan.enabled = False
    yukleme.enabled = True
    metin_ayarla(yukleme_ipucu, random.choice(YUKLEME_IPUCLARI))
    yukleme_ilerle(0.0, 'Hazirlaniyor...')


def yukleme_adimlari():
    global koyler, baslangic, H, durum, elde, sahip, onceki_poz, oyuncu_can, oyuncu_aclik, oyuncu_isi
    global kask_can, zirh_can, canta_var, gun_zamani, gece_onceki, boss_cikti, boss_yenildi
    global secili_esya, olta_durumu, kamera_3b, spawn_zamani
    yield 0.01, 'Hazirlaniyor...'
    dunya_durumunu_sifirla()
    envanter.clear()
    envanter.update({k: 0 for k in ESYA_ADLARI})
    sahip = {'el'}
    elde = 'el'
    oyuncu_can, oyuncu_aclik, oyuncu_isi = 100.0, 100.0, 36.6
    kask_can = zirh_can = 0.0
    canta_var = False
    gun_zamani = GUN_SURESI * BASLANGIC_SAATI
    gece_onceki = False
    boss_cikti = boss_yenildi = False
    secili_esya = None
    olta_durumu = None
    kamera_3b = False
    spawn_zamani = 5.0
    window.color = renk(*SIS_RENGI)
    try:
        scene.fog_color = renk(*SIS_RENGI)
        scene.fog_density = (110, 300)
        scene.setColorScale(1, 1, 1, 1)
    except Exception:
        pass
    random.seed(7)
    koyler = yield from koyleri_sec_adimli()
    yield 0.08, 'Arazi hesaplaniyor...'
    H = []
    for ix in range(NH + 1):
        H.append([yukseklik_hesapla(ix * ADIM, iz * ADIM) for iz in range(NH + 1)])
        if ix % 6 == 0:
            yield 0.08 + 0.17 * ix / NH, 'Arazi hesaplaniyor...'
    parca_n = math.ceil(NH / PARCA)
    sayac = 0
    for cx in range(parca_n):
        for cz in range(parca_n):
            arazi_parcasi_yap(cx, cz)
            sayac += 1
            yield 0.25 + 0.25 * sayac / (parca_n * parca_n), 'Arazi sekilleniyor...'
    su_ve_gok_yap()
    yield 0.51, 'Gokyuzu hazirlaniyor...'
    for oran, yazi in nesneleri_yerlestir_adimli():
        yield 0.52 + 0.28 * oran, yazi
    # Her yeni dunya acilisinda farkli ve guvenli bir kara noktasi sec.
    # Deniz, dik yamaçlar ve koy binalarindan uzak dur.
    secici = random.SystemRandom()
    adaylar = []
    for _ in range(180):
        x = secici.uniform(BOYUT * 0.19, BOYUT * 0.81)
        z = secici.uniform(BOYUT * 0.19, BOYUT * 0.81)
        h = zemin_yuksekligi(x, z)
        if not (SU_SEVIYESI + 1.6 < h < 12.0):
            continue
        if any(math.hypot(x - k['x'], z - k['z']) < 33 for k in koyler):
            continue
        if max(abs(zemin_yuksekligi(x + dx, z + dz) - h)
               for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))) > 0.85:
            continue
        adaylar.append((x, z))
        if len(adaylar) >= 8:
            break
    if adaylar:
        sx, sz = secici.choice(adaylar)
    elif koyler:
        sx, sz = koyler[0]['x'] + 30, koyler[0]['z']
    else:
        sx, sz = BOYUT / 2, BOYUT / 2
    sx, sz = cozumle(sx, sz, 0.5)
    baslangic = (sx, zemin_yuksekligi(sx, sz) + 0.5, sz)
    oyuncu_olustur()
    camera.fov = FOV_DEGERLERI[fov_i]
    yield 0.82, 'Nesneler olusturuluyor...'
    while True:
        bekleyen = nesne_akisi(butce_sn=0.02)
        yield 0.82 + 0.15 * (1 - 1 / (1 + len(aktifler) / 150)), 'Nesneler olusturuluyor...'
        if not bekleyen:
            break
    kol_yap()
    onceki_poz = Vec3(oyuncu.position)
    ag_dunya_hazir()
    yield 1.0, 'Hazir!'
    yukleme.enabled = False
    hud.enabled = True
    kaydi_uygula()
    hud_yenile()
    hud_istatistik_yenile()
    mouse.locked = True
    durum = 'oyun'
    if ag is not None and ag_hosgeldin is not None:
        bildirim('Cevrimici oyuna katildin!  F1-F4: hizli mesaj', 5.0)
        if ag_sunucu is not None:
            bildirim(f'Sunucun acik. Arkadaslarin su adrese baglansin: {yerel_ip()}:{AG_PORT}', 8.0)
    else:
        bildirim('Hayatta kal!  Agaclara vur, kasabaya dogru yuru. E: konus/etkilesim', 5.0)


def yukleme_guncelle():
    global yukleme_kare, yukleme_gen
    yukleme_kare += 1
    if yukleme_kare < 3:
        return
    if yukleme_gen is None:
        yukleme_gen = yukleme_adimlari()
    t0 = perf_counter()
    while perf_counter() - t0 < 0.03:
        try:
            oran, yazi = next(yukleme_gen)
            yukleme_ilerle(oran, yazi)
        except StopIteration:
            yukleme_gen = None
            return


# ===============================================================
#  COK OYUNCULU: sunucu ve istemci (JSON satirlari, TCP)
# ===============================================================
AG_PORT = 7777
AG_SURUM = 'troy-0.7'


class AgSunucu:
    def __init__(self, port):
        self.port = port
        self.sock = None
        self.istemciler = {}
        self.kilit = threading.Lock()
        self.sonraki_id = 1
        self.olaylar = []
        self.calisiyor = False

    def baslat(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(('0.0.0.0', self.port))
        self.sock.listen(8)
        self.calisiyor = True
        threading.Thread(target=self._kabul, daemon=True).start()

    def durdur(self):
        self.calisiyor = False
        try:
            self.sock.close()
        except Exception:
            pass
        with self.kilit:
            for c in list(self.istemciler.values()):
                try:
                    c['sock'].close()
                except Exception:
                    pass
            self.istemciler.clear()

    def _kabul(self):
        while self.calisiyor:
            try:
                s, _ = self.sock.accept()
            except OSError:
                break
            threading.Thread(target=self._istemci, args=(s,), daemon=True).start()

    @staticmethod
    def _gonder(s, mesaj):
        try:
            s.sendall((json.dumps(mesaj) + '\n').encode('utf-8'))
        except OSError:
            pass

    def _yayin(self, mesaj, haric=None):
        with self.kilit:
            hedefler = [c['sock'] for i, c in self.istemciler.items() if i != haric]
        for s in hedefler:
            self._gonder(s, mesaj)

    def _istemci(self, s):
        tampon = b''
        iid = None
        try:
            s.settimeout(120)
            while self.calisiyor:
                veri = s.recv(4096)
                if not veri:
                    break
                tampon += veri
                while b'\n' in tampon:
                    satir, tampon = tampon.split(b'\n', 1)
                    if satir.strip():
                        iid = self._isle(s, iid, json.loads(satir.decode('utf-8')))
        except (OSError, ValueError):
            pass
        finally:
            if iid is not None:
                with self.kilit:
                    self.istemciler.pop(iid, None)
                self._yayin({'t': 'ayril', 'id': iid})
            try:
                s.close()
            except OSError:
                pass

    def _isle(self, s, iid, m):
        t = m.get('t')
        if t == 'merhaba':
            if m.get('surum') != AG_SURUM:
                self._gonder(s, {'t': 'hata', 'm': 'Oyun surumleri uyusmuyor'})
                raise OSError('surum')
            isim = str(m.get('isim', 'Oyuncu'))[:16]
            with self.kilit:
                iid = self.sonraki_id
                self.sonraki_id += 1
                digerleri = [{'id': i, 'isim': c['isim'], 'gorunum': c['gorunum']}
                             for i, c in self.istemciler.items()]
                self.istemciler[iid] = {'sock': s, 'isim': isim, 'gorunum': m.get('gorunum', {})}
                olaylar = list(self.olaylar)
            self._gonder(s, {'t': 'hosgeldin', 'id': iid, 'seed': SEED, 'boyut': BOYUT,
                             'oyuncular': digerleri, 'olaylar': olaylar})
            self._yayin({'t': 'katil', 'id': iid, 'isim': isim, 'gorunum': m.get('gorunum', {})}, haric=iid)
        elif iid is None:
            return iid
        elif t == 'durum' or t == 'zaman':
            m['id'] = iid
            self._yayin(m, haric=iid)
        elif t == 'sohbet':
            with self.kilit:
                isim = self.istemciler.get(iid, {}).get('isim', '?')
            self._yayin({'t': 'sohbet', 'id': iid, 'isim': isim, 'mesaj': str(m.get('mesaj', ''))[:80]})
        elif t in ('sil', 'koy'):
            with self.kilit:
                if len(self.olaylar) < 6000:
                    self.olaylar.append(m)
            self._yayin(m, haric=iid)
        return iid


class AgIstemci:
    def __init__(self):
        self.sock = None
        self.gelen = queue.Queue()
        self.kilit = threading.Lock()
        self.hata = None
        self.kapali = False

    def baglan(self, adres, isim, gorunum):
        threading.Thread(target=self._calis, args=(adres, isim, gorunum), daemon=True).start()

    def _calis(self, adres, isim, gorunum):
        try:
            host, _, port = adres.strip().rpartition(':')
            if not host:
                host, port = adres.strip(), str(AG_PORT)
            self.sock = socket.create_connection((host, int(port)), timeout=4)
            self.sock.settimeout(None)
            self.gonder({'t': 'merhaba', 'isim': isim, 'gorunum': gorunum, 'surum': AG_SURUM})
            tampon = b''
            while not self.kapali:
                veri = self.sock.recv(4096)
                if not veri:
                    break
                tampon += veri
                while b'\n' in tampon:
                    satir, tampon = tampon.split(b'\n', 1)
                    if satir.strip():
                        self.gelen.put(json.loads(satir.decode('utf-8')))
        except (OSError, ValueError) as e:
            self.hata = str(e)
        finally:
            self.gelen.put({'t': 'koptu'})

    def gonder(self, mesaj):
        if self.sock is None or self.kapali:
            return
        try:
            with self.kilit:
                self.sock.sendall((json.dumps(mesaj) + '\n').encode('utf-8'))
        except OSError:
            pass

    def kapat(self):
        self.kapali = True
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass


def yerel_ip():
    try:
        return socket.gethostbyname(socket.gethostname())
    except OSError:
        return '127.0.0.1'


ag_sunucu = None
ag = None
ag_hosgeldin = None
ag_id = None
ag_uzak = {}
ag_durum_zamani = 0.0
ag_zaman_gonder = 0.0
ag_uzak_islem = False
oyuncu_adi_degeri = 'Oyuncu'
sohbet_satirlari = []
HIZLI_MESAJLAR = ['Merhaba!', 'Yardim lazim!', 'Bana gel!', 'Tesekkurler!']
SUNUCU_DOSYASI = os.path.join(_KLASOR, 'sunucular.json')
sunucu_listesi = [{'ad': 'Yerel Sunucu', 'adres': '127.0.0.1:7777'}]


def gorunum_sozlugu():
    return {'ten': ten_i, 'tisort': tisort_i, 'pant': pant_i, 'sac': sac_i}


def gorunumden_veri(gr):
    ad, rgb, arka = SAC_STILLERI[gr.get('sac', 0) % len(SAC_STILLERI)]
    v = {'ten': TEN_RENKLERI[gr.get('ten', 0) % len(TEN_RENKLERI)],
         'gomlek': TISORT_RENKLERI[gr.get('tisort', 0) % len(TISORT_RENKLERI)],
         'pantolon': PANTOLON_RENKLERI[gr.get('pant', 0) % len(PANTOLON_RENKLERI)]}
    if rgb is not None:
        if 'Sac' in ad:
            v['sac'] = 'kisa'
            v['sac_rengi'] = rgb
        elif 'Bere' in ad:
            v['sapka'] = 'bere'
        else:
            v['sapka'] = 'mavi'
    return v


def oyuncu_adi_oku():
    return alan_oku(oyuncu_adi_alani, oyuncu_adi_degeri) or 'Oyuncu'


def alan_oku(alan, varsayilan=''):
    try:
        yazi = alan.text.strip()
        return yazi if yazi else varsayilan
    except Exception:
        return varsayilan


def alan_yap(ebeveyn, x, y, genislik, varsayilan):
    try:
        from ursina.prefabs.input_field import InputField
        return InputField(parent=ebeveyn, default_value=varsayilan, position=(x, y),
                          scale=(genislik, 0.055), character_limit=40)
    except Exception as hata:
        print('InputField olusturulamadi:', hata)
        return None


# ---------------- sunucu listesi (sunucular.json) ----------------
def sunucu_listesi_yukle():
    global sunucu_listesi
    try:
        with open(SUNUCU_DOSYASI, encoding='utf-8') as f:
            veri = json.load(f)
        if isinstance(veri, list) and all(isinstance(a, dict) and 'adres' in a for a in veri):
            sunucu_listesi = veri[:6]
    except Exception:
        pass


def sunucu_listesi_kaydet():
    try:
        with open(SUNUCU_DOSYASI, 'w', encoding='utf-8') as f:
            json.dump(sunucu_listesi, f, ensure_ascii=False, indent=1)
    except Exception as hata:
        print('Sunucu listesi kaydedilemedi:', hata)


def sunucu_listesi_yenile():
    for i, (b, x) in enumerate(sunucu_satirlari):
        if i < len(sunucu_listesi):
            s = sunucu_listesi[i]
            b.text = f"{s.get('ad', 'Sunucu')}  -  {s['adres']}"
            b.enabled = True
            x.enabled = True
        else:
            b.enabled = False
            x.enabled = False


def sunucu_ekle():
    ad = alan_oku(sunucu_ad_alani, 'Sunucu')
    adres = alan_oku(sunucu_adres_alani, '')
    if not adres:
        metin_ayarla(sunucu_durum, 'Adres yaz (ornek: 192.168.1.20:7777)')
        return
    if len(sunucu_listesi) >= 6:
        metin_ayarla(sunucu_durum, 'En fazla 6 sunucu kaydedilebilir. Birini sil.')
        return
    sunucu_listesi.append({'ad': ad, 'adres': adres})
    sunucu_listesi_kaydet()
    sunucu_listesi_yenile()
    metin_ayarla(sunucu_durum, f'{ad} eklendi')


def sunucu_sil(i):
    if i < len(sunucu_listesi):
        del sunucu_listesi[i]
        sunucu_listesi_kaydet()
        sunucu_listesi_yenile()


def sunucu_ac():
    global durum
    durum = 'sunucu'
    sunucu_listesi_yenile()
    metin_ayarla(sunucu_durum, 'Bir sunucu sec ya da SUNUCU KUR ile kendi sunucunu ac.')
    ekran_goster('sunucu')


def sunucudan_cik():
    ag_kapat()
    ana_ekrana()


# ---------------- baglanma ----------------
def ag_baglan(adres):
    global ag, ag_hosgeldin
    if ag is not None:
        ag.kapat()
    ag = AgIstemci()
    ag_hosgeldin = None
    ag.baglan(adres, oyuncu_adi_oku(), gorunum_sozlugu())
    metin_ayarla(sunucu_durum, f'Baglaniyor: {adres} ...')


def sunucuya_katil(i):
    if i < len(sunucu_listesi):
        ag_baglan(sunucu_listesi[i]['adres'])


def sunucu_kur():
    global ag_sunucu
    if ag_sunucu is None:
        try:
            ag_sunucu = AgSunucu(AG_PORT)
            ag_sunucu.baslat()
        except OSError as e:
            ag_sunucu = None
            metin_ayarla(sunucu_durum, f'Sunucu kurulamadi: {e}')
            return
    ag_baglan(f'127.0.0.1:{AG_PORT}')


def ag_kapat():
    global ag, ag_sunucu, ag_hosgeldin, ag_id
    if ag is not None:
        ag.kapat()
        ag = None
    if ag_sunucu is not None:
        ag_sunucu.durdur()
        ag_sunucu = None
    for u in ag_uzak.values():
        destroy(u['ent'])
    ag_uzak.clear()
    ag_hosgeldin = None
    ag_id = None
    sohbet_satirlari.clear()


def ag_menu_guncelle():
    global ag, ag_hosgeldin, ag_id
    if ag is None or ag_hosgeldin is not None:
        return
    while True:
        try:
            m = ag.gelen.get_nowait()
        except queue.Empty:
            return
        t = m.get('t')
        if t == 'hosgeldin':
            if m.get('seed') != SEED or m.get('boyut') != BOYUT:
                metin_ayarla(sunucu_durum, 'Dunya ayarlari farkli, katilinamaz.')
                ag.kapat()
                ag = None
                return
            ag_hosgeldin = m
            ag_id = m['id']
            oyunu_baslat()
            return
        elif t in ('koptu', 'hata'):
            metin_ayarla(sunucu_durum, 'Baglanti basarisiz: ' + (ag.hata or m.get('m', 'sunucu yok')))
            ag = None
            return


# ---------------- oyun icinde ----------------
def uzak_oyuncu_ekle(uid, isim, gorunum):
    if uid in ag_uzak:
        return
    kok = Entity(position=(0, -100, 0))
    insan_modeli(kok, gorunumden_veri(gorunum))
    try:
        Text(text=isim, parent=kok, y=2.5, scale=14, billboard=True, origin=(0, 0), color=renk(255, 255, 255))
    except Exception:
        pass
    ag_uzak[uid] = {'ent': kok, 'isim': isim, 'x': 0.0, 'y': -100.0, 'z': 0.0, 'ry': 0.0,
                    'hx': 0.0, 'hy': -100.0, 'hz': 0.0, 'hry': 0.0, 'poz': 'dur', 'faz': 0.0,
                    'ilk': True, 'hareket': False}


def uzak_oyuncu_sil(uid):
    u = ag_uzak.pop(uid, None)
    if u is not None:
        destroy(u['ent'])


def nesneyi_uzaktan_sil(n):
    for lst in (toplar, ocaklar, isik_nesneleri, tuzaklar):
        if n in lst:
            lst.remove(n)
    nesne_sil(n)


def uzak_yerlestir(m):
    if m['id'] in nesne_idleri:
        return
    if m['esya'] == 'top':
        top_ekle(m['x'], m['z'], id=m['id'])
    else:
        n = nesne_ekle('yerlesim', m['x'], m['z'], id=m['id'], esya=m['esya'], can=1,
                       rot=m['rot'], mesafe_ek=30)
        yerlesim_kaydet(n)


def ag_mesaj_isle(m):
    global ag, ag_uzak_islem, gun_zamani
    t = m.get('t')
    if t == 'katil':
        uzak_oyuncu_ekle(m['id'], m['isim'], m.get('gorunum', {}))
        bildirim(f"{m['isim']} katildi", 3.0)
    elif t == 'ayril':
        u = ag_uzak.get(m['id'])
        if u:
            bildirim(f"{u['isim']} ayrildi", 3.0)
        uzak_oyuncu_sil(m['id'])
    elif t == 'durum':
        u = ag_uzak.get(m['id'])
        if u:
            u['hx'], u['hy'], u['hz'], u['hry'] = m['x'], m['y'], m['z'], m['ry']
            u['poz'] = m.get('poz', 'dur')
            if u['ilk']:
                u['x'], u['y'], u['z'], u['ry'] = m['x'], m['y'], m['z'], m['ry']
                u['ilk'] = False
    elif t == 'sohbet':
        sohbet_satirlari.append(f"{m['isim']}: {m['mesaj']}")
        del sohbet_satirlari[:-8]
    elif t == 'sil':
        n = nesne_idleri.get(m['id'])
        if n is not None:
            ag_uzak_islem = True
            try:
                nesneyi_uzaktan_sil(n)
            finally:
                ag_uzak_islem = False
    elif t == 'koy':
        uzak_yerlestir(m)
    elif t == 'zaman':
        if ag_sunucu is None and abs(gun_zamani - m['gz']) > 2.0:
            gun_zamani = m['gz']
    elif t in ('koptu', 'hata'):
        bildirim('Sunucu baglantisi koptu. Tek basina devam ediyorsun.', 4.0)
        for u in list(ag_uzak):
            uzak_oyuncu_sil(u)
        ag = None


def ag_dunya_hazir():
    # Dunya kurulduktan sonra: eski olaylari uygula ve mevcut oyunculari olustur
    if ag is None or ag_hosgeldin is None:
        return
    for o in ag_hosgeldin.get('oyuncular', []):
        uzak_oyuncu_ekle(o['id'], o['isim'], o.get('gorunum', {}))
    for olay in ag_hosgeldin.get('olaylar', []):
        ag_mesaj_isle(olay)


def ag_sil_bildir(n):
    if ag is not None and not ag_uzak_islem and ag_hosgeldin is not None:
        ag.gonder({'t': 'sil', 'id': n['id']})


def ag_koy_bildir(n, esya, rot):
    if ag is not None and ag_hosgeldin is not None:
        ag.gonder({'t': 'koy', 'id': n['id'], 'esya': esya, 'x': n['x'], 'z': n['z'], 'rot': rot})


def sohbet_gonder(i):
    if ag is not None and ag_hosgeldin is not None:
        ag.gonder({'t': 'sohbet', 'mesaj': HIZLI_MESAJLAR[i]})
    else:
        bildirim('Mesaj icin cevrimici olmalisin')


def ag_guncelle(dt):
    global ag_durum_zamani, ag_zaman_gonder
    if ag is None:
        return
    for _ in range(80):
        try:
            m = ag.gelen.get_nowait()
        except queue.Empty:
            break
        ag_mesaj_isle(m)
        if ag is None:
            return
    if ag_hosgeldin is None:
        return
    ag_durum_zamani += dt
    if ag_durum_zamani > 0.1:
        ag_durum_zamani = 0.0
        poz = oyuncu_mod if oyuncu_mod != 'yuru' else ('yuru' if oyuncu_hizi > 0.5 else 'dur')
        ag.gonder({'t': 'durum', 'x': round(oyuncu.x, 2), 'y': round(oyuncu.y, 2), 'z': round(oyuncu.z, 2),
                   'ry': round(oyuncu.rotation_y, 1), 'poz': poz})
    if ag_sunucu is not None:
        ag_zaman_gonder += dt
        if ag_zaman_gonder > 5.0:
            ag_zaman_gonder = 0.0
            ag.gonder({'t': 'zaman', 'gz': gun_zamani})
    for u in ag_uzak.values():
        k = min(1.0, dt * 10)
        eski_x, eski_z = u['x'], u['z']
        u['x'] += (u['hx'] - u['x']) * k
        u['y'] += (u['hy'] - u['y']) * k
        u['z'] += (u['hz'] - u['z']) * k
        fark = (u['hry'] - u['ry'] + 180) % 360 - 180
        u['ry'] += fark * k
        hiz = math.hypot(u['x'] - eski_x, u['z'] - eski_z) / max(dt, 1e-4)
        u['hareket'] = hiz > 0.4
        kok = u['ent']
        kok.position = Vec3(u['x'], u['y'], u['z'])
        kok.rotation_y = u['ry']
        if u['hareket']:
            u['faz'] += dt * (hiz * 2 + 2)
        poz = u['poz'] if u['poz'] in ('otur', 'yat') else ('yuru' if u['hareket'] else 'dur')
        insan_poz_uygula(kok, poz, u['faz'], dt)


sunucu_listesi_yukle()


# ===============================================================
#  ARAYUZ: arka plan, onizleme, ana menu, karakter ve sunucu ekranlari
# ===============================================================
def doku_yap():
    try:
        im = PILImage.new('RGB', (16, 16))
        px = im.load()
        for i in range(16):
            for j in range(16):
                t = random.randint(-9, 9)
                px[i, j] = (66 + t, 50 + t, 40 + t)
        d = Texture(im)
        d.filtering = None
        return d
    except Exception as hata:
        print('Arka plan dokusu olusturulamadi:', hata)
        return None


arkaplan = Entity(parent=camera.ui, model='quad', z=2,
                  scale=(3, 1.5), color=renk(66, 50, 40))
_doku = doku_yap()
if _doku:
    arkaplan.texture = _doku
    arkaplan.texture_scale = (36, 18)
    arkaplan.color = color.white

karartma = Entity(parent=camera.ui, model='quad', z=2, scale=(3, 1.5),
                  color=renk(0, 0, 0, 170), enabled=False)

yukleme = Entity(parent=camera.ui, enabled=False)
Entity(parent=yukleme, model='quad', z=2, scale=(3, 1.5), color=renk(18, 22, 28))
yukleme_logo = Entity(parent=yukleme, model='quad', texture='logo_survival.png',
                      scale=(0.85, 0.38), y=0.2)
Entity(parent=yukleme, model='quad', scale=(0.62, 0.036), y=-0.12, color=renk(44, 48, 58))
yukleme_dolgu = Entity(parent=yukleme, model='quad', z=-0.1, scale=(0.0001, 0.026),
                       position=(-0.3, -0.12), color=renk(90, 200, 110))
yukleme_yazi = Text(text='', parent=yukleme, origin=(0, 0), position=(0, -0.19), scale=1.3,
                    color=renk(240, 240, 240))
yukleme_ipucu = Text(text='', parent=yukleme, origin=(0, 0), position=(0, -0.33), scale=1.0,
                     color=renk(210, 205, 160))


# Three-language UI localization. Original gameplay identifiers are unchanged.
import re as _lang_re
LANGUAGES = ('Türkçe', 'English', 'Русский')
lang_index = 0
_LANG_WORDS = {'English': {'AYARLAR': 'SETTINGS', 'GERI': 'BACK', 'CIKIS': 'EXIT', 'OYUN DURAKLATILDI': 'GAME PAUSED', 'OYUNA DEVAM ET': 'RESUME GAME', 'ANA MENUYE DON': 'MAIN MENU', 'SUNUCULAR': 'SERVERS', 'SUNUCU EKLE': 'ADD SERVER', 'SUNUCU KUR (HOST)': 'HOST SERVER', 'URETIM MASASI': 'CRAFTING TABLE', 'KARAKTER': 'CHARACTER', 'OYNA': 'PLAY', 'BASLA': 'START', 'TEK OYUNCULU': 'SINGLE PLAYER', 'COK OYUNCULU': 'MULTIPLAYER', 'YENI OYUN': 'NEW GAME', 'DEVAM ET': 'CONTINUE', 'SUNUCU': 'SERVER', 'OYUNCU': 'PLAYER', 'Sunucu adi': 'Server name', 'Oyuncu adin': 'Player name', 'Ten Rengi': 'Skin color', 'Tisort Rengi': 'Shirt color', 'Pantolon Rengi': 'Pants color', 'Sac / Sapka': 'Hair / Hat', 'Cozunurluk': 'Resolution', 'Varsayilan': 'Default', 'Tam Ekran': 'Fullscreen', 'Gorus Acisi': 'Field of view', 'Fare Hassasiyeti': 'Mouse sensitivity', 'Nesne Mesafesi': 'Object distance', 'Golgeler': 'Shadows', 'Dusuk Sistem Modu': 'Low-end mode', 'Ses': 'Sound', 'Desteklenmiyor': 'Not supported', 'Yuksek': 'High', 'Dusuk': 'Low', 'KAPALI': 'OFF', 'ACIK': 'ON', 'Alet': 'Tools', 'Zirh': 'Armor', 'Malzeme': 'Materials', 'Mobilya': 'Furniture', 'Isik': 'Lighting', 'Esya': 'Items', 'Diger': 'Other', 'Odun': 'Wood', 'Tas': 'Stone', 'Komur': 'Coal', 'Demir': 'Iron', 'Elmas': 'Diamond', 'Balik': 'Fish', 'Et': 'Meat', 'Gun': 'Day', 'Gece': 'Night', 'Can': 'Health', 'Aclik': 'Hunger', 'Koyler seciliyor...': 'Selecting villages...', 'Dusuk Sistem Modu: nesne mesafesini ve golgeleri azaltir.': 'Low-end mode reduces object distance and shadows.'}, 'Русский': {'AYARLAR': 'НАСТРОЙКИ', 'GERI': 'НАЗАД', 'CIKIS': 'ВЫХОД', 'OYUN DURAKLATILDI': 'ПАУЗА', 'OYUNA DEVAM ET': 'ПРОДОЛЖИТЬ', 'ANA MENUYE DON': 'ГЛАВНОЕ МЕНЮ', 'SUNUCULAR': 'СЕРВЕРЫ', 'SUNUCU EKLE': 'ДОБАВИТЬ СЕРВЕР', 'SUNUCU KUR (HOST)': 'СОЗДАТЬ СЕРВЕР', 'URETIM MASASI': 'ВЕРСТАК', 'KARAKTER': 'ПЕРСОНАЖ', 'OYNA': 'ИГРАТЬ', 'BASLA': 'НАЧАТЬ', 'TEK OYUNCULU': 'ОДИНОЧНАЯ ИГРА', 'COK OYUNCULU': 'СЕТЕВАЯ ИГРА', 'YENI OYUN': 'НОВАЯ ИГРА', 'DEVAM ET': 'ПРОДОЛЖИТЬ', 'SUNUCU': 'СЕРВЕР', 'OYUNCU': 'ИГРОК', 'Sunucu adi': 'Имя сервера', 'Oyuncu adin': 'Имя игрока', 'Ten Rengi': 'Цвет кожи', 'Tisort Rengi': 'Цвет футболки', 'Pantolon Rengi': 'Цвет брюк', 'Sac / Sapka': 'Волосы / Шапка', 'Cozunurluk': 'Разрешение', 'Varsayilan': 'По умолчанию', 'Tam Ekran': 'Полный экран', 'Gorus Acisi': 'Угол обзора', 'Fare Hassasiyeti': 'Чувствительность мыши', 'Nesne Mesafesi': 'Дальность объектов', 'Golgeler': 'Тени', 'Dusuk Sistem Modu': 'Режим слабого ПК', 'Ses': 'Звук', 'Desteklenmiyor': 'Не поддерживается', 'Yuksek': 'Высокие', 'Dusuk': 'Низкие', 'KAPALI': 'ВЫКЛ', 'ACIK': 'ВКЛ', 'Alet': 'Инструменты', 'Zirh': 'Броня', 'Malzeme': 'Материалы', 'Mobilya': 'Мебель', 'Isik': 'Освещение', 'Esya': 'Предметы', 'Diger': 'Другое', 'Odun': 'Дерево', 'Tas': 'Камень', 'Komur': 'Уголь', 'Demir': 'Железо', 'Elmas': 'Алмаз', 'Balik': 'Рыба', 'Et': 'Мясо', 'Gun': 'День', 'Gece': 'Ночь', 'Can': 'Здоровье', 'Aclik': 'Голод', 'Koyler seciliyor...': 'Выбор деревень...', 'Dusuk Sistem Modu: nesne mesafesini ve golgeleri azaltir.': 'Режим слабого ПК уменьшает дальность объектов и тени.'}}
_LANG_WORDS['English'].update({'TICARET':'TRADE', 'Malzeme ver, esya al':'Exchange materials for items', 'KAPAT':'CLOSE', 'Ticaret tamamlandi!':'Trade complete!', 'Envanter dolu!':'Inventory full!', 'Ticaret icin yeterli esyan yok!':'Not enough items to trade!'})
_LANG_WORDS['Русский'].update({'TICARET':'ТОРГОВЛЯ', 'Malzeme ver, esya al':'Обменяйте материалы на предметы', 'KAPAT':'ЗАКРЫТЬ', 'Ticaret tamamlandi!':'Обмен завершён!', 'Envanter dolu!':'Инвентарь полон!', 'Ticaret icin yeterli esyan yok!':'Недостаточно предметов!'})
_lang_cache = {}
_lang_timer = 0.0

def _translate_ui(original):
    if lang_index == 0 or not original:
        return original
    dictionary = _LANG_WORDS[LANGUAGES[lang_index]]
    if original in dictionary:
        value = dictionary[original]
        return value
    result = original
    for key in sorted(dictionary, key=len, reverse=True):
        result = _lang_re.sub(r'(?<!\w)' + _lang_re.escape(key) + r'(?!\w)', dictionary[key], result)
    return result

def _refresh_language():
    # Cache the Turkish source for every label, including labels changed by gameplay.
    stack = [camera.ui]
    while stack:
        parent = stack.pop()
        stack.extend(list(getattr(parent, 'children', ())))
        if not isinstance(parent, (Text, Button)) or parent is globals().get('lang_button'):
            continue
        try:
            shown = parent.text
            if not isinstance(shown, str) or not shown:
                continue
            old = _lang_cache.get(id(parent))
            if old is None or shown != old[1]:
                original = shown
            else:
                original = old[0]
            translated = _translate_ui(original)
            if shown != translated:
                parent.text = translated
            _lang_cache[id(parent)] = (original, translated)
        except (AttributeError, TypeError):
            pass

def change_language():
    global lang_index
    lang_index = (lang_index + 1) % len(LANGUAGES)
    lang_button.text = 'Dil / Language: ' + LANGUAGES[lang_index]
    _refresh_language()


def menu_buton(yazi, y, islem, ebeveyn, genislik=0.5, x=0):
    return Button(parent=ebeveyn, text=yazi, scale=(genislik, 0.07), x=x, y=y,
                  color=renk(118, 118, 124),
                  highlight_color=renk(125, 135, 190),
                  pressed_color=renk(90, 95, 140),
                  on_click=islem)


def baslik(yazi, y, ebeveyn, x=0):
    return Text(text=yazi, parent=ebeveyn, origin=(0, 0), position=(x, y),
                scale=2, color=renk(255, 255, 255))


# ===============================================================
#  KARAKTER ONIZLEME (3B model, ana menudeki KARAKTER ekraninda)
# ===============================================================
onizleme = Entity(position=(-6.5, -3.4, 0), scale=3.0, enabled=False)
kp = {}


def kisi_parcasi(ad, olcu, konum):
    kp[ad] = Entity(parent=onizleme, model='cube', scale=olcu, position=konum)


kisi_parcasi('bacak_s', (0.3, 0.9, 0.3), (-0.17, 0.45, 0))
kisi_parcasi('bacak_o', (0.3, 0.9, 0.3), (0.17, 0.45, 0))
kisi_parcasi('govde', (0.7, 0.9, 0.4), (0, 1.35, 0))
kisi_parcasi('kol_ust_s', (0.25, 0.5, 0.28), (-0.48, 1.55, 0))
kisi_parcasi('kol_alt_s', (0.25, 0.4, 0.28), (-0.48, 1.1, 0))
kisi_parcasi('kol_ust_o', (0.25, 0.5, 0.28), (0.48, 1.55, 0))
kisi_parcasi('kol_alt_o', (0.25, 0.4, 0.28), (0.48, 1.1, 0))
kisi_parcasi('kafa', (0.52, 0.52, 0.52), (0, 2.0, 0))
kisi_parcasi('goz_s', (0.08, 0.09, 0.02), (-0.12, 2.03, -0.27))
kisi_parcasi('goz_o', (0.08, 0.09, 0.02), (0.12, 2.03, -0.27))
kisi_parcasi('sapka', (0.58, 0.2, 0.58), (0, 2.3, 0))
kisi_parcasi('sac_arka', (0.58, 0.6, 0.14), (0, 2.05, 0.3))
kp['goz_s'].color = renk(25, 25, 30)
kp['goz_o'].color = renk(25, 25, 30)


def karakteri_guncelle():
    ten = renk(*TEN_RENKLERI[ten_i])
    tisort = renk(*TISORT_RENKLERI[tisort_i])
    pant = renk(*PANTOLON_RENKLERI[pant_i])
    for ad in ('kafa', 'kol_alt_s', 'kol_alt_o'):
        kp[ad].color = ten
    for ad in ('govde', 'kol_ust_s', 'kol_ust_o'):
        kp[ad].color = tisort
    for ad in ('bacak_s', 'bacak_o'):
        kp[ad].color = pant
    ad, rgb, arka = SAC_STILLERI[sac_i]
    kp['sapka'].enabled = rgb is not None
    kp['sac_arka'].enabled = rgb is not None and arka
    if rgb is not None:
        kp['sapka'].color = renk(*rgb)
        kp['sac_arka'].color = renk(*rgb)
    sw_ten.color = ten
    sw_tisort.color = tisort
    sw_pant.color = pant
    ten_buton.text = f'Ten Rengi: {ten_i + 1}/{len(TEN_RENKLERI)}'
    tisort_buton.text = f'Tisort Rengi: {tisort_i + 1}/{len(TISORT_RENKLERI)}'
    pant_buton.text = f'Pantolon Rengi: {pant_i + 1}/{len(PANTOLON_RENKLERI)}'
    sac_buton.text = f'Sac / Sapka: {ad}'


def ten_degistir():
    global ten_i
    ten_i = (ten_i + 1) % len(TEN_RENKLERI)
    karakteri_guncelle()


def tisort_degistir():
    global tisort_i
    tisort_i = (tisort_i + 1) % len(TISORT_RENKLERI)
    karakteri_guncelle()


def pant_degistir():
    global pant_i
    pant_i = (pant_i + 1) % len(PANTOLON_RENKLERI)
    karakteri_guncelle()


def sac_degistir():
    global sac_i
    sac_i = (sac_i + 1) % len(SAC_STILLERI)
    karakteri_guncelle()



# ===============================================================
#  ANA MENU
# ===============================================================
ana = Entity(parent=camera.ui)
Entity(parent=ana, model='quad', texture='logo_survival.png',
       scale=(0.8, 0.36), y=0.30)
Text(text='Hayatta kal!', parent=ana, origin=(0, 0), position=(0.30, 0.13),
     rotation_z=15, scale=1.6, color=renk(255, 230, 60))
menu_buton('OYNA', 0.02, dunyalar_menusunu_ac, ana)
menu_buton('KARAKTER', -0.07, karakter_ac, ana)
menu_buton('SUNUCULAR', -0.16, sunucu_ac, ana)
menu_buton('AYARLAR', -0.25, lambda: ayarlar_ac('ana'), ana)
menu_buton('CIKIS', -0.34, application.quit, ana)
Text(text='TROY v0.7', parent=ana, position=(-0.85, -0.45), scale=0.9,
     color=renk(200, 200, 200))
ekranlar['ana'] = ana

# OYNA menusunde mevcut tek kayit yuvasi ve yeni dunya secenegi.
dunyalar_ekrani = Entity(parent=camera.ui, enabled=False)
baslik('DUNYALARIM', 0.32, dunyalar_ekrani)
dunya_bilgi = Text(text='', parent=dunyalar_ekrani, origin=(0, 0), y=0.20, scale=0.9)
dunya_kayit_buton = menu_buton('DUNYAM', 0.08, kaydi_ac, dunyalar_ekrani, 0.65)
menu_buton('YENI DUNYA', -0.07, oyunu_baslat, dunyalar_ekrani, 0.60)
menu_buton('GERI', -0.22, ana_ekrana, dunyalar_ekrani, 0.45)
ekranlar['dunyalar'] = dunyalar_ekrani

# ===============================================================
#  KARAKTER EKRANI
# ===============================================================
karakter = Entity(parent=camera.ui, enabled=False)
baslik('KARAKTER', 0.38, karakter, x=0.38)
ten_buton = menu_buton('', 0.22, ten_degistir, karakter, 0.5, 0.38)
tisort_buton = menu_buton('', 0.13, tisort_degistir, karakter, 0.5, 0.38)
pant_buton = menu_buton('', 0.04, pant_degistir, karakter, 0.5, 0.38)
sac_buton = menu_buton('', -0.05, sac_degistir, karakter, 0.5, 0.38)
sw_ten = Entity(parent=karakter, model='quad', scale=(0.06, 0.06), position=(0.72, 0.22))
sw_tisort = Entity(parent=karakter, model='quad', scale=(0.06, 0.06), position=(0.72, 0.13))
sw_pant = Entity(parent=karakter, model='quad', scale=(0.06, 0.06), position=(0.72, 0.04))
menu_buton('GERI', -0.20, ana_ekrana, karakter, 0.5, 0.38)
ekranlar['karakter'] = karakter


# ===============================================================
#  SUNUCULAR EKRANI (cok oyunculu)
# ===============================================================
sunucu = Entity(parent=camera.ui, enabled=False)
baslik('SUNUCULAR', 0.44, sunucu)
sunucu_durum = Text(text='', parent=sunucu, origin=(0, 0), position=(0, 0.385), scale=1.0,
                    color=renk(255, 230, 120))
sunucu_satirlari = []
for i in range(6):
    y = 0.3 - i * 0.075
    b = menu_buton('', y, lambda i=i: sunucuya_katil(i), sunucu, 0.62, -0.08)
    x = menu_buton('X', y, lambda i=i: sunucu_sil(i), sunucu, 0.08, 0.31)
    sunucu_satirlari.append((b, x))
Text(text='Sunucu adi', parent=sunucu, position=(-0.8, -0.165), scale=0.85, color=renk(220, 220, 220))
Text(text='Adres (IP:port)', parent=sunucu, position=(-0.8, -0.245), scale=0.85, color=renk(220, 220, 220))
Text(text='Oyuncu adin', parent=sunucu, position=(-0.8, -0.325), scale=0.85, color=renk(220, 220, 220))
sunucu_ad_alani = alan_yap(sunucu, -0.27, -0.2, 0.45, 'Arkadas Sunucusu')
sunucu_adres_alani = alan_yap(sunucu, -0.27, -0.28, 0.45, '127.0.0.1:7777')
oyuncu_adi_alani = alan_yap(sunucu, -0.27, -0.36, 0.45, 'Oyuncu')
menu_buton('SUNUCU EKLE', -0.24, sunucu_ekle, sunucu, 0.34, 0.34)
menu_buton('SUNUCU KUR (HOST)', -0.33, sunucu_kur, sunucu, 0.34, 0.34)
menu_buton('GERI', -0.46, sunucudan_cik, sunucu, 0.4)
ekranlar['sunucu'] = sunucu

# ===============================================================
#  AYARLAR EKRANI
# ===============================================================
ayarlar = Entity(parent=camera.ui, enabled=False)
baslik('AYARLAR', 0.38, ayarlar)
coz_buton = menu_buton('Cozunurluk: Varsayilan', 0.22, cozunurluk_degistir, ayarlar, 0.6, -0.34)
tam_buton = menu_buton('Tam Ekran: KAPALI', 0.13, tam_ekran_degistir, ayarlar, 0.6, -0.34)
vsync_buton = menu_buton('VSync: ACIK', 0.04, vsync_degistir, ayarlar, 0.6, -0.34)
fov_buton = menu_buton(f'Gorus Acisi: {FOV_DEGERLERI[fov_i]}', -0.05, fov_degistir, ayarlar, 0.6, -0.34)
has_buton = menu_buton(f'Fare Hassasiyeti: {HASSASIYET[has_i]}', -0.14, hassasiyet_degistir, ayarlar, 0.6, -0.34)
mesafe_buton = menu_buton(f'Nesne Mesafesi: {nesne_mesafe}', 0.22, mesafe_degistir, ayarlar, 0.6, 0.34)
golge_buton = menu_buton('Golgeler: Yuksek', 0.13, golge_degistir, ayarlar, 0.6, 0.34)
dusuk_buton = menu_buton('Dusuk Sistem Modu: KAPALI', 0.04, dusuk_sistem_degistir, ayarlar, 0.6, 0.34)
ses_buton = menu_buton('Ses: ACIK', -0.05, ses_degistir, ayarlar, 0.6, 0.34)
dlss_buton = menu_buton('DLSS: Desteklenmiyor', -0.14, dlss_bilgi, ayarlar, 0.6, 0.34)
ayar_bilgi = Text(text='Dusuk Sistem Modu: nesne mesafesini ve golgeleri azaltir.', parent=ayarlar,
                  origin=(0, 0), position=(0, -0.56), scale=0.9, color=renk(210, 210, 210))
menu_buton('AYARLARI KAYDET', -0.38, ayarlari_kaydet, ayarlar, 0.45, -0.33)
menu_buton('GERI', -0.38, ayarlardan_geri, ayarlar, 0.34, 0.34)
lang_button = menu_buton('Dil: Türkçe / Language', -0.46, change_language, ayarlar, 0.65)
efekt_buton = menu_buton('Bloom: KAPALI', -0.30, efektleri_degistir, ayarlar, 0.40, 0.34)
fps_buton = menu_buton('FPS Siniri: 60', -0.30, fps_sinirini_degistir, ayarlar, 0.40, -0.34)
ekranlar['ayarlar'] = ayarlar
try:
    fps_sinirini_uygula()
except Exception as hata:
    print('FPS ayari kullanilamadi:', hata)

# ===============================================================
#  DURAKLATMA MENUSU (oyun icinde Esc)
# ===============================================================
duraklatma = Entity(parent=camera.ui, enabled=False)
baslik('OYUN DURAKLATILDI', 0.28, duraklatma)
menu_buton('OYUNA DEVAM ET', 0.10, devam_et, duraklatma)
menu_buton('AYARLAR', 0.01, lambda: ayarlar_ac('duraklat'), duraklatma)
menu_buton('DUNYAYI KAYDET', -0.08, oyunu_kaydet, duraklatma)
menu_buton('ANA MENUYE DON', -0.17, ana_menuye_don, duraklatma)
menu_buton('CIKIS', -0.26, application.quit, duraklatma)
ekranlar['duraklat'] = duraklatma

# Koylu ticaret ekrani (E ile koyluya bakarak acilir).
ticaret_ekrani = Entity(parent=camera.ui, enabled=False)
ticaret_baslik = baslik('TICARET', 0.28, ticaret_ekrani)
Text(text='Malzeme ver, esya al', parent=ticaret_ekrani, origin=(0, 0), y=0.18, scale=1.1)
ticaret_butonlari = []
for i in range(2):
    ticaret_butonlari.append(menu_buton('', 0.07 - i * 0.12, lambda i=i: ticaret_yap(i), ticaret_ekrani, 0.85))
menu_buton('KAPAT (E / ESC)', -0.28, ust_ekran_kapat, ticaret_ekrani, 0.5)
ekranlar['ticaret'] = ticaret_ekrani

# ===============================================================
#  URETIM MASASI (C)
# ===============================================================
uretim = Entity(parent=camera.ui, enabled=False)
baslik('URETIM MASASI', 0.44, uretim)
uretim_env = Text(text='', parent=uretim, origin=(0, 0), position=(0, 0.395), scale=1.0,
                  color=renk(255, 230, 120))
uretim_kat_butonlari = {}
for i, kat in enumerate(KATEGORILER):
    uretim_kat_butonlari[kat] = menu_buton(kat, 0.33, lambda kat=kat: uretim_kategori_sec(kat), uretim,
                                           0.125, -0.39 + i * 0.13)
uretim_butonlari = []
uretim_aciklamalari = []
for i in range(7):
    y = 0.22 - i * 0.095
    uretim_butonlari.append(menu_buton('', y, lambda i=i: uret(i), uretim, 0.85))
    uretim_aciklamalari.append(Text(text='', parent=uretim, origin=(0, 0), position=(0, y - 0.047),
                                    scale=0.75, color=renk(200, 200, 200)))
menu_buton('KAPAT (C)', -0.46, ust_ekran_kapat, uretim, 0.4)
ekranlar['uretim'] = uretim

# ===============================================================
#  ENVANTER (I)
# ===============================================================
envanter_ekrani = Entity(parent=camera.ui, enabled=False)
baslik('ENVANTER', 0.44, envanter_ekrani)
env_metin = Text(text='', parent=envanter_ekrani, position=(-0.85, 0.36), scale=1.0, color=renk(255, 255, 255))
env_metin2 = Text(text='', parent=envanter_ekrani, position=(-0.56, 0.36), scale=1.0, color=renk(255, 255, 255))
Text(text='Yerlestirmek icin esya sec, sonra sag tikla', parent=envanter_ekrani, origin=(0, 0),
     position=(0.22, 0.36), scale=1.0, color=renk(255, 230, 120))
env_butonlari = []
for i in range(12):
    b = menu_buton('', 0.28 - (i // 3) * 0.09, lambda i=i: esya_sec(env_butonlari[i].esya),
                   envanter_ekrani, 0.26, -0.05 + (i % 3) * 0.27)
    b.esya = None
    env_butonlari.append(b)
muzik_buton = menu_buton('Muzik diski cal', -0.13, muzik_degistir, envanter_ekrani, 0.5, 0.22)
menu_buton('KAPAT (I)', -0.3, ust_ekran_kapat, envanter_ekrani, 0.5, 0.22)
ekranlar['envanter'] = envanter_ekrani

# ===============================================================
#  OCAK
# ===============================================================
ocak_ekrani = Entity(parent=camera.ui, enabled=False)
baslik('OCAK', 0.42, ocak_ekrani)
ocak_metin = Text(text='', parent=ocak_ekrani, origin=(0, 0), position=(0, 0.28), scale=1.2,
                  color=renk(255, 230, 120))
ocak_yakit_butonlari = {}
for i, ad in enumerate(OCAK_YAKITLARI):
    ocak_yakit_butonlari[ad] = menu_buton('', 0.1 - i * 0.09, lambda ad=ad: ocak_yakit_ekle(ad), ocak_ekrani, 0.85)
ocak_pisir_butonlari = {}
for i, ad in enumerate(OCAK_TARIFLERI):
    ocak_pisir_butonlari[ad] = menu_buton('', -0.2 - i * 0.09, lambda ad=ad: ocak_pisir(ad), ocak_ekrani, 0.85)
menu_buton('HAZIRLARI AL', -0.46, ocak_al, ocak_ekrani, 0.42, -0.23)
menu_buton('KAPAT (E)', -0.46, ust_ekran_kapat, ocak_ekrani, 0.42, 0.23)
ekranlar['ocak'] = ocak_ekrani

# ===============================================================
#  SANDIK
# ===============================================================
sandik_ekrani = Entity(parent=camera.ui, enabled=False)
baslik('SANDIK', 0.42, sandik_ekrani)
sandik_metin = Text(text='', parent=sandik_ekrani, origin=(0, 0), position=(0, 0.2), scale=1.2,
                    color=renk(255, 230, 120))
menu_buton('HEPSINI KOY', -0.2, sandik_koy, sandik_ekrani)
menu_buton('HEPSINI AL', -0.29, sandik_al, sandik_ekrani)
menu_buton('KAPAT (E)', -0.38, ust_ekran_kapat, sandik_ekrani)
ekranlar['sandik'] = sandik_ekrani

# ===============================================================
#  OLUM VE ZAFER EKRANLARI
# ===============================================================
oldu_ekrani = Entity(parent=camera.ui, enabled=False)
Text(text='OLDUN', parent=oldu_ekrani, origin=(0, 0), position=(0, 0.18), scale=4, color=renk(220, 40, 40))
Text(text='Esyalarini kaybetmedin. Yeniden dogabilirsin.', parent=oldu_ekrani, origin=(0, 0),
     position=(0, 0.08), scale=1.2, color=renk(230, 230, 230))
menu_buton('YENIDEN DOGUL', -0.05, yeniden_dogul, oldu_ekrani)
menu_buton('ANA MENUYE DON', -0.14, ana_menuye_don, oldu_ekrani)
ekranlar['oldu'] = oldu_ekrani

zafer_ekrani = Entity(parent=camera.ui, enabled=False)
Text(text='TEBRIKLER!', parent=zafer_ekrani, origin=(0, 0), position=(0, 0.2), scale=3.5, color=renk(255, 220, 80))
Text(text='Buyuk Golemi yendin ve koyleri kurtardin!', parent=zafer_ekrani, origin=(0, 0),
     position=(0, 0.1), scale=1.4, color=renk(240, 240, 240))
menu_buton('OYNAMAYA DEVAM', -0.05, zaferden_devam, zafer_ekrani)
menu_buton('ANA MENUYE DON', -0.14, ana_menuye_don, zafer_ekrani)
ekranlar['zafer'] = zafer_ekrani

# ===============================================================
#  OYUN ICI HUD
# ===============================================================
hud = Entity(parent=camera.ui, enabled=False)
flas = Entity(parent=hud, model='quad', z=1, scale=(3, 1.5), color=renk(255, 0, 0, 0))
su_ekrani = Entity(parent=hud, model='quad', z=1, scale=(3, 1.5), color=renk(30, 90, 170, 90), enabled=False)
uyku_ekran = Entity(parent=hud, model='quad', z=-1, scale=(3, 1.5), color=renk(0, 0, 0, 0))
Entity(parent=hud, model='quad', scale=(0.006, 0.006), color=renk(255, 255, 255, 200))      # nisangah
Entity(parent=hud, model='quad', z=1, scale=(0.85, 0.12), position=(-0.44, 0.43), color=renk(0, 0, 0, 110))
hud_env = Text(text='', parent=hud, position=(-0.85, 0.475), scale=1.0, color=renk(255, 255, 255))
hud_elde = Text(text='', parent=hud, position=(-0.85, 0.435), scale=1.0, color=renk(255, 230, 120))
hud_koy = Text(text='', parent=hud, position=(-0.85, 0.40), scale=0.95, color=renk(170, 220, 255))
hud_saat = Text(text='', parent=hud, position=(0.42, 0.475), scale=1.0, color=renk(255, 240, 180))
hud_ag = Text(text='', parent=hud, position=(0.42, 0.44), scale=0.9, color=renk(170, 255, 200))
sohbet_metin = Text(text='', parent=hud, position=(-0.86, 0.30), scale=0.9, color=renk(235, 235, 235))
hud_yer = Text(text='', parent=hud, origin=(0, 0), position=(0, -0.335), scale=0.9, color=renk(180, 255, 200))
Text(text='E: Etkilesim  C: Uretim  I: Envanter  F: Ye  1-6: Alet  V: Kamera  Sag tik: Yerlestir  Shift: Kos',
     parent=hud, origin=(0, 0), position=(0, -0.485), scale=0.72, color=renk(225, 225, 225))
bildirim_metin = Text(text='', parent=hud, origin=(0, 0), position=(0, 0.33), scale=1.5, color=renk(255, 240, 140))

# Boss can cubugu
boss_hud = Entity(parent=hud, enabled=False)
Entity(parent=boss_hud, model='quad', scale=(0.62, 0.035), position=(0, 0.4), color=renk(0, 0, 0, 160))
boss_dolgu = Entity(parent=boss_hud, model='quad', z=-0.1, scale=(0.6, 0.025), position=(0, 0.4),
                    color=renk(200, 40, 40))
Text(text='BUYUK GOLEM', parent=boss_hud, origin=(0, 0), position=(0, 0.43), scale=1.1, color=renk(255, 200, 200))

# Can, tokluk, zirh, vucut isisi cubuklari
barlar = {}
for i, (ad, rgb) in enumerate((('can', (220, 50, 50)), ('aclik', (230, 150, 40)),
                               ('zirh', (140, 160, 205)), ('isi', (90, 200, 110)))):
    y = -0.27 - i * 0.04
    Entity(parent=hud, model='quad', scale=(BAR_G + 0.01, 0.026), position=(BAR_X, y), color=renk(0, 0, 0, 150))
    dolgu = Entity(parent=hud, model='quad', z=-0.1, scale=(BAR_G, 0.02), position=(BAR_X, y), color=renk(*rgb))
    yazi = Text(text='', parent=hud, position=(BAR_X + BAR_G / 2 + 0.015, y + 0.012), scale=0.85,
                color=renk(255, 255, 255))
    barlar[ad] = (dolgu, yazi)

# Alet cubugu (1-6)
slotlar = []
for i, ad in enumerate(ARAC_SIRASI):
    x = -0.275 + i * 0.11
    kutu = Entity(parent=hud, model='quad', scale=(0.1, 0.1), position=(x, -0.4), color=renk(0, 0, 0, 130))
    Text(text=str(i + 1), parent=hud, position=(x - 0.045, -0.358), scale=0.8, color=renk(255, 255, 255))
    isim = Text(text=ARAC_ADLARI[ad], parent=hud, origin=(0, 0), position=(x, -0.41), scale=0.8,
                color=renk(255, 255, 255))
    slotlar.append((ad, kutu, isim))

ekran_goster('ana')


# ===============================================================
#  GIRDI VE GUNCELLEME
# ===============================================================
def input(key):
    if key == 'escape':
        if durum == 'oyun':
            duraklat()
        elif durum == 'duraklat':
            devam_et()
        elif durum in ('uretim', 'envanter', 'ocak', 'sandik', 'ticaret'):
            ust_ekran_kapat()
        elif durum == 'ayarlar':
            ayarlardan_geri()
        elif durum == 'sunucu':
            sunucudan_cik()
        elif durum == 'karakter':
            ana_ekrana()
    elif durum == 'oyun':
        if oyuncu_mod != 'yuru':
            if key == 'e' and oyuncu_mod == 'otur':
                kalk()
            return
        if key == 'left mouse down':
            vur()
        elif key == 'right mouse down':
            yerlestir()
        elif key == 'e':
            etkilesim()
        elif key == 'c':
            uretim_ac()
        elif key in ('i', 'tab'):
            envanter_ac()
        elif key == 'f':
            ye()
        elif key == 'r':
            yer_donus_degistir()
        elif key == 'v':
            kamera_degistir()
        elif key in ('f1', 'f2', 'f3', 'f4'):
            sohbet_gonder(int(key[1]) - 1)
        elif key in ('1', '2', '3', '4', '5', '6'):
            sec_arac(int(key) - 1)
    elif durum == 'uretim' and key == 'c':
        ust_ekran_kapat()
    elif durum == 'envanter' and key in ('i', 'tab'):
        ust_ekran_kapat()
    elif durum in ('ocak', 'sandik', 'ticaret') and key == 'e':
        ust_ekran_kapat()


def update():
    global salla, bildirim_sure, zaman, kol_sallanma, onceki_poz, akis_zamani, hud_zamani
    global yukleme_kare, gun_zamani, gece_onceki, gok_zamani, kirmizi_flas
    global _lang_timer
    _lang_timer += time.dt
    if _lang_timer >= 0.2:
        _lang_timer = 0.0
        try:
            _refresh_language()
        except Exception as hata:
            print("Dil arayuzu uyarisi:", hata)
    zaman += time.dt
    if bildirim_sure > 0:
        bildirim_sure -= time.dt
        if bildirim_sure <= 0:
            metin_ayarla(bildirim_metin, '')
    if durum == 'karakter':
        onizleme.rotation_y += 25 * time.dt
    if durum == 'sunucu':
        ag_menu_guncelle()
    if durum == 'yukleniyor':
        yukleme_guncelle()
        return
    if durum in ('uretim', 'ocak') and kol_kok:
        kol_kok.rotation_x = 8 + 22 * math.sin(zaman * 9)
    if durum == 'ocak' and oyuncu:
        ocak_guncelle(min(time.dt, 0.05))
        ocak_yenile()
    if durum == 'ticaret':
        tuccar_oyuncuya_bak()
    if durum != 'oyun' or not oyuncu:
        return
    dt = min(time.dt, 0.05)

    # Gun ve gece
    gun_zamani += dt
    gece = gece_mi()
    if gece and not gece_onceki:
        bildirim(f'Gece {gun_no()} basladi! Yaratiklara dikkat.', 4.0)
        if gun_no() >= BOSS_GECESI and not boss_cikti:
            boss_cikar()
    if gece != gece_onceki:
        pencereleri_guncelle()
    gece_onceki = gece
    gok_zamani += dt
    if gok_zamani > 0.2:
        gok_zamani = 0.0
        gok_guncelle()

    if oyuncu_mod == 'yat':
        uyku_guncelle(dt)
    oyuncu_guncelle(dt)
    ag_guncelle(dt)
    istatistik_guncelle(dt)
    if durum != 'oyun':
        return
    canlilari_guncelle()
    yaratik_spawn(dt)
    yaratik_guncelle(dt)
    mermileri_guncelle(dt)
    toplari_guncelle(dt)
    ocak_ve_diger_guncelle(dt)

    akis_zamani += dt
    if akis_zamani > 0.1:
        akis_zamani = 0.0
        nesne_akisi()
    hud_zamani += dt
    if hud_zamani > 0.25:
        hud_zamani = 0.0
        hud_istatistik_yenile()

    # Gorsel animasyonlar
    dalga_guncelle(dt)
    if su_ent:
        su_ent.y = SU_SEVIYESI + 0.05 * math.sin(zaman * 1.5)
    if su_ent2:
        su_ent2.y = SU_SEVIYESI + 0.1 + 0.05 * math.sin(zaman * 1.1 + 2)
    if yildizlar:
        yildizlar.position = oyuncu.position
        yildizlar.enabled = 0.64 <= gun_fazi() < 0.93
    for b in bulutlar:
        b.x += 0.8 * dt
        if b.x > oyuncu.x + 220:
            b.x -= 440
        elif b.x < oyuncu.x - 220:
            b.x += 440
    for n in aktifler:
        if n['tur'] == 'agac' and n['ent'] is not None and abs(n['x'] - oyuncu.x) < 30 and abs(n['z'] - oyuncu.z) < 30:
            n['ent'].rotation_z = 1.4 * math.sin(zaman * 1.3 + n['sallan'])
    kirmizi_flas = max(0.0, kirmizi_flas - dt)
    alfa = int(140 * min(1.0, kirmizi_flas / 0.35)) // 6 * 6
    if alfa != getattr(flas, '_alfa', -1):
        flas._alfa = alfa
        flas.color = renk(255, 0, 0, alfa)
    su_ekrani.enabled = camera.world_position.y < SU_SEVIYESI

    # Kol: yurume sallantisi ve vurma animasyonu
    if kol_kok:
        hareket = oyuncu_hizi > 0.5
        if hareket:
            kol_sallanma += dt * 9
        kol_kok.y = -0.42 + (0.014 * math.sin(kol_sallanma * 2) if hareket else 0)
        kol_kok.x = 0.45 + (0.012 * math.sin(kol_sallanma) if hareket else 0)
        if salla > 0:
            salla = max(0.0, salla - dt * 4)
            kol_kok.rotation_x = 8 + 55 * math.sin(salla * math.pi)
        else:
            kol_kok.rotation_x = 8
    oyuncu_modeli_guncelle(dt)
    onceki_poz = Vec3(oyuncu.position)
    if oyuncu.y < -20:
        oyuncu.position = Vec3(*baslangic)


sesleri_hazirla()
app.run()
