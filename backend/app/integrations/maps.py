"""TripWise AI — OpenStreetMap & Geographic Helper Integration."""

from __future__ import annotations

import urllib.parse
from typing import Any, Dict, List

from app.itinerary.engine import haversine_distance_km


def build_osm_view_url(latitude: float, longitude: float, zoom: int = 12) -> str:
    """Return an OpenStreetMap web URL centered on coordinates."""
    return f"https://www.openstreetmap.org/?mlat={latitude:.5f}&mlon={longitude:.5f}#map={zoom}/{latitude:.5f}/{longitude:.5f}"


def build_osm_navigation_url(
    from_lat: float,
    from_lon: float,
    to_lat: float,
    to_lon: float,
    mode: str = "driving",
) -> str:
    """Return an OpenStreetMap directions link between two points."""
    route = f"{from_lat:.5f},{from_lon:.5f};{to_lat:.5f},{to_lon:.5f}"
    engine = "fossgis_osrm_car" if mode == "driving" else "fossgis_osrm_foot"
    return f"https://www.openstreetmap.org/directions?engine={engine}&route={urllib.parse.quote(route, safe=',;')}"


def build_osm_search_url(query: str) -> str:
    return f"https://www.openstreetmap.org/search?query={urllib.parse.quote_plus(query)}"


def build_map_payload(destination: Dict[str, Any], attractions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Build structured map markers and route distances for client rendering."""
    d_lat = float(destination["latitude"])
    d_lon = float(destination["longitude"])
    markers = [
        {
            "id": destination.get("id", 0),
            "name": destination["name"],
            "type": "destination",
            "latitude": d_lat,
            "longitude": d_lon,
            "osm_url": build_osm_view_url(d_lat, d_lon, zoom=11),
            "distance_from_center_km": 0.0,
        }
    ]
    for a in attractions:
        lat = a.get("latitude")
        lon = a.get("longitude")
        if lat is None or lon is None:
            continue
        dist = haversine_distance_km(d_lat, d_lon, float(lat), float(lon))
        markers.append({
            "id": a.get("id", 0),
            "name": a["name"],
            "type": a.get("category", "attraction"),
            "latitude": float(lat),
            "longitude": float(lon),
            "osm_url": build_osm_view_url(float(lat), float(lon), zoom=14),
            "directions_url": build_osm_navigation_url(d_lat, d_lon, float(lat), float(lon)),
            "distance_from_center_km": dist,
        })
    return {
        "destination_name": destination["name"],
        "center_latitude": d_lat,
        "center_longitude": d_lon,
        "osm_url": build_osm_view_url(d_lat, d_lon, zoom=11),
        "markers": markers,
        "attribution": "© OpenStreetMap contributors",
    }
