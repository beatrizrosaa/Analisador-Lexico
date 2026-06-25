----------------------------------------------------------------------
  Analisador Lexico — BobEnzo2026-1             EQ04
  Arquivo: bobenzo.261
----------------------------------------------------------------------
  Linha  Coluna  Classe                Lexema
----------------------------------------------------------------------
      3       1  A01                   PROGRAM
      3       9  C01                   TESTE
      5       1  A02                   DECLARATIONS
      6       5  A13                   VARTYPE
      6      13  A30                   INTEGER
      6      21  B04                   :
      6      23  C01                   VALOR1
      6      30  B01                   ;
      7       5  A13                   VARTYPE
      7      13  A20                   REAL
      7      21  B04                   :
      7      23  C01                   VALOR2
      7      30  B01                   ;
      8       5  A13                   VARTYPE
      8      13  A34                   BOOLEAN
      8      21  B04                   :
      8      23  C01                   ATIVO
      8      29  B01                   ;
      9       1  A03                   ENDDECLARACIONS
     11       1  A07                   FUNCTIONS
     12       5  A14                   FUNCTYPE
     12      14  A30                   INTEGER
     12      22  B04                   :
     12      24  C01                   EXEMPLO
     12      31  B05                   (
     12      32  B06                   )
     12      34  B10                   {
     13       9  C01                   VAR1
     13      14  B12                   :=
     13      17  C02                   10
     13      20  B01                   ;
     14       9  C01                   VAR2
     14      14  B12                   :=
     14      17  C02                   3.14
     14      22  C02                   5
     14      24  B01                   ;
     15       9  C01                   VAR3
     15      14  B12                   :=
     16       9  C01                   VAR4
     16      14  B12                   :=
     16      18  C01                   A
     16      20  B01                   ;
     17       9  C01                   VAR5
     17      14  B12                   :=
     17      17  C02                   12
     17      19  C01                   E
     17      21  B01                   ;
     18       9  C01                   VAR6
     18      14  B12                   :=
     18      19  B01                   ;
     19       9  A07                   RETURN
     19      16  C01                   VAR1
     20       5  B11                   }
     20       7  A06                   ENDFUNCTION
     21       1  A08                   ENDFUNCTIONS
     22       1  A04                   ENDPROGRAM
----------------------------------------------------------------------
  ERROS LEXICOS (4):
    Erro na linha 14: Caractere inválido '.' desconsiderado.
    Erro na linha 15: Cadeia de caracteres constante (String) nao fechada.
    Erro na linha 16: Caractere inválido ''' desconsiderado.
    Erro na linha 18: Caractere inválido '@' desconsiderado.
----------------------------------------------------------------------
  Total de tokens reconhecidos : 56
  Total de erros lexicos       : 4
----------------------------------------------------------------------