# -*- coding: utf-8 -*-
"""v2.0.7.479 - Deneme portfoyu tablolarinin tanimi (deneme_portfoy.py ve db.init_db ortak kullanir).

BU DOSYA HICBIR SEY IMPORT ETMEZ: init_db her GitHub isinde calisir ve bazi islerde (ENAG Enflasyon Izleme) pandas
kurulu degildir. v2.0.7.477'de tanimlar pandas kullanan deneme_portfoy.py'deydi ve ENAG isi 25 Aralik'ta kirmizi bitti."""

TABLOLAR = ("deneme_durum", "deneme_gun", "deneme_islem", "deneme_sinyal")
SQL = ("""CREATE TABLE IF NOT EXISTS deneme_durum (
        ad TEXT PRIMARY KEY, durum TEXT NOT NULL, guncelleme TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)""",
       """CREATE TABLE IF NOT EXISTS deneme_gun (
        tarih DATE NOT NULL, ad TEXT NOT NULL, deger DOUBLE PRECISION NOT NULL, PRIMARY KEY (tarih, ad))""",
       """CREATE TABLE IF NOT EXISTS deneme_islem (
        id SERIAL PRIMARY KEY, portfoy TEXT NOT NULL, tarih DATE NOT NULL, islem TEXT NOT NULL, kategori TEXT NOT NULL,
        ticker TEXT NOT NULL, adet DOUBLE PRECISION NOT NULL, fiyat DOUBLE PRECISION NOT NULL,
        tutar DOUBLE PRECISION NOT NULL, masraf DOUBLE PRECISION NOT NULL, kar_zarar DOUBLE PRECISION, neden TEXT)""",
       """CREATE TABLE IF NOT EXISTS deneme_sinyal (
        donem TEXT PRIMARY KEY, sinyal_gunu DATE NOT NULL, liste TEXT NOT NULL, bilgi TEXT,
        uretim TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
