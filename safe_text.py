# -*- coding: utf-8 -*-
"""Validacao de texto para bloquear tags HTML/XML em dados recebidos.

Esta validacao e uma camada de defesa em profundidade. Ela nao substitui o
escape na saida (Jinja/Angular), que continua sendo a protecao principal
contra XSS. O objetivo aqui e impedir que conteudo com tags seja persistido
e alcance outros consumidores (frontend, exportacoes, PDF, integracoes).

Politica:
- Campos de nome/endereco/bairro: allowlist de caracteres comuns em nomes
  brasileiros (letras Unicode, numeros, espaco e pontuacao simples).
- Demais textos: rejeita tags HTML/XML e caracteres de controle, mas mantem
  pontuacao livre para nao quebrar cardapios, notas e descricoes.
"""
import json
import re

CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
HTML_TAG_RE = re.compile(r"<\s*/?\s*[a-zA-Z!?][^>]*>")

# Pontuacao aceita em nomes de escolas, enderecos, bairros e unidades especiais.
NAME_EXTRA_CHARS = frozenset(" .,'’/-()ºª&+_–—")


class ValidationError(ValueError):
    """Conteudo rejeitado pela validacao."""


def has_control_chars(value):
    return isinstance(value, str) and bool(CONTROL_CHARS_RE.search(value))


def has_html_tag(value):
    return isinstance(value, str) and bool(HTML_TAG_RE.search(value))


def contains_forbidden_markup(value):
    """Retorna True se houver tag HTML/XML ou caractere de controle."""
    if isinstance(value, str):
        return has_control_chars(value) or has_html_tag(value)
    if isinstance(value, dict):
        return any(
            contains_forbidden_markup(key) or contains_forbidden_markup(item)
            for key, item in value.items()
        )
    if isinstance(value, (list, tuple, set)):
        return any(contains_forbidden_markup(item) for item in value)
    return False


def is_valid_name(value):
    """Valida nomes/enderecos/bairros com allowlist de caracteres."""
    if not isinstance(value, str):
        return False
    if not value.strip() or not any(char.isalnum() for char in value):
        return False
    if "\r" in value or "\n" in value or "\t" in value:
        return False
    if contains_forbidden_markup(value):
        return False
    return all(
        char.isalnum() or char.isspace() or char in NAME_EXTRA_CHARS
        for char in value
    )


def validate_no_markup(value, path="payload"):
    """Valida recursivamente strings de um payload (dict/list/str)."""
    if isinstance(value, str):
        if has_control_chars(value):
            raise ValidationError(
                "{}: caractere de controle nao permitido".format(path)
            )
        if has_html_tag(value):
            raise ValidationError(
                "{}: tag HTML/XML nao permitida".format(path)
            )
    elif isinstance(value, dict):
        for key, item in value.items():
            item_path = "{}.{}".format(path, key)
            if isinstance(key, str) and (
                has_control_chars(key) or has_html_tag(key)
            ):
                raise ValidationError(
                    "{}: nome de campo com conteudo nao permitido".format(
                        path
                    )
                )
            validate_no_markup(item, item_path)
    elif isinstance(value, (list, tuple, set)):
        for index, item in enumerate(value):
            validate_no_markup(item, "{}[{}]".format(path, index))


def parse_json_if_possible(value):
    """Converte strings que sao JSON em estruturas para validacao recursiva."""
    if not isinstance(value, str):
        return value
    stripped = value.strip()
    if not stripped or stripped[0] not in "[{":
        return value
    try:
        return json.loads(stripped)
    except (TypeError, ValueError):
        return value
