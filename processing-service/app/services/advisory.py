import logging
from typing import Dict, Any, List, Optional
from app.config import settings
from app.schemas.models import AdvisoryRequest

logger = logging.getLogger(settings.SERVICE_NAME)

# ============================================================================
# PROFILS MÉTIER AGRONOMIQUES PAR CULTURE (Valeurs seuils de référence)
# ============================================================================
CROP_PROFILES: Dict[str, Dict[str, Any]] = {
    "ble_dur": {
        "name": "Blé Dur (Parcelle Nord)",
        "parcel_id": "parcel-001",
        "default_sensor": "sensor-001",
        "temp_ideal": (15.0, 28.0),
        "temp_max_alert": 35.0,
        "temp_min_alert": 5.0,
        "soil_critical_min": 25.0,
        "soil_optimal_min": 32.0,
        "soil_optimal_max": 58.0,
        "soil_excess_max": 75.0,
        "air_min_alert": 30.0,
        "air_fungal_risk": 85.0,
        "ph_ideal": (6.2, 7.8),
        "fertilizers": {
            "semis": {
                "formula": "DAP 18-46-0 (Engrais de fond riche en Phosphore)",
                "dosage": "120 à 150 kg/ha (soit 12–15 g/m²)",
                "method": "Enfouissement au sol lors de la préparation du lit de semence",
                "benefit": "Stimule l'enracinement rapide et la levée homogène du blé.",
            },
            "croissance": {
                "formula": "Ammonitrate 33.5% N ou Urée 46% N (Apport Azoté)",
                "dosage": "100 à 130 kg/ha (soit 10–13 g/m²)",
                "method": "Épandage fractionné au stade tallage / montaison sur sol légèrement humide",
                "benefit": "Favorise le nombre d'épis par m² et la biomasse foliaire.",
            },
            "floraison": {
                "formula": "NPK 15-5-25 + Soufre (Complément Azote-Potasse)",
                "dosage": "80 à 100 kg/ha (ou pulvérisation foliaire azotée 2%)",
                "method": "Application ciblée avant l'épiaison / floraison",
                "benefit": "Améliore le taux de protéines et la résistance au stress thermique.",
            },
            "maturation": {
                "formula": "Aucun engrais azoté recommandé (éventuel Potassium foliaire léger)",
                "dosage": "0 kg/ha d'azote (arrêt fertilisation de fond)",
                "method": "Laisser mûrir le grain sans stimuler de nouvelles pousses vertes",
                "benefit": "Évite la verse et garantit un remplissage optimal du grain.",
            },
        },
    },
    "tomates": {
        "name": "Maraîchage Tomates (Parcelle Sud)",
        "parcel_id": "parcel-002",
        "default_sensor": "sensor-003",
        "temp_ideal": (18.0, 29.0),
        "temp_max_alert": 34.0,
        "temp_min_alert": 10.0,
        "soil_critical_min": 25.0,
        "soil_optimal_min": 38.0,
        "soil_optimal_max": 65.0,
        "soil_excess_max": 80.0,
        "air_min_alert": 30.0,
        "air_fungal_risk": 82.0,
        "ph_ideal": (6.0, 7.0),
        "fertilizers": {
            "semis": {
                "formula": "NPK 13-40-13 (Starter Phosphoré) + Compost mûr",
                "dosage": "15 à 20 g/m² ou 1 g/L en fertigation",
                "method": "Incorporation au substrat ou goutte-à-goutte de reprise",
                "benefit": "Développe un système racinaire dense après repiquage.",
            },
            "croissance": {
                "formula": "NPK 20-20-20 équilibré + Magnésium (MgO)",
                "dosage": "1.5 à 2 g/L via fertigation goutte-à-goutte",
                "method": "Fertigation 2 fois par semaine en début de matinée",
                "benefit": "Assure une croissance végétative vigoureuse et équilibrée.",
            },
            "floraison": {
                "formula": "NPK 12-12-36 (Riche en Potasse) + Nitrate de Calcium",
                "dosage": "2 g/L de NPK + 1 g/L de Nitrate de Calcium (en alternance)",
                "method": "Fertigation goutte-à-goutte (ne pas mélanger Calcium et Phosphore)",
                "benefit": "Améliore la nouaison, le calibre des fruits et prévient la nécrose apicale.",
            },
            "maturation": {
                "formula": "Sulfate de Potassium (0-0-50) ou NPK 8-12-40",
                "dosage": "1.5 g/L en fertigation espacée",
                "method": "Goutte-à-goutte modéré pour concentrer les sucres",
                "benefit": "Optimise la coloration, la fermeté et le goût (Brix) des tomates.",
            },
        },
    },
    "agrumes": {
        "name": "Verger Agrumes (Parcelle Ouest)",
        "parcel_id": "parcel-003",
        "default_sensor": "sensor-005",
        "temp_ideal": (16.0, 30.0),
        "temp_max_alert": 35.0,
        "temp_min_alert": 4.0,
        "soil_critical_min": 25.0,
        "soil_optimal_min": 35.0,
        "soil_optimal_max": 60.0,
        "soil_excess_max": 78.0,
        "air_min_alert": 30.0,
        "air_fungal_risk": 85.0,
        "ph_ideal": (6.0, 7.2),
        "fertilizers": {
            "semis": {
                "formula": "NPK 15-30-15 + Matière Organique décomposée",
                "dosage": "150 à 200 g par jeune plant",
                "method": "Apport localisé autour de la cuvette d'arrosage",
                "benefit": "Renforce l'installation racinaire des jeunes agrumes.",
            },
            "croissance": {
                "formula": "NPK 20-10-10 + Chélate de Fer (Fe-EDDHA) & Zinc",
                "dosage": "250 à 350 g/arbre (ou fertigation fractionnée)",
                "method": "Fertigation ou épandage sous la frondaison suivi d'irrigation",
                "benefit": "Prévient la chlorose ferrique (feuilles jaunes) et stimule les pousses.",
            },
            "floraison": {
                "formula": "NPK 15-15-20 + Bore & Magnésium",
                "dosage": "200 à 300 g/arbre + pulvérisation foliaire oligo-éléments",
                "method": "Apport fractionné au sol + foliaire tôt le matin",
                "benefit": "Réduit la chute physiologique des fleurs et jeunes fruits.",
            },
            "maturation": {
                "formula": "NPK 12-8-30 (Dominante Potassique) + Magnésium",
                "dosage": "200 à 250 g/arbre en fertigation",
                "method": "Goutte-à-goutte jusqu'à 3 semaines avant la récolte",
                "benefit": "Augmente la teneur en jus, le calibre et la douceur des agrumes.",
            },
        },
    },
}


def _call_external_llm(
    prompt: str,
    api_key: Optional[str] = None,
    provider: Optional[str] = None,
) -> Optional[Dict[str, str]]:
    """
    Tente d'interroger un LLM externe (Gemini, OpenAI ou Ollama local) si configuré.
    Encadré par un timeout strict pour ne jamais bloquer le microservice (Circuit Breaker / Fallback).
    """
    import httpx

    chosen_provider = (provider or settings.LLM_PROVIDER or "auto").lower()
    gemini_key = api_key if chosen_provider == "gemini" else (api_key or settings.GEMINI_API_KEY)
    openai_key = api_key if chosen_provider == "openai" else (settings.OPENAI_API_KEY)
    ollama_url = settings.OLLAMA_URL

    # Détection automatique si l'utilisateur a collé une clé dans le dashboard
    if api_key and chosen_provider in ("auto", ""):
        if api_key.startswith("AIza"):
            chosen_provider = "gemini"
            gemini_key = api_key
        elif api_key.startswith("sk-"):
            chosen_provider = "openai"
            openai_key = api_key

    # 1. Google Gemini API
    if chosen_provider in ("gemini", "auto") and gemini_key:
        try:
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"gemini-2.0-flash:generateContent?key={gemini_key}"
            )
            with httpx.Client(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
                resp = client.post(
                    url,
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.3, "maxOutputTokens": 450},
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return {"engine": "LLM Cloud (Google Gemini)", "text": text.strip()}
        except Exception as exc:
            logger.warning(f"Fallback LLM : échec appel Gemini ({exc})")

    # 2. OpenAI API
    if chosen_provider in ("openai", "auto") and openai_key:
        try:
            with httpx.Client(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
                resp = client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {openai_key}"},
                    json={
                        "model": "gpt-4o-mini",
                        "temperature": 0.3,
                        "max_tokens": 450,
                        "messages": [
                            {
                                "role": "system",
                                "content": "Tu es un ingénieur agronome expert en agriculture de précision IoT. Réponds en français, de manière claire, structurée et actionnable.",
                            },
                            {"role": "user", "content": prompt},
                        ],
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = data["choices"][0]["message"]["content"]
                return {"engine": "LLM Cloud (OpenAI GPT-4o-mini)", "text": text.strip()}
        except Exception as exc:
            logger.warning(f"Fallback LLM : échec appel OpenAI ({exc})")

    # 3. Ollama local (LLM distribué sur site)
    if chosen_provider in ("ollama", "auto") and ollama_url:
        try:
            with httpx.Client(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
                resp = client.post(
                    f"{ollama_url.rstrip('/')}/api/generate",
                    json={"model": settings.OLLAMA_MODEL, "prompt": prompt, "stream": False},
                )
                resp.raise_for_status()
                data = resp.json()
                text = data.get("response", "").strip()
                if text:
                    return {
                        "engine": f"LLM Local Distribué (Ollama - {settings.OLLAMA_MODEL})",
                        "text": text,
                    }
        except Exception as exc:
            logger.warning(f"Fallback LLM : échec appel Ollama ({exc})")

    return None


def analyze_agronomic_conditions(req: AdvisoryRequest) -> Dict[str, Any]:
    """
    Moteur d'analyse agronomique en temps réel :
    1. Évalue les paramètres par rapport aux seuils métier de la culture choisie.
    2. Tranche clairement sur l'ARROSAGE (Oui urgent / Oui modéré / Non / Stop excès).
    3. Recommande les ENGRAIS adaptés et vérifie la sécurité d'application.
    4. Génère une synthèse claire via LLM (si disponible) ou Moteur Expert Hybride (fallback garanti).
    """
    crop_key = req.crop_type if req.crop_type in CROP_PROFILES else "tomates"
    profile = CROP_PROFILES[crop_key]
    stage = req.growth_stage if req.growth_stage in profile["fertilizers"] else "croissance"

    temp = round(float(req.temperature), 2)
    soil = round(float(req.soil_humidity), 2)
    air = round(float(req.air_humidity), 2)
    ph = round(float(req.soil_ph), 2) if req.soil_ph is not None else 6.8

    temp_max = min(profile["temp_max_alert"], settings.THRESHOLD_TEMPERATURE_MAX)
    soil_crit = max(profile["soil_critical_min"], settings.THRESHOLD_SOIL_HUMIDITY_MIN)
    soil_opt_min = profile["soil_optimal_min"]
    soil_excess = profile["soil_excess_max"]
    air_min = settings.THRESHOLD_AIR_HUMIDITY_MIN
    air_fungal = profile["air_fungal_risk"]

    # ------------------------------------------------------------------------
    # 1. DÉCISION D'ARROSAGE
    # ------------------------------------------------------------------------
    irrigation_reasons: List[str] = []
    if soil > soil_excess:
        need_irrigation = False
        urgency = "STOP_EXCES"
        verdict = "NON — STOPPER L'ARROSAGE (SOL SATURÉ EN EAU)"
        water_volume = "0 L/m² (Suspendre l'irrigation pendant 24 à 48 h)"
        best_timing = "Vérifier le drainage de la parcelle"
        irrigation_reasons.append(
            f"Humidité du sol trop élevée ({soil} % > seuil d'excès {soil_excess} %), risque d'asphyxie racinaire."
        )
    elif soil < soil_crit or (soil < soil_opt_min and temp > temp_max):
        need_irrigation = True
        urgency = "URGENT"
        verdict = "OUI — ARROSAGE URGENT RECOMMANDÉ"
        water_volume = "6 à 10 L/m² (35 à 45 min en goutte-à-goutte)"
        best_timing = (
            "Impérativement tôt le matin (05h–08h) ou en soirée (19h–21h) pour limiter l'évaporation"
            if temp >= 30.0
            else "Dès que possible (goutte-à-goutte lent pour bien humidifier les racines)"
        )
        if soil < soil_crit:
            irrigation_reasons.append(
                f"Humidité du sol critique ({soil} % < seuil critique {soil_crit} %) : stress hydrique avéré."
            )
        if temp > temp_max:
            irrigation_reasons.append(
                f"Forte chaleur ({temp} °C > seuil {temp_max} °C) augmentant fortement l'évapotranspiration."
            )
        if air < air_min:
            irrigation_reasons.append(
                f"Air très sec ({air} % < {air_min} %) accélérant le dessèchement des feuilles."
            )
    elif soil < soil_opt_min or (air < air_min and temp >= 31.0):
        need_irrigation = True
        urgency = "MODERE"
        verdict = "OUI — ARROSAGE MODÉRÉ À PRÉVOIR"
        water_volume = "3 à 5 L/m² (15 à 25 min en goutte-à-goutte)"
        best_timing = "Début de matinée (06h–09h) ou fin d'après-midi (18h–20h)"
        if soil < soil_opt_min:
            irrigation_reasons.append(
                f"Humidité du sol ({soil} %) sous la zone de confort de la culture ({soil_opt_min}–{profile['soil_optimal_max']} %)."
            )
        if air < air_min:
            irrigation_reasons.append(
                f"Humidité de l'air faible ({air} % < {air_min} %) nécessitant un appoint préventif."
            )
    else:
        need_irrigation = False
        urgency = "AUCUN"
        verdict = "NON — PAS D'ARROSAGE NÉCESSAIRE"
        water_volume = "0 L/m² (Économie d'eau recommandée)"
        best_timing = "Prochain contrôle automatique dans 6 à 12 heures"
        irrigation_reasons.append(
            f"Humidité du sol dans la plage optimale ({soil} % compris entre {soil_opt_min} % et {soil_excess} %)."
        )
        if temp <= temp_max:
            irrigation_reasons.append(f"Température maîtrisée ({temp} °C <= {temp_max} °C).")

    # ------------------------------------------------------------------------
    # 2. RECOMMANDATION ENGRAIS & CONDITIONS DE SÉCURITÉ
    # ------------------------------------------------------------------------
    base_fert = profile["fertilizers"][stage]
    fert_precautions: List[str] = []
    can_apply_now = True
    fert_timing_status = "CONDITIONS FAVORABLES — APPLICATION POSSIBLE"

    if temp > temp_max:
        can_apply_now = False
        fert_timing_status = "REPORTER L'APPORT D'ENGRAIS (TEMPÉRATURE TROP ÉLEVÉE)"
        fert_precautions.append(
            f"Ne pas fertiliser à {temp} °C (> {temp_max} °C) : risque élevé de brûlure foliaire/racinaire et perte d'azote par volatilisation. Attendre la fraîcheur du soir."
        )
    if soil < soil_crit:
        can_apply_now = False
        fert_timing_status = "IRRIGUER D'ABORD AVANT TOUT APPORT D'ENGRAIS"
        fert_precautions.append(
            f"Sol trop sec ({soil} % < {soil_crit} %) : l'engrais ne se dissoudra pas et risque de brûler les radicelles. Faire d'abord un arrosage de 15 min puis fertiliser (fertigation)."
        )
    if soil > soil_excess:
        can_apply_now = False
        fert_timing_status = "NE PAS FERTILISER SUR SOL SATURÉ (RISQUE LESSIVAGE)"
        fert_precautions.append(
            f"Excès d'eau ({soil} % > {soil_excess} %) : les nitrates seraient lessivés en profondeur avant d'être absorbés par la plante."
        )

    ph_min, ph_max = profile["ph_ideal"]
    if ph < ph_min:
        ph_note = f"pH acide ({ph} < {ph_min}) : envisager un amendement calcique léger (chaux agricole / dolomite) pour débloquer l'assimilation du Phosphore."
    elif ph > ph_max:
        ph_note = f"pH alcalin ({ph} > {ph_max}) : risque de blocage du Fer et du Zinc ; privilégier des engrais acidifiants (Sulfate d'ammonium) et des oligo-éléments chélatés (Fe-EDDHA)."
    else:
        ph_note = f"pH du sol optimal ({ph}, idéal {ph_min}–{ph_max}) : excellente biodisponibilité des nutriments NPK."

    if can_apply_now:
        fert_precautions.append(
            "Conditions climatiques compatibles : privilégier la fertigation ou un épandage suivi d'un léger arrosage d'incorporation."
        )

    # ------------------------------------------------------------------------
    # 3. RISQUES SANITAIRES & ALERTES ENVIRONNEMENTALES
    # ------------------------------------------------------------------------
    risks: List[str] = []
    if temp > temp_max:
        risks.append(f"Stress thermique élevé ({temp} °C > {temp_max} °C) : risque de coulure florale et flétrissement.")
    if temp < profile["temp_min_alert"]:
        risks.append(f"Risque de coup de froid ({temp} °C < {profile['temp_min_alert']} °C) : ralentissement de croissance.")
    if air >= air_fungal and soil >= 55.0:
        risks.append(
            f"Risque phytosanitaire élevé (Mildiou / Rouille) : air très humide ({air} % >= {air_fungal} %) combiné à un sol humide ({soil} %). Aérer et éviter l'arrosage par aspersion sur les feuilles."
        )
    if not risks:
        risks.append("Aucun risque climatique ou phytosanitaire majeur détecté à cet instant.")

    # ------------------------------------------------------------------------
    # 4. SCORE GLOBAL DE SANTÉ DE LA PARCELLE (0 à 100)
    # ------------------------------------------------------------------------
    score = 100
    if soil < soil_crit or soil > soil_excess:
        score -= 35
    elif soil < soil_opt_min:
        score -= 15
    if temp > temp_max or temp < profile["temp_min_alert"]:
        score -= 30
    elif temp > profile["temp_ideal"][1]:
        score -= 10
    if air < air_min or air >= air_fungal:
        score -= 15
    if ph < ph_min or ph > ph_max:
        score -= 10
    health_score = max(10, min(100, score))

    # ------------------------------------------------------------------------
    # 5. SYNTHÈSE IA (LLM EXTERNE SI CONFIGURÉ, SINON MOTEUR EXPERT HYBRIDE)
    # ------------------------------------------------------------------------
    llm_prompt = (
        f"Analyse agronomique en temps réel pour AgriSense :\n"
        f"- Culture : {profile['name']} (Stade : {stage})\n"
        f"- Mesures capteurs : Température = {temp} °C, Humidité sol = {soil} %, Humidité air = {air} %, pH = {ph}\n"
        f"- Seuils métier : Temp max = {temp_max} °C, Sol critique = {soil_crit} %, Sol optimal = {soil_opt_min}-{profile['soil_optimal_max']} %, Air min = {air_min} %\n"
        f"- Verdict arrosage calculé : {verdict} ({water_volume})\n"
        f"- Engrais préconisé : {base_fert['formula']} ({fert_timing_status})\n\n"
        f"Rédige en 4 à 6 lignes claires et accessibles pour un agriculteur :\n"
        f"1) Un diagnostic simple de l'état de la parcelle,\n"
        f"2) L'action immédiate sur l'arrosage,\n"
        f"3) Le conseil pratique sur les engrais et la prévention des risques."
    )

    llm_result = None
    if req.use_llm:
        llm_result = _call_external_llm(
            llm_prompt,
            api_key=req.llm_api_key,
            provider=req.llm_provider,
        )

    if llm_result:
        ai_engine = llm_result["engine"]
        ai_summary = llm_result["text"]
    else:
        ai_engine = "Moteur Expert Agronomique IA (Mode Hybride Hors-Ligne Résilient)"
        action_arrosage = (
            f"Déclenchez un arrosage ({water_volume}) {best_timing.lower()}."
            if need_irrigation
            else f"N'arrosez pas aujourd'hui ({water_volume}), ce qui permet d'économiser la ressource en eau tout en protégeant les racines."
        )
        action_engrais = (
            f"Vous pouvez appliquer **{base_fert['formula']}** ({base_fert['dosage']}) selon la méthode : {base_fert['method'].lower()}."
            if can_apply_now
            else f"**Attention engrais :** {fert_timing_status.lower()}. Une fois les conditions normalisées, prévoyez **{base_fert['formula']}** ({base_fert['dosage']})."
        )
        ai_summary = (
            f"**Diagnostic ({profile['name']} — stade {stage}) :** Score de santé évalué à **{health_score}/100** "
            f"(T = {temp} °C, Sol = {soil} %, Air = {air} %, pH = {ph}).\n\n"
            f"• **Décision Eau :** {action_arrosage}\n"
            f"• **Conseil Fertilisation :** {action_engrais}\n"
            f"• **Vigilance :** {risks[0]}"
        )

    return {
        "crop_key": crop_key,
        "crop_name": profile["name"],
        "growth_stage": stage,
        "health_score": health_score,
        "inputs": {
            "temperature": temp,
            "soil_humidity": soil,
            "air_humidity": air,
            "soil_ph": ph,
        },
        "thresholds": {
            "temp_ideal": list(profile["temp_ideal"]),
            "temp_max_alert": temp_max,
            "soil_critical_min": soil_crit,
            "soil_optimal_min": soil_opt_min,
            "soil_optimal_max": profile["soil_optimal_max"],
            "soil_excess_max": soil_excess,
            "air_min_alert": air_min,
            "air_fungal_risk": air_fungal,
            "ph_ideal": list(profile["ph_ideal"]),
        },
        "irrigation": {
            "need_irrigation": need_irrigation,
            "urgency": urgency,
            "verdict": verdict,
            "water_volume": water_volume,
            "best_timing": best_timing,
            "reasons": irrigation_reasons,
        },
        "fertilizer": {
            "can_apply_now": can_apply_now,
            "timing_status": fert_timing_status,
            "formula": base_fert["formula"],
            "dosage": base_fert["dosage"],
            "method": base_fert["method"],
            "benefit": base_fert["benefit"],
            "ph_note": ph_note,
            "precautions": fert_precautions,
        },
        "risks": risks,
        "ai_engine": ai_engine,
        "ai_summary": ai_summary,
    }
