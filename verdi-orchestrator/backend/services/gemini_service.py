import os
import re
import json
from google import genai


def _get_client():
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return None
    try:
        return genai.Client(api_key=api_key)
    except Exception as e:
        print(f"Failed to initialize GenAI client: {e}")
        return None


def _call_gemini(prompt: str) -> str | None:
    client = _get_client()
    if not client:
        return None
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text
    except Exception as e:
        err = (
            f"!!! ERRO CRÍTICO GEMINI API !!!\n"
            f"Tipo: {type(e).__name__}\nDetalhes: {e}\n\n"
            f"-> Se for '429 RESOURCE_EXHAUSTED', sua cota gratuita do Google acabou para o dia."
        )
        print(err)
        return err


# ──────────────────────────────────────────────────────────────────────────────
# Script / conteúdo textual principal
# ──────────────────────────────────────────────────────────────────────────────

def generate_script(theme: str, products: list[str], duration: int, specialists: list[dict]) -> str | None:
    """Gera o rascunho principal de conteúdo para todos os produtos solicitados."""
    roles_text = ", ".join([f"{s['name']} ({s['role']})" for s in specialists])
    produtos_str = ", ".join(products)

    prompt = f"""
Atue como um time de especialistas altamente técnicos da Verdi Educação Ambiental: {roles_text}.
A tarefa: Elaborar conteúdo sobre o tema "{theme}".

IDIOMA OBRIGATÓRIO: Todo o conteúdo gerado — textos, legendas, roteiros, títulos, descrições e PROMPTS DE IMAGEM —
deve ser escrito EXCLUSIVAMENTE em Português Brasileiro. Não use inglês em nenhuma parte da resposta.

DIRETRIZ TÉCNICA OBRIGATÓRIA: Todo o conteúdo gerado DEVE citar explicitamente as referências técnicas
aplicáveis (normativas ABNT, ISO, resoluções CONAMA, legislações vigentes, literatura científica pertinente).
O embasamento científico e regulatório é inegociável para a Verdi.

ATENÇÃO: Gere APENAS e OBRIGATORIAMENTE os seguintes produtos solicitados: {produtos_str}.
"""

    if "artigos" in products:
        comprimento = "~1200 palavras (Blog Técnico)"
        prompt += f"""
[START_ARTIGO]
(Redija um paper técnico completo em formato Markdown com título, introdução, desenvolvimento
estruturado em seções, conclusão e referências. Comprimento: {comprimento}.
Cite normativas, legislações e literatura científica ao longo do texto.)
[END_ARTIGO]
"""

    if "reels_roteiro" in products:
        prompt += """
[START_REELS]
(Escreva 3 roteiros completos para Reels do Instagram sobre o tema, cada um com:
- GANCHO (primeiros 3 segundos — frase impactante que prende atenção)
- CORPO (desenvolvimento de 30-45 segundos, linguagem direta e educativa)
- CTA (chamada para ação clara: seguir, comentar, acessar link na bio)
- SUGESTÃO VISUAL (1-2 linhas descrevendo o tipo de imagem/cena ideal para o reel)
- HASHTAGS (10-15 hashtags relevantes em português e inglês)
Separe cada reel com "--- REEL X ---")
[END_REELS]
"""

    if "carrossel_instagram" in products:
        prompt += """
[START_CARROSSEL]
(Crie um carrossel completo para Instagram com 8-10 slides sobre o tema:
SLIDE 1 — CAPA: Título impactante + subtítulo curto (máx. 15 palavras)
SLIDES 2-8 — CONTEÚDO: Para cada slide, forneça:
  - TÍTULO DO SLIDE (máx. 8 palavras)
  - TEXTO PRINCIPAL (2-4 bullet points concisos, linguagem acessível)
  - SUGESTÃO VISUAL (descrição de imagem de fundo ideal para gerar via IA)
SLIDE FINAL — CTA: Frase de encerramento + chamada para ação + hashtags principais (5-8)
Separe cada slide com "--- SLIDE X ---")
[END_CARROSSEL]
"""

    if "video_aula" in products:
        prompt += """
[START_VIDEO_AULA]
(Redija um roteiro completo de vídeo aula em formato longo, com aproximadamente 20-30 minutos de conteúdo. 
Estruture em:
1. INTRODUÇÃO (Abertura, objetivos de aprendizagem, contexto técnico inicial).
2. DESENVOLVIMENTO (Mínimo 5 seções detalhadas, aprofundando em legislações, normas técnicas ABNT/ISO/CONAMA e estudos de caso reais). 
3. CONCLUSÃO e RECAPITULAÇÃO.
4. REFERÊNCIAS BIBLIOGRÁFICAS E NORMATIVAS.
O tom deve ser altamente técnico, profissional e educativo.)
[END_VIDEO_AULA]
"""

    if "post_instagram" in products:
        prompt += """
[START_POST_INSTAGRAM]
(Crie X posts para Instagram sobre o tema. Para cada post:
POST [N]:
LEGENDA: Texto persuasivo, emojis, CTA.
HASHTAGS: 5-8 hashtags.
PROMPT DE IMAGEM: Descrição visual 1:1 em português brasileiro para gerar via IA.)
[END_POST_INSTAGRAM]
"""

    if "post_linkedin" in products:
        prompt += """
[START_POST_LINKEDIN]
(Crie X posts para LinkedIn sobre o tema. Para cada post:
POST [N]:
TEXTO: Tom profissional, insights técnicos, estrutura de artigo curto.
HASHTAGS: 3-5 hashtags.
PROMPT DE IMAGEM: Descrição visual profissional 1.91:1 em português brasileiro para gerar via IA.)
[END_POST_LINKEDIN]
"""

    prompt += "\nSubstitua as instruções entre parênteses pelo conteúdo real. Garanta que TODAS as tags solicitadas acima estejam presentes na resposta final."

    return _call_gemini(prompt)


# ──────────────────────────────────────────────────────────────────────────────
# YouTube SEO Metadata
# ──────────────────────────────────────────────────────────────────────────────

def generate_seo_metadata(script: str) -> str:
    prompt = f"""
Atue como um Especialista Ph.D. em SEO e CTR para YouTube, um Arquiteto de Descrições e um Especialista em Tags SEO.
Aqui está o conteúdo aprovado gerado pela equipe Verdi:

---
{script}
---

Com base exclusivamente nele, crie os seguintes metadados para o YouTube:

1. TÍTULOS (Método Joba e Ph.D.):
- Gere 5 opções com foco em elementos intrigantes, benefício claro, gatilho de curiosidade e concisão (< 60 caracteres).
- Gere mais 5 opções usando os formatos do Método Joba: "Como [X] mesmo com [Y]", "[X] anos de experiência em [Y] min", "A melhor estratégia para [X]", etc.

2. DESCRIÇÃO PREMIUM:
- Um parágrafo inicial (Hook) de 2 a 3 linhas com emojis resumindo o maior benefício para reter atenção.
- OBRIGATÓRIO: Em seguida, pule uma linha e insira estritamente o texto:
  Acesse nosso portal oficial da Verdi Educação
  https://verdieducacao.com.br
- Em seguida, gere de 4 a 6 Capítulos Automáticos no formato "00:00 - [Título Instigante]".
- Finalize a descrição com o seguinte rodapé EXATO E COMPLETO:
  ---
  **Conheça a Verdi Educação:**
  A Verdi Educação é referência em treinamentos e capacitação corporativa práticos para as áreas de Meio Ambiente, Gerenciamento de Áreas Contaminadas, Sustentabilidade (ESG) e HSE! 🌿👷 Transforme o conhecimento do seu time com nossos especialistas de mercado! 🚀

  **Nossos Cursos Digitais:**
  https://verdieducacao.com.br

  🚀 **Vamos nos conectar?**
  🌐 Site Oficial: https://verdieducacao.com.br
  🔗 LinkedIn: https://br.linkedin.com/company/verdi-educa%C3%A7%C3%A3o
  📸 Instagram: https://www.instagram.com/verdieducacao/
  ---

3. TAGS SEO:
- 2-3 Tags de Foco principal.
- 5-8 Tags de Cauda Longa (dúvidas de usuários).
- 2 Tags de Marca: "Verdi Educação", "Verdi Meio Ambiente".
- Responda apenas com a lista completa, separada por vírgulas.
"""
    result = _call_gemini(prompt)
    return result or "Erro na extração de SEO pelo Gemini."


# ──────────────────────────────────────────────────────────────────────────────
# Instagram Reels — roteiro detalhado com prompts de imagem
# ──────────────────────────────────────────────────────────────────────────────

def generate_reels_content(theme: str, script: str, design_base: str, specialists: list[dict]) -> dict:
    """
    Gera roteiros completos para Instagram Reels com sugestões visuais ricas.
    Retorna dict com lista de reels prontos para publicação.
    """
    roles_text = ", ".join([f"{s['name']} ({s['role']})" for s in specialists])
    brand_voice = _brand_voice(design_base)

    prompt = f"""
Você é o Agente de Marketing e Design da Verdi ({brand_voice}).
Equipe técnica de referência: {roles_text}.
Tema: "{theme}"

Com base no conteúdo técnico abaixo, crie 3 roteiros COMPLETOS e DISTINTOS para Reels do Instagram.
Cada roteiro deve estar 100% pronto para publicação, com linguagem acessível mas embasamento técnico.

Conteúdo de referência:
---
{script[:3000]}
---

Para cada Reel, use EXATAMENTE este formato:

=== REEL [N] ===
TÍTULO: [título curto para identificar internamente]
DURAÇÃO: [entre 30 e 60 segundos]

GANCHO (0-3s):
[Frase de abertura impactante — deve criar curiosidade ou surpresa imediata]

CORPO (3s-45s):
[Texto completo do roteiro, linguagem de fala natural, dividido em blocos de 2-3 frases.
Inclua 1 dado estatístico ou referência normativa de forma acessível.]

CTA (últimos 5s):
[Chamada para ação específica e direta]

LEGENDA INSTAGRAM:
[Legenda completa com emojis, texto de até 2200 caracteres, tom {brand_voice}]

HASHTAGS:
[20 hashtags: 5 de alto volume, 10 de nicho técnico, 5 de marca Verdi]

PROMPT DE IMAGEM CAPA:
[Descrição detalhada em português brasileiro para gerar a imagem de capa do Reel via IA.
Inclua: tema visual, composição, paleta de cores, estilo, atmosfera.]

PROMPT DE IMAGEM BACKGROUND:
[Descrição detalhada em português brasileiro para gerar imagem de fundo do Reel via IA.]
=== FIM REEL [N] ===

Gere os 3 Reels completos agora.
"""
    result = _call_gemini(prompt)
    return {"raw": result or "Erro na geração de Reels.", "theme": theme, "design_base": design_base}


# ──────────────────────────────────────────────────────────────────────────────
# Instagram Carrossel — slides com prompts de imagem
# ──────────────────────────────────────────────────────────────────────────────

def generate_carousel_content(theme: str, script: str, design_base: str, specialists: list[dict]) -> dict:
    """
    Gera carrossel completo para Instagram com conteúdo por slide e prompts de imagem.
    Retorna dict com estrutura de slides prontos.
    """
    roles_text = ", ".join([f"{s['name']} ({s['role']})" for s in specialists])
    brand_voice = _brand_voice(design_base)

    prompt = f"""
Você é o Agente de Marketing e Design da Verdi ({brand_voice}).
Equipe técnica de referência: {roles_text}.
Tema: "{theme}"

Crie UM CARROSSEL COMPLETO para Instagram com EXATAMENTE 10 SLIDES. 
O conteúdo deve ser 100% pronto para publicação, com tom {brand_voice}.
Linguagem técnica tornada acessível para profissionais de meio ambiente.

Conteúdo técnico de referência:
---
{script[:3000]}
---

REGRAS RÍGIDAS DE FORMATAÇÃO:
Para cada slide, você DEVE escrever EXATAMENTE este bloco:

=== SLIDE [N] ===
TÍTULO: [máx. 8 palavras]
SUBTÍTULO: [máx. 12 palavras]
CORPO:
• [Bullet point 1]
• [Bullet point 2]
• [Bullet point 3 — opcional]
NOTA TÉCNICA: [Referência normativa ou dado técnico real]
PROMPT DE IMAGEM: [Descrição detalhada em português brasileiro para a IA gerar a imagem. Deve ser a ÚLTIMA LINHA do bloco do slide.]
=== FIM SLIDE [N] ===

ESTRUTURA SUGERIDA:
SLIDE 1: Capa com título gancho.
SLIDES 2-9: Desenvolvimento técnico progressivo (conceitos, desafios, soluções, legislação).
SLIDE 10: Call to Action (CTA) e contatos Verdi.

Gere os 10 slides completos agora.
"""
    result = _call_gemini(prompt)
    return {"raw": result or "Erro na geração do Carrossel.", "theme": theme, "design_base": design_base}


# ──────────────────────────────────────────────────────────────────────────────
# Helpers internos
# ──────────────────────────────────────────────────────────────────────────────

def generate_newsletter_content(topics: list[str], design_base: str = "verdi_educacao") -> dict | None:
    """
    Gera conteúdo editorial completo para newsletter com até 4 tópicos.
    Retorna dict estruturado pronto para montagem HTML.
    """
    from datetime import datetime
    voice = _brand_voice(design_base)
    topics_list = "\n".join([f"- Tópico {i+1}: {t}" for i, t in enumerate(topics)])
    num_topics = len(topics)
    now = datetime.now()
    months = ["Janeiro","Fevereiro","Março","Abril","Maio","Junho","Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"]
    mes_ano = f"{months[now.month-1]} de {now.year}"

    prompt = f"""
Você é o time editorial da Verdi Educação Ambiental — especialistas em meio ambiente, HSE, sustentabilidade e educação corporativa. ({voice})

Crie conteúdo completo para uma newsletter HTML profissional com {num_topics} tópico(s):

{topics_list}

OBJETIVO DA NEWSLETTER:
- Chamar leitores para artigos, cursos, palestras e o site verdieducacao.com.br
- Textos MUITO chamativos, urgentes e persuasivos — as pessoas precisam sentir que perderão algo se não clicarem
- Misturar informação técnica de qualidade com chamadas de ação comerciais
- Tom: apaixonado por meio ambiente + autoridade técnica + senso de urgência

Retorne APENAS um JSON válido (sem markdown, sem ```json, sem texto antes ou depois do JSON):

{{
  "edicao": "Edição {now.month:02d}/{now.year}",
  "mes_ano": "{mes_ano}",
  "topicos": [
    {{
      "categoria": "🌿 Nome da Categoria (escolha emoji e categoria que combine com o tópico)",
      "titulo": "Título chamativo e urgente com verbo de ação (máx. 80 chars)",
      "subtitulo": "Subtítulo que complementa e gera curiosidade (máx. 120 chars)",
      "pontos": [
        "Ponto revelador com dado técnico ou norma específica ABNT/ISO/CONAMA",
        "Ponto que mostra consequência prática urgente para o profissional",
        "Ponto que conecta ao site verdieducacao.com.br ou a um curso/palestra",
        "Ponto com gatilho emocional ou de escassez"
      ],
      "paragrafo": "Parágrafo completo de 3-4 frases persuasivas e tecnicamente embasadas sobre o tema. Mencione legislação quando pertinente. Termine com gancho para o site da Verdi.",
      "destaque": "💡 Frase de destaque impactante — revele uma ferramenta, recurso ou oportunidade exclusiva da Verdi Educação para este tema. Inclua chamada para verdieducacao.com.br.",
      "imagem_prompt": "Descrição visual detalhada em português para gerar imagem editorial profissional: cenário relacionado ao tópico, composição, iluminação natural, paleta verde floresta e âmbar, atmosfera de educação ambiental de alto nível."
    }}
  ]
}}

Gere {num_topics} objeto(s) no array topicos com conteúdo único e diferenciado para cada tópico.
"""
    result = _call_gemini(prompt)
    if not result:
        return None

    try:
        cleaned = result.strip()
        cleaned = re.sub(r'^```(?:json)?\s*\n?', '', cleaned)
        cleaned = re.sub(r'\n?```\s*$', '', cleaned)
        return json.loads(cleaned)
    except Exception as e:
        print(f"[Newsletter] Erro ao parsear JSON do Gemini: {e}")
        print(f"[Newsletter] Raw (primeiros 600 chars): {result[:600]}")
        return None


def _brand_voice(design_base: str) -> str:
    if design_base == "inteligencia_verdi":
        return (
            "Inteligência Verdi — tom corporativo, direto, autoridade técnica, "
            "linguagem de consultoria de alto nível, foco em tomadores de decisão e gestores"
        )
    return (
        "Verdi Educação — tom educativo e inspirador, acessível e motivador, "
        "foco em profissionais em formação e equipes técnicas operacionais"
    )
