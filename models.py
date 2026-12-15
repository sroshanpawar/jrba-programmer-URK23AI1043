import math
import re

_PARCEL_ID_RE = re.compile(r"^VPS\d{4}$")
_TRANSITIONS = {
    "BOOKED": "IN_TRANSIT",
    "IN_TRANSIT": "OUT_FOR_DELIVERY",
    "OUT_FOR_DELIVERY": "DELIVERED",
}


class InvalidStatusError(Exception):
    """Raised when an invalid parcel status transition is attempted."""


# AI-assisted (Gemini 4 Hydrogen), checked by me
class Parcel:
    """Base class representing a parcel booking."""

    service = "parcel"

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or not _PARCEL_ID_RE.fullmatch(parcel_id):
            raise ValueError(f"Invalid parcel id: {parcel_id!r}")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender must not be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination must not be empty")
        if (
            isinstance(weight_kg, bool)
            or not isinstance(weight_kg, (int, float))
            or math.isnan(weight_kg)
            or math.isinf(weight_kg)
            or weight_kg <= 0
            or weight_kg > 30
        ):
            raise ValueError(f"Invalid weight_kg: {weight_kg!r}")

        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Return weight rounded up to the next whole kg, minimum 1."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Return total shipping charge in rupees."""
        raise NotImplementedError("Subclasses must implement charge()")

    def advance(self):
        """Advance parcel to the next valid delivery status."""
        if self.status not in _TRANSITIONS:
            raise InvalidStatusError(f"Cannot advance parcel from status {self.status}")
        self.status = _TRANSITIONS[self.status]
        self.history.append(self.status)
        return self.status

    def mark_returned(self):
        """Mark parcel as RETURNED if it is in transit or out for delivery."""
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(f"Cannot return parcel from status {self.status}")
        self.status = "RETURNED"
        self.history.append(self.status)
        return self.status

    def to_dict(self):
        """Return a JSON-serializable dictionary representation of the parcel."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "weight_kg": self.weight_kg,
            "service": self.service,
            "charge": self.charge(),
            "status": self.status,
            "history": list(self.history),
        }

    def __repr__(self):
        return (
            f"{self.__class__.__name__}({self.parcel_id!r}, {self.sender!r}, "
            f"{self.destination!r}, {self.weight_kg!r}, status={self.status!r})"
        )


class StandardParcel(Parcel):
    """Standard parcel service: Rs 40 base + Rs 20 per billable kg."""

    service = "standard"

    def charge(self):
        """Return standard service charge in rupees."""
        return 40 + 20 * self.billable_kg()


class ExpressParcel(Parcel):
    """Express parcel service: Rs 60 base + Rs 30 per billable kg."""

    service = "express"

    def charge(self):
        """Return express service charge in rupees."""
        return 60 + 30 * self.billable_kg()


class FragileParcel(StandardParcel):
    """Fragile parcel service: standard charge plus Rs 25 handling fee."""

    service = "fragile"

    def charge(self):
        """Return fragile service charge in rupees."""
        return super().charge() + 25


_SERVICE_MAP = {
    "standard": StandardParcel,
    "express": ExpressParcel,
    "fragile": FragileParcel,
}


# AI-assisted (Gemini 4 Hydrogen), checked by me
def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Instantiate the appropriate Parcel subclass for the given service name."""
    key = service.strip().lower() if isinstance(service, str) else ""
    cls = _SERVICE_MAP.get(key)
    if cls is None:
        raise ValueError(f"Unknown service: {service}")
    return cls(parcel_id, sender, destination, weight_kg)


# AI-assisted (Gemini 4 Hydrogen), checked by me
class Hub:
    """Distribution hub managing a collection of parcels keyed by parcel ID."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        """Add a parcel to the hub, raising ValueError on duplicate parcel IDs."""
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Return the parcel with parcel_id, or None if not present."""
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return a list of parcels destined for destination."""
        target = destination.strip()
        return [p for p in self._parcels.values() if p.destination == target]

    def count_by_status(self):
        """Return a dictionary mapping each status to its parcel count."""
        counts = {}
        for parcel in self._parcels.values():
            counts[parcel.status] = counts.get(parcel.status, 0) + 1
        return counts

    def total_revenue(self):
        """Return total charge of all non-returned parcels."""
        return sum(p.charge() for p in self._parcels.values() if p.status != "RETURNED")

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        return iter(self._parcels.values())
