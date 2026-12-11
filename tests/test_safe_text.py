# -*- coding: utf-8 -*-
import unittest

from safe_text import (ValidationError, contains_forbidden_markup,
                       has_html_tag, is_valid_name, parse_json_if_possible,
                       validate_no_markup)


class TestSafeText(unittest.TestCase):

    def test_aceita_nomes_reais(self):
        nomes = [
            "EMEF PROF. JOÃO SOUZA FERRAZ - (MIST)",
            "E.M.E.F. PROF.ª MARIA D'ÁVILA",
            "CEU POLO BUTANTÃ",
            "R. SÃO JOÃO, 123 - BLOCO B",
            "JD. PALMARES",
            "S/N",
            "EMEI PAULO CAMILHIER FLORENCANO - (TERCEI.)",
            "CEMEI VILA SÔNIA & CIA",
            "UE_TESTE_2026",
        ]
        for nome in nomes:
            self.assertTrue(is_valid_name(nome), nome)

    def test_rejeita_tags_em_nomes(self):
        nomes = [
            "<script>alert(1)</script>",
            "ESCOLA <b>BONITA</b>",
            "<img src=x onerror=alert(1)>",
            "<svg/onload=alert(1)>",
            "ESCOLA < script >alert(1)</ script >",
        ]
        for nome in nomes:
            self.assertFalse(is_valid_name(nome), nome)

    def test_rejeita_caracteres_perigosos_em_nomes(self):
        nomes = [
            'ESCOLA "QUOTED"',
            "ESCOLA = 1",
            "ESCOLA\nQUEBRADA",
            "ESCOLA\x00",
            "ESCOLA;DROP",
        ]
        for nome in nomes:
            self.assertFalse(is_valid_name(nome), nome)

    def test_rejeita_nome_vazio_ou_so_pontuacao(self):
        for nome in ["", "   ", "...", "-/-"]:
            self.assertFalse(is_valid_name(nome), nome)

    def test_detecta_tag_html(self):
        self.assertTrue(has_html_tag("<script>alert(1)</script>"))
        self.assertTrue(has_html_tag("< script >alert(1)</ script >"))
        self.assertTrue(has_html_tag("<img src=x onerror=alert(1)>"))
        self.assertFalse(has_html_tag("cardápio < 5g"))
        self.assertFalse(has_html_tag("E.M.E.F. PROF. JOÃO"))

    def test_contains_forbidden_markup_em_estrutura(self):
        payload = {
            "nome": "ESCOLA OK",
            "cardapio": {"segunda": ["Arroz", "<script>alert(1)</script>"]},
        }
        self.assertTrue(contains_forbidden_markup(payload))

    def test_validate_no_markup_aceita_payload_normal(self):
        payload = {
            "nome": "EMEF PROF. JOÃO",
            "idade": ["D - 0 A 5 MESES"],
            "lat": -23.5,
            "lon": -46.6,
        }
        validate_no_markup(payload)

    def test_validate_no_markup_rejeita_tag_aninhada(self):
        payload = {"cardapio": {"segunda": ["<b>Arroz</b>"]}}
        with self.assertRaises(ValidationError):
            validate_no_markup(payload)

    def test_parse_json_if_possible(self):
        self.assertEqual(
            parse_json_if_possible('{"nome": "ESCOLA"}'),
            {"nome": "ESCOLA"}
        )
        self.assertEqual(
            parse_json_if_possible('["a", "b"]'),
            ["a", "b"]
        )
        self.assertEqual(parse_json_if_possible("texto"), "texto")
        self.assertEqual(parse_json_if_possible("{invalido"), "{invalido")


if __name__ == "__main__":
    unittest.main()
