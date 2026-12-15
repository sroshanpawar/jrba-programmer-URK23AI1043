import argparse
import csv
import json
from pathlib import Path
import sys

import algorithms
import models

DEFAULT_ROADS_PATH = "data/roads.csv"


# AI-assisted (Gemini 4 Hydrogen), checked by me
def load_bookings(path):
    """Load parcel bookings from a CSV file into a Hub and a rejected-rows list."""
    hub = models.Hub("Tiruchirappalli")
    rejected = []

    with open(path, mode="r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        for line_no, row in enumerate(reader, start=1):
            if line_no == 1:
                continue
            if not row or all(not cell.strip() for cell in row):
                continue

            values = [cell.strip() for cell in row]
            if len(values) != 5:
                rejected.append(
                    {"line": line_no, "reason": f"Expected 5 columns, got {len(values)}"}
                )
                continue

            parcel_id, sender, destination, weight_text, service = values
            if not weight_text:
                rejected.append({"line": line_no, "reason": "Missing weight_kg"})
                continue

            try:
                weight_kg = float(weight_text)
            except ValueError:
                rejected.append(
                    {"line": line_no, "reason": f"Non-numeric weight_kg: {weight_text!r}"}
                )
                continue

            try:
                parcel = models.make_parcel(parcel_id, sender, destination, weight_kg, service)
                hub.add(parcel)
            except ValueError as exc:
                rejected.append({"line": line_no, "reason": str(exc)})

    return hub, rejected


# AI-assisted (Gemini 4 Hydrogen), checked by me
def _load_road_graph(path):
    """Load road edges from a CSV file and build an undirected graph."""
    rows = []
    with open(path, mode="r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows.append((row["from"].strip(), row["to"].strip(), int(row["km"].strip())))
    return algorithms.build_graph(rows)


def _cmd_summary(bookings_path):
    hub, rejected = load_bookings(bookings_path)
    parcels = list(hub)
    service_counts = {}
    for parcel in parcels:
        service_counts[parcel.service] = service_counts.get(parcel.service, 0) + 1

    by_service = ", ".join(f"{svc}={service_counts[svc]}" for svc in sorted(service_counts))
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {hub.total_revenue()}")
    print(f"By service: {by_service}")
    return 0


def _cmd_export(bookings_path, output_path):
    hub, rejected = load_bookings(bookings_path)
    parcels = [parcel.to_dict() for parcel in hub]
    payload = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": parcels,
    }

    out_file = Path(output_path)
    if out_file.parent:
        out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, mode="w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)

    print(f"Wrote {output_path} ({len(parcels)} parcels)")
    return 0


def _cmd_route(origin, destination, roads_path):
    graph = _load_road_graph(roads_path)
    total_km, path = algorithms.shortest_route(graph, origin, destination)
    if total_km is None:
        print(f"No route from {origin} to {destination}")
    else:
        route_str = " -> ".join(path)
        print(f"{route_str} ({total_km} km)")
    return 0


# AI-assisted (Gemini 4 Hydrogen), checked by me
def _build_parser():
    parser = argparse.ArgumentParser(prog="vps", description="Velavan Parcel Service CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    summary_parser = subparsers.add_parser("summary", help="Print booking summary")
    summary_parser.add_argument("bookings", help="Path to bookings CSV file")

    export_parser = subparsers.add_parser("export", help="Export valid bookings to JSON")
    export_parser.add_argument("bookings", help="Path to bookings CSV file")
    export_parser.add_argument("output", help="Path to output JSON file")

    route_parser = subparsers.add_parser("route", help="Find shortest route between towns")
    route_parser.add_argument("origin", help="Starting town")
    route_parser.add_argument("destination", help="Destination town")
    route_parser.add_argument("--roads", default=DEFAULT_ROADS_PATH, help="Path to roads CSV")

    return parser


def main(argv=None):
    """CLI entry point for Velavan Parcel Service."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "summary":
            return _cmd_summary(args.bookings)
        if args.command == "export":
            return _cmd_export(args.bookings, args.output)
        if args.command == "route":
            return _cmd_route(args.origin, args.destination, args.roads)
    except FileNotFoundError as exc:
        missing = exc.filename or getattr(args, "bookings", None) or getattr(args, "roads", "")
        print(f"Error: file not found: {missing}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
