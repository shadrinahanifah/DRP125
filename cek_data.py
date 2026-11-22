import pandas as pd

df = pd.read_csv("cosmetics.csv", sep=",")

#print(df.shape)

#print(df.head())

# cek kesehatan data
#df.info()
#print(df.isna().sum())

#cek duplikat
#print("jumlah data duplikat",df.duplicated().sum())

#cek penulisan
#print(df["Brand"].value_counts())

#cek kolom dengan type float atau int
#print(df[["Price","Rank"]].describe())

#buat ngapus duplicat klo ada
#df = df.drop_duplicates()
#df.info()

# 1. Cek awal & hapus duplikat persis
print("Shape awal:", df.shape)
df.info()
print("Jumlah data duplikat:", df.duplicated().sum())
df = df.drop_duplicates().copy()

# 2. Bersihkan kolom Ingredients (ubah placeholder/error jadi pd.NA + rapikan spasi)
ing_str = df["Ingredients"].astype(str).str.strip()
is_no_info = ing_str.str.lower() == "no info"
is_boutique = ing_str.str.contains(
    r"^visit the .* boutique$", case=False, na=False
)
is_name_err = ing_str.str.contains(r"#NAME\?", case=False, na=False)
is_invalid_ing = is_no_info | is_boutique | is_name_err

df["has_valid_ingredients"] = ~is_invalid_ing
df["Ingredients_clean"] = (
    ing_str.where(~is_invalid_ing, pd.NA)
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

# 3. Tangani Rank == 0.0 (buat kolom bersih tanpa merusak data asli)
df["is_unranked_zero"] = df["Rank"] == 0.0
df["Rank_clean"] = df["Rank"].where(df["Rank"] != 0.0, float("nan"))

# 4. Tandai baris yang seluruh flag tipe kulitnya 0
skin_cols = ["Combination", "Dry", "Normal", "Oily", "Sensitive"]
df["has_skin_label"] = (df[skin_cols].sum(axis=1) > 0).astype(int)

# 5. Cek nama produk nyaris identik per Brand
df["norm_name"] = (
    df["Name"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
)
near_dups = df[df.duplicated(subset=["Brand", "norm_name"], keep=False)]
print("Jumlah baris nama nyaris identik:", len(near_dups))

# 6. Simpan dataset bersih
out_cols = [
    "Label",
    "Brand",
    "Name",
    "Price",
    "Rank",
    "Rank_clean",
    "is_unranked_zero",
    "Ingredients",
    "Ingredients_clean",
    "has_valid_ingredients",
    "Combination",
    "Dry",
    "Normal",
    "Oily",
    "Sensitive",
    "has_skin_label",
]
df_clean = df[out_cols].copy()
df_clean.to_csv("cosmetics_clean.csv", index=False)

# 7. Verifikasi akhir kesehatan data
print("\n=== Verifikasi Akhir ===")
print("Shape akhir:", df_clean.shape)
print("Missing values:\n", df_clean.isna().sum())
print("Statistik Price & Rank_clean:\n", df_clean[["Price", "Rank_clean"]].describe())