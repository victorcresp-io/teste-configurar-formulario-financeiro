#!/bin/bash
# Script de deploy para VPS
# Executar no servidor VPS (Ubuntu/Debian)

set -e

echo "🚀 Deploy - Gastos Financeiros"
echo "================================"

# Configurações
APP_NAME="gastos-financeiros"
APP_DIR="/var/www/${APP_NAME}"
USER="www-data"

echo ""
echo "1️⃣  Atualizando sistema..."
apt-get update
apt-get upgrade -y

echo ""
echo "2️⃣  Instalando dependências..."
apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    nginx \
    git \
    curl

echo ""
echo "3️⃣  Criando diretório da aplicação..."
mkdir -p ${APP_DIR}
cd ${APP_DIR}

echo ""
echo "4️⃣  Clonando repositório..."
# Substitua pela URL do seu repositório
# git clone https://github.com/SEU-USUARIO/gastos-financeiros.git .
echo "⚠️  Execute: git clone https://github.com/SEU-USUARIO/gastos-financeiros.git ."
read -p "Pressione Enter após clonar..."

echo ""
echo "5️⃣  Criando ambiente virtual..."
python3 -m venv venv
source venv/bin/activate

echo ""
echo "6️⃣  Instalando dependências Python..."
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

echo ""
echo "7️⃣  Configurando variáveis de ambiente..."
mkdir -p /etc/${APP_NAME}
cp .env.example /etc/${APP_NAME}/.env
echo "✏️  Edite /etc/${APP_NAME}/.env com suas credenciais"
nano /etc/${APP_NAME}/.env

echo ""
echo "8️⃣  Copiando credenciais do Google Cloud..."
mkdir -p ${APP_DIR}/credentials
echo "📁 Copie seu arquivo service-account.json para ${APP_DIR}/credentials/"
read -p "Pressione Enter após copiar..."

echo ""
echo "9️⃣  Configurando systemd..."
cp deploy/${APP_NAME}.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable ${APP_NAME}

echo ""
echo "🔟 Configurando Nginx..."
cp deploy/nginx.conf /etc/nginx/sites-available/${APP_NAME}
ln -sf /etc/nginx/sites-available/${APP_NAME} /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

echo ""
echo "1️⃣1️⃣  Iniciando serviços..."
systemctl start ${APP_NAME}
systemctl restart nginx

echo ""
echo "1️⃣2️⃣  Verificando status..."
systemctl status ${APP_NAME} --no-pager
systemctl status nginx --no-pager

echo ""
echo "================================"
echo "✅ Deploy concluído!"
echo ""
echo "📝 Próximos passos:"
echo "   1. Configure o DNS: gastos.seudominio.com -> IP do servidor"
echo "   2. (Opcional) Instale SSL: certbot --nginx -d gastos.seudominio.com"
echo "   3. Acesse: http://gastos.seudominio.com"
echo ""
echo "🔧 Comandos úteis:"
echo "   - Ver logs: journalctl -u ${APP_NAME} -f"
echo "   - Reiniciar: systemctl restart ${APP_NAME}"
echo "   - Parar: systemctl stop ${APP_NAME}"
echo ""
