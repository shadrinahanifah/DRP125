import os
import pandas as pd

# ==========================================
# 1. PERSIAPAN DATA & FOLDER OUTPUT
# ==========================================
# Membuat folder khusus untuk menyimpan seluruh hasil CSV
folder_output = 'hasil_analisis'
os.makedirs(folder_output, exist_ok=True)

# Membaca data bersih dari folder data2
df = pd.read_csv('data2/cosmetics_bersih_4.csv')

# ==========================================
# 2. PEMETAAN KOLOM (Dokumentasi Struktur)
# ==========================================
kolom_identitas = ['Name', 'base_name']
kolom_kategori = ['Label', 'Brand', 'variant_type', 'is_all_skin_types']
kolom_angka = ['Price', 'Rank', 'skin_type_count']
# Catatan: Dataset tidak memiliki kolom Waktu (tanggal/tahun)

# ==========================================
# 3. KOLOM TURUNAN
# ==========================================
# Karena tidak ada kolom Waktu, dibuat kolom turunan segmen harga & rating
def kategori_harga(harga):
    if harga < 30:
        return '1. Budget (<$30)'
    elif harga <= 70:
        return '2. Mid-Range ($30-$70)'
    else:
        return '3. Luxury (>$70)'

df['Price_Tier'] = df['Price'].apply(kategori_harga)
df['Rating_Tier'] = pd.cut(
    df['Rank'], 
    bins=[0, 3.5, 4.2, 5.0], 
    labels=['Rendah (<=3.5)', 'Bagus (3.6-4.2)', 'Sangat Bagus (>4.2)']
)

# ==========================================
# 4. PERHITUNGAN KPI UTAMA (Kartu Angka)
# ==========================================
df_kpi = pd.DataFrame({
    'KPI': [
        'Total Produk Unik',
        'Total Brand',
        'Rata-Rata Harga ($)',
        'Rata-Rata Rating (Rank)',
        'Persentase Produk All Skin Types (%)'
    ],
    'Nilai': [
        df['Name'].nunique(),
        df['Brand'].nunique(),
        round(df['Price'].mean(), 2),
        round(df['Rank'].mean(), 2),
        round(df['is_all_skin_types'].mean() * 100, 2)
    ]
})
df_kpi.to_csv(f'{folder_output}/1_kpi_utama.csv', index=False)

# ==========================================
# 5. PENGELOMPOKAN / GROUPING (Grafik Batang)
# ==========================================
# Ringkasan per Kategori Produk (Label)
df_group_label = df.groupby('Label').agg(
    Jumlah_Produk=('Name', 'count'),
    Total_Nilai_Harga=('Price', 'sum'),
    Rata_Rata_Harga=('Price', 'mean'),
    Rata_Rata_Rating=('Rank', 'mean')
).round(2).sort_values(by='Jumlah_Produk', ascending=False).reset_index()
df_group_label.to_csv(f'{folder_output}/2_ringkasan_per_label.csv', index=False)

# Ringkasan per Brand (Diurutkan dari produk terbanyak)
df_group_brand = df.groupby('Brand').agg(
    Jumlah_Produk=('Name', 'count'),
    Rata_Rata_Harga=('Price', 'mean'),
    Rata_Rata_Rating=('Rank', 'mean')
).round(2).sort_values(by='Jumlah_Produk', ascending=False).reset_index()
df_group_brand.to_csv(f'{folder_output}/3_ringkasan_per_brand.csv', index=False)

# ==========================================
# 6. ANALISIS PERINGKAT & PROPORSI
# ==========================================
# Porsi dan performa tiap segmen harga
df_peringkat_harga = df.groupby('Price_Tier').agg(
    Jumlah_Produk=('Name', 'count'),
    Rata_Rata_Rating=('Rank', 'mean')
).round(2).reset_index()
df_peringkat_harga['Proporsi_Persen'] = round((df_peringkat_harga['Jumlah_Produk'] / len(df)) * 100, 2)
df_peringkat_harga = df_peringkat_harga.sort_values(by='Jumlah_Produk', ascending=False)
df_peringkat_harga.to_csv(f'{folder_output}/4_peringkat_segmen_harga.csv', index=False)

# Top 10 Produk Termahal
df_top_produk = df[['Name', 'Brand', 'Label', 'Price', 'Rank']].sort_values(by='Price', ascending=False).head(10)
df_top_produk.to_csv(f'{folder_output}/5_top10_produk_termahal.csv', index=False)

# ==========================================
# 7. TABEL SILANG / PIVOT TABLE (Peta Panas)
# ==========================================
# Jumlah produk berdasarkan kategori (Label) vs segmen harga (Price_Tier)
df_pivot = pd.pivot_table(
    df,
    values='Price',
    index='Label',
    columns='Price_Tier',
    aggfunc='count',
    fill_value=0
).reset_index()
df_pivot.to_csv(f'{folder_output}/6_pivot_label_vs_pricetier.csv', index=False)

print("Analisis selesai! Semua file CSV berhasil disimpan di folder:", folder_output)