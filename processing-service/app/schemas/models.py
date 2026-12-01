from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class EvaluateMeasurementRequest(BaseModel):
    measurement_id: int
    sensor_id: str
    temperature: float
    soil_humidity: float
    air_humidity: float
    measured_at: Optional[datetime] = None


class IndicatorStats(BaseModel):
    min: Optional[float] = None
    max: Optional[float] = None
    average: Optional[float] = None


class AdvisoryRequest(BaseModel):
    crop_type: str = Field(
        default="tomates",
        description="Type de culture : ble_dur, tomates, agrumes",
    )
    growth_stage: str = Field(
        default="croissance",
        description="Stade de développement : semis, croissance, floraison, maturation",
    )
    temperature: float = Field(..., ge=-40.0, le=80.0, description="Température en °C")
    soil_humidity: float = Field(..., ge=0.0, le=100.0, description="Humidité du sol en %")
    air_humidity: float = Field(..., ge=0.0, le=100.0, description="Humidité de l'air en %")
    soil_ph: Optional[float] = Field(default=6.8, ge=3.5, le=9.5, description="pH du sol (optionnel)")
    sensor_id: Optional[str] = Field(default="sensor-001", description="Capteur associé")
    use_llm: bool = Field(default=True, description="Activer la synthèse LLM si disponible")
    llm_api_key: Optional[str] = Field(default=None, description="Clé API Gemini/OpenAI optionnelle fournie à la volée")
    llm_provider: Optional[str] = Field(default=None, description="Fournisseur LLM : gemini, openai, ollama")
