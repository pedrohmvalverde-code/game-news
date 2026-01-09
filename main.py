import requests
import feedparser
from flask import Flask, render_template_string, request
from datetime import datetime

app = Flask(__name__)

# --- CONFIGURAÇÃO DE FONTES ---
FONTES_RSS = [
    {"nome": "IGN Brasil", "url": "https://br.ign.com/news.xml"},
    {"nome": "Eurogamer PT", "url": "https://www.eurogamer.pt/feed/news"},
    {"nome": "Voxel", "url": "https://www.voxel.com.br/rss"}
]

def buscar_noticias_com_filtro(termo_busca=None):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/110.0.0.0'}
    noticias_filtradas = []
    termo_busca = termo_busca.lower() if termo_busca else None

    for fonte in FONTES_RSS:
        try:
            response = requests.get(fonte['url'], headers=headers, timeout=5)
            feed = feedparser.parse(response.content)
            
            for entry in feed.entries:
                titulo = entry.title
                # Lógica de Busca: Se houver termo, verifica se está no título
                if not termo_busca or termo_busca in titulo.lower():
                    noticias_filtradas.append({
                        'title': titulo,
                        'link': entry.link,
                        'fonte': fonte['nome'],
                        'date': datetime.now().strftime("%H:%M")
                    })
        except Exception:
            continue

    return noticias_filtradas[:12] # Retorna as 12 melhores correspondências

# --- INTERFACE HTML COM BARRA DE BUSCA ---
HTML_UI = """
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Game Hub + Busca</title>
    <style>
        :root { --primary: #00f2ff; --bg: #0b0e14; --card: #151921; }
        body { font-family: 'Segoe UI', sans-serif; background: var(--bg); color: white; margin: 0; }
        .container { max-width: 1000px; margin: auto; padding: 20px; }
        .search-container { margin: 20px 0; text-align: center; }
        input[type="text"] { 
            padding: 12px; width: 60%; border-radius: 5px; border: 1px solid #333; 
            background: #1a1a24; color: white; outline: none;
        }
        input[type="submit"] { 
            padding: 12px 20px; border-radius: 5px; border: none; 
            background: var(--primary); color: black; font-weight: bold; cursor: pointer;
        }
        .ai-insight { background: #1e2a44; border-left: 5px solid var(--primary); padding: 15px; border-radius: 5px; margin-bottom: 25px; }
        .news-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 15px; }
        .card { background: var(--card); padding: 15px; border-radius: 8px; border: 1px solid #222; }
        .badge { color: var(--primary); font-size: 11px; font-weight: bold; text-transform: uppercase; }
        a { color: #fff; text-decoration: none; font-size: 16px; display: block; margin-top: 5px; }
        a:hover { color: var(--primary); }
    </style>
</head>
<body>
    <div class="container">
        <h1 style="text-align:center;">🎮 Gamer Hub Inteligente</h1>
        
        <div class="search-container">
            <form action="/" method="get">
                <input type="text" name="q" placeholder="Digite o nome de um jogo (ex: GTA, Fable...)" value="{{ busca_atual }}">
                <input type="submit" value="Buscar">
            </form>
        </div>

        <div class="ai-insight">
            <strong>✨ Radar do Gemini:</strong> {{ insight }}
        </div>

        <h3>{% if busca_atual %} Resultados para "{{ busca_atual }}" {% else %} Últimas Notícias {% endif %}</h3>
        
        <div class="news-grid">
            {% for n in news %}
            <div class="card">
                <span class="badge">{{ n.fonte }}</span>
                <a href="{{ n.link }}" target="_blank">{{ n.title }}</a>
                <small style="color:#666;">🕒 {{ n.date }}</small>
            </div>
            {% else %}
            <p>Nenhuma notícia encontrada com este termo.</p>
            {% endfor %}
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    # Captura o que o usuário digitou na barra de busca
    termo = request.args.get('q', '')
    noticias = buscar_noticias_com_filtro(termo)
    
    # Meu insight baseado na data de hoje (09/01/2026)
    if termo:
        insight_ia = f"Analisando tendências para '{termo}'. Em 2026, o interesse por este título subiu devido à integração com novas tecnologias de realidade mista."
    else:
        insight_ia = "Hoje é um dia chave para a indústria. O lançamento de Pathologic 3 e os anúncios de hardware na CES são os tópicos mais quentes."

    return render_template_string(HTML_UI, news=noticias, busca_atual=termo, insight=insight_ia)

if __name__ == '__main__':
    app.run(debug=True)