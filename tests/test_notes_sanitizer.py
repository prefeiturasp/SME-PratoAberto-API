# -*- coding: utf-8 -*-
from notes_sanitizer import sanitize_notes


def test_preserva_formatacao_basica():
    html = '<p><strong>Importante</strong> e <em>urgente</em></p>'
    assert sanitize_notes(html) == html


def test_remove_script():
    sanitized = sanitize_notes('<p>Antes</p><script>alert(1)</script><p>Depois</p>')
    assert '<script' not in sanitized
    assert 'alert(1)' not in sanitized
    assert 'Antes' in sanitized
    assert 'Depois' in sanitized


def test_remove_eventos_de_tag_permitida():
    sanitized = sanitize_notes('<p onclick="alert(1)">Texto</p>')
    assert sanitized == '<p>Texto</p>'


def test_remove_eventos_de_imagem():
    sanitized = sanitize_notes('<img src="https://exemplo.com/foto.png" onerror="alert(1)">')
    assert 'onerror' not in sanitized
    assert 'src="https://exemplo.com/foto.png"' in sanitized


def test_remove_iframe():
    sanitized = sanitize_notes('<iframe src="https://exemplo.com"></iframe>')
    assert '<iframe' not in sanitized


def test_remove_javascript_em_link():
    sanitized = sanitize_notes('<a href="javascript:alert(1)">Clique</a>')
    assert 'javascript:' not in sanitized
    assert 'Clique' in sanitized


def test_preserva_link_http():
    html = '<a href="https://exemplo.com" title="Exemplo">Clique</a>'
    assert sanitize_notes(html) == html


def test_texto_nulo_vira_string_vazia():
    assert sanitize_notes(None) == ''
