# -*- coding: utf-8 -*-
"""Sanitizacao das notas rich text exibidas no Prato Aberto.

As notas sao editoradas com um editor HTML, por isso precisam de uma allowlist
de tags/atributos. O objetivo e manter formatacao basica e remover scripts,
eventos e URLs perigosas.
"""
import re

import bleach

# Remove blocos script/style inteiros; o bleach cuida do restante da allowlist.
RAW_BLOCK_RE = re.compile(r'(?is)<(script|style)\b[^>]*>.*?</\1\s*>')

ALLOWED_TAGS = [
    'a',
    'b',
    'blockquote',
    'br',
    'div',
    'em',
    'h1',
    'h2',
    'h3',
    'h4',
    'h5',
    'h6',
    'hr',
    'i',
    'img',
    'li',
    'ol',
    'p',
    'pre',
    's',
    'strong',
    'sub',
    'sup',
    'u',
    'ul',
]

ALLOWED_ATTRIBUTES = {
    'a': ['href', 'title'],
    'img': ['src', 'alt', 'title', 'width', 'height'],
}

ALLOWED_PROTOCOLS = ['http', 'https', 'mailto']


def sanitize_notes(value):
    """Retorna o HTML das notas restrito a uma allowlist segura."""
    if value is None:
        return ''
    if not isinstance(value, str):
        value = str(value)
    value = RAW_BLOCK_RE.sub('', value)
    return bleach.clean(
        value,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        protocols=ALLOWED_PROTOCOLS,
        strip=True,
        strip_comments=True,
    )
