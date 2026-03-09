"""Módulo principal da aplicação Flask."""
import os
from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv

from src.forms import ExpenseForm
from src.bigquery_service import BigQueryService

load_dotenv()


def create_app(config=None):
    """Factory para criar a aplicação Flask."""
    app = Flask(__name__)

    # Configurações padrão
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['BIGQUERY_PROJECT_ID'] = os.getenv('BIGQUERY_PROJECT_ID')
    app.config['BIGQUERY_DATASET_ID'] = os.getenv('BIGQUERY_DATASET_ID', 'gastos_financeiros')
    app.config['BIGQUERY_TABLE_ID'] = os.getenv('BIGQUERY_TABLE_ID', 'gastos')

    # Sobrescrever configurações para testes
    if config:
        app.config.update(config)

    # Inicializar serviço BigQuery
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

        if not form.validate_on_submit():
            flash('Por favor, corrija os erros no formulário.', 'error')
            return render_template('form.html', form=form), 400

        # Preparar dados do gasto
        expense_data = {
            'descricao': form.descricao.data,
            'valor': float(form.valor.data),
            'categoria': form.categoria.data,
            'data': form.data.data,
        }

        # Validar dados antes de inserir
        is_valid, errors = bigquery_service.validate_expense_data(expense_data)
        if not is_valid:
            for error in errors:
                flash(error, 'error')
            return render_template('form.html', form=form), 400

        # Inserir no BigQuery
        result = bigquery_service.insert_expense(expense_data)

        if result['success']:
            flash('Gasto registrado com sucesso!', 'success')
            return redirect(url_for('success'))
        else:
            flash('Erro ao registrar gasto. Tente novamente.', 'error')
            return render_template('form.html', form=form), 500

    @app.route('/success')
    def success():
        """Página de sucesso após registro."""
        return render_template('success.html')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
