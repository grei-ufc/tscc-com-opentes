#!/usr/bin/env bash
# Abre a documentação em http://127.0.0.1:8000 — funciona de qualquer pasta.
cd "$(dirname "$0")" && uv run mkdocs serve "$@"
