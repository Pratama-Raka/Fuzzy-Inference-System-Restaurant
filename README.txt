======================================================
  FIS MAMDANI - SISTEM PENILAIAN KELAYAKAN RESTORAN
======================================================

REQUIREMENT
-----------
Python 3.x
Library yang dibutuhkan:
  - pandas
  - numpy
  - matplotlib
  - openpyxl

Jika belum terinstall, jalankan perintah berikut di terminal:
  pip install pandas numpy matplotlib openpyxl

FORMAT FILE INPUT (restoran.xlsx)
----------------------------------
File Excel harus memiliki kolom berikut:
  - id Pelanggan  : ID unik restoran
  - Pelayanan     : nilai kualitas servis (0 - 100)
  - harga         : harga rata-rata menu (20000 - 55000)


CARA MENJALANKAN
----------------
1. Pastikan file restoran.xlsx berada di folder yang sama dengan main.py
2. Buka terminal / command prompt
3. Masuk ke folder program:
     cd path/ke/folder
4. Jalankan program:
     python main.py


OUTPUT
------
Program akan menghasilkan:
  1. Grafik membership function (tampil di layar + tersimpan sebagai membership_functions.png)
  2. File peringkat.xlsx berisi 5 restoran dengan skor kelayakan tertinggi
