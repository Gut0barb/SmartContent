import os
from google import genai
from services.nanobanana_service import generate_image_url


# ──────────────────────────────────────────────────────────────────────────────
# Design tokens por base de marca
# ──────────────────────────────────────────────────────────────────────────────

DESIGN_TOKENS = {
    "inteligencia_verdi": {
        "primary": "#0D47A1",        # Deep navy blue
        "secondary": "#00BCD4",      # Electric teal
        "accent": "#FFD600",         # Gold accent
        "bg": "#0A0E1A",             # Dark background
        "surface": "#111827",        # Dark surface
        "text": "#E2E8F0",           # Light text
        "text_muted": "#94A3B8",
        "gradient": "linear-gradient(135deg, #0D47A1, #00BCD4)",
        "mermaid_primary": "#0D3080",
        "mermaid_border": "#00BCD4",
        "mermaid_text": "#FFFFFF",
        "mermaid_line": "#00BCD4",
        "font": "Inter, sans-serif",
        "logo_text": "Inteligência Verdi",
        "logo_subtitle": "Consultoria & SaaS Ambiental",
    },
    "verdi_educacao": {
        "primary": "#2E7D32",        # Forest green
        "secondary": "#F57F17",      # Warm amber
        "accent": "#1565C0",         # Educational blue
        "bg": "#F8FAF5",             # Light warm background
        "surface": "#FFFFFF",
        "text": "#1B3A1F",           # Dark green text
        "text_muted": "#6B7280",
        "gradient": "linear-gradient(135deg, #2E7D32, #66BB6A)",
        "mermaid_primary": "#C8E6C9",
        "mermaid_border": "#2E7D32",
        "mermaid_text": "#1B3A1F",
        "mermaid_line": "#388E3C",
        "font": "Inter, sans-serif",
        "logo_text": "Verdi Educação",
        "logo_subtitle": "Capacitação Ambiental & HSE",
    },
}


def get_tokens(design_base: str) -> dict:
    return DESIGN_TOKENS.get(design_base, DESIGN_TOKENS["verdi_educacao"])


# ──────────────────────────────────────────────────────────────────────────────
# Main generator
# ──────────────────────────────────────────────────────────────────────────────

def generate_notebooklm_artifacts(
    theme: str, 
    article_content: str, 
    design_base: str = "verdi_educacao",
    brand_tokens: dict = None
) -> str:
    """
    Simula o NotebookLM gerando um Study Guide e um Mind Map Mermaid
    usando Gemini, e retornando um dashboard visual HTML completo.
    """
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Erro: Nenhuma API Key do Gemini encontrada para o NotebookLM.")
        return "Erro: API Key não encontrada."

    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        print(f"Failed to initialize GenAI client: {e}")
        return "Erro ao inicializar cliente GenAI."

    # Prioriza tokens da marca, senão usa o design_base legacional
    base_tk = get_tokens(design_base)
    tk = {**base_tk, **brand_tokens} if brand_tokens else base_tk
    print(f"[NotebookLM] Gerando Dashboard — tema: {theme} | marca_dinamica: {bool(brand_tokens)}")

    mindmap_prompt = f"""Você é um especialista em diagramas Mermaid.js.
Baseado no conteúdo abaixo sobre "{theme}", gere UM ÚNICO flowchart Mermaid válido.

REGRAS OBRIGATÓRIAS:
- Inicie EXATAMENTE com "graph TD" na primeira linha
- Use APENAS setas -->
- Coloque TODOS os rótulos de nós entre aspas duplas: A["Texto aqui"]
- NÃO use crases, NÃO use blocos de código markdown
- NÃO adicione comentários ou explicações — apenas o código Mermaid puro
- Use no máximo 20 nós para manter clareza
- Evite caracteres especiais como parênteses, barras ou colchetes DENTRO dos rótulos

CONTEÚDO:
{article_content[:12000]}

Retorne SOMENTE o código Mermaid, começando com "graph TD":"""

    studyguide_prompt = f"""Você é a IA do NotebookLM gerando um Guia de Estudos didático (Informações Técnicas).
Baseado no conteúdo abaixo sobre "{theme}", gere um resumo HTML completo.

REGRAS OBRIGATÓRIAS:
- Use EXCLUSIVAMENTE tags HTML: <h3>, <ul>, <li>, <p>, <strong>
- NÃO use Markdown, NÃO use crases, NÃO use blocos de código
- Organize em seções temáticas com <h3>
- MANTENHA OBRIGATORIAMENTE uma seção dedicada à LEGISLAÇÃO e normas aplicáveis (ex: <h3>⚖️ 5. Legislação Aplicável</h3>)
- Inclua pontos-chave, conceitos importantes e aplicações práticas
- Pode usar emojis nos títulos <h3>
- Retorne SOMENTE o HTML, sem DOCTYPE, sem <html>, sem <body>

CONTEÚDO:
{article_content[:12000]}

Retorne SOMENTE o HTML:"""

    infographic_prompt = f"""Você é um Designer de Infográficos Técnicos.
Baseado no conteúdo abaixo sobre "{theme}", crie um INFOGRÁFICO VISUAL em HTML/CSS (inline).

REGRAS OBRIGATÓRIAS:
- Use APENAS HTML e CSS inline (dentro de tags style ou atributos style).
- Crie uma estrutura visual atraente (ex: um fluxo de 4 passos, um funil, ou uma comparação lado a lado).
- Use cores que combinem com o tema (tons de azul, verde ou cinza profissional).
- Use ícones emoji para ilustrar os pontos.
- O design deve ser RESPONSIVO.
- Use fontes equilibradas (títulos ~1.1rem, texto ~0.9rem). EVITE fontes exageradamente grandes.
- NÃO use imagens externas, apenas formas CSS, cores e texto.
- Retorne SOMENTE o código HTML do componente (uma <div> principal), sem <html> ou <body>.

CONTEÚDO:
{article_content[:12000]}

Retorne SOMENTE o código HTML do infográfico:"""

    mindmap_code = (
        'graph TD\n'
        f'  A["{theme}"] --> B["Conteudo em processamento"]\n'
        '  B --> C["Tente novamente em instantes"]'
    )
    studyguide_html = "<p>Erro ao gerar guia de estudos.</p>"
    infographic_html = "<p>Infográfico será gerado em breve.</p>"

    try:
        print("[NotebookLM] Chamando Gemini para Mapa Mental...")
        mm_response = client.models.generate_content(model="gemini-2.5-flash", contents=mindmap_prompt)
        raw_mm = mm_response.text.strip()
        # Remove markdown code fences if model added them
        raw_mm = raw_mm.replace("```mermaid", "").replace("```", "").strip()
        # Fix common arrow typos
        raw_mm = raw_mm.replace("->>", "-->").replace("-->>", "-->")
        if raw_mm.startswith(("graph ", "flowchart ", "mindmap")):
            mindmap_code = raw_mm
        else:
            # Try to find the graph block inside the response
            for line in raw_mm.splitlines():
                if line.strip().startswith(("graph ", "flowchart ")):
                    mindmap_code = raw_mm[raw_mm.index(line):]
                    break
            else:
                mindmap_code = "graph TD\n" + raw_mm
        print("[NotebookLM] Mapa Mental gerado com sucesso.")
    except Exception as e:
        print(f"!!! Erro ao gerar Mapa Mental via Gemini: {type(e).__name__}: {e}")

    try:
        print("[NotebookLM] Chamando Gemini para Guia de Estudos...")
        sg_response = client.models.generate_content(model="gemini-2.5-flash", contents=studyguide_prompt)
        raw_sg = sg_response.text.strip()
        raw_sg = raw_sg.replace("```html", "").replace("```", "").strip()
        if raw_sg:
            studyguide_html = raw_sg
        print("[NotebookLM] Guia de Estudos gerado com sucesso.")
    except Exception as e:
        print(f"!!! Erro ao gerar Guia de Estudos via Gemini: {type(e).__name__}: {e}")

    try:
        print("[NotebookLM] Chamando Gemini para Infográfico Visual...")
        info_response = client.models.generate_content(model="gemini-2.5-flash", contents=infographic_prompt)
        raw_info = info_response.text.strip()
        raw_info = raw_info.replace("```html", "").replace("```", "").strip()
        if raw_info:
            infographic_html = raw_info
        print("[NotebookLM] Infográfico gerado com sucesso.")
    except Exception as e:
        print(f"!!! Erro ao gerar Infográfico via Gemini: {type(e).__name__}: {e}")

    # Generate hero image via NanoBanana (with Pollinations fallback)
    image_prompt = (
        f"A highly detailed, cinematic corporate or scientific diagram background "
        f"visualizing {theme}, elegant, professional, soft lighting, high quality"
    )
    image_url = generate_image_url(image_prompt, width=1200, height=400, design_base=design_base)
    fallback_image = "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1200&q=80"

    return _render_html(theme, mindmap_code, studyguide_html, infographic_html, image_url, fallback_image, tk)


# ──────────────────────────────────────────────────────────────────────────────
# HTML renderer
# ──────────────────────────────────────────────────────────────────────────────

def _render_html(
    theme: str,
    mindmap_code: str,
    studyguide_html: str,
    infographic_html: str,
    image_url: str,
    fallback_image: str,
    tk: dict,
) -> str:
    is_dark = tk["bg"].startswith("#0") or tk["bg"].startswith("#1")
    card_shadow = "0 4px 20px rgba(0,0,0,0.4)" if is_dark else "0 4px 20px rgba(0,0,0,0.06)"

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NotebookLM Dashboard — {theme}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <style>
        :root {{
            --bg: {tk["bg"]};
            --surface: {tk["surface"]};
            --text: {tk["text"]};
            --text-muted: {tk["text_muted"]};
            --primary: {tk["primary"]};
            --secondary: {tk["secondary"]};
            --accent: {tk["accent"]};
            --gradient: {tk["gradient"]};
            --card-shadow: {card_shadow};
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: {tk["font"]};
            background: var(--bg);
            color: var(--text);
            padding: 2rem;
            display: flex;
            flex-direction: column;
            gap: 2rem;
            align-items: center;
            min-height: 100vh;
        }}
        .brand-header {{
            text-align: center;
            padding: 1.5rem 2rem;
            background: var(--surface);
            border-radius: 16px;
            box-shadow: var(--card-shadow);
            width: 100%;
            max-width: 1200px;
            border-top: 4px solid {tk["primary"]};
        }}
        .brand-name {{
            font-size: 0.85rem;
            font-weight: 600;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: var(--primary);
            margin-bottom: 0.5rem;
        }}
        .brand-header h1 {{
            font-size: 2rem;
            font-weight: 700;
            background: var(--gradient);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 0.4rem;
        }}
        .brand-header p {{
            color: var(--text-muted);
            font-size: 0.95rem;
        }}
        .hero-image {{
            width: 100%;
            max-width: 1200px;
            height: 320px;
            object-fit: cover;
            border-radius: 16px;
            box-shadow: var(--card-shadow);
            background-color: {tk["primary"]};
        }}
        .content-container {{
            display: flex;
            flex-direction: column;
            gap: 2rem;
            max-width: 1200px;
            width: 100%;
        }}
        .card {{
            background: var(--surface);
            padding: 1.75rem;
            border-radius: 16px;
            box-shadow: var(--card-shadow);
            overflow: auto;
            border: 1px solid {tk["primary"]}22;
        }}
        .card h2 {{
            font-size: 1rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--primary);
            border-bottom: 2px solid {tk["secondary"]}44;
            padding-bottom: 0.75rem;
            margin-bottom: 1.25rem;
        }}
        .mermaid {{
            display: flex;
            justify-content: center;
        }}
        .study-guide h3 {{ color: var(--secondary); margin: 1.25rem 0 0.5rem; font-size: 0.95rem; }}
        .study-guide ul {{ padding-left: 1.25rem; margin-bottom: 0.75rem; }}
        .study-guide li {{ margin-bottom: 0.4rem; line-height: 1.6; color: var(--text); font-size: 0.9rem; }}
        .study-guide p {{ color: var(--text); font-size: 0.9rem; line-height: 1.6; margin-bottom: 0.5rem; }}
        .study-guide strong {{ color: var(--primary); }}
        .footer {{
            text-align: center;
            font-size: 0.8rem;
            color: var(--text-muted);
            padding: 1rem;
        }}
        /* Normalização do Infográfico */
        .infographic-container h1, 
        .infographic-container h2, 
        .infographic-container h3 {{ 
            font-size: 1.1rem !important; 
            color: var(--primary) !important;
            margin-bottom: 0.5rem !important;
        }}
        .infographic-container p, 
        .infographic-container li, 
        .infographic-container div {{ 
            font-size: 0.9rem !important;
            line-height: 1.5 !important;
        }}
    </style>
</head>
<body>
    <div class="brand-header">
        <p class="brand-name">{tk["logo_text"]} · {tk["logo_subtitle"]}</p>
        <h1>Dashboard de Conhecimento</h1>
        <p>Tema: <strong style="color: var(--secondary);">{theme}</strong></p>
    </div>

    <img src="{image_url}"
         onerror="this.onerror=null;this.src='{fallback_image}';"
         alt="Imagem gerada por IA para o tema {theme}"
         class="hero-image">

    <div class="content-container">
        <div class="card study-guide">
            <h2>📚 Informações técnicas</h2>
            {studyguide_html}
        </div>

        <div class="card">
            <h2>🧠 Mapa Mental do Conteúdo</h2>
            <div class="mermaid">
{mindmap_code}
            </div>
        </div>

        <div class="card infographic-container" style="background: transparent; box-shadow: none; border: none; padding: 0;">
            {infographic_html}
        </div>
    </div>

    <div class="footer">
        Gerado pela IA Verdi · {tk["logo_text"]} · verdieducacao.com.br
    </div>
    <script>
        mermaid.initialize({{
            startOnLoad: true,
            theme: 'base',
            securityLevel: 'loose',
            themeVariables: {{
                primaryColor: '{tk["mermaid_primary"]}',
                primaryTextColor: '{tk["mermaid_text"]}',
                primaryBorderColor: '{tk["mermaid_border"]}',
                lineColor: '{tk["mermaid_line"]}',
                fontFamily: '{tk["font"]}'
            }}
        }});
    </script>
</body>
</html>"""
