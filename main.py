"""Executa o analisador léxico BobEnzo e gera os relatórios .LEX e .TAB."""

import sys
import os
from lexer import Lexer

def main():
    """Valida o arquivo de entrada, executa o lexer e grava os relatórios."""

    if len(sys.argv) < 2:
        print("Erro: forneça o nome do arquivo fonte como parâmetro.")
        print("Uso:  python main.py <NomeDoArquivo>")
        sys.exit(1)

    nome_base = sys.argv[1]
    if nome_base.endswith(".261"):
        nome_base = nome_base[:-4]

    arquivo_entrada = f"{nome_base}.261"

    if not os.path.exists(arquivo_entrada):
        print(f"Erro: arquivo fonte '{arquivo_entrada}' não encontrado.")
        sys.exit(1)


    lexer = Lexer()
    lexer.tokenize(arquivo_entrada)

    print("[*] Análise léxica concluída.")
    if lexer.errors:
        print(f"[!] {len(lexer.errors)} erro(s)/aviso(s) léxico(s) detectado(s).")


    relatorio_lex = lexer.generate_lex(arquivo_entrada)
    relatorio_tab = lexer.symtable.generate_tab(arquivo_entrada)

    nome_lex = f"{nome_base}.LEX"
    nome_tab = f"{nome_base}.TAB"

    with open(nome_lex, "w", encoding="utf-8") as f:
        f.write(relatorio_lex)
    print(f"[+] Relatório léxico gravado em : {nome_lex}")

    with open(nome_tab, "w", encoding="utf-8") as f:
        f.write(relatorio_tab)
    print(f"[+] Tabela de símbolos gravada em: {nome_tab}")


if __name__ == "__main__":
    main()
