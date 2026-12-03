import io
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

import tela_completa as tela
from controle_interface import PADRAO
from leds_lotus import LotusLantern
from leds_openrgb import cores_alvo


class CorCapaTests(unittest.TestCase):
    def test_cinza_escuro_dominante_define_branco_no_anel_e_na_iluminacao(self):
        imagem = Image.new("RGB", (128, 128), (48, 50, 52))
        imagem.paste((0, 0, 0), (0, 0, 48, 128))
        imagem.paste((160, 160, 160), (96, 0, 128, 128))
        imagem.putpixel((100, 100), (220, 30, 55))
        dados = io.BytesIO()
        imagem.save(dados, format="PNG")
        capa, cor_media, cor_viva = tela.preparar_capa(dados.getvalue())
        estado = dict(musica=("Faixa", "Artista"), capa=capa, cor_capa=cor_media,
                      cor_viva=cor_viva, pos=50, dur=100, modo_exibicao="spotify")
        config = dict(PADRAO)
        zonas = [(nome, None, SimpleNamespace(leds=[0]))
                 for nome in ("Addressable Header", "PCH", "IO Cover")]

        alvo = cores_alvo(estado, 50, zonas, {}, config)
        self.assertEqual(alvo, {nome: [(127, 127, 127)] for nome, _, _ in zonas})
        fita = LotusLantern(SimpleNamespace(config=config), estado, lambda _: 50, None, lambda _: None)
        for modo in ("musica", "dinamico"):
            with self.subTest(modo=modo):
                self.assertEqual(fita._cor_alvo(config=dict(config, lotus_modo=modo)), (127, 127, 127))

        raio = tela.TAM_CAPA // 2 + 18
        with patch.object(tela, "_prog_suave", None, create=True):
            quadro = tela.renderizar(estado)
        self.assertEqual(quadro.getpixel((240 + raio - 1, 240)), (255, 255, 255, 255))
        self.assertEqual(quadro.getpixel((240 - raio + 1, 240)), (255, 255, 255, 35))

    def test_fundo_preto_usa_a_cor_secundaria_nos_leds_e_no_anel(self):
        imagem = Image.new("RGB", (128, 128))
        imagem.paste((150, 22, 20), (0, 0, 8, 128))
        imagem.paste((210, 18, 26), (16, 0, 24, 128))
        imagem.paste((25, 60, 255), (30, 0, 40, 128))
        dados = io.BytesIO()
        imagem.save(dados, format="PNG")
        capa, cor_media, cor_viva = tela.preparar_capa(dados.getvalue())
        self.assertGreater(cor_viva[0], 3 * max(cor_viva[1:3]))
        estado = dict(musica=("Faixa", "Artista"), capa=capa, cor_capa=cor_media,
                      cor_viva=cor_viva, pos=50, dur=100, modo_exibicao="spotify")
        config = dict(PADRAO, lotus_modo="dinamico")
        zonas = [("Addressable Header", None, SimpleNamespace(leds=[0]))]
        cor_pc = cores_alvo(estado, 100, zonas, {}, config)["Addressable Header"][0]
        self.assertGreater(cor_pc[0], 3 * max(cor_pc[1:]))
        fita = LotusLantern(SimpleNamespace(config=config), estado, lambda _: 100, None, lambda _: None)
        self.assertEqual(fita._cor_alvo(), cor_pc)

        raio = tela.TAM_CAPA // 2 + 18
        with patch.object(tela, "_prog_suave", None, create=True):
            quadro = tela.renderizar(estado)
        self.assertEqual(quadro.getpixel((240 + raio - 1, 240)), cor_viva)

    def test_cor_secundaria_pode_ser_escura(self):
        capa = Image.new("RGB", (64, 64))
        capa.paste((27, 58, 33), (10, 10, 30, 30))
        fallback = (0, 0, 0, 255)
        self.assertEqual(tela.cor_viva_da_capa(capa, fallback), (27, 58, 33, 255))

    def test_paleta_conserva_cores_escuras_saturadas_e_cinza_claro(self):
        for cor in ((5, 15, 55), (70, 8, 22), (140, 140, 140)):
            with self.subTest(cor=cor):
                fallback = (*cor, 255)
                capa = Image.new("RGB", (64, 64), cor)
                self.assertEqual(tela.cor_viva_da_capa(capa, fallback), fallback)
