"""
NanoBanana Image Generation Service
Integrates with NanoBanana AI (nanobanana.ai) for high-quality image generation.
Falls back to Pollinations AI if NanoBanana is unavailable or key is missing.
"""
import os
import requests
import urllib.parse
import base64
from typing import Optional

NANOBANANA_BASE_URL = os.getenv("NANOBANANA_BASE_URL", "https://api.nanobanana.ai")


def generate_image(
    prompt: str,
    width: int = 1200,
    height: int = 628,
    style: str = "photorealistic",
    design_base: str = "verdi_educacao",
) -> dict:
    """
    Generate an image via NanoBanana API.

    Returns a dict with:
        - url: public image URL (str or None)
        - b64: base64-encoded image bytes (str or None)
        - source: 'nanobanana' | 'pollinations' (which provider served the image)
        - error: error message if both providers failed (str or None)
    """
    api_key = os.getenv("NANOBANANA_API_KEY", "")

    # Enrich prompt with brand context
    brand_context = _brand_context(design_base)
    full_prompt = f"{prompt}. {brand_context}"

    if api_key:
        result = _call_nanobanana(api_key, full_prompt, width, height, style)
        if result.get("url") or result.get("b64"):
            return result
        print(f"[NanoBanana] Primary call failed: {result.get('error')} — falling back to Pollinations.")

    # Fallback: Pollinations AI (free, no key required)
    return _call_pollinations(full_prompt, width, height)


def generate_image_url(
    prompt: str,
    width: int = 1200,
    height: int = 628,
    design_base: str = "verdi_educacao",
) -> str:
    """
    Convenience wrapper that always returns a usable URL string.
    Returns Pollinations URL if NanoBanana is unavailable.
    """
    result = generate_image(prompt, width, height, design_base=design_base)
    if result.get("url"):
        return result["url"]
    # Last resort: return a plain Pollinations URL
    encoded = urllib.parse.quote(prompt)
    return f"https://pollinations.ai/p/{encoded}?width={width}&height={height}&nologo=true"


# ──────────────────────────────────────────────
# Private helpers
# ──────────────────────────────────────────────

def _brand_context(design_base: str) -> str:
    """Return a style suffix that aligns the image with the chosen brand."""
    if design_base == "inteligencia_verdi":
        return (
            "Corporate SaaS aesthetic, deep navy blue and electric teal color palette, "
            "minimalist data visualization style, dark background, professional consulting tone, "
            "high contrast, geometric shapes, technology-forward"
        )
    # default: verdi_educacao
    return (
        "Environmental education aesthetic, forest green and warm amber color palette, "
        "bright and optimistic atmosphere, nature-inspired textures, clean modern design, "
        "educational and approachable tone, soft lighting"
    )


def _call_nanobanana(
    api_key: str,
    prompt: str,
    width: int,
    height: int,
    style: str,
) -> dict:
    """
    Call the NanoBanana REST API.

    Endpoint assumption (adjust if docs differ):
      POST /v1/generate
      Authorization: Bearer <api_key>
      Body: { prompt, width, height, style, output_format: "url" }

    Response:
      { image_url: "...", ... }   OR   { data: [{ url: "..." }], ... }
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "prompt": prompt,
        "width": width,
        "height": height,
        "style": style,
        "output_format": "url",
        "num_images": 1,
    }

    try:
        resp = requests.post(
            f"{NANOBANANA_BASE_URL}/v1/generate",
            json=payload,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()

        # Handle different response shapes
        image_url: Optional[str] = None
        if isinstance(data, dict):
            image_url = (
                data.get("image_url")
                or data.get("url")
                or (data.get("data", [{}])[0].get("url") if data.get("data") else None)
            )

        if image_url:
            return {"url": image_url, "b64": None, "source": "nanobanana", "error": None}

        return {"url": None, "b64": None, "source": None, "error": f"Unexpected response shape: {str(data)[:200]}"}

    except requests.exceptions.ConnectionError:
        return {"url": None, "b64": None, "source": None, "error": "NanoBanana API unreachable (connection error)"}
    except requests.exceptions.Timeout:
        return {"url": None, "b64": None, "source": None, "error": "NanoBanana API timeout"}
    except requests.exceptions.HTTPError as e:
        return {"url": None, "b64": None, "source": None, "error": f"NanoBanana HTTP {e.response.status_code}: {e.response.text[:200]}"}
    except Exception as e:
        return {"url": None, "b64": None, "source": None, "error": str(e)}


def _call_pollinations(prompt: str, width: int, height: int) -> dict:
    """Fallback: return a Pollinations AI image URL (no API key needed)."""
    encoded = urllib.parse.quote(prompt)
    url = f"https://pollinations.ai/p/{encoded}?width={width}&height={height}&nologo=true"
    return {"url": url, "b64": None, "source": "pollinations", "error": None}
