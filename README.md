# Analisar Documentos — Azure AI

Projeto para o Microsoft Certification Challenge #4 - AI 102.

Feito por: Paulo Junqueira

Descrição
---------
Aplicação web simples em Flask que permite enviar imagens ou PDFs de cartões para análise usando o Azure Document Intelligence (Form Recognizer). O fluxo principal faz upload do arquivo para um container do Azure Blob Storage e, em seguida, chama o serviço de análise de documentos para extrair informações como nome do titular, número do cartão, validade e banco emissor.

Status
------
Prototipo / PoC. Prioriza organização mínima do código (rotas e serviços separados) e uma interface minimalista preto/branco/roxo.

Requisitos
----------
- Python 3.8+
- Dependências listadas em `requirements.txt` (instale com pip)
- Conta e recursos do Azure: Document Intelligence (Form Recognizer) e Blob Storage

Configuração (.env)
--------------------
Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis (exemplo):

```env
# String de conexão do Azure Storage (Blob)
STORAGE-CONNECTION-STRING="DefaultEndpointsProtocol=https;AccountName=...;AccountKey=...;EndpointSuffix=core.windows.net"

# Nome do container (opcional, padrão: cartoes)
CONTAINER-NAME=cartoes

# Azure Document Intelligence (Document Analysis) endpoint e chave
DOC-ENDPOINT=https://<seu-recurso>.cognitiveservices.azure.com/
DOC-KEY=<sua-chave>
```

Instalação e execução
---------------------
1. Recomendo usar um ambiente virtual.

```powershell
# criar e ativar ambiente (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate
pip install -r requirements.txt
```

2. Rodar a aplicação

```powershell
python main.py
```

3. Abrir no navegador:

http://localhost:5000

Estrutura do projeto
--------------------
- `main.py` — inicializa o Flask e registra as rotas
- `routes/api.py` — blueprint com rotas `/` e `/analyze` (template + endpoint de análise)
- `services/blob_service.py` — função para upload para Azure Blob
- `services/document_service.py` — função para chamar o Azure Document Intelligence e extrair informações
- `requirements.txt` — dependências do projeto

Notas
-----
- Configure corretamente as variáveis de ambiente antes de usar os endpoints do Azure.
- O template HTML está embutido em `routes/api.py`. Posso mover para `templates/index.html` se preferir.
- Para produção, remova `debug=True` e proteja as chaves de API.

Licença
-------
Use conforme desejar. Código fornecido como exemplo/poC.
# analyze-documents-azureai