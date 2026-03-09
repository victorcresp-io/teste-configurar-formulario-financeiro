"""Script para criar o schema da tabela no BigQuery."""
import os
import sys
from dotenv import load_dotenv
from google.cloud import bigquery
from google.api_core.exceptions import Conflict, BadRequest

load_dotenv()


def create_schema():
    """Cria o dataset e a tabela no BigQuery."""
    
    # Obter configurações do ambiente
    project_id = os.getenv('BIGQUERY_PROJECT_ID')
    dataset_id = os.getenv('BIGQUERY_DATASET_ID', 'gastos_financeiros')
    table_id = os.getenv('BIGQUERY_TABLE_ID', 'gastos')
    
    if not project_id:
        print("❌ ERRO: BIGQUERY_PROJECT_ID não configurado no .env")
        sys.exit(1)
    
    print(f"📊 Projeto: {project_id}")
    print(f"📁 Dataset: {dataset_id}")
    print(f"📄 Tabela: {table_id}")
    print("-" * 50)
    
    # Inicializar cliente BigQuery
    client = bigquery.Client(project=project_id)
    
    # 1. Criar dataset se não existir
    dataset_ref = f"{project_id}.{dataset_id}"
    dataset = bigquery.Dataset(dataset_ref)
    dataset.location = "US"  # ou "southamerica-east1" para Brasil
    dataset.description = "Dataset para gastos financeiros"
    
    try:
        dataset = client.create_dataset(dataset, exists_ok=True)
        print(f"✅ Dataset '{dataset_id}' verificado/criado com sucesso!")
    except Exception as e:
        print(f"❌ ERRO ao criar dataset: {e}")
        sys.exit(1)
    
    # 2. Definir schema da tabela
    schema = [
        bigquery.SchemaField(
            "id", 
            "STRING", 
            mode="REQUIRED",
            description="ID único do gasto (UUID)"
        ),
        bigquery.SchemaField(
            "descricao", 
            "STRING", 
            mode="REQUIRED",
            description="Descrição do gasto"
        ),
        bigquery.SchemaField(
            "valor", 
            "FLOAT64", 
            mode="REQUIRED",
            description="Valor do gasto em reais"
        ),
        bigquery.SchemaField(
            "categoria", 
            "STRING", 
            mode="REQUIRED",
            description="Categoria do gasto (Alimentação, Transporte, etc.)"
        ),
        bigquery.SchemaField(
            "data", 
            "DATE", 
            mode="REQUIRED",
            description="Data do gasto"
        ),
        bigquery.SchemaField(
            "timestamp", 
            "TIMESTAMP", 
            mode="REQUIRED",
            description="Timestamp de criação do registro"
        ),
    ]
    
    # 3. Criar tabela
    table_ref = f"{project_id}.{dataset_id}.{table_id}"
    table = bigquery.Table(table_ref, schema=schema)
    table.description = "Tabela para registro de gastos financeiros do formulário web"
    
    # Configurar particionamento por data (opcional, melhora performance)
    table.time_partitioning = bigquery.TimePartitioning(
        type_=bigquery.TimePartitioningType.DAY,
        field="data",
    )
    
    try:
        table = client.create_table(table, exists_ok=True)
        print(f"✅ Tabela '{table_id}' criada com sucesso!")
        print(f"   Full ID: {table.full_table_id}")
        print(f"   Schema: {[field.name for field in table.schema]}")
    except BadRequest as e:
        if "already exists" in str(e).lower():
            print(f"⚠️  Tabela '{table_id}' já existe!")
            print(f"   Full ID: {table_ref}")
        else:
            print(f"❌ ERRO ao criar tabela: {e}")
            sys.exit(1)
    except Exception as e:
        print(f"❌ ERRO ao criar tabela: {e}")
        sys.exit(1)
    
    # 4. Verificar tabela criada
    try:
        table = client.get_table(table_ref)
        print("\n📋 Schema da tabela:")
        for field in table.schema:
            print(f"   - {field.name}: {field.field_type} ({field.mode})")
            if field.description:
                print(f"     └─ {field.description}")
    except Exception as e:
        print(f"❌ ERRO ao verificar tabela: {e}")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("✅ Schema criado com sucesso!")
    print("=" * 50)
    print("\n📝 Agora você pode usar o formulário para registrar gastos.")
    print(f"🔗 URL: http://localhost:5000")
    print("\n💡 Dica: Execute 'python -m flask --app src.app run --debug'")


if __name__ == "__main__":
    create_schema()
