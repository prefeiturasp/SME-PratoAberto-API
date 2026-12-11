# -*- coding: utf-8 -*-
import json
import os

import pytest

import api

API_KEY = os.environ.setdefault('API_KEY', 'test-api-key')
AUTH_HEADERS = {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'key': API_KEY,
}


def test_filter_remove_campos_fora_da_allowlist():
    payload = {
        'nome': 'ESCOLA TESTE',
        'status': 'ativo',
        '_id': 123,
        'campo_invasor': 'x',
    }
    filtered = api.filter_payload_fields(
        payload, api.SCHOOL_ALLOWED_FIELDS)
    assert filtered == {'nome': 'ESCOLA TESTE', 'status': 'ativo'}


def test_filter_rejeita_payload_que_nao_e_objeto():
    with pytest.raises(api.ValidationError):
        api.filter_payload_fields([], api.SCHOOL_ALLOWED_FIELDS)


def test_allowlist_de_historico_remove_campos_desconhecidos():
    item = {
        '_id': 123,
        'nome': 'ESCOLA HISTORICA',
        'campo_invasor': 'x',
    }
    filtered = api.filter_payload_fields(
        item, api.SCHOOL_HISTORY_ALLOWED_FIELDS)
    assert filtered == {'_id': 123, 'nome': 'ESCOLA HISTORICA'}


def test_allowlist_de_cardapio():
    item = {
        '_id': 'abc',
        'cardapio': {'Almoço': ['Arroz']},
        'status': 'SALVO',
        'campo_invasor': 'x',
    }
    filtered = api.filter_payload_fields(
        item, api.CARDAPIO_ALLOWED_FIELDS)
    assert filtered == {
        'cardapio': {'Almoço': ['Arroz']},
        'status': 'SALVO',
    }


def test_post_escola_nao_persiste_campo_fora_da_allowlist(client):
    escola_id = 999999
    payload = {
        '_id': escola_id,
        'nome': 'ESCOLA WHITELIST',
        'status': 'ativo',
        'campo_invasor': 'nao deve ser salvo',
    }
    try:
        response = client.post(
            '/editor/escola/{}'.format(escola_id),
            data=json.dumps(payload),
            headers=AUTH_HEADERS,
        )
        assert response.status_code == 200

        escola = api.db.escolas.find_one({'_id': escola_id})
        assert escola is not None
        assert escola['nome'] == 'ESCOLA WHITELIST'
        assert 'campo_invasor' not in escola
    finally:
        api.db.escolas.delete_one({'_id': escola_id})
        api.db.escolas_editais.delete_many({'escola': escola_id})
