import re
import pandas as pd
from pathlib import Path

# 1. Baca dataset dari tahap sebelumnya
df = pd.read_csv(Path("data2")/"cosmetics_bersih_2.csv", sep=",")
# --- POIN 3: VALIDASI & PENANDAAN FLAG TIPE KULIT ---
skin_cols = ["Combination", "Dry", "Normal", "Oily", "Sensitive"]

# Pastikan bertipe integer 0/1
for col in skin_cols:
    df[col] = df[col].astype(int)

# Hitung total tipe kulit yang cocok per produk dan buat kolom penanda
df["skin_type_count"] = df[skin_cols].sum(axis=1)
df["is_unlabeled_skin"] = (df["skin_type_count"] == 0).astype(int)   # 471 baris tanpa label tipe kulit
df["is_all_skin_types"] = (df["skin_type_count"] == 5).astype(int)   # 662 baris untuk semua tipe kulit

# --- POIN 4: SERAGAMKAN LABEL & TANDAI VARIAN PRODUK ---
# Ubah kapitalisasi Label menjadi Title Case yang konsisten ("Eye cream" -> "Eye Cream", "Sun protect" -> "Sun Protect")
df["Label"] = df["Label"].str.strip().str.title()

# Deteksi varian ukuran/edisi pada kolom Name
variant_pattern = r"\b(?:mini|limited[- ]edition|travel size|value size|refill|set|duo|trio|kit)\b"
df["is_variant"] = df["Name"].str.contains(variant_pattern, case=False, regex=True).astype(int)

# Buat base_name untuk mengelompokkan produk dengan nama dasar yang sama
df["base_name"] = (
    df["Name"]
    .str.replace(r"[®™*]", "", regex=True)
    .str.replace(variant_pattern, "", case=False, regex=True)
    .str.replace(r"\s+", " ", regex=True)
    .str.strip(" -")
)

# 2. Validasi hasil perbaikan
print("Distribusi Label setelah diseragamkan:")
print(df["Label"].value_counts())

print("\nDistribusi jumlah tipe kulit per produk (skin_type_count):")
print(df["skin_type_count"].value_counts().sort_index())

print("\nJumlah produk terdeteksi sebagai varian (is_variant == 1):", df["is_variant"].sum())
print("Jumlah pasangan duplikat nama dasar (Brand + base_name):", df.duplicated(subset=["Brand", "base_name"]).sum())

# 3. Simpan dataset bersih final
df.to_csv(Path("data2")/"cosmetics_bersih_3.csv", index=False)