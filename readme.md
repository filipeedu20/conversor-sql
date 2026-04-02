# Conversor Universal MySQL 8.0+ para MySQL 5.7

Script Python que converte dumps SQL gerados pelo MySQL 8.0+ para compatibilidade com MySQL 5.7, corrigindo automaticamente incompatibilidades de charset, collation, tipos de dados e comentários de versão.

## Por que usar?

Ao exportar um banco de dados do MySQL 8.0+ e tentar importar no MySQL 5.7, erros de compatibilidade são comuns. Este script resolve automaticamente as diferenças mais frequentes entre as duas versões.

## O que o script converte

| Problema | De | Para |
|---|---|---|
| Collation | `utf8mb4_0900_ai_ci` | `utf8mb4_unicode_ci` |
| Charset | `utf8mb3` | `utf8` |
| Tipo inteiro | `int NOT NULL` | `int(11) NOT NULL` |
| ENGINE | `COLLATE=utf8mb4_0900_ai_ci` | `COLLATE=utf8mb4_unicode_ci` |
| Comentarios | `/*!50503 ...*/` | `/*!40101 ...*/` |
| Cabecalho | Header do MySQL 8.0 | Header compativel com 5.7 |

## Requisitos

- Python 3.6+
- Nenhuma dependencia externa (usa apenas bibliotecas padrao)

## Uso

```bash
# Uso basico (gera arquivo com sufixo _mysql57)
python conversor-mysql.py meu_banco.sql

# Especificando o arquivo de saida
python conversor-mysql.py meu_banco.sql meu_banco_convertido.sql
```

## Exemplo de saida

```
Conversor Universal MySQL 8.0+ -> MySQL 5.7
==================================================
v Arquivo lido: meu_banco.sql
  Tamanho: 152430 caracteres
v Cabecalho atualizado para banco: minha_aplicacao

Conversao concluida com sucesso!
Arquivo salvo como: meu_banco_mysql57.sql

Estatisticas da conversao:
   - Charset utf8mb4_0900_ai_ci -> utf8mb4_unicode_ci: 12 ocorrencias
   - Charset utf8mb3 -> utf8: 0 ocorrencias
   - Tipos INT -> INT(11): 34 conversoes
   - Engines corrigidas: 12 tabelas
   - Comentarios MySQL 8.0 removidos: 3
```

## Fluxo recomendado

1. Exporte o banco do MySQL 8.0+ com `mysqldump`
2. Execute o conversor sobre o arquivo gerado
3. Importe o arquivo convertido no MySQL 5.7
4. Verifique se todas as tabelas foram criadas corretamente

## Limitacoes

- Nao converte funcoes ou sintaxes SQL exclusivas do MySQL 8.0 (ex: CTEs recursivas, window functions)
- Nao altera dados, apenas a estrutura do dump
- O arquivo de entrada deve estar em UTF-8
