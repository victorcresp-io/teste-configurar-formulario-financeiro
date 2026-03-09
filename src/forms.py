"""Formulários WTForms para a aplicação."""
from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, SelectField, DateField
from wtforms.validators import DataRequired, NumberRange, ValidationError
from datetime import datetime


class ExpenseForm(FlaskForm):
    """Formulário para registro de gastos financeiros."""

    descricao = StringField(
        'Descrição',
        validators=[DataRequired(message='A descrição é obrigatória')]
    )

    valor = DecimalField(
        'Valor',
        validators=[
            DataRequired(message='O valor é obrigatório'),
            NumberRange(min=0.01, message='O valor deve ser maior que zero')
        ],
        render_kw={'step': '0.01'}
    )

    categoria = SelectField(
        'Categoria',
        choices=[
            ('Alimentação', 'Alimentação'),
            ('Transporte', 'Transporte'),
            ('Moradia', 'Moradia'),
            ('Saúde', 'Saúde'),
            ('Educação', 'Educação'),
            ('Lazer', 'Lazer'),
            ('Vestuário', 'Vestuário'),
            ('Outros', 'Outros'),
        ],
        validators=[DataRequired(message='A categoria é obrigatória')]
    )

    data = DateField(
        'Data',
        validators=[DataRequired(message='A data é obrigatória')],
        format='%Y-%m-%d'
    )

    def validate_data(self, field):
        """Valida se a data não é futura."""
        if field.data:
            data_value = field.data
            # Se for string, converter para date
            if isinstance(data_value, str):
                try:
                    data_value = datetime.strptime(data_value, '%Y-%m-%d').date()
                except ValueError:
                    raise ValidationError('Formato de data inválido. Use YYYY-MM-DD')
            
            if data_value > datetime.now().date():
                raise ValidationError('A data não pode ser futura')
