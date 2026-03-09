"""Módulo principal da aplicação Flask."""
import os
from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv

from src.forms import ExpenseForm
from src.bigquery_service import BigQueryService

load_dotenv()


def create_app(config=None):
    """Factory para criar a aplicação Flask."""
    app = Flask(__name__, template_folder='../templates', static_folder='../static')

    # Configurações padrão
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['BIGQUERY_PROJECT_ID'] = os.getenv('BIGQUERY_PROJECT_ID')
    app.config['BIGQUERY_DATASET_ID'] = os.getenv('BIGQUERY_DATASET_ID', 'gastos_financeiros')
    app.config['BIGQUERY_TABLE_ID'] = os.getenv('BIGQUERY_TABLE_ID', 'gastos')

    # Sobrescrever configurações para testes
    if config:
        app.config.update(config)

    # Inicializar serviço BigQuery (ou usar mock se fornecido para testes)
    if app.config.get('TESTING') and app.config.get('MOCK_BIGQUERY_SERVICE'):
        bigquery_service = app.config['MOCK_BIGQUERY_SERVICE']
    else:
        # Em produção, usa o serviço real do BigQuery
        bigquery_service = BigQueryService(
            project_id=app.config['BIGQUERY_PROJECT_ID'],
            dataset_id=app.config['BIGQUERY_DATASET_ID'],
            table_id=app.config['BIGQUERY_TABLE_ID']
        )

    @app.route('/')
    def index():
        """Exibe o formulário de registro de gastos."""
        form = ExpenseForm()
        return render_template('form.html', form=form)

    @app.route('/submit', methods=['POST'])
    def submit():
        """Processa o envio do formulário."""
        form = ExpenseForm()

        try:
            if not form.validate_on_submit():
                flash('Por favor, corrija os erros no formulário.', 'error')
                return render_template('form.html', form=form), 400
        except (TypeError, ValueError) as e:
            # Erro na validação do formulário (ex: valor inválido)
            flash(f'Erro de validação: {str(e)}', 'error')
            return render_template('form.html', form=form), 400

        # Preparar dados do gasto
        try:
            expense_data = {
                'descricao': form.descricao.data,
                'valor': float(form.valor.data),
                'categoria': form.categoria.data,
                'data': form.data.data,
            }
        except (ValueError, TypeError) as e:
            flash(f'Erro ao processar valor: {str(e)}', 'error')
            return render_template('form.html', form=form), 400

        # Validar dados antes de inserir
        is_valid, errors = bigquery_service.validate_expense_data(expense_data)
        if not is_valid:
            for error in errors:
                flash(error, 'error')
            return render_template('form.html', form=form), 400

        # Inserir no BigQuery
        try:
            result = bigquery_service.insert_expense(expense_data)

            if result['success']:
                flash('Gasto registrado com sucesso!', 'success')
                return redirect(url_for('success'))
            else:
                for error in result.get('errors', []):
                    flash(error, 'error')
                return render_template('form.html', form=form), 500
        except Exception as e:
            flash(f'Erro ao conectar com BigQuery: {str(e)}', 'error')
            return render_template('form.html', form=form), 500

    @app.route('/success')
    def success():
        """Página de sucesso após registro."""
        return render_template('success.html')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
