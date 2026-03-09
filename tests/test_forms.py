"""Testes para o formulário de gastos financeiros."""
from datetime import datetime


class TestFormRoutes:
    """Testes para as rotas do formulário."""

    def test_get_form_page_returns_200(self, client):
        """Testa se a página do formulário é carregada com sucesso."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Registro de Gastos Financeiros' in response.data

    def test_post_valid_expense_redirects(self, client):
        """Testa o envio de um gasto válido."""
        expense_data = {
            'descricao': 'Compra de mercado',
            'valor': '150.50',
            'categoria': 'Alimentação',
            'data': '2024-01-15',
        }
        response = client.post('/submit', data=expense_data, follow_redirects=True)
        assert response.status_code == 200

    def test_post_expense_with_missing_fields_returns_400(self, client):
        """Testa o envio de um gasto com campos faltando."""
        expense_data = {
            'descricao': '',
            'valor': '',
        }
        response = client.post('/submit', data=expense_data)
        assert response.status_code == 400

    def test_post_expense_with_invalid_value_returns_400(self, client):
        """Testa o envio de um gasto com valor inválido."""
        expense_data = {
            'descricao': 'Teste',
            'valor': 'valor_invalido',
            'categoria': 'Outros',
            'data': '2024-01-15',
        }
        response = client.post('/submit', data=expense_data)
        assert response.status_code == 400

    def test_post_expense_with_future_date_returns_400(self, client):
        """Testa o envio de um gasto com data futura."""
        future_date = '2099-01-15'
        expense_data = {
            'descricao': 'Gasto futuro',
            'valor': '100.00',
            'categoria': 'Outros',
            'data': future_date,
        }
        response = client.post('/submit', data=expense_data)
        assert response.status_code == 400

    def test_success_page_shows_after_submission(self, client):
        """Testa se a página de sucesso é exibida após envio."""
        response = client.get('/success')
        assert response.status_code == 200
        assert b'Gasto registrado com sucesso' in response.data


class TestExpenseForm:
    """Testes para o formulário WTForms."""

    def test_form_with_valid_data(self, app):
        """Testa validação do formulário com dados válidos."""
        with app.test_request_context('/'):
            from src.forms import ExpenseForm
            form = ExpenseForm(data={
                'descricao': 'Compra de mercado',
                'valor': 150.50,
                'categoria': 'Alimentação',
                'data': '2024-01-15',
            })
            assert form.validate() is True

    def test_form_with_empty_description(self, app):
        """Testa validação do formulário com descrição vazia."""
        with app.test_request_context('/'):
            from src.forms import ExpenseForm
            form = ExpenseForm(data={
                'descricao': '',
                'valor': 150.50,
                'categoria': 'Alimentação',
                'data': '2024-01-15',
            })
            assert form.validate() is False
            assert 'descricao' in form.errors

    def test_form_with_invalid_value(self, app):
        """Testa validação do formulário com valor inválido."""
        with app.test_request_context('/'):
            from src.forms import ExpenseForm
            # Valor inválido (string) não passa pelo DecimalField, então testamos com None
            form = ExpenseForm(data={
                'descricao': 'Teste',
                'valor': None,
                'categoria': 'Outros',
                'data': '2024-01-15',
            })
            assert form.validate() is False
            assert 'valor' in form.errors

    def test_form_with_negative_value(self, app):
        """Testa validação do formulário com valor negativo."""
        with app.test_request_context('/'):
            from src.forms import ExpenseForm
            form = ExpenseForm(data={
                'descricao': 'Teste',
                'valor': -100.00,
                'categoria': 'Outros',
                'data': '2024-01-15',
            })
            assert form.validate() is False
            assert 'valor' in form.errors
