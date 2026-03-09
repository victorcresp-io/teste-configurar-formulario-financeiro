"""Testes para o serviço de integração com BigQuery."""
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
import pytest
from google.cloud import bigquery


class TestBigQueryService:
    """Testes para o serviço BigQuery."""

    def test_insert_expense_success(self):
        """Testa inserção de gasto com sucesso."""
        # Criar mock client
        mock_client = MagicMock(spec=bigquery.Client)
        mock_client.insert_rows_json.return_value = []

        from src.bigquery_service import BigQueryService
        bigquery_service = BigQueryService(
            project_id='test-project',
            dataset_id='test_dataset',
            table_id='gastos',
            client=mock_client
        )

        expense_data = {
            'descricao': 'Compra de mercado',
            'valor': 150.50,
            'categoria': 'Alimentação',
            'data': '2024-01-15',
        }

        result = bigquery_service.insert_expense(expense_data)

        assert result['success'] is True
        assert 'id' in result
        assert result['descricao'] == expense_data['descricao']

    def test_insert_expense_with_error(self):
        """Testa inserção de gasto com erro."""
        # Criar mock client
        mock_client = MagicMock(spec=bigquery.Client)
        mock_client.insert_rows_json.return_value = [
            {'error': 'Erro de inserção'}
        ]

        from src.bigquery_service import BigQueryService
        bigquery_service = BigQueryService(
            project_id='test-project',
            dataset_id='test_dataset',
            table_id='gastos',
            client=mock_client
        )

        expense_data = {
            'descricao': 'Compra de mercado',
            'valor': 150.50,
            'categoria': 'Alimentação',
            'data': '2024-01-15',
        }

        result = bigquery_service.insert_expense(expense_data)

        assert result['success'] is False
        assert 'errors' in result

    def test_insert_expense_creates_correct_row(self):
        """Testa se a linha inserida tem o formato correto."""
        # Criar mock client
        mock_client = MagicMock(spec=bigquery.Client)
        mock_client.insert_rows_json.return_value = []

        from src.bigquery_service import BigQueryService
        bigquery_service = BigQueryService(
            project_id='test-project',
            dataset_id='test_dataset',
            table_id='gastos',
            client=mock_client
        )

        expense_data = {
            'descricao': 'Teste',
            'valor': 100.00,
            'categoria': 'Outros',
            'data': '2024-01-15',
        }

        bigquery_service.insert_expense(expense_data)

        mock_client.insert_rows_json.assert_called_once()
        inserted_row = mock_client.insert_rows_json.call_args[0][1][0]

        assert inserted_row['descricao'] == expense_data['descricao']
        assert inserted_row['valor'] == expense_data['valor']
        assert inserted_row['categoria'] == expense_data['categoria']
        assert 'timestamp' in inserted_row

    def test_validate_expense_data_valid(self, bigquery_service):
        """Testa validação de dados de gasto válidos."""
        expense_data = {
            'descricao': 'Compra de mercado',
            'valor': 150.50,
            'categoria': 'Alimentação',
            'data': '2024-01-15',
        }

        is_valid, errors = bigquery_service.validate_expense_data(expense_data)

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_expense_data_missing_description(self, bigquery_service):
        """Testa validação com descrição faltando."""
        expense_data = {
            'descricao': '',
            'valor': 150.50,
            'categoria': 'Alimentação',
            'data': '2024-01-15',
        }

        is_valid, errors = bigquery_service.validate_expense_data(expense_data)

        assert is_valid is False
        assert any('descrição' in error for error in errors)

    def test_validate_expense_data_invalid_value(self, bigquery_service):
        """Testa validação com valor inválido."""
        expense_data = {
            'descricao': 'Teste',
            'valor': -100.00,
            'categoria': 'Outros',
            'data': '2024-01-15',
        }

        is_valid, errors = bigquery_service.validate_expense_data(expense_data)

        assert is_valid is False
        assert any('valor' in error.lower() for error in errors)

    def test_validate_expense_data_future_date(self, bigquery_service):
        """Testa validação com data futura."""
        expense_data = {
            'descricao': 'Gasto futuro',
            'valor': 100.00,
            'categoria': 'Outros',
            'data': '2099-01-15',
        }

        is_valid, errors = bigquery_service.validate_expense_data(expense_data)

        assert is_valid is False
        assert any('data' in error.lower() for error in errors)
