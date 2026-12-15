# -*- coding: utf-8 -*-
import os

import api

API_KEY = os.environ.setdefault('API_KEY', 'test-api-key')
AUTH_HEADERS = {'key': API_KEY}


def test_regex_from_text_escapa_metacaracteres():
    assert api.regex_from_text('.*') == r'\.\*'
    assert api.regex_from_text('PROF JOAO') == r'PROF.*JOAO'


def test_valid_query_date():
    assert api._valid_query_date('20261211')
    assert not api._valid_query_date('2026-12-11')
    assert not api._valid_query_date('20261301')
    assert not api._valid_query_date('202612')


def test_query_limit_invalido_retorna_400(client):
    response = client.get('/escolas?limit=abc')
    assert response.status_code == 400


def test_query_page_negativa_retorna_400(client):
    response = client.get('/escolas?page=-1')
    assert response.status_code == 400


def test_query_limit_muito_grande_retorna_400(client):
    response = client.get('/escolas?limit=999999')
    assert response.status_code == 400


def test_query_data_invalida_retorna_400(client):
    response = client.get('/escolas?data_inicial=2026-12-11')
    assert response.status_code == 400


def test_query_data_inexistente_retorna_400(client):
    response = client.get('/escolas?data_inicial=20261301')
    assert response.status_code == 400


def test_query_texto_muito_longo_retorna_400(client):
    response = client.get('/escolas?nome=' + ('a' * 201))
    assert response.status_code == 400


def test_query_unidade_invalida_retorna_400(client):
    response = client.get(
        '/editor/cardapios-unidade-especial/?unidade=abc',
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 400
