import os
import json
import base64
from typing import Optional, List
import uuid
from google import genai
from google.genai import types

BRANDS_DIR = "brands"
os.makedirs(BRANDS_DIR, exist_ok=True)

class BrandManager:
    @staticmethod
    def seed_defaults():
        """Cria as marcas padrão se não existirem."""
        defaults = [
            {
                "id": "verdi_educacao",
                "name": "Verdi Educação",
                "tokens": {
                    "primary": "#2E7D32",
                    "secondary": "#F57F17"
                },
                "visual_description": "Estilo educacional, profissional, focado em meio ambiente e sustentabilidade. Cores verdes e ambares quentes. Imagens limpas e informativas.",
                "assets": []
            },
            {
                "id": "inteligencia_verdi",
                "name": "Inteligência Verdi",
                "tokens": {
                    "primary": "#0D47A1",
                    "secondary": "#00BCD4"
                },
                "visual_description": "Estilo tecnológico e corporativo SaaS. Cores azuis profundas e teal elétrico. Visual moderno, minimalista e focado em inteligência de dados.",
                "assets": []
            }
        ]
        
        for brand in defaults:
            brand_path = os.path.join(BRANDS_DIR, brand["id"])
            if not os.path.exists(brand_path):
                BrandManager.save_brand(brand)
                print(f"[BrandManager] Marca padrão '{brand['name']}' semeada.")

    @staticmethod
    def list_brands() -> List[dict]:
        brands = []
        if not os.path.exists(BRANDS_DIR):
            return []
        for brand_id in os.listdir(BRANDS_DIR):
            config_path = os.path.join(BRANDS_DIR, brand_id, "config.json")
            if os.path.exists(config_path):
                with open(config_path, "r", encoding="utf-8") as f:
                    brands.append(json.load(f))
        return brands

    @staticmethod
    def get_brand(brand_id: str) -> Optional[dict]:
        config_path = os.path.join(BRANDS_DIR, brand_id, "config.json")
        if os.path.exists(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    @staticmethod
    def save_brand(brand_data: dict) -> dict:
        brand_id = brand_data.get("id") or str(uuid.uuid4())[:8]
        brand_data["id"] = brand_id
        
        brand_path = os.path.join(BRANDS_DIR, brand_id)
        os.makedirs(brand_path, exist_ok=True)
        os.makedirs(os.path.join(brand_path, "assets"), exist_ok=True)
        
        config_path = os.path.join(brand_path, "config.json")
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(brand_data, f, indent=2, ensure_ascii=False)
        
        return brand_data

    @staticmethod
    def delete_brand(brand_id: str):
        brand_path = os.path.join(BRANDS_DIR, brand_id)
        if os.path.exists(brand_path):
            import shutil
            shutil.rmtree(brand_path)

    @staticmethod
    def describe_references(brand_id: str, ref_filenames: List[str], api_key: str) -> str:
        """
        Usa o Gemini Vision para descrever as imagens de referência de uma marca.
        Retorna uma descrição textual rica para ser usada no prompt do Imagen 3.
        """
        if not ref_filenames:
            return ""

        client = genai.Client(api_key=api_key)
        parts = ["Analise as seguintes imagens de referência visual desta marca e descreva seu estilo estético (cores, iluminação, composição, clima, traços) de forma que eu possa reproduzir essa estética em novas gerações de imagem:"]
        
        brand_path = os.path.join(BRANDS_DIR, brand_id, "assets")
        
        for fname in ref_filenames:
            fpath = os.path.join(brand_path, fname)
            if os.path.exists(fpath):
                with open(fpath, "rb") as f:
                    img_data = f.read()
                    parts.append(types.Part.from_bytes(data=img_data, mime_type="image/png"))

        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=parts
            )
            return response.text
        except Exception as e:
            print(f"Erro ao descrever referências: {e}")
            return ""

    @staticmethod
    def delete_asset(brand_id: str, filename: str):
        """Remove um asset da lista no config.json e exclui o arquivo físico."""
        brand_path = os.path.join(BRANDS_DIR, brand_id)
        config_path = os.path.join(brand_path, "config.json")
        
        if os.path.exists(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                brand = json.load(f)
            
            # Remover da lista de assets
            brand["assets"] = [a for a in brand.get("assets", []) if a["filename"] != filename]
            
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(brand, f, indent=2, ensure_ascii=False)
            
            # Remover arquivo físico
            fpath = os.path.join(brand_path, "assets", filename)
            if os.path.exists(fpath):
                os.remove(fpath)
            
            return brand
        return None
