import json
import os

API_KEY = os.environ.setdefault('API_KEY', 'test-api-key')
AUTH_HEADERS = {'key': API_KEY}


class TestEditor:

    def test_get_cardapios_editor(self, client):
        res = client.get('/editor/cardapios', headers=AUTH_HEADERS)
        assert res.status_code == 200

    def test_get_escolas_editor(self, client):
        res = client.get('/v2/editor/escolas', headers=AUTH_HEADERS)
        assert res.status_code == 200

    def test_post_escolas_editor(self, client):
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'key': API_KEY,
        }
        data = {
                "nome": "EMEI PAULO CAMILHIER FLORENCANO - (TERCEI.)",
                "telefone": "(11)25578348",
                "idades": ["Z - UNIDADES SEM FAIXA"],
                "endereco": "R. FELICIANO DE MENDONCA, 502",
                "lon": -46.398452, "lat": -23.553905,
                "tipo_atendimento": "TERCEIRIZADA",
                "status": "inativo",
                "edital": "EDITAL 78/2016",
                "agrupamento": "EDITAL 78/2016",
                "_id": 86,
                "tipo_unidade": "EMEI",
                "agrupamento_regiao": 2,
                "bairro": "GUAIANASES",
                "refeicoes": ["L5 - LANCHE 5 HORAS", "R1 - REFEICAO 1"]
                }

        url = '/editor/escola/86'

        res = client.post(url, data=json.dumps(data), headers=headers)

        assert res.status_code == 200


    def test_post_invalido_escolas_editor(self, client):
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'key': API_KEY,
        }
        data = '{"name": '

        url = '/editor/escola/86'

        res = client.post(url, data=data, headers=headers)

        assert res.status_code == 400

    def test_post_escola_com_tag(self, client):
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'key': API_KEY,
        }
        data = {
            "nome": "<script>alert(1)</script>",
            "endereco": "R. FELICIANO DE MENDONCA, 502",
            "bairro": "GUAIANASES",
        }

        res = client.post(
            '/editor/escola/86', data=json.dumps(data), headers=headers)

        assert res.status_code == 400

    def test_post_unidade_especial_com_tag(self, client):
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'key': API_KEY,
        }
        data = {"nome": "<img src=x onerror=alert(1)>"}

        res = client.post(
            '/editor/unidade_especial/', data=json.dumps(data), headers=headers)

        assert res.status_code == 400

    def test_post_escola_com_caractere_invalido(self, client):
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'key': API_KEY,
        }
        data = {"nome": 'ESCOLA "COM ASPAS"', "endereco": "RUA A", "bairro": "CENTRO"}

        res = client.post(
            '/editor/escola/86', data=json.dumps(data), headers=headers)

        assert res.status_code == 400
