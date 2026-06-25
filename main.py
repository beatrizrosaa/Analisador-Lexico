import sys
import os
from lexer import Lexer

def main():
    if len(sys.argv) < 2:
        print("Erro: Forneça o nome do arquivo fonte como parâmetro.")
        print("Uso: python main.py <NomeDoArquivo>")
        sys.exit(1)
    
    nome_base = sys.argv[1]
    
    if nome_base.endswith('.261'):
        nome_base = nome_base[:-4]
        
    arquivo_entrada = f"{nome_base}.261"
    
    if not os.path.exists(arquivo_entrada):
        print(f"Erro: O arquivo fonte '{arquivo_entrada}' não foi encontrado.")
        sys.exit(1)
     
    # CORREÇÃO: Lê de fato o conteúdo textual do arquivo para passar ao Lexer
    with open(arquivo_entrada, "r", encoding="utf-8") as f:
        codigo_fonte = f.read()
    
    lexer = Lexer()
    lexer.tokenize(codigo_fonte)

    print("[*] Análise concluída com sucesso!")

    relatorio_lex = lexer.generate_lex(arquivo_entrada)
    relatorio_tab = lexer.symtable.generate_tab(arquivo_entrada)

    nome_saida_lex = f"{nome_base}.LEX"
    nome_saida_tab = f"{nome_base}.TAB"

    with open(nome_saida_lex, "w", encoding="utf-8") as f:
        f.write(relatorio_lex)
    print(f"[+] Relatório Léxico gravado em: {nome_saida_lex}")

    with open(nome_saida_tab, "w", encoding="utf-8") as f:
        f.write(relatorio_tab)
    print(f"[+] Relatório da Tabela de Símbolos gravado em: {nome_saida_tab}")


if __name__ == "__main__":
    main()