import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# =====================================================================
# 1. BACA & TULIS FILE
def baca_data_restoran(nama_file):

    df = pd.read_excel(nama_file)
    df = df.dropna()
    return df.to_dict(orient='records')

def simpan_peringkat_terbaik(data_hasil, nama_file_output):

    # Mengubah kembali list of dict ke DataFrame
    df_hasil = pd.DataFrame(data_hasil)
    
    # Mengurutkan berdasarkan skor kelayakan tertinggi
    df_sorted = df_hasil.sort_values(by='Skor', ascending=False)
    
    # Mengambil top 5 sesuai aturan tugas
    top_5 = df_sorted.head(5)
    
    # Menyimpan ke Excel
    top_5.to_excel(nama_file_output, index=False)
    print(f"\nBerhasil menyimpan 5 restoran terbaik ke {nama_file_output}")
    print(top_5)

# =====================================================================
# 2. FUZZIFICATION
def kurva_segitiga(x, a, b, c):
    """Fungsi untuk menghitung derajat keanggotaan kurva segitiga"""
    if x <= a or x >= c:
        return 0.0
    elif a < x <= b:
        return (x - a) / (b - a)
    elif b < x < c:
        return (c - x) / (c - b)
    return 0.0

def kurva_trapesium(x, a, b, c, d):
    """Fungsi untuk menghitung derajat keanggotaan kurva trapesium"""
    if x < a or x > d:
        return 0.0
    elif a < x < b:
        return (x - a) / (b - a)
    elif b <= x <= c:
        return 1.0
    elif c < x < d:
        return (d - x) / (d - c)
    return 0.0

def fuzzifikasi_servis(kualitas):
    """Proses fuzzification kualitas servis"""
    derajat = {
        'rendah': kurva_trapesium(kualitas, 0, 0, 35, 60),
        'sedang': kurva_segitiga(kualitas, 35, 60, 90),
        'tinggi': kurva_trapesium(kualitas, 60, 90, 100, 100)
    }
    return derajat

def fuzzifikasi_harga(harga):
    """Proses fuzzification harga"""
    derajat = {
        'murah': kurva_trapesium(harga, 20000, 20000, 28750, 37500),
        'sedang': kurva_segitiga(harga, 28750, 37500, 46250),
        'mahal': kurva_trapesium(harga, 37500, 46250, 55000, 55000)
    }
    return derajat

# =====================================================================
# 3. INFERENCE
def inferensi(fuz_servis, fuz_harga):
    """penentuan rule"""
    # Rule 1: IF Servis Tinggi AND Harga Murah THEN Bagus
    r1 = min(fuz_servis['tinggi'], fuz_harga['murah'])
    
    # RULE 2: IF Servis Tinggi AND Harga Sedang THEN Bagus
    r2 = min(fuz_servis['tinggi'], fuz_harga['sedang'])

    # RULE 3: IF Servis Tinggi AND Harga Mahal THEN Lumayan
    r3 = min(fuz_servis['tinggi'], fuz_harga['mahal'])

    # Rule 4: IF Servis Sedang AND Harga Murah THEN Lumayan
    r4 = min(fuz_servis['sedang'], fuz_harga['murah'])

    # Rule 5: IF Servis Sedang AND Harga Sedang THEN Lumayan
    r5 = min(fuz_servis['sedang'], fuz_harga['sedang'])
    
    # Rule 6: IF Servis Sedang AND Harga Mahal THEN Buruk
    r6 = min(fuz_servis['sedang'], fuz_harga['mahal'])

    # Rule 7: IF Servis Rendah THEN Buruk
    r7 = fuz_servis['rendah']

    hasil_inferensi = {
        'buruk': max(r6, r7),
        'lumayan': max(r3, r4, r5),
        'bagus': max(r1, r2)
    }
    return hasil_inferensi

# =====================================================================
# 4. DEFUZZIFICATION
def defuzzifikasi_centroid(inf):
    """Menghitung titik berat (Centroid)"""
    pembilang = 0.0
    penyebut = 0.0
    
    # ambil sampel titik z dari 0 sampai 100 dengan interval 1
    for z in range(0, 101, 1):
        # Tentukan derajat keanggotaan titik z pada himpunan output
        derajat_buruk = kurva_trapesium(z, 0, 0, 30, 50)
        derajat_lumayan = kurva_segitiga(z, 30, 50, 80)
        derajat_bagus = kurva_trapesium(z, 60, 80, 100, 100)
        
        # Potong kurva output berdasarkan hasil inferensi
        clip_buruk = min(derajat_buruk, inf['buruk'])
        clip_lumayan = min(derajat_lumayan, inf['lumayan'])
        clip_bagus = min(derajat_bagus, inf['bagus'])
        
        # Ambil nilai maksimum dari gabungan ketiga kurva yang sudah dipotong
        mu_z = max(clip_buruk, clip_lumayan, clip_bagus)
        
        # Rumus Centroid
        pembilang += z * mu_z
        penyebut += mu_z
        
    # Cegah error division by zero jika penyebut 0
    if penyebut == 0:
        return 0.0
        
    skor_akhir = pembilang / penyebut
    return round(skor_akhir, 2)

# =====================================================================
# 5. VISUALISASI MEMBERSHIP FUNCTIONS
def visualisasi_membership_functions():
    """Menampilkan grafik membership function untuk semua variabel"""
    # pakai vectorize supaya bisa dipakai dengan array numpy
    trap_v = np.vectorize(kurva_trapesium)
    tri_v  = np.vectorize(kurva_segitiga)
 
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
 
    # Servis
    x = np.linspace(0, 100, 500)
    axes[0].plot(x, trap_v(x, 0, 0, 35, 60),      label='Rendah')
    axes[0].plot(x, tri_v(x, 35, 60, 90),           label='Sedang')
    axes[0].plot(x, trap_v(x, 60, 90, 100, 100),    label='Tinggi')
    axes[0].set_title('Kualitas Servis')
    axes[0].set_xlabel('Nilai (0-100)')
    axes[0].set_ylabel('Derajat keanggotaan')
    axes[0].legend()
    axes[0].grid(True)
 
    # Harga
    x2 = np.linspace(20000, 55000, 500)
    axes[1].plot(x2, trap_v(x2, 20000, 20000, 28750, 37500), label='Murah')
    axes[1].plot(x2, tri_v(x2, 28750, 37500, 46250), label='Sedang')
    axes[1].plot(x2, trap_v(x2, 37500, 46250, 55000, 55000), label='Mahal')
    axes[1].set_title('Harga')
    axes[1].set_xlabel('Harga (Rp)')
    axes[1].legend()
    axes[1].grid(True)
 
    # Output
    axes[2].plot(x, trap_v(x, 0, 0, 30, 50), label='Buruk')
    axes[2].plot(x, tri_v(x, 30, 50, 80), label='Lumayan')
    axes[2].plot(x, trap_v(x, 60, 80, 100, 100), label='Bagus')
    axes[2].set_title('Skor Kelayakan')
    axes[2].set_xlabel('Skor (0-100)')
    axes[2].legend()
    axes[2].grid(True)
 
    plt.tight_layout()
    plt.savefig('membership_functions.png', dpi=150, bbox_inches='tight')
    plt.show()
 

# =====================================================================
# 6. MAIN PROGRAM
def main():
    # Baca input
    file_input = 'restoran.xlsx'
    data_mentah = baca_data_restoran(file_input)
    
    hasil_akhir = []
    
    # Proses data satu per satu
    for resto in data_mentah:
        # Ekstrak nilai
        servis = resto['Pelayanan'] 
        harga = resto['harga']
        
        # Jalankan tahapan FIS
        f_servis = fuzzifikasi_servis(servis)
        f_harga = fuzzifikasi_harga(harga)
        inf = inferensi(f_servis, f_harga)
        skor_crisp = defuzzifikasi_centroid(inf)
        
        # Simpan hasil untuk restoran ini
        hasil_akhir.append({
            'ID': resto['id Pelanggan'],
            'Kualitas Servis': servis,
            'Harga': harga,
            'Skor': skor_crisp
        })
        
    # Simpan output dalam file xlsx
    simpan_peringkat_terbaik(hasil_akhir, 'peringkat.xlsx')

    # Tampilkan grafik membership functions
    visualisasi_membership_functions()

if __name__ == "__main__":
    main()