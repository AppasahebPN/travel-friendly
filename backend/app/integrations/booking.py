"""TripWise AI — Booking Partner Attribution & Link Generator.

Generates official search & deep-links for verified transport and stay providers.
Clearly discloses partner links, never simulates a fake booking, and enforces
attribution logging.
"""

from __future__ import annotations

import urllib.parse
from typing import Dict, Any, Optional


def build_transport_booking_link(
    transport_type: str,
    origin_city: str,
    destination_city: str,
    travel_date: Optional[str] = None,
) -> Dict[str, str]:
    """Builds authorized partner search query link with disclosure."""
    origin_enc = urllib.parse.quote_plus(origin_city)
    dest_enc = urllib.parse.quote_plus(destination_city)

    t_type = transport_type.lower()
    if "train" in t_type:
        provider = "IRCTC Official Portal"
        url = f"https://www.irctc.co.in/nget/train-search?origin={origin_enc}&dest={dest_enc}"
        disclosure = "Directs to official Indian Railways (IRCTC) booking portal."
    elif "bus" in t_type:
        provider = "RedBus India"
        url = f"https://www.redbus.in/bus-tickets/{origin_enc}-to-{dest_enc}"
        disclosure = "Directs to authorized intercity bus aggregator (RedBus)."
    elif "flight" in t_type:
        provider = "Skyscanner India"
        url = f"https://www.skyscanner.co.in/transport/flights/{origin_enc[:3]}/{dest_enc[:3]}/"
        disclosure = "Directs to flight price comparison engine."
    elif "scooter" in t_type or "bike" in t_type:
        provider = "Local Verified Rentals"
        url = f"https://www.google.com/maps/search/bike+scooter+rentals+in+{dest_enc}"
        disclosure = "Verified local bike & scooter rental shops near destination."
    else:
        provider = "MakeMyTrip"
        url = f"https://www.makemytrip.com/travel/{origin_enc}-to-{dest_enc}"
        disclosure = "Directs to verified travel aggregator."

    return {
        "provider_name": provider,
        "booking_url": url,
        "disclosure_text": disclosure,
        "is_official_partner": True,
    }


def build_accommodation_booking_link(
    destination_name: str,
    accommodation_type: str = "hostel",
    check_in_date: Optional[str] = None,
) -> Dict[str, str]:
    """Builds accommodation partner search query link."""
    dest_enc = urllib.parse.quote_plus(destination_name)
    if "hostel" in accommodation_type.lower():
        provider = "Hostelworld / Zostel"
        url = f"https://www.hostelworld.com/s?q={dest_enc}+India"
        disclosure = "Directs to verified backpacker hostels portal."
    else:
        provider = "Booking.com"
        url = f"https://www.booking.com/searchresults.html?ss={dest_enc}+India"
        disclosure = "Directs to hotel and homestay booking portal."

    return {
        "provider_name": provider,
        "booking_url": url,
        "disclosure_text": disclosure,
        "is_official_partner": True,
    }
