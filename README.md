# Analisador Lexico - BobEnzo2026-1

Static Checker lexico para a linguagem BobEnzo2026-1. O programa le um arquivo-fonte `.261`, gera o relatorio de tokens `.LEX` e a tabela de simbolos `.TAB`.

## Como executar

```bash
python main.py <NomeDoArquivo>
python main.py <NomeDoArquivo>.261
```

A extensao `.261` pode ser omitida. Quando um caminho e informado, os relatorios sao gravados no mesmo caminho base:

```bash
python main.py pasta/Teste
```

gera:

```text
pasta/Teste.LEX
pasta/Teste.TAB
```

## Arquivos

```text
main.py      entrada do programa e geracao dos relatorios
lexer.py     InputBuffer, Token e reconhecimento lexico
symtable.py  tabela de simbolos
```

## Regras implementadas

- A linguagem e case-insensitive; lexemas internos sao normalizados para maiusculas.
- Comentarios `//` e `/* ... */` sao descartados sem gerar token.
- Caracteres invalidos sao filtrados sem gerar erro e sem funcionar como delimitador de atomos.
- Atomos sao truncados para 30 caracteres no token e na tabela, mantendo os tamanhos antes/depois da truncagem.
- `PROGRAM nome` registra `nome` como `C03`.
- `FUNCTYPE tipo : nome` registra `nome` como `C02`.
- Demais identificadores sao `C01`.
- Declaracoes `VARTYPE tipo : x, y` inferem `TipoSimb` quando possivel.
- Declaracoes `VARTYPE tipo [] : v[10]` inferem tipo de vetor quando possivel.
- A tabela registra identificadores `C01`, `C02` e `C03`, com chave por `(codigo, lexema)`.

## Codigos principais

Palavras reservadas:

```text
BOOLEAN A01  BREAK A02  CHARACTER A03  DECLARATIONS A04
ELSE A05  ENDDECLARATIONS A06  ENDFUNCTION A07  ENDFUNCTIONS A08
ENDIF A09  ENDPROGRAM A10  ENDWHILE A11  FALSE A12
FUNCTIONS A13  FUNCTYPE A14  IF A15  INTEGER A16
PARAMTYPE A17  PRINT A18  PROGRAM A19  REAL A20
RETURN A21  STRING A22  TRUE A23  VARTYPE A24
VOID A25  WHILE A26
```

Simbolos reservados:

```text
; B01    , B02    : B03    := B04   ? B05
( B06    ) B07    [ B08    ] B09    { B10    } B11
+ B12    - B13    * B14    / B15    % B16
== B17   != B18   # B18    < B19    <= B20   > B21   >= B22
```

Identificadores e constantes:

```text
variable C01       functionName C02   programName C03
stringConst C04    charConst C05      intConst C06      realConst C07
```

## Testes manuais obrigatorios

Crie um arquivo `.261` com cada entrada abaixo e execute `python main.py <nome>`.

Teste 1:

```text
var1 var2 var3
var1 var1 var1
var2 var2 var1
; := [ real
```

Esperado: `VAR1`, `VAR2`, `VAR3` como `C01`; `;` como `B01`; `:=` como `B04`; `[` como `B08`; `REAL` como `A20`.

Teste 2:

```text
program meuPrograma
declarations
varType integer: x, y
endDeclarations
endProgram
```

Esperado: `PROGRAM A19`, `MEUPROGRAMA C03`, `VARTYPE A24`, `INTEGER A16`, `X/Y C01` com `TipoSimb IN`.

Teste 3:

```text
funcType integer: soma(?)
return 10
endFunction
```

Esperado: `FUNCTYPE A14`, `INTEGER A16`, `SOMA C02`, `? B05`, `RETURN A21`, `10 C06`, `ENDFUNCTION A07`.

Teste 4:

```text
va@r1
```

Esperado: um unico token `VAR1 C01`, sem erro lexico para `@`.

Teste 5:

```text
123
123.45
123.45e10
123.45e-10
123.45e+10
```

Esperado: `123 C06`; os demais como `C07`.

Teste 6:

```text
"ABC 123 $_."
'A'
```

Esperado: string como `C04`; char como `C05`.

## Formato dos relatorios

Os arquivos `.LEX` e `.TAB` seguem o formato de relatorio exigido para a entrega.
Ambos iniciam com o cabecalho da equipe, a lista de componentes, o titulo do
relatorio e o nome do texto fonte analisado.

Cabecalho comum:

```text
Codigo da Equipe: EQ04

Componentes:
Atila Bezerra Almeida; 0atila.brz0@gmail.com; +55 71 99103-2377
Beatriz Rosa de Almeida; beatriz.almeida@aln.senaicimatec.edu.br; 55 71 98898-8992
Guilherme Gradin Costa; guilherme.c@aln.senaicimatec.edu.br; +55 71 99104-6059
Uriel Henrique Ribeiro Oliveira; uriel.oliveira@ba.estudante.senai.br; +55 71 99184-1382
```

### Relatorio `.LEX`

O `.LEX` registra todos os atomos reconhecidos, na mesma ordem em que aparecem
no arquivo `.261`.

Estrutura:

```text
Codigo da Equipe: EQ04

Componentes:
<nome>; <email>; <telefone>

RELATORIO DA ANALISE LEXICA.
Texto fonte analisado: <arquivo-fonte>.261

Lexeme: <lexema>, Codigo: <codigo>, indiceTabSimb: <indice-ou->, Linha: <linha>.
...

Total de tokens reconhecidos : <quantidade>
Total de erros lexicos       : <quantidade>
----------------------------------------------------------------
```

Exemplo de linhas de token:

```text
Lexeme: VAR1, Codigo: C01, indiceTabSimb: 1, Linha: 1.
Lexeme: ;, Codigo: B01, indiceTabSimb: -, Linha: 4.
```

Quando houver erros ou avisos lexicos, eles sao listados antes dos totais:

```text
----------------------------------------------------------------
  ERROS / AVISOS LEXICOS (<quantidade>):
    Erro na linha <linha>: <descricao>.
----------------------------------------------------------------
```

### Relatorio `.TAB`

O `.TAB` registra a situacao final da tabela de simbolos. Sao inseridos os
identificadores `C01`, `C02` e `C03`; constantes, palavras reservadas e simbolos
reservados aparecem no `.LEX` com `indiceTabSimb: -`.

Estrutura:

```text
Codigo da Equipe: EQ04

Componentes:
<nome>; <email>; <telefone>

RELATORIO DA TABELA DE SIMBOLOS.
Texto fonte analisado: <arquivo-fonte>.261

Entrada: <indice>, Codigo: <codigo>, Lexeme: <lexema>,
QtdCharsAntesTrunc: <quantidade>, QtdCharDepoisTrunc: <quantidade>,
TipoSimb: <tipo-ou->, Linhas: (<linhas>).
----------------------------------------------------------------

Total de identificadores distintos : <quantidade>
Total de ocorrencias registradas   : <quantidade>
Palavras reservadas da linguagem   : 48
----------------------------------------------------------------
```

Exemplo de entrada na tabela:

```text
Entrada: 1, Codigo: C01, Lexeme: VAR1,
QtdCharsAntesTrunc: 4, QtdCharDepoisTrunc: 4,
TipoSimb: -, Linhas: (1, 2, 3).
```

Observacoes:

- `Entrada` e o indice do simbolo na tabela.
- `QtdCharsAntesTrunc` e o tamanho original do atomo reconhecido.
- `QtdCharDepoisTrunc` e o tamanho depois do limite de 30 caracteres.
- `TipoSimb` usa `-` quando o tipo nao foi inferido.
- `Linhas` guarda ate cinco linhas de ocorrencia do mesmo simbolo.
