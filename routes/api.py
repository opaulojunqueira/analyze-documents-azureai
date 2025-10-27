import uuid
from flask import Blueprint, request, jsonify, render_template_string
from services.blob_service import upload_to_blob
from services.document_service import analyze_credit_card

api_bp = Blueprint('api', __name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1" />
    <title>Analisador</title>
    <style>
        :root{
            --bg:#0b0b0c; /* preto */
            --card:#ffffff; /* branco */
            --muted:#6b6b6b;
            --purple:#7b4bff; /* roxo */
            --radius:12px;
        }

        *{box-sizing:border-box}
        html,body{height:100%}
        body{
            margin:0;
            font-family:Inter,Segoe UI, system-ui, -apple-system, "Helvetica Neue", Arial;
            background:var(--bg);
            color:#111;
            display:flex;
            align-items:center;
            justify-content:center;
            padding:24px;
        }

        .card{
            width:100%;
            max-width:720px;
            background:var(--card);
            border-radius:var(--radius);
            padding:28px;
            box-shadow:0 10px 30px rgba(0,0,0,0.4);
        }

        header{display:flex;align-items:center;gap:12px;margin-bottom:18px}
        .brand{font-weight:700;color:var(--bg);font-size:18px}
        .subtitle{color:var(--muted);font-size:13px}

        .upload-area{
            border:1px dashed #e6e6e6;
            border-radius:10px;
            padding:22px;
            display:flex;
            gap:16px;
            align-items:center;
            cursor:pointer;
        }

        .upload-area.dragover{background: #faf7ff;border-color:var(--purple)}

        .upload-icon{width:48px;height:48px;flex:0 0 48px}

        .upload-info{flex:1}
        .upload-title{font-weight:600;color:var(--bg);font-size:15px}
        .upload-desc{color:var(--muted);font-size:13px}

        .controls{display:flex;gap:12px;margin-top:18px}

        .btn{
            border:0;padding:10px 18px;border-radius:10px;cursor:pointer;font-weight:600
        }

        .btn.primary{background:linear-gradient(90deg,var(--purple),#5f3bff);color:white}
        .btn.ghost{background:transparent;border:1px solid #eee;color:var(--bg)}
        .btn:disabled{opacity:0.6;cursor:not-allowed}

        .preview{margin-top:18px;text-align:center}
        .preview img{max-width:100%;max-height:360px;border-radius:8px;display:inline-block}

        .results{margin-top:20px;padding:14px;border-radius:10px;background:#fbfbfb;border:1px solid #f0f0f0}
        .result-row{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #f5f5f5}
        .result-row:last-child{border-bottom:0}
        .result-label{color:var(--muted);font-size:13px}
        .result-value{font-weight:600;color:var(--bg)}

        .error{color:#a40000;background:#fff0f0;padding:10px;border-radius:8px;margin-top:12px;border:1px solid #ffd6d6}

        /* spinner */
        .spinner{width:20px;height:20px;border:3px solid #eee;border-top-color:var(--purple);border-radius:50%;animation:spin 1s linear infinite;display:inline-block}
        @keyframes spin{to{transform:rotate(360deg)}}
        @keyframes dotPulse{0%{transform:scale(1);opacity:0.6}50%{transform:scale(1.6);opacity:1}100%{transform:scale(1);opacity:0.6}}
        .card.analyzing{box-shadow:0 12px 40px rgba(123,75,255,0.18);transform:translateY(-4px);transition:transform .18s ease,box-shadow .18s ease}
    </style>
</head>
<body>
    <div class="card" id="cardRoot">
        <header>
            <div class="brand">Analisador de Cartões</div>
            <div style="flex:1"></div>
        </header>

        <div id="uploadArea" class="upload-area">
            <!-- upload SVG icon -->
            <svg class="upload-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect x="3" y="13" width="18" height="8" rx="2" fill="#f2f2f2"/>
                <path d="M12 3v10" stroke="#7b4bff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
                <path d="M8 7l4-4 4 4" stroke="#7b4bff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>

            <div class="upload-info">
                <div class="upload-title">Clique ou arraste sua imagem</div>
                <div class="upload-desc">JPG, PNG ou PDF — enviado para análise</div>
            </div>

            <input id="fileInput" type="file" accept="image/*,.pdf" style="display:none" />
        </div>

        <div class="controls">
            <button id="analyzeBtn" class="btn primary" disabled>
                <!-- analyze icon -->
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" style="vertical-align:middle;margin-right:8px" xmlns="http://www.w3.org/2000/svg"><path d="M21 21l-4.35-4.35" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><circle cx="11" cy="11" r="6" stroke="white" stroke-width="1.8"/></svg>
                Analisar
            </button>

            <button id="clearBtn" class="btn ghost">Limpar</button>
            <div style="flex:1"></div>
            <div id="status" style="display:flex;align-items:center;gap:8px;color:var(--muted);font-size:13px"></div>
        </div>

        <div class="preview" id="preview"></div>

        <div id="analyzingOverlay" style="display:none;position:fixed;inset:0;align-items:center;justify-content:center;pointer-events:none">
            <div style="width:100%;height:100%;backdrop-filter:blur(4px);background:rgba(11,11,12,0.35);display:flex;align-items:center;justify-content:center;pointer-events:auto;">
                <div style="background:rgba(255,255,255,0.02);border:1px solid rgba(255,255,255,0.04);padding:20px;border-radius:14px;display:flex;flex-direction:column;align-items:center;gap:12px;">
                    <div class="spinner" style="width:36px;height:36px;border-width:4px;border-top-color:var(--purple);border-color:rgba(255,255,255,0.12)"></div>
                    <div style="color:#fff;font-weight:600;letter-spacing:0.2px">Analisando documento</div>
                    <div style="display:flex;gap:8px;align-items:center">
                        <div class="dot" style="width:8px;height:8px;background:var(--purple);border-radius:50%;animation:dotPulse 1s infinite ease-in-out"></div>
                        <div class="dot" style="width:8px;height:8px;background:var(--purple);border-radius:50%;animation:dotPulse 1s .15s infinite ease-in-out"></div>
                        <div class="dot" style="width:8px;height:8px;background:var(--purple);border-radius:50%;animation:dotPulse 1s .3s infinite ease-in-out"></div>
                    </div>
                </div>
            </div>
        </div>

        <div id="error" class="error" style="display:none"></div>

        <div id="results" class="results" style="display:none"></div>
    </div>

    <script>
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');
        const analyzeBtn = document.getElementById('analyzeBtn');
        const clearBtn = document.getElementById('clearBtn');
        const preview = document.getElementById('preview');
        const status = document.getElementById('status');
        const results = document.getElementById('results');
        const errorDiv = document.getElementById('error');
        let selectedFile = null;

        uploadArea.addEventListener('click', () => fileInput.click());

        uploadArea.addEventListener('dragover', (e) => { e.preventDefault(); uploadArea.classList.add('dragover'); });
        uploadArea.addEventListener('dragleave', () => { uploadArea.classList.remove('dragover'); });
        uploadArea.addEventListener('drop', (e) => { e.preventDefault(); uploadArea.classList.remove('dragover'); const files = e.dataTransfer.files; if (files.length) handleFile(files[0]); });

        fileInput.addEventListener('change', (e) => { if (e.target.files.length) handleFile(e.target.files[0]); });

        function handleFile(file){
            selectedFile = file; analyzeBtn.disabled = false; errorDiv.style.display = 'none'; results.style.display = 'none';
            if (file.type.startsWith('image/')){
                const reader = new FileReader();
                reader.onload = (e) => { preview.innerHTML = `<img src="${e.target.result}" alt="preview">`; };
                reader.readAsDataURL(file);
            } else {
                preview.innerHTML = `<div style="padding:18px;border-radius:8px;background:#f7f7f7;border:1px solid #eee;color:#444;display:inline-block">${file.name}</div>`;
            }
        }

        clearBtn.addEventListener('click', () => { selectedFile = null; analyzeBtn.disabled = true; preview.innerHTML = ''; results.style.display = 'none'; errorDiv.style.display = 'none'; status.innerHTML = ''; fileInput.value = ''; });

        analyzeBtn.addEventListener('click', async () => {
            if (!selectedFile) return;
            analyzeBtn.disabled = true; status.innerHTML = '<span class="spinner"></span> Enviando...';
            const formData = new FormData(); formData.append('file', selectedFile);
            const overlay = document.getElementById('analyzingOverlay');
            const card = document.getElementById('cardRoot');
            try{
                overlay.style.display = 'flex';
                card.classList.add('analyzing');
                const res = await fetch('/analyze', { method:'POST', body: formData });
                const data = await res.json();
                if (res.ok){ renderResults(data); status.innerHTML = 'Pronto'; }
                else { showError(data.error || 'Erro ao analisar documento'); }
            }catch(err){ showError('Erro de conexão: ' + err.message); }
            finally{ analyzeBtn.disabled = false; setTimeout(()=>{ status.innerHTML = ''; overlay.style.display = 'none'; card.classList.remove('analyzing') },1500); }
        });

        function renderResults(data){
            let html = '';
            const rows = [];
            if (data.card_holder_name) rows.push(['Nome do Titular', data.card_holder_name]);
            if (data.card_number) rows.push(['Número do Cartão', data.card_number]);
            if (data.expiry_date) rows.push(['Validade', data.expiry_date]);
            if (data.bank_name) rows.push(['Banco', data.bank_name]);

            if (!rows.length) html = '<div style="color:var(--muted)">Nenhuma informação encontrada</div>';
            else{
                rows.forEach(r => { html += `<div class="result-row"><div class="result-label">${r[0]}</div><div class="result-value">${r[1]}</div></div>` });
            }

            results.innerHTML = html; results.style.display = 'block';
        }

        function showError(msg){ errorDiv.textContent = msg; errorDiv.style.display = 'block'; status.innerHTML = ''; }
    </script>
</body>
</html>
'''


@api_bp.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@api_bp.route('/analyze', methods=['POST'])
def analyze():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Nenhum arquivo enviado'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Arquivo vazio'}), 400

        file_extension = '.' + file.filename.rsplit('.', 1)[-1] if '.' in file.filename else ''
        unique_filename = f"{uuid.uuid4()}{file_extension}"

        blob_url = upload_to_blob(file, unique_filename)

        card_info = analyze_credit_card(blob_url)

        return jsonify(card_info)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
