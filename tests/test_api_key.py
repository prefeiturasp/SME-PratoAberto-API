# -*- coding: utf-8 -*-
import json

import api


def test_rotas_internas_do_editor_exigem_api_key():
    assert api.editor_endpoint_requer_api_key('/editor/escola/86', 'POST')
    assert api.editor_endpoint_requer_api_key('/editor/cardapios', 'GET')
    assert api.editor_endpoint_requer_api_key('/editor/cardapios', 'POST')
    assert api.editor_endpoint_requer_api_key('/editor/unidades_especiais', 'GET')
    assert api.editor_endpoint_requer_api_key('/editor/vigencias_tipo_alimentacao', 'GET')
    assert api.editor_endpoint_requer_api_key('/editor/remove-cardapio', 'POST')
    assert api.editor_endpoint_requer_api_key('/editor/editar_notas', 'POST')
    assert api.editor_endpoint_requer_api_key('/v2/editor/escolas', 'GET')
    assert api.editor_endpoint_requer_api_key('/migrar_historico_editais', 'GET')
    assert api.editor_endpoint_requer_api_key('/ajuste-datas-cardapios', 'GET')


def test_rotas_publicas_nao_exigem_api_key():
    assert not api.editor_endpoint_requer_api_key('/escolas', 'GET')
    assert not api.editor_endpoint_requer_api_key('/escola/1', 'GET')
    assert not api.editor_endpoint_requer_api_key('/cardapios', 'GET')
    assert not api.editor_endpoint_requer_api_key('/cardapio-pdf', 'GET')
    assert not api.editor_endpoint_requer_api_key('/editor/editar_notas', 'GET')


def test_api_key_valida_com_header_correto(monkeypatch):
    monkeypatch.setattr(api, 'API_KEY', 'segredo')
    with api.app.test_request_context(
            '/editor/escola/1', headers={'key': 'segredo'}):
        assert api.api_key_valida()


def test_api_key_invalida_ou_ausente(monkeypatch):
    monkeypatch.setattr(api, 'API_KEY', 'segredo')
    with api.app.test_request_context('/editor/escola/1'):
        assert not api.api_key_valida()
    with api.app.test_request_context(
            '/editor/escola/1', headers={'key': 'errado'}):
        assert not api.api_key_valida()


def test_api_key_nao_configurada_falha_fechado(monkeypatch, client):
    monkeypatch.setattr(api, 'API_KEY', None)
    response = client.get('/editor/unidades_especiais')
    assert response.status_code == 401


def test_rota_de_editor_sem_header_retorna_401(monkeypatch, client):
    monkeypatch.setattr(api, 'API_KEY', 'segredo')
    response = client.post(
        '/editor/escola/86',
        data=json.dumps({'nome': 'ESCOLA TESTE'}),
        headers={'Content-Type': 'application/json'},
    )
    assert response.status_code == 401
