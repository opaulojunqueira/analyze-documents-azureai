import os
from dotenv import load_dotenv
from flask import Flask

# Carregar variáveis de ambiente antes de importar módulos que dependem delas
load_dotenv()

app = Flask(__name__)

# Registrar blueprints das rotas
from routes.api import api_bp
app.register_blueprint(api_bp)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)