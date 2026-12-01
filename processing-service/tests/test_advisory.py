from app.schemas.models import AdvisoryRequest
from app.services.advisory import analyze_agronomic_conditions


def test_advisory_urgent_irrigation_and_delay_fertilizer():
    req = AdvisoryRequest(
        crop_type="tomates",
        growth_stage="floraison",
        temperature=38.5,
        soil_humidity=18.0,
        air_humidity=24.0,
        soil_ph=6.5,
        use_llm=False,
    )
    res = analyze_agronomic_conditions(req)
    assert res["irrigation"]["need_irrigation"] is True
    assert res["irrigation"]["urgency"] == "URGENT"
    assert res["fertilizer"]["can_apply_now"] is False
    assert "NPK 12-12-36" in res["fertilizer"]["formula"]
    assert res["health_score"] < 50


def test_advisory_optimal_conditions_no_irrigation():
    req = AdvisoryRequest(
        crop_type="ble_dur",
        growth_stage="croissance",
        temperature=23.0,
        soil_humidity=45.0,
        air_humidity=55.0,
        soil_ph=6.8,
        use_llm=False,
    )
    res = analyze_agronomic_conditions(req)
    assert res["irrigation"]["need_irrigation"] is False
    assert res["irrigation"]["urgency"] == "AUCUN"
    assert res["fertilizer"]["can_apply_now"] is True
    assert res["health_score"] == 100


def test_advisory_excess_water_stop_irrigation():
    req = AdvisoryRequest(
        crop_type="agrumes",
        growth_stage="maturation",
        temperature=24.0,
        soil_humidity=85.0,
        air_humidity=88.0,
        soil_ph=6.6,
        use_llm=False,
    )
    res = analyze_agronomic_conditions(req)
    assert res["irrigation"]["need_irrigation"] is False
    assert res["irrigation"]["urgency"] == "STOP_EXCES"
    assert res["fertilizer"]["can_apply_now"] is False
