# Gastos Financeiros - Formulário Flask

Aplicação web para registro de gastos financeiros com integração ao Google BigQuery.

## 📋 Visão Geral

Este projeto fornece um formulário online para registro de gastos financeiros que são armazenados diretamente no Google BigQuery. A aplicação foi desenvolvida usando **Flask** (Python) com **desenvolvimento baseado em testes (TDD)**.

## 🚀 Funcionalidades

- Formulário web responsivo e moderno
- Validação de dados (descrição, valor, categoria, data)
- Impede registro de gastos com data futura
- Integração com Google BigQuery para armazenamento
- 100% dos testes automatizados passando

## 🛠️ Tecnologias

- **Python 3.11+**
- **Flask 3.x** - Framework web
- **WTForms** - Validação de formulários
- **Google BigQuery** - Armazenamento de dados
- **pytest** - Framework de testes
- **pytest-cov** - Cobertura de testes

## 📁 Estrutura do Projeto

```
projeto-pipeline/
├── src/
│   ├── __init__.py          # Módulo principal
│   ├── app.py               # Factory da aplicação Flask
│   ├── forms.py             # Formulários WTForms
│   └── bigquery_service.py  # Serviço de integração BigQuery
├── tests/
│   ├── conftest.py          # Fixtures e configurações
│   ├── test_forms.py        # Testes do formulário
│   └── test_bigquery_service.py  # Testes do serviço BigQuery
├── templates/
│   ├── form.html            # Template do formulário
│   └── success.html         # Template de sucesso
├── static/                  # Arquivos estáticos (CSS, JS)
├── .env.example             # Exemplo de variáveis de ambiente
├── requirements.txt         # Dependências Python
├── pyproject.toml           # Configuração do projeto
└── README.md                # Esta documentação
```

## ⚙️ Configuração

### 1. Clone o repositório

```bash
git clone <url-do-repositorio>
cd projeto-pipeline
```

### 2. Crie o ambiente virtual

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas credenciais:

```env
SECRET_KEY=sua-chave-secreta-aqui
BIGQUERY_PROJECT_ID=seu-projeto-gcp
BIGQUERY_DATASET_ID=gastos_financeiros
BIGQUERY_TABLE_ID=gastos
GOOGLE_APPLICATION_CREDENTIALS=/caminho/para/service-account.json
```

### 5. Crie a tabela no BigQuery

Execute o seguinte SQL no BigQuery:

```sql
CREATE TABLE `seu-projeto.gastos_financeiros.gastos` (
  id STRING OPTIONS(description="ID único do gasto"),
  descricao STRING OPTIONS(description="Descrição do gasto"),
  valor FLOAT64 OPTIONS(description="Valor do gasto"),
  categoria STRING OPTIONS(description="Categoria do gasto"),
  data DATE OPTIONS(description="Data do gasto"),
  timestamp TIMESTAMP OPTIONS(description="Timestamp de criação")
);
```

## 🧪 Rodando os Testes

```bash
# Ative o ambiente virtual
source venv/bin/activate

# Execute os testes com cobertura
pytest tests/ -v --cov=src --cov-report=html

# Ou apenas execute os testes
pytest tests/ -v
```

## 🏃 Executando a Aplicação

```bash
# Ative o ambiente virtual
source venv/bin/activate

# Execute a aplicação
python -m flask --app src.app run --host 0.0.0.0 --port 5000 --debug
```

A aplicação estará disponível em `http://localhost:5000`

## 📊 Cobertura de Testes

Após rodar os testes, um relatório HTML de cobertura é gerado na pasta `htmlcov/`.

```bash
# Abra o relatório no navegador
open htmlcov/index.html  # Mac/Linux
start htmlcov\index.html  # Windows
```

## 🔐 Segurança

- **Nunca** commit o arquivo `.env`
- Mantenha sua `SECRET_KEY` em segredo
- Use credenciais do Google Cloud com permissões mínimas necessárias
- Em produção, use HTTPS

## 🚀 Deploy

### Hospedagem no mesmo servidor do site

1. Configure um subdomínio (ex: `gastos.seusite.com`)
2. Use **Gunicorn** como servidor WSGI:

```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:5000 "src.app:create_app()"
```

3. Configure o **Nginx** como proxy reverso:

```nginx
server {
    listen 80;
    server_name gastos.seusite.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

4. Use **systemd** para gerenciar o serviço:

```ini
[Unit]
Description=Gastos Financeiros Flask App
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/projeto-pipeline
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn --bind 0.0.0.0:5000 "src.app:create_app()"

[Install]
WantedBy=multi-user.target
```

## 📝 Categorias Disponíveis

- Alimentação
- Transporte
- Moradia
- Saúde
- Educação
- Lazer
- Vestuário
- Outros

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova feature'`)
4. Push para a branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT.

## 👤 Autor

Desenvolvido como parte de um projeto de engenharia de dados com Airflow, dbt e BigQuery.
