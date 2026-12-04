#import library yang dibutuhkan
import re
import numpy as np
import pandas as pd
from pathlib import Path

#membaca data yang tadi udh dibersihin 1
df = pd.read_csv(Path("data2")/"cosmetics_bersih_1.csv", sep=",")

def clean_ingredients(text):
    if pd.isna(text):
        return np.nan
    s = str(text).strip()

    # 2. Ubah teks non-bahan / placeholder menjadi NaN
    invalid_patterns = [
        r"^no info$",
        r"^visit the .* boutique$",
        r"^#name\?$",
        r"^this ingredient list is subject to change\.",
        r"^\*+\s*(ingredients from organic farming|100% natural fragrance|essential oil|natural|organic|certified organic|plant origin|hadasei-3|fragrances of natural origin).*$",
        r"^-[a-z\s\-]+$"  # poin klaim singkat seperti "-Pearl Extract -Niacinamide" tanpa daftar INCI
    ]
    for pat in invalid_patterns:
        if re.match(pat, s, flags=re.IGNORECASE):
            return np.nan

    # 3. Hapus teks disclaimer footer & kode divisi internal di depan "Ingredients:"
    s = re.sub(r"Please be aware that ingredient lists may change.*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"^.*?Division:\s*El\s*\(Estee Lauder\)\s*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"^(Inactive\s+)?Ingredients\s*:\s*", "", s, flags=re.IGNORECASE)

    # 4. Rapikan spasi dan tanda baca
    s = re.sub(r"\s+", " ", s)      # spasi ganda / tab / newline -> 1 spasi
    s = re.sub(r"\s+,", ",", s)     # hapus spasi sebelum koma ("Water , Glycerin" -> "Water, Glycerin")
    s = re.sub(r",+", ",", s)       # koma ganda -> 1 koma
    s = re.sub(r",\s*", ", ", s)    # seragamkan 1 spasi setelah koma
    s = s.strip(" ,.")

    return s if s else np.nan

# Terapkan pembersihan & buat kolom penanda kelengkapan bahan
df["Ingredients"] = df["Ingredients"].apply(clean_ingredients)
df["has_valid_ingredients"] = df["Ingredients"].notna().astype(int)

# 5. Validasi hasil perbaikan
print("Total baris:", len(df))
print("Ingredients menjadi NaN (non-bahan/placeholder):", df["Ingredients"].isna().sum())
print("Ingredients valid tersisa:", df["Ingredients"].notna().sum())
print("Sisa spasi sebelum koma:", df["Ingredients"].dropna().str.contains(r"\s+,").sum())
print("Sisa spasi ganda:", df["Ingredients"].dropna().str.contains(r"\s{2,}").sum())

# 6. Simpan hasil sementara (opsional)
df.to_csv(Path("data2")/"cosmetics_bersih_2.csv", index=False)