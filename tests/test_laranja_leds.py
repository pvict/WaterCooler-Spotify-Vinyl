import colorsys
import unittest

from leds_openrgb import realcar


class LaranjaLedsTests(unittest.TestCase):
    def test_laranjas_saturados_mantem_matiz_alaranjado(self):
        for cor in ((232, 90, 24), (246, 98, 34), (190, 65, 16), (152, 68, 27)):
            with self.subTest(cor=cor):
                alvo = realcar(cor)
                matiz, saturacao, _ = colorsys.rgb_to_hsv(*(canal / 255 for canal in alvo))
                self.assertGreaterEqual(matiz * 360, 18)
                self.assertLessEqual(matiz * 360, 21)
                self.assertGreaterEqual(saturacao, 0.93)
                self.assertLessEqual(max(alvo), 120)

    def test_laranja_quente_ganha_um_pouco_de_vermelho(self):
        self.assertEqual(realcar((232, 90, 24)), (120, 41, 5))

    def test_vermelho_rosa_branco_e_azul_mantem_a_calibracao(self):
        for cor, esperado in (((250, 0, 1), (95, 4, 1)),
                              ((240, 100, 119), (255, 85, 132)),
                              ((255, 255, 255), (255, 255, 255)),
                              ((10, 20, 100), (11, 16, 110))):
            with self.subTest(cor=cor):
                self.assertEqual(realcar(cor), esperado)
