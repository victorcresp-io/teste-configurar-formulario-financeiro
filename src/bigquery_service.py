"""Serviço de integração com Google BigQuery."""
import uuid
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from google.cloud import bigquery
from google.api_core.exceptions import GoogleAPIError
from dotenv import load_dotenv


class BigQueryService:
    """Serviço para operações de inserção de dados no BigQuery."""

    def __init__(self, project_id: str, dataset_id: str, table_id: str, client: Optional[bigquery.Client] = None):
        """
        Inicializa o serviço BigQuery.

        Args:
            project_id: ID do projeto Google Cloud
            dataset_id: ID do dataset no BigQuery
            table_id: ID da tabela no BigQuery
            client: Cliente BigQuery opcional (para testes)
        """
        self.project_id = project_id
        self.dataset_id = dataset_id
        self.table_id = table_id
        self._client = client
        self.table_ref = f"{project_id}.{dataset_id}.{table_id}"

    @property
    def client(self):
        """Lazy initialization do cliente BigQuery."""
        if self._client is None:
            self._client = bigquery.Client(project=self.project_id)
        return self._client

    def insert_expense(self, expense_data: Dict) -> Dict:
        """
        Insere um gasto na tabela do BigQuery.

        Args:
            expense_data: Dicionário com dados do gasto

        Returns:
            Dicionário com status da operação
        """
        try:
            # Converter data para string se for objeto date/datetime
            data_value = expense_data['data']
            if hasattr(data_value, 'isoformat'):
                data_value = data_value.isoformat()
            elif isinstance(data_value, str):
                pass  # Já é string
            else:
                data_value = str(data_value)

            # Preparar linha para inserção
            row = {
                'id': str(uuid.uuid4()),
                'descricao': expense_data['descricao'],
                'valor': float(expense_data['valor']),
                'categoria': expense_data['categoria'],
                'data': data_value,
                'timestamp': datetime.now().isoformat(),
            }

            # Inserir na tabela
            errors = self.client.insert_rows_json(self.table_ref, [row])

            if errors:
                return {
                    'success': False,
                    'errors': [str(error) for error in errors]
                }

            return {
                'success': True,
                'id': row['id'],
                'descricao': row['descricao'],
                'valor': row['valor'],
                'categoria': row['categoria'],
                'data': row['data'],
            }

        except GoogleAPIError as e:
            return {
                'success': False,
                'errors': [f"Erro na API do BigQuery: {str(e)}"]
            }
        except Exception as e:
            return {
                'success': False,
                'errors': [f"Erro inesperado: {str(e)}"]
            }

    def validate_expense_data(self, expense_data: Dict) -> Tuple[bool, List[str]]:
        """
        Valida os dados do gasto antes da inserção.

        Args:
            expense_data: Dicionário com dados do gasto

        Returns:
            Tuple com (é_válido, lista_de_erros)
        """
        errors = []

        # Validar descrição
        if not expense_data.get('descricao') or not expense_data['descricao'].strip():
            errors.append('A descrição é obrigatória')

        # Validar valor
        try:
            valor = float(expense_data.get('valor', 0))
            if valor <= 0:
                errors.append('O valor deve ser maior que zero')
        except (TypeError, ValueError):
            errors.append('O valor deve ser um número válido')

        # Validar categoria
        categorias_validas = [
            'Alimentação', 'Transporte', 'Moradia', 'Saúde',
            'Educação', 'Lazer', 'Vestuário', 'Outros'
        ]
        if expense_data.get('categoria') not in categorias_validas:
            errors.append('Categoria inválida')

        # Validar data
        try:
            data = expense_data.get('data')
            if isinstance(data, str):
                data = datetime.strptime(data, '%Y-%m-%d').date()

            if data > datetime.now().date():
                errors.append('A data não pode ser futura')
        except (ValueError, TypeError):
            errors.append('A data deve estar no formato YYYY-MM-DD')

        return len(errors) == 0, errors
