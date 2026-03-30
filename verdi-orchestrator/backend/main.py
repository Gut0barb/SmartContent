import os
import io
import re
import shutil
import zipfile
import json
import base64
import uuid
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import uvicorn

from services.gemini_service import (
    generate_script,
    generate_seo_metadata,
    generate_reels_content,
    generate_carousel_content,
    generate_newsletter_content,
)
from services.notebooklm_service import generate_notebooklm_artifacts
from services.imagen_service import (
    generate_carousel_images,
    generate_reel_images,
    generate_social_post_images,
    generate_newsletter_images,
)
from services.brand_service import BrandManager

load_dotenv()
print(f"DEBUG: GEMINI_API_KEY loaded: {os.getenv('GEMINI_API_KEY')[:4] if os.getenv('GEMINI_API_KEY') else 'NOT FOUND'}")
print(f"DEBUG: Image generation: Gemini Imagen 3 / Gemini 2.0 Flash (no external URL dependencies)")

HISTORY_DIR = "history"
os.makedirs(HISTORY_DIR, exist_ok=True)
METADATA_FILE = os.path.join(HISTORY_DIR, "metadata.json")

if not os.path.exists(METADATA_FILE):
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump([], f)

app = FastAPI(title="Verdi Content Orchestrator API")
print("DEBUG: FastAPI app initialized")

# Seed default brands on startup
BrandManager.seed_defaults()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3500", "http://127.0.0.1:3500",
        "http://localhost:8080", "http://127.0.0.1:8080",
        "http://localhost:8088", "http://127.0.0.1:8088",
        "http://localhost:8500", "http://127.0.0.1:8500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BrandTokens(BaseModel):
    primary: str
    secondary: str

class BrandAsset(BaseModel):
    filename: str
    type: str # "logo" | "reference"

class BrandSchema(BaseModel):
    id: str | None = None
    name: str
    tokens: BrandTokens
    visual_description: str = ""
    assets: list[BrandAsset] = []

class OrchestrationRequest(BaseModel):
    specialists: list[dict]
    products: list[str]
    theme: str
    design_base: str = "verdi_educacao"   # "verdi_educacao" | "inteligencia_verdi"
    reels_count: int = 3
    article_length: str = "medio"          # curto | medio | longo
    carousel_slides: int = 10
    posts_insta_count: int = 2
    posts_linkedin_count: int = 1
    custom_instructions: str = ""
    custom_script: str | None = None       # script revisado pela UI
    brand_id: str | None = None            # ID da marca selecionada
    selected_refs: list[str] = []          # Lista de nomes de arquivos de referência a usar
    newsletter_topics: list[str] = []      # Até 4 tópicos para a newsletter





@app.get("/health")
def health_check():
    return {"status": "ok", "service": "Verdi Content Orchestrator"}


@app.post("/api/generate_script")
async def generate_script_endpoint(req: OrchestrationRequest):
    print(f"Generating script for theme: {req.theme}")
    ai_content = generate_script(req.theme, req.products, 0, req.specialists)
    if not ai_content:
        ai_content = "Erro na geração do LLM. Verifique a GEMINI_API_KEY no servidor."
    # Strip section tags before sending to the review modal
    cleaned = re.sub(r'\[(?:START|END)_\w+\]', '', ai_content).strip()
    return {"script": cleaned}


@app.post("/api/orchestrate")
async def orchestrate(req: OrchestrationRequest):
    """
    Orquestra a geração de múltiplos produtos em um fluxo de Streaming (Progresso Real-time).
    """

    async def generate_event_stream():
        try:
            # ── 1. Preparação Brand/Context ──────────────────────────────────────
            brand_id = req.brand_id
            brand_config = BrandManager.get_brand(brand_id) if brand_id else None
            
            # Contexto visual da marca
            brand_ctx = brand_config.get("visual_description") if brand_config else None
            
            # Contexto de referências visuais (Vision)
            ref_ctx = ""
            if brand_id and req.selected_refs:
                yield json.dumps({"status": "progress", "progress": 7, "message": "Analisando referências visuais com Gemini Vision..."}) + "\n"
                api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
                ref_ctx = BrandManager.describe_references(brand_id, req.selected_refs, api_key)

            # Design tokens para o Dashboard/HTML
            # Se não houver marca, usa o design_base legacional
            tokens = brand_config.get("tokens") if brand_config else None

            # ── 2. Conteúdo ──────────────────────────────────────────────────────
            ai_content = req.custom_script if (req.custom_script and req.custom_script.strip()) else "Script base não fornecido"
            
            yield json.dumps({"status": "progress", "progress": 9, "message": "Iniciando orquestração..."}) + "\n"

            files_output: dict[str, str | bytes | None] = {}
            binary_files: set[str] = set()

            # ── 2. Artigo técnico ──────────────────────────────────────────────────
            if "artigos" in req.products:
                yield json.dumps({"status": "progress", "progress": 10, "message": "Extraindo artigo técnico..."}) + "\n"
                files_output["artigo_tecnico.md"] = _extract_tagged_section(ai_content, "ARTIGO")

            # ── 3. NotebookLM — Dashboard Visual ───────────────────────────────────
            if any(p in req.products for p in ["artigos", "reels_roteiro", "carrossel_instagram", "video_aula"]):
                yield json.dumps({"status": "progress", "progress": 15, "message": "Gerando Dashboard (Study Guide + Mapa Mental)..."}) + "\n"
                # NotebookLM agora aceita brand_tokens dinâmicos
                notebooklm_html = generate_notebooklm_artifacts(
                    req.theme, ai_content, req.design_base, brand_tokens=tokens
                )
                files_output["notebooklm_dashboard.html"] = notebooklm_html

            # ── 4. YouTube SEO Metadata ────────────────────────────────────────────
            if "youtube_metadata" in req.products:
                yield json.dumps({"status": "progress", "progress": 20, "message": "Gerando SEO para YouTube..."}) + "\n"
                files_output["youtube_metadata.md"] = generate_seo_metadata(ai_content)

            # ── 5. Instagram Reels ─────────────────────────────────────────────────
            if "reels_roteiro" in req.products:
                yield json.dumps({"status": "progress", "progress": 25, "message": "Gerando roteiros de Reels..."}) + "\n"
                reels_data = generate_reels_content(req.theme, ai_content, req.design_base, req.specialists)
                
                yield json.dumps({"status": "progress", "progress": 30, "message": "Gerando capas de Reels em paralelo..."}) + "\n"
                
                reel_image_results = generate_reel_images(
                    req.theme, req.design_base, count=3,
                    brand_ctx_override=brand_ctx, ref_ctx_override=ref_ctx
                )
                reels_data["image_results"] = reel_image_results
                reels_md = _format_reels_markdown(reels_data)
                files_output["reels_instagram.md"] = reels_md
                files_output["reels_raw.json"] = json.dumps({k: v for k, v in reels_data.items() if k != "image_results"}, ensure_ascii=False, indent=2)
                
                for img in reel_image_results:
                    if img.get("b64"):
                        key = f"imagens_reels/{img['filename']}"
                        files_output[key] = img["b64"]; binary_files.add(key)

            # ── 6. Instagram Carrossel ─────────────────────────────────────────────
            if "carrossel_instagram" in req.products:
                yield json.dumps({"status": "progress", "progress": 40, "message": "Estruturando slides do carrossel..."}) + "\n"
                carousel_data = generate_carousel_content(req.theme, ai_content, req.design_base, req.specialists)
                real_prompts = _extract_carousel_prompts(carousel_data["raw"])
                
                yield json.dumps({"status": "progress", "progress": 45, "message": f"Gerando {len(real_prompts)} imagens do carrossel em paralelo..."}) + "\n"
                
                carousel_image_results = generate_carousel_images(
                    req.theme, req.design_base, slide_prompts=real_prompts, 
                    count=req.carousel_slides,
                    brand_ctx_override=brand_ctx, ref_ctx_override=ref_ctx
                )
                carousel_data["image_results"] = carousel_image_results
                carousel_md = _format_carousel_markdown(carousel_data)
                files_output["carrossel_instagram.md"] = carousel_md
                files_output["carrossel_raw.json"] = json.dumps({k: v for k, v in carousel_data.items() if k != "image_results"}, ensure_ascii=False, indent=2)
                
                for img in carousel_image_results:
                    if img.get("b64"):
                        key = f"imagens_carrossel/{img['filename']}"
                        files_output[key] = img["b64"]; binary_files.add(key)
                
                yield json.dumps({"status": "progress", "progress": 75, "message": "Imagens do carrossel concluídas."}) + "\n"

            # ── 7. Instagram Posts ────────────────────────────────────────────────
            if "post_instagram" in req.products:
                yield json.dumps({"status": "progress", "progress": 80, "message": "Gerando posts do Instagram..."}) + "\n"
                posts_data = _extract_post_data(ai_content, "POST_INSTAGRAM")
                post_prompts = [p["image_prompt"] for p in posts_data if p["image_prompt"]]
                post_image_results = generate_social_post_images(
                    req.theme, req.design_base, post_prompts, platform="instagram",
                    brand_ctx_override=brand_ctx, ref_ctx_override=ref_ctx
                )
                
                files_output["posts_instagram.md"] = "# Posts Insta\n\n" + "\n\n---\n\n".join([p["text"] for p in posts_data])
                for img in post_image_results:
                    if img.get("b64"):
                        key = f"posts_instagram/{img['filename']}"; files_output[key] = img["b64"]; binary_files.add(key)

            # ── 8. LinkedIn Posts ──────────────────────────────────────────────────
            if "post_linkedin" in req.products:
                yield json.dumps({"status": "progress", "progress": 85, "message": "Gerando posts do LinkedIn..."}) + "\n"
                posts_data = _extract_post_data(ai_content, "POST_LINKEDIN")
                post_prompts = [p["image_prompt"] for p in posts_data if p["image_prompt"]]
                post_image_results = generate_social_post_images(
                    req.theme, req.design_base, post_prompts, platform="linkedin",
                    brand_ctx_override=brand_ctx, ref_ctx_override=ref_ctx
                )
                
                files_output["posts_linkedin.md"] = "# Posts LinkedIn\n\n" + "\n\n---\n\n".join([p["text"] for p in posts_data])
                for img in post_image_results:
                    if img.get("b64"):
                        key = f"posts_linkedin/{img['filename']}"; files_output[key] = img["b64"]; binary_files.add(key)

            # ── 9. Newsletter HTML ────────────────────────────────────────────────
            if "newsletter" in req.products:
                topics = [t for t in req.newsletter_topics if t.strip()]
                if topics:
                    yield json.dumps({"status": "progress", "progress": 88, "message": f"Gerando conteúdo editorial da newsletter ({len(topics)} tópicos)..."}) + "\n"
                    nl_content = generate_newsletter_content(topics, req.design_base)

                    if nl_content:
                        nl_topicos = nl_content.get("topicos", [])
                        nl_prompts = [t.get("imagem_prompt", f"Imagem profissional sobre {topics[i]}") for i, t in enumerate(nl_topicos)]

                        yield json.dumps({"status": "progress", "progress": 91, "message": f"Gerando {len(nl_prompts)} imagem(ns) da newsletter em paralelo..."}) + "\n"
                        nl_images = generate_newsletter_images(
                            nl_prompts, req.design_base,
                            brand_ctx_override=brand_ctx, ref_ctx_override=ref_ctx
                        )

                        yield json.dumps({"status": "progress", "progress": 93, "message": "Montando HTML final da newsletter..."}) + "\n"
                        nl_html = _assemble_newsletter_html(nl_content, nl_images)
                        files_output["newsletter.html"] = nl_html
                    else:
                        files_output["newsletter_erro.txt"] = "Erro ao gerar conteúdo da newsletter. Verifique os tópicos informados."

            # ── Finalização e ZIP ─────────────────────────────────────────────────
            yield json.dumps({"status": "progress", "progress": 95, "message": "Empacotando resultados..."}) + "\n"
            
            files_output["gemini_raw_output.md"] = re.sub(r'\[(?:START|END)_\w+\]', '', ai_content).strip()
            files_output["verdi_metadados.json"] = json.dumps({**req.model_dump(), "generated_at": datetime.now().isoformat()}, ensure_ascii=False, indent=2)

            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zf:
                for filename, content in files_output.items():
                    if content is not None:
                        if filename in binary_files:
                            zf.writestr(filename, base64.b64decode(content))
                        else:
                            zf.writestr(filename, content)
            
            # Persistir
            gen_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + str(uuid.uuid4())[:8]
            gen_dir = os.path.join(HISTORY_DIR, gen_id)
            os.makedirs(gen_dir, exist_ok=True)
            zip_path = os.path.join(gen_dir, "verdi_orchestration_results.zip")
            with open(zip_path, "wb") as f:
                f.write(zip_buffer.getvalue())
            
            # Metadata
            if os.path.exists(METADATA_FILE):
                with open(METADATA_FILE, "r", encoding="utf-8") as f: metadata_list = json.load(f)
            else:
                metadata_list = []
            
            metadata_list.insert(0, {"id": gen_id, "theme": req.theme, "products": req.products, "design_base": req.design_base, "date": datetime.now().strftime("%d/%m/%Y %H:%M:%S")})
            with open(METADATA_FILE, "w", encoding="utf-8") as f: json.dump(metadata_list, f, indent=2, ensure_ascii=False)

            zip_b64 = base64.b64encode(zip_buffer.getvalue()).decode("utf-8")

            # FINAL EVENT
            yield json.dumps({
                "status": "completed",
                "progress": 100,
                "zip_base64": zip_b64,
                "files": files_output,
                "gen_id": gen_id
            }) + "\n"

        except Exception as e:
            import traceback
            print(f"ERRO NA ORQUESTRACAO: {e}")
            traceback.print_exc()
            yield json.dumps({"status": "error", "message": str(e)}) + "\n"

    return StreamingResponse(generate_event_stream(), media_type="application/json")


# ──────────────────────────────────────────────────────────────────────────────
# BRAND MANAGEMENT ENDPOINTS
# ──────────────────────────────────────────────────────────────────────────────

@app.get("/api/brands")
def list_brands():
    return BrandManager.list_brands()

@app.post("/api/brands")
def save_brand(brand: BrandSchema):
    asset_count = len(brand.assets)
    print(f"DEBUG: Saving brand: {brand.name} (ID: {brand.id}) with {asset_count} assets.")
    for i, asset in enumerate(brand.assets):
        print(f"  - Asset {i+1}: {asset.filename} ({asset.type})")
        
    try:
        return BrandManager.save_brand(brand.model_dump())
    except Exception as e:
        print(f"ERROR: Failed to save brand: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/brands/{brand_id}")
def delete_brand(brand_id: str):
    BrandManager.delete_brand(brand_id)
    return {"status": "success"}

from fastapi import UploadFile, File
@app.post("/api/brands/{brand_id}/upload")
async def upload_brand_asset(brand_id: str, file: UploadFile = File(...)):
    brand_path = os.path.join("brands", brand_id, "assets")
    os.makedirs(brand_path, exist_ok=True)
    
    file_path = os.path.join(brand_path, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())
        
    return {"filename": file.filename, "url": f"/api/brands/{brand_id}/assets/{file.filename}"}

@app.get("/api/brands/{brand_id}/assets/{filename}")
def get_brand_asset(brand_id: str, filename: str):
    file_path = os.path.join("brands", brand_id, "assets", filename)
    if os.path.exists(file_path):
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="Asset não encontrado")

@app.delete("/api/brands/{brand_id}/assets/{filename}")
def delete_brand_asset(brand_id: str, filename: str):
    """Remove um logotipo ou imagem de referência."""
    result = BrandManager.delete_asset(brand_id, filename)
    if result: return result
    raise HTTPException(status_code=404, detail="Marca ou arquivo não encontrado")


# ──────────────────────────────────────────────────────────────────────────────
# History endpoints (unchanged from original)
# ──────────────────────────────────────────────────────────────────────────────

@app.get("/api/history")
def get_history():
    if not os.path.exists(METADATA_FILE):
        return []
    with open(METADATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/history/{gen_id}/download")
def download_history_zip(gen_id: str):
    zip_path = os.path.join(HISTORY_DIR, gen_id, "verdi_orchestration_results.zip")
    if os.path.exists(zip_path):
        return FileResponse(
            zip_path,
            media_type="application/x-zip-compressed",
            filename=f"verdi_{gen_id}.zip",
        )
    raise HTTPException(status_code=404, detail="Arquivo histórico não encontrado")


@app.delete("/api/history/{gen_id}")
def delete_history(gen_id: str):
    gen_dir = os.path.join(HISTORY_DIR, gen_id)
    if os.path.exists(gen_dir):
        shutil.rmtree(gen_dir)

    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "r", encoding="utf-8") as f:
            metadata_list = json.load(f)
        metadata_list = [m for m in metadata_list if m["id"] != gen_id]
        with open(METADATA_FILE, "w", encoding="utf-8") as f:
            json.dump(metadata_list, f, indent=2, ensure_ascii=False)

    return {"status": "deleted"}


@app.get("/api/history/{gen_id}/files")
def get_history_files(gen_id: str):
    zip_path = os.path.join(HISTORY_DIR, gen_id, "verdi_orchestration_results.zip")
    if not os.path.exists(zip_path):
        raise HTTPException(status_code=404, detail="Zip not found")
    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            return {"files": z.namelist()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/history/{gen_id}/file/{filename:path}")
def get_history_file_content(gen_id: str, filename: str):
    zip_path = os.path.join(HISTORY_DIR, gen_id, "verdi_orchestration_results.zip")
    if not os.path.exists(zip_path):
        raise HTTPException(status_code=404, detail="Zip not found")
    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            if filename not in z.namelist():
                raise HTTPException(status_code=404, detail="File not found in zip")
            content = z.read(filename).decode("utf-8")
            return {"filename": filename, "content": content}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ──────────────────────────────────────────────────────────────────────────────
# Private helpers
# ──────────────────────────────────────────────────────────────────────────────

def _extract_tagged_section(content: str, tag: str) -> str:
    """Extract content between [START_TAG] and [END_TAG] markers. Falls back to full content."""
    match = re.search(rf'\[START_{tag}\](.*?)\[END_{tag}\]', content, re.DOTALL)
    if match:
        return match.group(1).strip()
    # Fallback: remove any leftover tags from the whole content
    cleaned = re.sub(r'\[(?:START|END)_\w+\]', '', content).strip()
    return cleaned


def _extract_post_data(content: str, tag: str) -> list[dict]:
    """Extrai legendas e prompts de imagem para posts individuais."""
    section = _extract_tagged_section(content, tag)
    # Divide por "POST [N]:"
    posts = re.split(r'POST \d+:', section)
    results = []
    for p in posts:
        if not p.strip(): continue
        text = p.strip()
        image_prompt = ""
        img_match = re.search(r'PROMPT DE IMAGEM:\s*(.*?)(?=$)', text, re.DOTALL | re.IGNORECASE)
        if img_match:
            image_prompt = img_match.group(1).strip()
        results.append({"text": text, "image_prompt": image_prompt})
    return results


def _extract_carousel_prompts(raw: str) -> list[str]:
    """Extrai os prompts de imagem gerados para cada slide do carrossel."""
    # Busca por blocos PROMPT DE IMAGEM: ... até o fim do slide ou marcador de fechamento
    # O regex agora é mais flexível para capturar o conteúdo até o final da linha ou marcador ===
    prompts = re.findall(r'PROMPT DE IMAGEM:\s*(.*?)(?=\n===|\n\n|===|$)', raw, re.DOTALL | re.IGNORECASE)
    return [p.strip() for p in prompts if p.strip()]



def _format_reels_markdown(reels_data: dict) -> str:
    raw_content = reels_data.get("raw", "")
    
    # Inserir imagens de capa Markdown logo após cada reel
    formatted_reels = raw_content
    for img in reels_data.get("image_results", []):
        if img.get("b64"):
            # Formato esperado no Gemini: === REEL [N] ===
            slide_num = img.get("filename", "").split("_")[-1].split(".")[0]
            marker = f"=== REEL {int(slide_num)} ==="
            img_tag = f"\n\n![Capa Reel {slide_num}](imagens_reels/{img['filename']})\n\n"
            if marker in formatted_reels:
                formatted_reels = formatted_reels.replace(marker, marker + img_tag)
            else:
                formatted_reels += f"\n\n--- Capa Reel {slide_num} ---\n{img_tag}"

    lines = [
        "# 📱 Roteiros para Reels do Instagram",
        f"**Tema:** {reels_data.get('theme', '')}",
        f"**Base de Design:** {reels_data.get('design_base', '')}",
        "",
        "---",
        "",
        formatted_reels,
        "",
        "---",
        "",
        "## Status das Capas (Gemini Imagen)",
        "",
    ]
    for img in reels_data.get("image_results", []):
        filename = img.get("filename", "")
        source = img.get("source") or "erro"
        error = img.get("error", "")
        if img.get("b64"):
            lines.append(f"**{filename}** — gerada via {source} ✅")
        else:
            lines.append(f"**{filename}** — falhou: {error} ❌")
        lines.append("")
    return "\n".join(lines)


def _format_carousel_markdown(carousel_data: dict) -> str:
    raw_content = carousel_data.get("raw", "")
    
    # Inserir imagens Markdown logo após cada slide para visualização direta
    formatted_slides = raw_content
    for img in carousel_data.get("image_results", []):
        if img.get("b64"):
            # Tentar encontrar a tag de fim de slide correspondente para inserir a imagem antes
            slide_num = img.get("filename", "").split("_")[-1].split(".")[0]
            # Formato esperado: === FIM SLIDE [N] ===
            marker = f"=== FIM SLIDE {int(slide_num)} ==="
            img_tag = f"\n\n![Slide {slide_num}](imagens_carrossel/{img['filename']})\n\n"
            if marker in formatted_slides:
                formatted_slides = formatted_slides.replace(marker, img_tag + marker)
            else:
                # Fallback: anexar ao final se não achar o marcador exato
                formatted_slides += f"\n\n--- Visual Slide {slide_num} ---\n{img_tag}"

    lines = [
        "# 🃏 Carrossel Instagram",
        f"**Tema:** {carousel_data.get('theme', '')}",
        f"**Base de Design:** {carousel_data.get('design_base', '')}",
        "",
        "---",
        "",
        formatted_slides,
        "",
        "---",
        "",
        "## Status das Imagens (Gemini Imagen)",
        "",
    ]
    for img in carousel_data.get("image_results", []):
        filename = img.get("filename", "")
        source = img.get("source") or "erro"
        error = img.get("error", "")
        if img.get("b64"):
            lines.append(f"**{filename}** — gerada via {source} ✅")
        else:
            lines.append(f"**{filename}** — falhou: {error} ❌")
        lines.append("")
    return "\n".join(lines)


def _assemble_newsletter_html(content: dict, image_results: list[dict]) -> str:
    """Monta o HTML final da newsletter com conteúdo gerado e imagens embutidas como data URIs."""

    edicao  = content.get("edicao", "Edição 2026")
    mes_ano = content.get("mes_ano", "2026")
    topicos = content.get("topicos", [])

    LOGO_URL = (
        "https://static.wixstatic.com/media/e49aa9_b671c2a66c734683bcc808e121b2da90~mv2.png"
        "/v1/crop/x_0,y_123,w_1875,h_847/fill/w_151,h_68,al_c,q_85,usm_0.66_1.00_0.01,"
        "enc_avif,quality_auto/logo-verdi-site.png"
    )

    def img_src(idx: int) -> str:
        if idx < len(image_results) and image_results[idx] and image_results[idx].get("b64"):
            mime = image_results[idx].get("mime_type", "image/png")
            return f"data:{mime};base64,{image_results[idx]['b64']}"
        return ""

    def numbered_points(pontos: list[str]) -> str:
        rows = ""
        for j, ponto in enumerate(pontos):
            rows += (
                f'<table cellpadding="0" cellspacing="0" border="0" style="margin-bottom:10px; width:100%;">'
                f'<tr>'
                f'<td style="vertical-align:top; width:22px;">'
                f'<div style="width:20px;height:20px;background-color:#1a4a2e;border-radius:50%;text-align:center;line-height:20px;">'
                f'<span style="font-family:Arial,sans-serif;font-size:11px;font-weight:700;color:#ffffff;">{j+1}</span>'
                f'</div></td>'
                f'<td style="vertical-align:top;padding-left:8px;">'
                f'<p style="font-family:\'Nunito\',Arial,sans-serif;font-size:12.5px;color:#3a4a3a;margin:0;line-height:1.55;">{ponto}</p>'
                f'</td></tr></table>'
            )
        return rows

    def highlight_box(texto: str) -> str:
        if not texto:
            return ""
        return (
            f'<table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:16px;">'
            f'<tr><td style="background-color:#f0f9e8;border-left:4px solid #4caf50;border-radius:0 8px 8px 0;padding:13px 16px;">'
            f'<p style="font-family:\'Nunito\',Arial,sans-serif;font-size:12.5px;color:#1a4a2e;margin:0;line-height:1.6;font-weight:700;">{texto}</p>'
            f'</td></tr></table>'
        )

    def img_block(src: str, alt: str) -> str:
        if not src:
            return ""
        return (
            f'<p style="margin:16px 0 0 0;text-align:center;">'
            f'<img src="{src}" alt="{alt}" width="716" style="max-width:100%;height:auto;border-radius:8px;display:block;margin:0 auto;" />'
            f'</p>'
        )

    DIVIDER = (
        '<tr><td style="padding:0 32px;">'
        '<hr style="border:none;border-top:1px solid #d4edba;margin:0;" />'
        '</td></tr>'
    )

    sections = ""
    for i, t in enumerate(topicos):
        categoria  = t.get("categoria", "📰 Destaque")
        titulo     = t.get("titulo", "")
        subtitulo  = t.get("subtitulo", "")
        pontos     = t.get("pontos", [])
        paragrafo  = t.get("paragrafo", "")
        destaque   = t.get("destaque", "")
        src        = img_src(i)

        badge_dark  = (
            f'<span style="display:inline-block;background-color:#1a4a2e;color:#a8e063;'
            f'font-family:\'Nunito\',Arial,sans-serif;font-size:10px;font-weight:800;'
            f'text-transform:uppercase;letter-spacing:0.1em;padding:4px 14px;border-radius:999px;margin-bottom:14px;">'
            f'{categoria}</span>'
        )
        badge_light = (
            f'<span style="display:inline-block;background-color:#e8f5e2;border:1px solid #b8dda0;'
            f'border-radius:999px;font-family:\'Nunito\',Arial,sans-serif;font-size:10px;font-weight:800;'
            f'color:#1a4a2e;padding:3px 12px;margin-bottom:12px;">'
            f'{categoria}</span>'
        )

        if i == 0:
            # Hero section
            sections += f"""
    <tr>
      <td style="background-color:#ffffff;padding:24px 32px 8px 32px;text-align:center;">
        {badge_dark}
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:17px;font-weight:800;color:#1a4a2e;line-height:1.45;margin:0 0 6px 0;text-align:center;">{titulo}</p>
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:14px;font-weight:700;color:#2d6e47;line-height:1.45;margin:0 0 20px 0;text-align:center;">{subtitulo}</p>
      </td>
    </tr>
    <tr>
      <td style="padding:4px 32px 22px 32px;">
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:15px;font-weight:800;color:#1a4a2e;margin:0 0 14px 0;">Por que isso importa para você?</p>
        {numbered_points(pontos)}
        {img_block(src, titulo)}
        {highlight_box(destaque)}
      </td>
    </tr>"""
        else:
            sections += f"""
    {DIVIDER}
    <tr>
      <td style="padding:22px 32px 22px 32px;">
        {badge_light}
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:15px;font-weight:800;color:#1a4a2e;margin:0 0 14px 0;">{titulo}</p>
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:12.5px;color:#3a4a3a;margin:0 0 12px 0;line-height:1.65;text-align:justify;">{paragrafo}</p>
        {numbered_points(pontos)}
        {img_block(src, titulo)}
        {highlight_box(destaque)}
      </td>
    </tr>"""

    footer_cta = """
    <tr>
      <td style="background-color:#c8e6b0;padding:22px 32px;text-align:center;">
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:16px;font-weight:900;color:#1a4a2e;margin:0 0 6px 0;">Aprenda com os maiores especialistas em meio ambiente do Brasil!</p>
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:13px;color:#3a6e3a;margin:0 0 14px 0;">Cursos, trilhas práticas e ferramentas de IA exclusivas para profissionais de meio ambiente, HSE e sustentabilidade</p>
        <a href="https://www.verdieducacao.com.br" style="display:inline-block;background-color:#1a4a2e;color:#a8e063;font-family:'Nunito',Arial,sans-serif;font-size:14px;font-weight:800;text-decoration:none;padding:12px 32px;border-radius:999px;letter-spacing:0.03em;">🌿 verdieducacao.com.br</a>
      </td>
    </tr>"""

    footer_info = """
    <tr>
      <td style="background-color:#1a4a2e;padding:16px 32px;text-align:center;">
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:11px;color:#a8e063;margin:0 0 5px 0;font-weight:700;">Verdi Educação — Formando profissionais ambientais do futuro</p>
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:10px;color:#6aaa6a;margin:0 0 4px 0;">
          🌐 <a href="https://www.verdieducacao.com.br" style="color:#a8e063;text-decoration:none;">verdieducacao.com.br</a>
          &nbsp;·&nbsp;
          📸 <a href="https://www.instagram.com/verdieducacao/" style="color:#a8e063;text-decoration:none;">@verdieducacao</a>
        </p>
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:10px;color:#6aaa6a;margin:0;">Para cancelar sua inscrição, responda este e-mail com CANCELAR</p>
      </td>
    </tr>"""

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta http-equiv="X-UA-Compatible" content="IE=edge" />
  <title>Newsletter Verdi — {mes_ano}</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap');
    body, table, td, p, a {{ -webkit-text-size-adjust:100%; -ms-text-size-adjust:100%; }}
    table, td {{ mso-table-lspace:0pt; mso-table-rspace:0pt; }}
    img {{ -ms-interpolation-mode:bicubic; border:0; outline:none; text-decoration:none; }}
    body {{ margin:0; padding:0; background-color:#e8f5e2; font-family:'Nunito',Arial,sans-serif; }}
    @media only screen and (max-width:600px) {{
      .ec {{ border-radius:0!important; }}
      .pad {{ padding-left:20px!important; padding-right:20px!important; }}
    }}
  </style>
</head>
<body>
<div style="width:100%;background-color:#e8f5e2;padding:30px 0;">
<table width="100%" cellpadding="0" cellspacing="0" border="0">
<tr><td align="center" style="padding:30px 16px;">

  <table class="ec" width="780" cellpadding="0" cellspacing="0" border="0"
    style="max-width:780px;width:100%;background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,0.10);">

    <!-- HEADER -->
    <tr>
      <td class="pad" style="background-color:#c8e6b0;padding:28px 32px 20px 32px;">
        <table width="100%" cellpadding="0" cellspacing="0" border="0">
          <tr>
            <td style="vertical-align:top;">
              <p style="font-family:'Nunito',Arial,sans-serif;font-size:28px;font-weight:900;color:#1a4a2e;margin:0 0 5px 0;line-height:1.1;">Newsletter Verdi</p>
              <p style="font-family:'Nunito',Arial,sans-serif;font-size:13px;color:#3a6e3a;margin:0;font-weight:400;">Acompanhe as novidades do mercado ambiental</p>
            </td>
            <td style="vertical-align:top;text-align:right;width:160px;">
              <img src="{LOGO_URL}" alt="Verdi" width="151" height="68" style="display:inline-block;border:0;" />
            </td>
          </tr>
        </table>
      </td>
    </tr>

    <!-- DATE BAR -->
    <tr>
      <td style="background-color:#ffffff;text-align:center;padding:10px 32px;border-bottom:2px solid #d4edba;">
        <p style="font-family:'Nunito',Arial,sans-serif;font-size:13px;font-weight:700;color:#3a6e3a;margin:0;letter-spacing:0.04em;">{edicao} — {mes_ano}</p>
      </td>
    </tr>

    {sections}

    {footer_cta}
    {footer_info}

  </table>

</td></tr>
</table>
</div>
</body>
</html>"""


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8500, reload=True)
