#!/usr/bin/env python3
"""
Script Universal para Conversão MySQL 8.0+ para MySQL 5.7
Converte qualquer dump MySQL 8.0+ para compatibilidade com MySQL 5.7

Uso:
    python mysql_universal_converter.py <arquivo_origem> [arquivo_destino]

Exemplo:
    python mysql_universal_converter.py meu_banco.sql meu_banco_mysql57.sql
"""

import re
import sys
import os
from pathlib import Path

def convert_mysql_dump_universal(input_file, output_file=None):
    """
    Converte um dump MySQL 8.0+ para compatibilidade com MySQL 5.7
    
    Args:
        input_file (str): Caminho do arquivo SQL de entrada
        output_file (str): Caminho do arquivo SQL de saída (opcional)
    """
    
    # Se não especificar arquivo de saída, cria um com sufixo _mysql57
    if output_file is None:
        base_name = Path(input_file).stem
        directory = Path(input_file).parent
        extension = Path(input_file).suffix
        output_file = directory / f"{base_name}_mysql57{extension}"
    
    try:
        # Lê o arquivo original
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"✓ Arquivo lido: {input_file}")
        print(f"  Tamanho: {len(content)} caracteres")
        
        # === CONVERSÕES PRINCIPAIS ===
        
        # 1. Charset: utf8mb4_0900_ai_ci → utf8mb4_unicode_ci (MySQL 5.7 compatível)
        conversions_made = 0
        original_count = content.count('utf8mb4_0900_ai_ci')
        content = re.sub(r'utf8mb4_0900_ai_ci', 'utf8mb4_unicode_ci', content)
        conversions_made += original_count
        
        # 2. Charset: utf8mb3 → utf8 (nome antigo)
        utf8mb3_count = content.count('utf8mb3')
        content = re.sub(r'utf8mb3', 'utf8', content)
        conversions_made += utf8mb3_count
        
        # 3. Tipos de dados: INT → INT(11) para compatibilidade
        int_patterns = [
            (r'`(\w+)` int NOT NULL AUTO_INCREMENT', r'`\1` int(11) NOT NULL AUTO_INCREMENT'),
            (r'`(\w+)` int NOT NULL(?! AUTO_INCREMENT)', r'`\1` int(11) NOT NULL'),
            (r'`(\w+)` int DEFAULT', r'`\1` int(11) DEFAULT'),
            (r'`(\w+)` int NULL', r'`\1` int(11) NULL'),
            (r' int COMMENT', r' int(11) COMMENT'),
            (r' int,', r' int(11),')
        ]
        
        int_conversions = 0
        for pattern, replacement in int_patterns:
            matches = len(re.findall(pattern, content))
            content = re.sub(pattern, replacement, content)
            int_conversions += matches
        
        # 4. Remove comentários específicos do MySQL 8.0
        mysql8_comments = [
            r'/\*!50503 SET character_set_client = utf8mb4 \*/;',
            r'/\*!50503[^*]*\*/;?'
        ]
        
        comment_removals = 0
        for pattern in mysql8_comments:
            matches = len(re.findall(pattern, content))
            content = re.sub(pattern, '/*!40101 SET character_set_client = utf8mb4 */;', content)
            comment_removals += matches
        
        # 5. Atualiza cabeçalho do dump
        header_pattern = r'-- MySQL dump.*?\n(?:.*?\n)*?-- Server version\s+8\.0\..*?\n'
        if re.search(header_pattern, content, re.MULTILINE | re.DOTALL):
            database_name = extract_database_name(content)
            new_header = f"""-- MySQL dump convertido para MySQL 5.7
--
-- Host: localhost    Database: {database_name}
-- ------------------------------------------------------
-- Compatível com MySQL 5.7

"""
            content = re.sub(header_pattern, new_header, content, flags=re.MULTILINE | re.DOTALL)
            print(f"✓ Cabeçalho atualizado para banco: {database_name}")
        
        # 6. Corrige ENGINE statements problemáticos
        engine_pattern = r'ENGINE=InnoDB( AUTO_INCREMENT=\d+)? DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci'
        engine_replacement = r'ENGINE=InnoDB\1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci'
        engine_fixes = len(re.findall(engine_pattern, content))
        content = re.sub(engine_pattern, engine_replacement, content)
        
        # === SALVA O ARQUIVO CONVERTIDO ===
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # === RELATÓRIO DE CONVERSÃO ===
        print(f"\n🎉 Conversão concluída com sucesso!")
        print(f"📁 Arquivo salvo como: {output_file}")
        print(f"\n📊 Estatísticas da conversão:")
        print(f"   • Charset utf8mb4_0900_ai_ci → utf8mb4_unicode_ci: {original_count} ocorrências")
        print(f"   • Charset utf8mb3 → utf8: {utf8mb3_count} ocorrências")
        print(f"   • Tipos INT → INT(11): {int_conversions} conversões")
        print(f"   • Engines corrigidas: {engine_fixes} tabelas")
        print(f"   • Comentários MySQL 8.0 removidos: {comment_removals}")
        
        print(f"\n✅ O arquivo está pronto para uso no MySQL 5.7!")
        
        return True
        
    except FileNotFoundError:
        print(f"❌ Erro: Arquivo '{input_file}' não encontrado!")
        return False
    except UnicodeDecodeError:
        print(f"❌ Erro: Problema de codificação no arquivo '{input_file}'")
        print("   Tente verificar se o arquivo está em UTF-8")
        return False
    except Exception as e:
        print(f"❌ Erro durante a conversão: {e}")
        return False

def extract_database_name(content):
    """Extrai o nome do banco de dados do dump SQL"""
    match = re.search(r'-- Host: .*?Database: (\w+)', content)
    if match:
        return match.group(1)
    
    # Fallback: busca por CREATE DATABASE ou USE
    match = re.search(r'(?:CREATE DATABASE|USE)\s+`?(\w+)`?', content, re.IGNORECASE)
    if match:
        return match.group(1)
    
    return "database"

def main():
    """Função principal do script"""
    print("🔧 Conversor Universal MySQL 8.0+ → MySQL 5.7")
    print("=" * 50)
    
    if len(sys.argv) < 2:
        print("❌ Uso incorreto!")
        print("📝 Uso: python mysql_universal_converter.py <arquivo_origem> [arquivo_destino]")
        print("\n📚 Exemplos:")
        print("   python mysql_universal_converter.py meu_banco.sql")
        print("   python mysql_universal_converter.py meu_banco.sql meu_banco_convertido.sql")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Verifica se o arquivo existe
    if not os.path.exists(input_file):
        print(f"❌ Erro: Arquivo '{input_file}' não existe!")
        sys.exit(1)
    
    # Executa a conversão
    success = convert_mysql_dump_universal(input_file, output_file)
    
    if success:
        print("\n🚀 Conversão finalizada! Você pode agora:")
        print("   1. Importar o arquivo no MySQL 5.7")
        print("   2. Verificar se todas as tabelas foram criadas corretamente")
        print("   3. Executar testes para garantir compatibilidade")
    else:
        print("\n💥 A conversão falhou. Verifique os erros acima.")
        sys.exit(1)

if __name__ == "__main__":
    main()