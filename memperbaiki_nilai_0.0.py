#import library yang dibutuhkan
#semua codingan yang dilakukan, ada ketrangannya itu untuk apa
import numpy as np
import pandas as pd
#mau ngambil data mentah, data mentahnya ada didlm suatu folder
from pathlib import Path

#membaca data mentah
df = pd.read_csv(Path("data")/"cosmetics.csv", sep=",")

# 2. Catat baris dengan Rank == 0.0 sebelum diubah
zero_mask = df["Rank"] == 0
print(f"Jumlah baris dengan Rank == 0.0: {zero_mask.sum()}")

# Buat kolom penanda (opsional, berguna untuk melacak data asal)
df["is_unranked"] = zero_mask.astype(int)

# 3. Pilih salah satu metode perbaikan:
# Opsi A (Direkomendasikan): Ubah 0.0 menjadi NaN agar tidak membiaskan rata-rata/statistik
df.loc[zero_mask, "Rank"] = np.nan

# Opsi B (Alternatif): Jika ingin langsung mengisi dengan median Rank valid (4.3),
# hapus/komentari Opsi A di atas lalu aktifkan baris di bawah ini:
# rank_median = df.loc[df["Rank"] > 0, "Rank"].median()
# df.loc[zero_mask, "Rank"] = rank_median

# 4. Validasi hasil perbaikan
print("\nStatistik Rank setelah perbaikan:")
print(df["Rank"].describe())
print("Jumlah Rank == 0.0 tersisa:", (df["Rank"] == 0).sum())
print("Jumlah Rank di luar rentang [1.0, 5.0] (selain NaN):",
      df["Rank"].dropna().apply(lambda x: x < 1.0 or x > 5.0).sum())

#simpan hasil
df.to_csv(Path("data2")/"cosmetics_bersih_1.csv", index=False)
