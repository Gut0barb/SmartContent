"""
Gemini Imagen Service — gera imagens via Google Imagen 3 / Gemini 2.0 Flash Image Generation.
Substitui o fallback Pollinations do nanobanana_service para o carrossel e reels.
"""
import os
import base64
from concurrent.futures import ThreadPoolExecutor, as_completed
from google import genai
from google.genai import types

BRAND_CONTEXT = {
    "inteligencia_verdi": (
        "Estética de consultoria ambiental corporativa, paleta de cores azul marinho profundo e teal elétrico, "
        "estilo minimalista de visualização de dados, fundo profissional escuro, alto contraste, "
        "formas geométricas, visual tecnológico, identidade de marca SaaS premium, limpo e autoritativo"
    ),
    "verdi_educacao": (
        "Estética de educação ambiental, paleta de cores verde floresta e âmbar quente, "
        "atmosfera otimista e luminosa, texturas inspiradas na natureza, design moderno e limpo, "
        "tom educativo e acessível, público de profissionais ambientais brasileiros, "
        "vibrante e inspirador"
    ),
}


def generate_image(
    prompt: str,
    slide_index: int = 0,
    design_base: str = "verdi_educacao",
    aspect_ratio: str = "1:1",
    prefix: str = "slide",
    brand_ctx_override: str = None,
    ref_ctx_override: str = None,
) -> dict:
    """
    Gera uma imagem via Imagen 3. 
    Suporta brand_ctx_override (texto fixo da marca) e ref_ctx_override (descrição da visão).
    """
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    filename = f"{prefix}_{slide_index:02d}.png"

    if not api_key:
        return _error_result(filename, "GEMINI_API_KEY não configurada")

    brand_ctx = brand_ctx_override if brand_ctx_override else BRAND_CONTEXT.get(design_base, BRAND_CONTEXT["verdi_educacao"])
    
    ref_part = f" Siga esta referência de estilo visual: {ref_ctx_override}." if ref_ctx_override else ""

    full_prompt = (
        f"{prompt}. "
        f"Estilo visual: {brand_ctx}. {ref_part}"
        f"Alta qualidade, profissional, adequado para post em redes sociais."
    )

    client = genai.Client(api_key=api_key)

    # Tentativa 1: Gemini 3.1 Flash Image Preview (mais recente)
    result = _call_gemini_image_model(client, full_prompt, filename, "gemini-3.1-flash-image-preview")
    if result.get("b64"):
        print(f"[Gemini3.1FlashImage] Slide {slide_index} gerada com sucesso")
        return result

    print(f"[Gemini3.1FlashImage] Falhou: {result.get('error')} — tentando Gemini 2.5 Flash Image...")

    # Tentativa 2: Gemini 2.5 Flash Image
    result = _call_gemini_image_model(client, full_prompt, filename, "gemini-2.5-flash-image")
    if result.get("b64"):
        print(f"[Gemini2.5FlashImage] Slide {slide_index} gerada com sucesso")
        return result

    print(f"[Gemini2.5FlashImage] Falhou: {result.get('error')} — tentando Gemini 3 Pro Image...")

    # Tentativa 3: Gemini 3 Pro Image Preview
    result = _call_gemini_image_model(client, full_prompt, filename, "gemini-3-pro-image-preview")
    if result.get("b64"):
        print(f"[Gemini3ProImage] Slide {slide_index} gerada com sucesso")
        return result

    print(f"[Gemini3ProImage] Falhou: {result.get('error')}")
    return _error_result(filename, result.get("error", "Todos os providers falharam"))


def generate_carousel_images(
    theme: str,
    design_base: str,
    slide_prompts: list[str] | None = None,
    count: int = 10,
    context: str = "slide de carrossel do Instagram, formato quadrado 1:1, fundo com identidade de marca",
    progress_callback: callable = None,
    brand_ctx_override: str = None,
    ref_ctx_override: str = None,
) -> list[dict]:
    """Gera `count` imagens para slides de carrossel em paralelo."""
    results = [None] * count
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {}
        for i in range(count):
            if slide_prompts and i < len(slide_prompts):
                prompt = slide_prompts[i]
            else:
                variation = f", variação de composição {i + 1}" if count > 1 else ""
                prompt = f"Visual profissional de alta qualidade sobre '{theme}', {context}, conteúdo de marca{variation}"
            
            future = executor.submit(
                generate_image, 
                prompt=prompt, 
                slide_index=i + 1, 
                design_base=design_base, 
                prefix="carousel_slide",
                brand_ctx_override=brand_ctx_override,
                ref_ctx_override=ref_ctx_override
            )
            futures[future] = i

        for future in as_completed(futures):
            idx = futures[future]
            res = future.result()
            results[idx] = res
            if progress_callback:
                progress_callback(idx + 1, count, "carousel")
                
    return results


def generate_reel_images(
    theme: str,
    design_base: str,
    count: int = 3,
    progress_callback: callable = None,
    brand_ctx_override: str = None,
    ref_ctx_override: str = None,
) -> list[dict]:
    """Gera `count` imagens de capa para Reels em paralelo."""
    results = [None] * count
    with ThreadPoolExecutor(max_workers=count) as executor:
        futures = {}
        for i in range(count):
            prompt = (
                f"Imagem de capa para Reel do Instagram sobre '{theme}', formato vertical 9:16, "
                f"visual impactante para redes sociais, espaço para tipografia em destaque, reel {i + 1} de {count}"
            )
            future = executor.submit(
                generate_image, 
                prompt=prompt, 
                slide_index=i + 1, 
                design_base=design_base, 
                aspect_ratio="9:16", 
                prefix="reel_cover",
                brand_ctx_override=brand_ctx_override,
                ref_ctx_override=ref_ctx_override
            )
            futures[future] = i
        
        for future in as_completed(futures):
            idx = futures[future]
            res = future.result()
            results[idx] = res
            if progress_callback:
                progress_callback(idx + 1, count, "reels")
    return results


def generate_social_post_images(
    theme: str,
    design_base: str,
    post_prompts: list[str],
    platform: str = "instagram",
    progress_callback: callable = None,
    brand_ctx_override: str = None,
    ref_ctx_override: str = None,
) -> list[dict]:
    """Gera imagens para posts individuais em paralelo."""
    count = len(post_prompts)
    results = [None] * count
    aspect_ratio = "1:1" if platform == "instagram" else "1.91:1"
    prefix = f"post_{platform}"

    with ThreadPoolExecutor(max_workers=count) as executor:
        futures = {}
        for i, prompt in enumerate(post_prompts):
            future = executor.submit(
                generate_image, 
                prompt=prompt, 
                slide_index=i + 1, 
                design_base=design_base, 
                aspect_ratio=aspect_ratio, 
                prefix=prefix,
                brand_ctx_override=brand_ctx_override,
                ref_ctx_override=ref_ctx_override
            )
            futures[future] = i
        
        for future in as_completed(futures):
            idx = futures[future]
            res = future.result()
            results[idx] = res
            if progress_callback:
                progress_callback(idx + 1, count, f"post_{platform}")
    return results


def generate_newsletter_images(
    image_prompts: list[str],
    design_base: str = "verdi_educacao",
    brand_ctx_override: str = None,
    ref_ctx_override: str = None,
) -> list[dict]:
    """Gera imagens widescreen 16:9 para cada seção da newsletter em paralelo."""
    count = len(image_prompts)
    results = [None] * count

    with ThreadPoolExecutor(max_workers=min(count, 4)) as executor:
        futures = {}
        for i, prompt in enumerate(image_prompts):
            full_prompt = (
                f"Imagem editorial profissional widescreen para newsletter de educação ambiental: {prompt}. "
                f"Formato 16:9, visual de alto impacto, qualidade editorial premium."
            )
            future = executor.submit(
                generate_image,
                prompt=full_prompt,
                slide_index=i + 1,
                design_base=design_base,
                aspect_ratio="16:9",
                prefix="newsletter_img",
                brand_ctx_override=brand_ctx_override,
                ref_ctx_override=ref_ctx_override,
            )
            futures[future] = i

        for future in as_completed(futures):
            idx = futures[future]
            results[idx] = future.result()

    return results


# ──────────────────────────────────────────────
# Helpers privados
# ──────────────────────────────────────────────

def _call_gemini_image_model(client, prompt: str, filename: str, model: str) -> dict:
    """
    Chama um modelo Gemini com capacidade de geração de imagem via responseModalities.
    Compatível com: gemini-2.5-flash-image, gemini-3-pro-image-preview, gemini-3.1-flash-image-preview
    """
    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"]
            ),
        )
        for part in response.candidates[0].content.parts:
            if hasattr(part, "inline_data") and part.inline_data is not None:
                data = part.inline_data.data
                mime_type = part.inline_data.mime_type or "image/png"
                if isinstance(data, bytes):
                    b64 = base64.b64encode(data).decode("utf-8")
                else:
                    b64 = data  # já é base64
                ext = "jpg" if "jpeg" in mime_type else "png"
                fname = filename.rsplit(".", 1)[0] + f".{ext}"
                source = model.replace("models/", "").replace("-", "_")
                return {"b64": b64, "mime_type": mime_type, "filename": fname, "source": source, "error": None}
        return _error_result(filename, f"Nenhuma parte de imagem na resposta de {model}")
    except Exception as e:
        return _error_result(filename, f"{model}: {e}")


def _error_result(filename: str, error: str) -> dict:
    return {"b64": None, "mime_type": "image/png", "filename": filename, "source": None, "error": error}
