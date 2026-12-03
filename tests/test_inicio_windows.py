from pathlib import Path
import unittest
from unittest.mock import patch

import inicio_windows
import interface

from controle_interface import validar


class InicioWindowsTests(unittest.TestCase):
    def test_escolha_de_inicio_independe_do_modo_atual(self):
        padrao = validar({"modo": "spotify"})
        self.assertEqual(padrao.get("modo_inicio"), "dinamico")
        escolhido = validar({"modo_inicio": "clipe"}, padrao)
        self.assertEqual(escolhido["modo_inicio"], "clipe")
        self.assertEqual(escolhido["modo"], "spotify")
        self.assertEqual(validar({"modo_inicio": "incorreto"}, escolhido)["modo_inicio"], "clipe")

    def test_registro_do_windows_usa_o_launcher_com_o_argumento_de_inicio(self):
        with patch.object(inicio_windows, "winreg") as registro, \
             patch.object(inicio_windows.sys, "executable", "C:/Pasta com espaço/python.exe"), \
             patch.object(Path, "is_file", return_value=True):
            inicio_windows.configurar_inicio_windows(True)
            registro.SetValueEx.assert_called_once()
            _, nome, _, tipo, comando = registro.SetValueEx.call_args.args
            self.assertEqual(nome, inicio_windows.NOME_ENTRADA)
            self.assertEqual(tipo, registro.REG_SZ)
            self.assertTrue(comando.startswith(f'"{Path("C:/Pasta com espaço/pythonw.exe")}" '))
            self.assertTrue(comando.endswith("iniciar_interface.pyw --inicio-windows"))
            registro.QueryValueEx.return_value = comando, tipo
            self.assertTrue(inicio_windows.inicio_windows_ativo())
            inicio_windows.configurar_inicio_windows(False)
            registro.DeleteValue.assert_called_once_with(
                registro.OpenKey.return_value.__enter__.return_value, nome)
            registro.QueryValueEx.side_effect = FileNotFoundError
            self.assertFalse(inicio_windows.inicio_windows_ativo())

    def test_abertura_com_o_windows_inicia_o_motor_no_modo_salvo(self):
        config = validar({"modo": "spotify", "modo_inicio": "clipe", "gaming": True})
        with patch.object(interface, "carregar", return_value=config), \
             patch.object(interface, "salvar"), \
             patch.object(interface.Motor, "iniciar") as iniciar:
            janela = interface.Janela(inicio_windows=True)
            try:
                janela.update_idletasks()
                iniciar.assert_called_once()
                configuracao_motor = iniciar.call_args.args[0]
                self.assertEqual(configuracao_motor["modo"], "clipe")
                self.assertFalse(configuracao_motor["gaming"])
            finally:
                janela.fechar()

    def test_painel_altera_a_inicializacao_sem_mudar_a_exibicao_atual(self):
        config = validar({"modo": "spotify"})
        with patch.object(interface, "carregar", return_value=config), \
             patch.object(interface, "salvar") as salvar, \
             patch.object(interface, "inicio_windows_ativo", side_effect=[False, False, True, True]), \
             patch.object(interface, "configurar_inicio_windows") as configurar, \
             patch.object(interface.Motor, "iniciar") as iniciar:
            janela = interface.Janela()
            try:
                janela.inicio_botao.comando()
                janela.update_idletasks()
                self.assertTrue(janela.inicio_painel.ativar.winfo_viewable())
                self.assertTrue(janela.inicio_painel.modos["dinamico"].selecionado)
                janela.inicio_painel.ativar.comando()
                configurar.assert_called_once_with(True)
                self.assertTrue(janela.inicio_painel.ativar.selecionado)
                janela.inicio_painel.modos["video"].comando()
                self.assertTrue(janela.inicio_painel.modos["video"].selecionado)
                self.assertEqual(salvar.call_args.args[0]["modo_inicio"], "video")
                self.assertEqual(janela.config_usuario["modo"], "spotify")
                iniciar.assert_not_called()
                janela.fundo_botao.comando()
                self.assertFalse(janela.inicio_painel_aberto)
                self.assertTrue(janela.fundo_painel_aberto)
            finally:
                janela.fechar()
