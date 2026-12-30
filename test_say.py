# SPDX-License-Identifier: GPL-3.0-only
import datetime
import unittest

import say

ILK = datetime.date(2027, 1, 1)


def ilerlet(gecmis, gunluk, gun):
    onceki = gecmis[-1]["toplam"] if gecmis else {"aktif": 0, "indirme": 0}
    toplam = {a: onceki[a] + gunluk[i] for i, a in enumerate(say.ALANLAR)}
    return say.gun_ekle(gecmis, toplam, ILK + datetime.timedelta(days=gun))


class SayacTesti(unittest.TestCase):
    def kur(self, gun=20):
        gecmis = []
        for i in range(gun):
            self.assertEqual(ilerlet(gecmis, (40, 5), i), [])
        return gecmis

    def test_isinmada_gizli_sonra_gorunur(self):
        self.assertIsNone(say.ozet(self.kur(14))["aktif"])
        self.assertEqual(say.ozet(self.kur(20)), {"gun": "2027-01-19", "aktif": 40, "indirme": 95})

    def test_sisirme_yazilmaz_ve_toplami_bozmaz(self):
        g = self.kur()
        self.assertEqual(ilerlet(g, (5000, 1000), 20), ["aktif", "indirme"])
        self.assertEqual(say.ozet(g), {"gun": "2027-01-19", "aktif": 40, "indirme": 95})
        self.assertEqual(ilerlet(g, (42, 6), 21), [])
        self.assertEqual(say.ozet(g), {"gun": "2027-01-21", "aktif": 42, "indirme": 101})

    def test_gercek_patlama_ucuncu_gun_sayilir(self):
        g = self.kur()
        self.assertEqual(ilerlet(g, (5000, 1000), 20), ["aktif", "indirme"])
        self.assertEqual(ilerlet(g, (6000, 1200), 21), ["aktif", "indirme"])
        self.assertIn("6000 (bekliyor)", say.tablo(g))
        self.assertEqual(ilerlet(g, (7000, 1500), 22), [])
        self.assertEqual(say.ozet(g), {"gun": "2027-01-22", "aktif": 7000, "indirme": 95 + 3700})
        self.assertEqual(ilerlet(g, (7500, 1600), 23), [])

    def test_iki_gunluk_sisirme_sayilmaz(self):
        g = self.kur()
        ilerlet(g, (5000, 1000), 20)
        ilerlet(g, (5000, 1000), 21)
        ilerlet(g, (41, 5), 22)
        self.assertEqual((say.ozet(g)["aktif"], say.ozet(g)["indirme"]), (41, 100))

    def test_karar(self):
        for karar, aktif, indirme in (("gercek", 5000, 1095), ("sahte", 40, 95)):
            g = self.kur()
            ilerlet(g, (5000, 1000), 20)
            say.karar_ver(g, karar)
            self.assertEqual((say.ozet(g)["aktif"], say.ozet(g)["indirme"]), (aktif, indirme))

    def test_ayni_gun_iki_kez_sayilmaz(self):
        g = self.kur()
        ilerlet(g, (10, 10), 19)
        self.assertEqual(len(g), 20)

    def test_kacan_gun_bolunur_ve_sifirlanan_sayac(self):
        g = self.kur()
        ilerlet(g, (80, 10), 21)
        self.assertEqual((g[-1]["aktif"], g[-1]["indirme"]), (40, 10))
        say.gun_ekle(g, {"aktif": 7, "indirme": 2}, ILK + datetime.timedelta(days=22))
        self.assertEqual((g[-1]["aktif"], g[-1]["indirme"]), (7, 2))


if __name__ == "__main__":
    unittest.main()
