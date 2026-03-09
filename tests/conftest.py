"""Fixtures e configurações para os testes."""
import pytest
import sys
import os
from unittest.mock import MagicMock

# Adicionar o diretório raiz ao path para imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.app import create_app
from src.bigquery_service import BigQueryService
from google.cloud import bigquery


@pytest.fixture
def app():
    """Cria e configura a aplicação Flask para testes."""
    # Criar mock client para BigQuery (apenas para testes)
    mock_client = MagicMock(spec=bigquery.Client)
    mock_client.insert_rows_json.return_value = []
    
    # Criar serviço mock apenas para testes de rotas
    mock_service = MagicMock(spec=BigQueryService)
    mock_service.insert_expense.return_value = {
        'success': True,
        'id': 'test-id',
        'descricao': 'Teste',
        'valor': 100.00,
        'categoria': 'Outros',
        'data': '2024-01-15',
    }
    mock_service.validate_expense_data.return_value = (True, [])

    app = create_app({
        'TESTING': True,
        'WTF_CSRF_ENABLED': False,
        'BIGQUERY_PROJECT_ID': 'test-project',
        'BIGQUERY_DATASET_ID': 'test_dataset',
        'BIGQUERY_TABLE_ID': 'gastos',
        'MOCK_BIGQUERY_SERVICE': mock_service,
    })
    yield app


@pytest.fixture
def client(app):
    """Cria um cliente de teste para a aplicação."""
    return app.test_client()


@pytest.fixture
def bigquery_service():
    """Cria uma instância do serviço BigQuery para testes."""
    mock_client = MagicMock(spec=bigquery.Client)
    return BigQueryService(
        project_id='test-project',
        dataset_id='test_dataset',
        table_id='gastos',
        client=mock_client
    )


@pytest.fixture
def real_bigquery_service():
    """Cria uma instância real do serviço BigQuery (para testes de integração)."""
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    return BigQueryService(
        project_id=os.getenv('BIGQUERY_PROJECT_ID'),
        dataset_id=os.getenv('BIGQUERY_DATASET_ID', 'gastos_financeiros'),
        table_id=os.getenv('BIGQUERY_TABLE_ID', 'gastos')
    )
