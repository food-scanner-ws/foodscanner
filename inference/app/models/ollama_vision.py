"""
Llama 3.2 Vision food detection model via Ollama.

Uses the llama3.2-vision:11b model running locally through Ollama
to detect food items, estimate quantities, and return structured results.
"""

import json
import base64
import logging
import httpx
from .base import BaseFoodModel, DetectedFood, FoodDetectionResult

logger = logging.getLogger(__name__)

FOOD_DETECTION_PROMPT = """You are a food nutrition analysis system. Analyze this image of a meal and identify every individual food item visible.

For EACH food item, provide:
- name: the specific food name (e.g. "steamed rice", "dal tadka", "chapati", "paneer butter masala")
- quantity_g: estimated weight in grams (be realistic based on visual portion size)
- confidence: your confidence in identifying this food (0.0 to 1.0)
- quantity_confidence: your confidence in the quantity estimate (0.0 to 1.0)

Rules:
- List EVERY distinct food item separately (don't combine "rice and curry" into one item)
- For Indian foods, use common names (chapati, roti, dosa, idli, sambar, dal, paneer, etc.)
- Estimate quantities realistically: a serving of rice is ~150-200g, one chapati ~40g, one idli ~50g, a bowl of dal ~150-200g
- If you see a plate with multiple items, list each one
- Be conservative with confidence scores
- If you cannot identify any food in the image, return an empty items list

Respond ONLY with valid JSON in this exact format, no other text:
{"items": [{"name": "food name", "quantity_g": 150, "confidence": 0.85, "quantity_confidence": 0.6}]}"""


class OllamaVisionModel(BaseFoodModel):
    """Food detection using Llama 3.2 Vision via Ollama."""

    def __init__(
        self,
        model_name: str = "llama3.2-vision:11b",
        ollama_url: str = "http://localhost:11434",
    ):
        self.model_name = model_name
        self.ollama_url = ollama_url
        logger.info(f"OllamaVisionModel initialized: {model_name} @ {ollama_url}")

    def get_model_info(self) -> dict:
        return {
            "name": self.model_name,
            "version": "1.0.0",
            "type": "ollama-vision",
            "description": "Llama 3.2 Vision 11B via Ollama for food detection",
        }

    async def detect_food(self, image_bytes: bytes) -> FoodDetectionResult:
        """Send image to Ollama and parse structured food detection results."""
        image_b64 = base64.b64encode(image_bytes).decode("utf-8")

        payload = {
            "model": self.model_name,
            "prompt": FOOD_DETECTION_PROMPT,
            "images": [image_b64],
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 1024,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.ollama_url}/api/generate",
                    json=payload,
                )
                response.raise_for_status()
                result = response.json()

            raw_text = result.get("response", "").strip()
            logger.info(f"Ollama raw response: {raw_text[:500]}")

            items = self._parse_response(raw_text)

            return FoodDetectionResult(items=items)

        except httpx.ConnectError:
            logger.error("Cannot connect to Ollama. Is it running? Try: ollama serve")
            raise RuntimeError(
                "Ollama is not running. Start it with: ollama serve"
            )
        except Exception as e:
            logger.error(f"Ollama inference failed: {e}")
            raise

    def _parse_response(self, text: str) -> list[DetectedFood]:
        """Parse the JSON response from the LLM, handling common formatting issues."""
        # Try to extract JSON from the response
        # The model might wrap it in markdown code blocks
        cleaned = text.strip()

        # Remove markdown code fences if present
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            # Remove first and last lines (``` markers)
            lines = [l for l in lines if not l.strip().startswith("```")]
            cleaned = "\n".join(lines).strip()

        # Try direct JSON parse
        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            # Try to find JSON object in the text
            start = cleaned.find("{")
            end = cleaned.rfind("}") + 1
            if start >= 0 and end > start:
                try:
                    data = json.loads(cleaned[start:end])
                except json.JSONDecodeError:
                    logger.warning(f"Could not parse Ollama response as JSON: {cleaned[:200]}")
                    return []
            else:
                logger.warning(f"No JSON found in Ollama response: {cleaned[:200]}")
                return []

        items = []
        for raw_item in data.get("items", []):
            name = raw_item.get("name", "").strip()
            if not name:
                continue

            items.append(
                DetectedFood(
                    name=name,
                    confidence=float(raw_item.get("confidence", 0.7)),
                    estimated_grams=float(raw_item.get("quantity_g", 100)),
                    quantity_confidence=float(raw_item.get("quantity_confidence", 0.5)),
                    bounding_box=None,
                )
            )

        logger.info(f"Detected {len(items)} food items: {[i.name for i in items]}")
        return items
