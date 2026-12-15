import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out


# ---- my own tests below ----


def test_round_up_kg_edge_cases():
    assert billing.round_up_kg(0.2) == 1
    assert billing.round_up_kg(4) == 4


def test_chargeable_weight_uses_higher():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_parse_amount_handles_commas_and_spaces():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_discount_percent_inclusive_thresholds():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(19999) == 5
    assert billing.discount_percent(20000) == 10


def test_add_line_does_not_share_default_list():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert first == [{"description": "Parcel VPS1001", "amount": 100}]
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]


def test_invoice_total_includes_first_line():
    assert billing.invoice_total([{"amount": 3000}, {"amount": 2500}]) == {
        "subtotal": 5500,
        "discount": 275,
        "gst": 940,
        "total": 6165,
    }
    assert billing.invoice_total([{"amount": 4000}]) == {
        "subtotal": 4000,
        "discount": 0,
        "gst": 720,
        "total": 4720,
    }
    assert billing.invoice_total([]) == {
        "subtotal": 0,
        "discount": 0,
        "gst": 0,
        "total": 0,
    }


def test_binary_search_missing_and_empty():
    assert algorithms.binary_search([3, 8, 15, 21, 34, 55], 4) == -1
    assert algorithms.binary_search([], 5) == -1


def test_merge_sort_stability_and_non_mutation():
    original = [("b", 2), ("a", 1), ("c", 2), ("d", 1)]
    sorted_items = algorithms.merge_sort(original, key=lambda item: item[1])
    assert sorted_items == [("a", 1), ("d", 1), ("b", 2), ("c", 2)]
    assert original == [("b", 2), ("a", 1), ("c", 2), ("d", 1)]


def test_find_duplicates_and_top_k_heaviest():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002", "VPS1001"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]

    parcels = [("VPS1003", 12), ("VPS1001", 2.5), ("VPS1002", 12), ("VPS1004", 5)]
    assert algorithms.top_k_heaviest(parcels, 2) == ["VPS1002", "VPS1003"]
    assert algorithms.top_k_heaviest(parcels, 0) == []
    assert algorithms.top_k_heaviest(parcels, 10) == ["VPS1002", "VPS1003", "VPS1004", "VPS1001"]


def test_shortest_route_connected_disconnected_and_unknown():
    graph = algorithms.build_graph(
        [
            ("Tiruchirappalli", "Dindigul", 100),
            ("Dindigul", "Madurai", 65),
            ("Ramanathapuram", "Rameswaram", 55),
        ]
    )
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Madurai") == (
        165,
        ["Tiruchirappalli", "Dindigul", "Madurai"],
    )
    assert algorithms.shortest_route(graph, "Madurai", "Madurai") == (0, ["Madurai"])
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Rameswaram") == (None, [])
    with pytest.raises(ValueError, match="Unknown town"):
        algorithms.shortest_route(graph, "Tiruchirappalli", "Atlantis")


def test_parcel_validation_and_fragile_inheritance():
    fragile = models.make_parcel("VPS1003", " Arul Pharma ", "Karur", 12, "FRAGILE")
    assert isinstance(fragile, models.StandardParcel)
    assert fragile.sender == "Arul Pharma"
    assert fragile.charge() == 305

    with pytest.raises(ValueError):
        models.make_parcel("VP1010", "Sender", "Madurai", 2, "standard")
    with pytest.raises(ValueError):
        models.make_parcel("VPS1001", "   ", "Madurai", 2, "standard")
    with pytest.raises(ValueError):
        models.make_parcel("VPS1001", "Sender", "Madurai", True, "standard")
    with pytest.raises(ValueError):
        models.make_parcel("VPS1001", "Sender", "Madurai", 35, "standard")
    with pytest.raises(ValueError, match="Unknown service"):
        models.make_parcel("VPS1001", "Sender", "Madurai", 2, "overnight")


def test_status_transitions_and_hub_revenue():
    p1 = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    p2 = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "express")
    p3 = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")

    with pytest.raises(models.InvalidStatusError):
        p2.mark_returned()

    hub = models.Hub("Tiruchirappalli")
    hub.add(p1)
    hub.add(p2)
    hub.add(p3)
    assert len(hub) == 3
    assert hub.total_revenue() == 495

    p2.advance()
    p2.mark_returned()
    assert hub.total_revenue() == 405
    assert hub.count_by_status() == {"BOOKED": 2, "RETURNED": 1}

    with pytest.raises(models.InvalidStatusError):
        p2.advance()
    with pytest.raises(ValueError, match="Duplicate parcel id"):
        hub.add(p1)


def test_load_bookings_and_export(tmp_path, capsys):
    hub, rejected = vps.load_bookings("data/bookings.csv")
    assert len(hub) == 11
    assert [row["line"] for row in rejected] == [5, 9, 10, 12, 13, 18, 20]

    out_file = tmp_path / "nested" / "report.json"
    assert vps.main(["export", "data/bookings.csv", str(out_file)]) == 0
    captured = capsys.readouterr().out
    assert "11 parcels" in captured
    assert out_file.exists()


def test_route_command_and_errors(capsys):
    assert vps.main(["route", "Tiruchirappalli", "Madurai"]) == 0
    assert "Tiruchirappalli -> Dindigul -> Madurai (165 km)" in capsys.readouterr().out

    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    assert "No route from Tiruchirappalli to Rameswaram" in capsys.readouterr().out

    assert vps.main(["summary", "data/does_not_exist.csv"]) == 1
    assert "Error: file not found:" in capsys.readouterr().err

    assert vps.main(["route", "Tiruchirappalli", "Atlantis"]) == 1
    assert "Error: Unknown town: Atlantis" in capsys.readouterr().err
