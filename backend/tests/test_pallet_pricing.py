import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("vnt_pallet_pricing", ROOT / "api" / "pallet_pricing.py")
PRICING = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PRICING)


def line(destination="Girona", pallets=1, weight_kg=500, origin="Girona", origin_manual=False, town_manual=False):
    return {
        "origin": origin,
        "origin_manual": origin_manual,
        "town": destination,
        "town_manual": town_manual,
        "pallets": pallets,
        "weight_kg": weight_kg,
    }


def price(destination="Girona", pallets=1, weight_kg=500, origin="Girona", origin_manual=False):
    return PRICING.calculate_pallet_quote([
        line(destination, pallets, weight_kg, origin, origin_manual)
    ])


def test_tariff_has_five_zone_rates_and_minimums():
    zones = PRICING.public_zones()
    assert [(zone["id"], zone["price"], zone["minimum_charge"]) for zone in zones] == [
        (1, 33, 60), (2, 39, 80), (3, 44, 100), (4, 65, 250), (5, 75, 300)
    ]
    assert len(PRICING.public_towns()) == 398
    assert len(PRICING.TOWN_TO_ZONE) == 398


def test_two_zone_one_pallets_at_500kg_exceed_minimum():
    result = price("Girona", pallets=2, weight_kg=500)
    assert result["lines"][0]["factor"] == 1
    assert result["lines"][0]["billable_pallets"] == 2
    assert result["total"] == 66
    assert result["lines"][0]["minimum_applied"] is False


@pytest.mark.parametrize(
    ("weight_kg", "factor", "base_subtotal"),
    [
        (1, 1, 33),
        (500, 1, 33),
        (501, 1.2, 39.6),
        (750, 1.2, 39.6),
        (751, 1.5, 49.5),
        (1000, 1.5, 49.5),
        (1001, 1.8, 59.4),
        (1300, 1.8, 59.4),
    ],
)
def test_weight_factor_thresholds_apply_before_minimum(weight_kg, factor, base_subtotal):
    result = price(weight_kg=weight_kg)
    assert result["lines"][0]["factor"] == factor
    assert result["lines"][0]["base_subtotal"] == pytest.approx(base_subtotal)
    assert result["lines"][0]["minimum_applied"] is True
    assert result["total"] == 60


def test_overweight_line_requires_review_and_is_not_added_to_total():
    result = price(weight_kg=1300.01)
    assert result["consultation_required"] is True
    assert result["lines"][0]["subtotal"] is None
    assert result["billable_pallets"] == 0
    assert result["total"] is None


def test_fractional_pallets_apply_weight_factor_and_round_to_cents():
    result = price(pallets="2,345", weight_kg=750)
    assert result["lines"][0]["billable_pallets"] == 2.814
    assert result["total"] == 92.86


def test_manually_entered_quantities_over_999_are_still_calculated():
    result = price(pallets=1001)
    assert result["lines"][0]["billable_pallets"] == 1001
    assert result["total"] == 33033


@pytest.mark.parametrize(("destination", "zone", "total"), [
    ("Olot", 1, 60), ("Darnius", 2, 80), ("Mataró", 2, 80), ("Vic", 2, 80),
    ("Barcelona", 3, 100), ("Campdevànol", 4, 250), ("Tarragona", 5, 300),
])
def test_destination_zones_and_minimums(destination, zone, total):
    result = price(destination)
    assert result["lines"][0]["zone"] == zone
    assert result["total"] == total


def test_accents_and_case_are_ignored_for_town_lookup():
    assert price("l'ESCALA")["lines"][0]["destination"] == "L'Escala"
    assert price("la bisbal d'emporda")["lines"][0]["unit_price"] == 33


def test_origins_inside_zones_one_to_three_use_automatic_price():
    assert price(origin="Girona")["total"] == price(origin="Barcelona")["total"]


def test_every_delivery_town_is_selectable_as_origin_and_outside_zones_are_manual():
    for town in PRICING.public_towns():
        result = price(origin=town["name"])
        requires_quote = town["zone"] > PRICING.MAX_AUTOMATIC_ORIGIN_ZONE
        assert result["lines"][0]["origin"] == town["name"]
        assert result["lines"][0]["origin_requires_consultation"] is requires_quote
        assert result["consultation_required"] is requires_quote


@pytest.mark.parametrize(("origin", "zone"), [("Lleida", 4), ("Tarragona", 5)])
def test_origins_outside_corridor_are_kept_as_manual_quotes(origin, zone):
    result = price(origin=origin, pallets=2)
    line_result = result["lines"][0]
    assert line_result["origin_zone"] == zone
    assert line_result["origin_requires_consultation"] is True
    assert line_result["subtotal"] is None
    assert result["consultation_required"] is True
    assert result["billable_pallets"] == 2
    assert result["total"] is None


def test_manual_origin_can_be_entered_but_never_gets_an_automatic_price():
    result = price(origin="Sant Jaume dels Domenys", origin_manual=True, pallets=2)
    assert result["consultation_required"] is True
    assert result["lines"][0]["origin"] == "Sant Jaume dels Domenys"
    assert result["lines"][0]["subtotal"] is None
    assert result["total"] is None


def test_unknown_origin_must_be_explicitly_marked_for_manual_quote():
    with pytest.raises(ValueError, match="elegirse de la lista"):
        price(origin="Sant Jaume dels Domenys")


def test_origin_is_required_for_a_corridor_price():
    with pytest.raises(ValueError, match="Selecciona el origen"):
        price(origin="")


def test_town_not_in_the_automatic_tariff_is_rejected_for_manual_quote():
    with pytest.raises(ValueError, match="no está en las zonas"):
        price("Sant Jaume dels Domenys")


def test_invalid_weight_pallet_count_and_line_count_are_rejected():
    with pytest.raises(ValueError, match="Peso por palé"):
        price(weight_kg=0)
    assert price(weight_kg=1301)["consultation_required"] is True
    with pytest.raises(ValueError, match="Número de palés"):
        price(pallets=0)
    with pytest.raises(ValueError, match="entre 1 y 20"):
        PRICING.calculate_pallet_quote([line()] * 21)


def test_multiple_lines_sum_and_consultation_flag_survives_mixed_quotes():
    result = PRICING.calculate_pallet_quote([
        line("Girona", pallets=2, weight_kg=500),
        line("Barcelona", pallets=1, weight_kg=1301),
        line("Tarragona", pallets="0,5", weight_kg=751),
    ])
    assert result["line_count"] == 3
    assert result["total"] == 366
    assert result["input_pallets"] == 3.5
    assert result["billable_pallets"] == 2.75
    assert result["consultation_required"] is True


def test_multiple_deliveries_in_same_zone_are_excluded_from_automatic_total():
    result = PRICING.calculate_pallet_quote([
        line("Barcelona"), line("Gavà"), line("Darnius"),
    ])
    assert result["consultation_required"] is True
    for delivery in result["lines"][:2]:
        assert delivery["subtotal"] is None
        assert "Varias entregas en la zona 3" in delivery["consultation_reasons"][0]
    assert result["total"] == 80


def test_manual_destination_can_be_submitted_for_consultation():
    result = PRICING.calculate_pallet_quote([line("Cistella", town_manual=True)])
    delivery = result["lines"][0]
    assert delivery["destination"] == "Cistella"
    assert delivery["town_manual"] is True
    assert delivery["zone"] is None
    assert result["total"] is None
    assert "destino a consultar" in PRICING.describe_pallet_quote(result)
