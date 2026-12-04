import pandas as pd
from pathlib import Path

# 1. Baca dataset dari tahap sebelumnya
df = pd.read_csv(Path("data2")/"cosmetics_bersih_3.csv", sep=",")

# 2. Seragamkan format kolom Label ke Title Case
# ("Eye cream" -> "Eye Cream", "Sun protect" -> "Sun Protect")
df["Label"] = df["Label"].astype(str).str.strip().str.title()

# 3. Rapikan spasi berlebih pada Brand dan Name (tetap pertahankan kapitalisasi asli Brand)
df["Brand"] = df["Brand"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
df["Name"] = df["Name"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)

# 4. Deteksi varian ukuran / edisi pada Name
variant_regex = r"\b(mini|limited[- ]edition|travel size|value size|refill|set|duo|trio|kit)\b"
extracted_variant = df["Name"].str.extract(variant_regex, expand=False).str.lower().str.strip()

df["is_variant"] = extracted_variant.notna().astype(int)
df["variant_type"] = extracted_variant.fillna("regular")

# 5. Buat base_name untuk mengelompokkan lini produk yang sama
df["base_name"] = (
    df["Name"]
    .str.replace(r"[®™*]", "", regex=True)
    .str.replace(variant_regex, "", case=False, regex=True)
    .str.replace(r"\s+", " ", regex=True)
    .str.strip(" -")
)

# 6. Validasi hasil poin keempat
print("Distribusi Label:")
print(df["Label"].value_counts())

print("\nDistribusi variant_type:")
print(df["variant_type"].value_counts())

print("\nJumlah produk varian (is_variant == 1):", df["is_variant"].sum())
print("Jumlah baris duplikat (Brand + base_name):", df.duplicated(subset=["Brand", "base_name"]).sum())

# 7. Simpan hasil akhir
df.to_csv(Path("data2")/"cosmetics_bersih_4.csv", index=False)