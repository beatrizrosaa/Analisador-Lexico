#!/usr/bin/env python3
# =============================================================================
# main.py  —  Ponto de entrada  |  Compilador BobEnzo2026-1  (Etapa LEX)
# Equipe EQ04 — SENAI Cimatec  |  Compiladores 2026-1
# =============================================================================
#
# Uso:
#   python main.py <arquivo.261>
#
# Saídas geradas no mesmo diretório do arquivo-fonte:
#   <arquivo>.lex  — relatório de tokens (Analisador Léxico)
#   <arquivo>.tab  — relatório de símbolos (Tabela de Símbolos)
# =============================================================================

import sys
import os

from symtable import SymbolTable
from lexer    import Lexer, LexerError


# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------
EXTENSAO_FONTE   = ".261"
EXTENSAO_LEX     = ".lex"
EXTENSAO_TAB     = ".tab"
VERSAO_COMPILADOR = "BobEnzo2026-1  |  Etapa 6 — LEX  |  EQ04"


# ---------------------------------------------------------------------------
# Utilitários de I/O
# ---------------------------------------------------------------------------

def _cabecalho():
    print("=" * 60)
    print(f"  Compilador {VERSAO_COMPILADOR}")
    print("=" * 60)


def _ler_fonte(caminho: str) -> str:
    """Lê o arquivo-fonte e retorna seu conteúdo como string."""
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"[ERRO] Arquivo nao encontrado: '{caminho}'")
        sys.exit(1)
    except PermissionError:
        print(f"[ERRO] Sem permissao para ler: '{caminho}'")
        sys.exit(1)


def _salvar(caminho: str, conteudo: str):
    """Grava 'conteudo' em 'caminho'."""
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    print(f"  Gerado : {caminho}")


# ---------------------------------------------------------------------------
# Fluxo principal
# ---------------------------------------------------------------------------

def compilar(caminho_fonte: str):
    """
    Executa a etapa LEX sobre 'caminho_fonte':
      1. Lê o arquivo .261
      2. Aplica o analisador léxico (filtro 1º nível + tokenização)
      3. Grava o relatório .LEX
      4. Grava o relatório .TAB
    """
    # ── Validar extensão ─────────────────────────────────────────────── #
    if not caminho_fonte.lower().endswith(EXTENSAO_FONTE):
        print(f"[AVISO] O arquivo '{caminho_fonte}' nao possui "
              f"extensao '{EXTENSAO_FONTE}'. Continuando mesmo assim.")

    nome_base  = os.path.splitext(caminho_fonte)[0]
    nome_arq   = os.path.basename(caminho_fonte)

    # ── Ler fonte ────────────────────────────────────────────────────── #
    print(f"\n  Lendo fonte : {caminho_fonte}")
    codigo = _ler_fonte(caminho_fonte)

    # ── Análise léxica ───────────────────────────────────────────────── #
    symtable = SymbolTable()
    lexer    = Lexer(codigo, symtable)

    print("  Executando analise lexica...")
    tokens, erros = lexer.tokenize()

    # ── Relatórios ───────────────────────────────────────────────────── #
    caminho_lex = nome_base + EXTENSAO_LEX
    caminho_tab = nome_base + EXTENSAO_TAB

    _salvar(caminho_lex, lexer.generate_lex(nome_arq))
    _salvar(caminho_tab, symtable.generate_tab(nome_arq))

    # ── Sumário no console ───────────────────────────────────────────── #
    print()
    print(f"  Tokens reconhecidos : {len(tokens)}")
    print(f"  Identificadores     : {len(symtable.symbols())}")
    print(f"  Erros lexicos       : {len(erros)}")

    if erros:
        print()
        print("  [ERROS ENCONTRADOS]")
        for e in erros:
            print(f"    {e}")
        print()
        print("  Compilacao encerrada com erros lexicos.")
        sys.exit(1)
    else:
        print()
        print("  Analise lexica concluida sem erros.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    _cabecalho()

    if len(sys.argv) != 2:
        print(f"\n  Uso: python main.py <arquivo{EXTENSAO_FONTE}>")
        print(f"\n  Exemplo:")
        print(f"    python main.py programa.261")
        print()
        sys.exit(1)

    compilar(sys.argv[1])
    print()


if __name__ == "__main__":
    main()
