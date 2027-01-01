"""TripWise AI — Expanded Curated Indian Destinations (44 additional destinations).

Combined with the 8 base destinations in seed_data.py, this gives 52 real Indian
destinations spanning North, South, Northeast, West, Central, and East India.

IMPORTANT: Prices, entry fees, and transit times are indicative/estimated figures
labeled as `estimated` (not live availability or verified partner quotes).
"""

from __future__ import annotations

from typing import List, Dict, Any

# Compact tuple specs expanded into full destination dicts matching seed_data.py schema.
# Each entry defines real coordinates, state, region, type, tags, best months,
# difficulty, daily budget estimate (paise), hidden gem flag, crowd pattern, and
# representative attractions.

_EXTENDED_SPECS: List[Dict[str, Any]] = [
    # ── NORTH INDIA ──────────────────────────────────────────────────
    {
        "name": "Manali", "slug": "manali", "state": "Himachal Pradesh", "region": "North India",
        "type": "hill_station", "lat": 32.2432, "lon": 77.1892, "days": 4, "budget": 240000,
        "difficulty": "easy", "hidden": False, "months": [3, 4, 5, 6, 10, 11, 12, 1],
        "tags": ["mountain", "adventure", "snow", "trekking", "nature"],
        "desc": "Popular Himalayan valley town along the Beas River with pine forests, adventure sports at Solang Valley, and gateway access to Atal Tunnel and Lahaul.",
        "source": "https://himachaltourism.gov.in/",
        "attractions": [
            ("Hadimba Devi Temple", "temple", 32.2484, 77.1806, 60, 0),
            ("Solang Valley", "viewpoint", 32.3166, 77.1573, 180, 0),
            ("Old Manali & Vashisht Hot Springs", "hot_spring", 32.2654, 77.1872, 120, 0),
        ],
        "crowd": "high",
    },
    {
        "name": "Shimla", "slug": "shimla", "state": "Himachal Pradesh", "region": "North India",
        "type": "hill_station", "lat": 31.1048, "lon": 77.1734, "days": 3, "budget": 220000,
        "difficulty": "easy", "hidden": False, "months": [3, 4, 5, 6, 10, 11, 12, 1],
        "tags": ["mountain", "heritage", "family", "budget"],
        "desc": "Former summer capital with colonial architecture on The Ridge, Mall Road, Jakhoo Temple, and the UNESCO-listed Kalka-Shimla Toy Train.",
        "source": "https://himachaltourism.gov.in/",
        "attractions": [
            ("The Ridge & Christ Church", "monument", 31.1049, 77.1753, 90, 0),
            ("Jakhoo Temple", "temple", 31.1008, 77.1844, 90, 0),
            ("Kufri Viewpoint", "viewpoint", 31.0979, 77.2678, 120, 0),
        ],
        "crowd": "high",
    },
    {
        "name": "McLeod Ganj", "slug": "mcleod-ganj", "state": "Himachal Pradesh", "region": "North India",
        "type": "hill_station", "lat": 32.2426, "lon": 76.3213, "days": 3, "budget": 180000,
        "difficulty": "easy", "hidden": False, "months": [3, 4, 5, 6, 9, 10, 11],
        "tags": ["mountain", "cultural", "trekking", "budget"],
        "desc": "Tibetan spiritual center above Dharamshala known for Tsuglagkhang Monastery, Triund ridge trek, and affordable hillside cafes.",
        "source": "https://himachaltourism.gov.in/",
        "attractions": [
            ("Namgyal Monastery", "temple", 32.2356, 76.3249, 90, 0),
            ("Triund Trek Base", "trek", 32.2654, 76.3511, 240, 0),
            ("Bhagsunag Waterfall", "waterfall", 32.2484, 76.3376, 90, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Kasol", "slug": "kasol", "state": "Himachal Pradesh", "region": "North India",
        "type": "mountain", "lat": 32.0099, "lon": 77.3149, "days": 3, "budget": 160000,
        "difficulty": "moderate", "hidden": False, "months": [3, 4, 5, 6, 9, 10, 11],
        "tags": ["mountain", "trekking", "budget", "nature", "adventure"],
        "desc": "Backpacker village in Parvati Valley serving as base for Kheerganga, Tosh, and Chalal river walks.",
        "source": "https://himachaltourism.gov.in/",
        "attractions": [
            ("Chalal Nature Trail", "trek", 32.0124, 77.3082, 120, 0),
            ("Manikaran Sahib Gurudwara", "temple", 32.0273, 77.3471, 90, 0),
            ("Tosh Village Viewpoint", "viewpoint", 32.0122, 77.4508, 150, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Tirthan Valley", "slug": "tirthan-valley", "state": "Himachal Pradesh", "region": "North India",
        "type": "nature", "lat": 31.6401, "lon": 77.3516, "days": 3, "budget": 170000,
        "difficulty": "moderate", "hidden": True, "months": [3, 4, 5, 6, 10, 11],
        "tags": ["nature", "hidden_gem", "waterfall", "trekking", "wildlife"],
        "desc": "Quiet riverside valley bordering Great Himalayan National Park (UNESCO), ideal for eco-homestays, trout streams, and forest trails.",
        "source": "https://himachaltourism.gov.in/",
        "attractions": [
            ("Chhoie Waterfall", "waterfall", 31.6352, 77.3672, 120, 0),
            ("Great Himalayan National Park Gate", "park", 31.7011, 77.4203, 180, 5000),
            ("Jalori Pass", "viewpoint", 31.5349, 77.3688, 150, 0),
        ],
        "crowd": "low",
    },
    {
        "name": "Bir Billing", "slug": "bir-billing", "state": "Himachal Pradesh", "region": "North India",
        "type": "adventure", "lat": 32.0378, "lon": 76.7165, "days": 3, "budget": 190000,
        "difficulty": "easy", "hidden": True, "months": [3, 4, 5, 10, 11],
        "tags": ["adventure", "mountain", "hidden_gem", "cultural", "budget"],
        "desc": "India's paragliding capital with Tibetan monasteries, tea gardens, cycling lanes, and vibrant sunset views at the landing site.",
        "source": "https://himachaltourism.gov.in/",
        "attractions": [
            ("Billing Takeoff Point", "viewpoint", 32.0574, 76.7438, 120, 0),
            ("Chokling Monastery", "temple", 32.0398, 76.7176, 60, 0),
            ("Bir Landing Site Sunset Point", "viewpoint", 32.0332, 76.7135, 90, 0),
        ],
        "crowd": "low",
    },
    {
        "name": "Nainital", "slug": "nainital", "state": "Uttarakhand", "region": "North India",
        "type": "lake", "lat": 29.3803, "lon": 79.4636, "days": 3, "budget": 210000,
        "difficulty": "easy", "hidden": False, "months": [3, 4, 5, 6, 10, 11],
        "tags": ["lake", "mountain", "family", "nature"],
        "desc": "Kumaon lake town framed by lush hills, offering boating on Naini Lake, cable car rides to Snow View, and nearby Bhimtal.",
        "source": "https://uttarakhandtourism.gov.in/",
        "attractions": [
            ("Naini Lake Boating", "lake", 29.3842, 79.4573, 90, 21000),
            ("Snow View Point", "viewpoint", 29.3935, 79.4630, 90, 0),
            ("Naina Devi Temple", "temple", 29.3919, 79.4547, 60, 0),
        ],
        "crowd": "high",
    },
    {
        "name": "Mussoorie", "slug": "mussoorie", "state": "Uttarakhand", "region": "North India",
        "type": "hill_station", "lat": 30.4598, "lon": 78.0644, "days": 3, "budget": 210000,
        "difficulty": "easy", "hidden": False, "months": [3, 4, 5, 6, 9, 10, 11],
        "tags": ["mountain", "nature", "waterfall", "family"],
        "desc": "Queen of the Hills overlooking Doon Valley, paired with quiet Landour lanes, Kempty Falls, and George Everest peak walks.",
        "source": "https://uttarakhandtourism.gov.in/",
        "attractions": [
            ("Gun Hill Viewpoint", "viewpoint", 30.4567, 78.0756, 75, 0),
            ("Landour Lal Tibba", "viewpoint", 30.4648, 78.1059, 90, 0),
            ("George Everest House Trail", "trek", 30.4602, 78.0211, 120, 0),
        ],
        "crowd": "high",
    },
    {
        "name": "Valley of Flowers", "slug": "valley-of-flowers", "state": "Uttarakhand", "region": "North India",
        "type": "trekking", "lat": 30.7280, "lon": 79.6053, "days": 5, "budget": 200000,
        "difficulty": "hard", "hidden": True, "months": [7, 8, 9],
        "tags": ["trekking", "nature", "mountain", "wildlife", "hidden_gem"],
        "desc": "UNESCO World Heritage alpine meadow blooming with hundreds of endemic Himalayan wildflowers during the monsoon months.",
        "source": "https://uttarakhandtourism.gov.in/",
        "attractions": [
            ("Valley of Flowers National Park", "park", 30.7280, 79.6053, 300, 15000),
            ("Hemkund Sahib Lake", "lake", 30.7003, 79.6152, 240, 0),
            ("Ghangaria Base Camp", "viewpoint", 30.7010, 79.5910, 120, 0),
        ],
        "crowd": "low",
    },
    {
        "name": "Munsiyari", "slug": "munsiyari", "state": "Uttarakhand", "region": "North India",
        "type": "mountain", "lat": 30.0668, "lon": 80.2377, "days": 4, "budget": 180000,
        "difficulty": "moderate", "hidden": True, "months": [3, 4, 5, 10, 11],
        "tags": ["mountain", "hidden_gem", "trekking", "nature"],
        "desc": "Remote Kumaon ridge town directly facing the Panchachuli snow peaks, base for Khaliya Top and Milam Glacier routes.",
        "source": "https://uttarakhandtourism.gov.in/",
        "attractions": [
            ("Khaliya Top Trek", "trek", 30.0897, 80.1932, 240, 0),
            ("Birthi Falls", "waterfall", 30.0155, 80.1558, 60, 0),
            ("Nanda Devi Temple Munsiyari", "temple", 30.0642, 80.2361, 60, 0),
        ],
        "crowd": "very_low",
    },
    {
        "name": "Varanasi", "slug": "varanasi", "state": "Uttar Pradesh", "region": "North India",
        "type": "pilgrimage", "lat": 25.3176, "lon": 82.9739, "days": 3, "budget": 150000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["cultural", "heritage", "pilgrimage", "budget"],
        "desc": "One of the world's oldest continuously inhabited cities, celebrated for its sacred Ganges ghats, evening Ganga Aarti, and nearby Sarnath.",
        "source": "https://uptourism.gov.in/",
        "attractions": [
            ("Dashashwamedh Ghat Aarti", "temple", 25.3068, 83.0104, 90, 0),
            ("Kashi Vishwanath Corridor", "temple", 25.3109, 83.0107, 120, 0),
            ("Sarnath Stupa & Museum", "monument", 25.3814, 83.0214, 150, 2500),
        ],
        "crowd": "very_high",
    },
    {
        "name": "Agra", "slug": "agra", "state": "Uttar Pradesh", "region": "North India",
        "type": "historical", "lat": 27.1767, "lon": 78.0081, "days": 2, "budget": 160000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["historical", "heritage", "cultural", "budget"],
        "desc": "Home to the UNESCO-listed Taj Mahal, Agra Fort, and Fatehpur Sikri — a cornerstone Mughal heritage weekend trip.",
        "source": "https://uptourism.gov.in/",
        "attractions": [
            ("Taj Mahal", "monument", 27.1751, 78.0421, 150, 5000),
            ("Agra Fort", "fort", 27.1795, 78.0211, 120, 5000),
            ("Mehtab Bagh", "park", 27.1801, 78.0421, 60, 2500),
        ],
        "crowd": "very_high",
    },
    {
        "name": "Amritsar", "slug": "amritsar", "state": "Punjab", "region": "North India",
        "type": "cultural", "lat": 31.6340, "lon": 74.8723, "days": 2, "budget": 150000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["cultural", "heritage", "pilgrimage", "budget"],
        "desc": "Spiritual heart of Sikhism featuring the Golden Temple, historic Jallianwala Bagh, Attari-Wagah ceremony, and acclaimed Punjabi cuisine.",
        "source": "https://punjabtourism.punjab.gov.in/",
        "attractions": [
            ("Golden Temple (Sri Harmandir Sahib)", "temple", 31.6200, 74.8765, 150, 0),
            ("Jallianwala Bagh", "monument", 31.6206, 74.8801, 60, 0),
            ("Partition Museum", "museum", 31.6273, 74.8794, 90, 1000),
        ],
        "crowd": "high",
    },
    {
        "name": "Leh Ladakh", "slug": "leh-ladakh", "state": "Ladakh", "region": "North India",
        "type": "adventure", "lat": 34.1526, "lon": 77.5771, "days": 7, "budget": 380000,
        "difficulty": "hard", "hidden": False, "months": [5, 6, 7, 8, 9],
        "tags": ["mountain", "adventure", "lake", "cultural", "trekking"],
        "desc": "High-altitude cold desert spanning Pangong Tso, Nubra Valley sand dunes, and centuries-old Buddhist monasteries.",
        "source": "https://ladakh.nic.in/tourism/",
        "attractions": [
            ("Pangong Tso Lake", "lake", 33.7595, 78.6674, 240, 40000),
            ("Shanti Stupa", "monument", 34.1743, 77.5747, 60, 0),
            ("Thiksey Monastery", "temple", 34.0566, 77.6669, 90, 5000),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Pushkar", "slug": "pushkar", "state": "Rajasthan", "region": "West India",
        "type": "cultural", "lat": 26.4897, "lon": 74.5511, "days": 2, "budget": 140000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["cultural", "desert", "budget", "pilgrimage"],
        "desc": "Laid-back sacred lake town beside the Aravallis famed for Brahma Temple, rooftop sunset cafes, and desert camel trails.",
        "source": "https://www.tourism.rajasthan.gov.in/",
        "attractions": [
            ("Pushkar Lake Ghats", "lake", 26.4879, 74.5539, 90, 0),
            ("Savitri Mata Temple Hill", "viewpoint", 26.4801, 74.5441, 90, 0),
            ("Brahma Temple", "temple", 26.4877, 74.5482, 45, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Jim Corbett", "slug": "jim-corbett", "state": "Uttarakhand", "region": "North India",
        "type": "wildlife", "lat": 29.5300, "lon": 78.7747, "days": 3, "budget": 260000,
        "difficulty": "easy", "hidden": False, "months": [11, 12, 1, 2, 3, 4, 5],
        "tags": ["wildlife", "nature", "adventure", "family"],
        "desc": "India's oldest national park in the Himalayan foothills, known for Bengal tigers, elephants, and riverine safari zones.",
        "source": "https://corbettonline.uk.gov.in/",
        "attractions": [
            ("Dhikala / Jhirna Safari Zone", "wildlife", 29.5858, 78.8422, 240, 20000),
            ("Garjiya Devi Temple", "temple", 29.4864, 79.1463, 60, 0),
            ("Corbett Museum Kaladhungi", "museum", 29.2797, 79.3547, 60, 5000),
        ],
        "crowd": "moderate",
    },
    # ── SOUTH INDIA ──────────────────────────────────────────────────
    {
        "name": "Munnar", "slug": "munnar", "state": "Kerala", "region": "South India",
        "type": "hill_station", "lat": 10.0889, "lon": 77.0595, "days": 3, "budget": 200000,
        "difficulty": "easy", "hidden": False, "months": [9, 10, 11, 12, 1, 2, 3],
        "tags": ["nature", "mountain", "wildlife", "budget"],
        "desc": "Rolling emerald tea plantations in the Western Ghats, misty valleys, and endangered Nilgiri tahr habitats at Eravikulam.",
        "source": "https://www.keralatourism.org/",
        "attractions": [
            ("Eravikulam National Park", "wildlife", 10.1972, 77.0419, 180, 20000),
            ("Mattupetty Dam & Tea Estates", "lake", 10.1066, 77.1235, 90, 0),
            ("Top Station Viewpoint", "viewpoint", 10.1257, 77.2450, 90, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Alleppey", "slug": "alleppey", "state": "Kerala", "region": "South India",
        "type": "lake", "lat": 9.4981, "lon": 76.3388, "days": 2, "budget": 220000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["lake", "beach", "nature", "family"],
        "desc": "Venice of the East offering tranquil backwater shikara cruises, government ferry rides on a budget, and Marari Beach.",
        "source": "https://www.keralatourism.org/",
        "attractions": [
            ("Vembanad Backwaters Ferry", "lake", 9.4980, 76.3510, 180, 3000),
            ("Marari Beach", "beach", 9.6001, 76.2981, 120, 0),
            ("Alappuzha Lighthouse", "monument", 9.4926, 76.3189, 45, 2000),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Wayanad", "slug": "wayanad", "state": "Kerala", "region": "South India",
        "type": "nature", "lat": 11.6854, "lon": 76.1320, "days": 3, "budget": 190000,
        "difficulty": "moderate", "hidden": False, "months": [10, 11, 12, 1, 2, 3, 4],
        "tags": ["nature", "waterfall", "wildlife", "trekking"],
        "desc": "Highland spice district with prehistoric Edakkal Caves, Chembra Peak trek, misty forests, and serene reservoir viewpoints.",
        "source": "https://www.keralatourism.org/",
        "attractions": [
            ("Edakkal Caves", "cave", 11.6258, 76.2349, 120, 5000),
            ("Banasura Sagar Dam", "lake", 11.6713, 75.9570, 90, 4000),
            ("Soochipara Waterfalls", "waterfall", 11.5117, 76.1636, 120, 8000),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Varkala", "slug": "varkala", "state": "Kerala", "region": "South India",
        "type": "beach", "lat": 8.7379, "lon": 76.7163, "days": 3, "budget": 170000,
        "difficulty": "easy", "hidden": True, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["beach", "hidden_gem", "budget", "nature"],
        "desc": "Dramatic red laterite cliffs dropping onto the Arabian Sea with relaxed cliffside cafes, yoga retreats, and Munroe Island day trips.",
        "source": "https://www.keralatourism.org/",
        "attractions": [
            ("Varkala North Cliff & Beach", "beach", 8.7371, 76.7032, 180, 0),
            ("Kappil Beach & Backwaters", "beach", 8.7810, 76.6780, 120, 0),
            ("Janardanaswamy Temple", "temple", 8.7310, 76.7073, 45, 0),
        ],
        "crowd": "low",
    },
    {
        "name": "Ooty", "slug": "ooty", "state": "Tamil Nadu", "region": "South India",
        "type": "hill_station", "lat": 11.4102, "lon": 76.6950, "days": 3, "budget": 200000,
        "difficulty": "easy", "hidden": False, "months": [3, 4, 5, 10, 11, 12, 1],
        "tags": ["mountain", "nature", "family", "lake"],
        "desc": "Nilgiri hill station featuring the UNESCO Nilgiri Mountain Railway, Government Botanical Gardens, and scenic Coonoor tea trails.",
        "source": "https://www.tamilnadutourism.tn.gov.in/",
        "attractions": [
            ("Government Botanical Gardens", "park", 11.4191, 76.7110, 120, 5000),
            ("Doddabetta Peak", "viewpoint", 11.4008, 76.7357, 90, 2000),
            ("Ooty Lake", "lake", 11.4046, 76.6873, 90, 2000),
        ],
        "crowd": "high",
    },
    {
        "name": "Kodaikanal", "slug": "kodaikanal", "state": "Tamil Nadu", "region": "South India",
        "type": "hill_station", "lat": 10.2381, "lon": 77.4892, "days": 3, "budget": 180000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3, 4, 5],
        "tags": ["mountain", "lake", "nature", "budget"],
        "desc": "Princess of Hill Stations in the Palani Hills known for Kodai Lake, Coaker's Walk, pine forests, and Pillar Rocks.",
        "source": "https://www.tamilnadutourism.tn.gov.in/",
        "attractions": [
            ("Coaker's Walk", "viewpoint", 10.2323, 77.4932, 60, 2000),
            ("Pillar Rocks", "viewpoint", 10.2121, 77.4682, 75, 2000),
            ("Kodaikanal Lake", "lake", 10.2351, 77.4859, 90, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Pondicherry", "slug": "pondicherry", "state": "Puducherry", "region": "South India",
        "type": "beach", "lat": 11.9416, "lon": 79.8083, "days": 3, "budget": 180000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["beach", "cultural", "heritage", "budget"],
        "desc": "Coastal town blending French colonial boulevards in White Town, Promenade Beach, Tamil quarters, and nearby Auroville.",
        "source": "https://tourism.py.gov.in/",
        "attractions": [
            ("White Town & Rock Beach", "beach", 11.9338, 79.8358, 120, 0),
            ("Sri Aurobindo Ashram", "monument", 11.9369, 79.8342, 60, 0),
            ("Paradise Beach (Chunnambar)", "beach", 11.8749, 79.8211, 150, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Mahabalipuram", "slug": "mahabalipuram", "state": "Tamil Nadu", "region": "South India",
        "type": "historical", "lat": 12.6208, "lon": 80.1945, "days": 2, "budget": 150000,
        "difficulty": "easy", "hidden": False, "months": [11, 12, 1, 2, 3],
        "tags": ["historical", "beach", "heritage", "budget"],
        "desc": "UNESCO Pallava shore-temple town on the Bay of Bengal famed for rock-cut monuments, Pancha Rathas, and surf-friendly shores.",
        "source": "https://www.tamilnadutourism.tn.gov.in/",
        "attractions": [
            ("Shore Temple", "temple", 12.6164, 80.1993, 90, 4000),
            ("Pancha Rathas", "monument", 12.6089, 80.1895, 60, 4000),
            ("Arjuna's Penance", "monument", 12.6177, 80.1930, 45, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Araku Valley", "slug": "araku-valley", "state": "Andhra Pradesh", "region": "South India",
        "type": "nature", "lat": 18.3273, "lon": 82.8775, "days": 2, "budget": 150000,
        "difficulty": "easy", "hidden": True, "months": [10, 11, 12, 1, 2],
        "tags": ["nature", "hidden_gem", "waterfall", "budget", "cultural"],
        "desc": "Scenic Eastern Ghats coffee valley reached via the famous tunnel-studded Vistadome train from Visakhapatnam.",
        "source": "https://tourism.ap.gov.in/",
        "attractions": [
            ("Borra Caves", "cave", 18.2804, 83.0389, 120, 8000),
            ("Chaparai Water Cascade", "waterfall", 18.2994, 82.8058, 90, 2000),
            ("Araku Tribal Museum", "museum", 18.3324, 82.8712, 60, 4000),
        ],
        "crowd": "low",
    },
    {
        "name": "Gandikota", "slug": "gandikota", "state": "Andhra Pradesh", "region": "South India",
        "type": "historical", "lat": 14.8152, "lon": 78.2846, "days": 2, "budget": 130000,
        "difficulty": "easy", "hidden": True, "months": [10, 11, 12, 1, 2],
        "tags": ["historical", "hidden_gem", "adventure", "budget", "nature"],
        "desc": "Dramatic red-granite canyon carved by the Pennar River, crowned by a medieval fort and sweeping sunset vistas.",
        "source": "https://tourism.ap.gov.in/",
        "attractions": [
            ("Gandikota Canyon Viewpoint", "viewpoint", 14.8158, 78.2820, 120, 0),
            ("Gandikota Fort Ruins", "fort", 14.8142, 78.2869, 90, 0),
            ("Belum Caves", "cave", 15.1024, 78.1112, 120, 6500),
        ],
        "crowd": "very_low",
    },
    {
        "name": "Mysuru", "slug": "mysuru", "state": "Karnataka", "region": "South India",
        "type": "historical", "lat": 12.2958, "lon": 76.6394, "days": 2, "budget": 160000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["historical", "cultural", "heritage", "family", "budget"],
        "desc": "Royal heritage capital famous for the illuminated Mysore Palace, Chamundi Hill, sandalwood markets, and easy weekend train links.",
        "source": "https://www.karnatakatourism.org/",
        "attractions": [
            ("Mysore Palace", "monument", 12.3052, 76.6552, 120, 10000),
            ("Chamundi Hill Temple", "temple", 12.2724, 76.6708, 90, 0),
            ("Brindavan Gardens", "park", 12.4216, 76.5724, 120, 5000),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Kudremukh", "slug": "kudremukh", "state": "Karnataka", "region": "South India",
        "type": "trekking", "lat": 13.2266, "lon": 75.2528, "days": 2, "budget": 160000,
        "difficulty": "hard", "hidden": True, "months": [10, 11, 12, 1, 2],
        "tags": ["trekking", "mountain", "nature", "hidden_gem", "wildlife"],
        "desc": "Rolling shola-grassland peaks inside the Western Ghats sanctuary, offering one of Karnataka's most scenic permit-based day treks.",
        "source": "https://www.karnatakatourism.org/",
        "attractions": [
            ("Kudremukh Peak Trail", "trek", 13.1332, 75.2683, 360, 50000),
            ("Hanuman Gundi Falls", "waterfall", 13.2712, 75.1587, 90, 10000),
        ],
        "crowd": "very_low",
    },
    {
        "name": "Havelock Island", "slug": "havelock-island", "state": "Andaman and Nicobar Islands", "region": "South India",
        "type": "island", "lat": 11.9761, "lon": 92.9876, "days": 4, "budget": 380000,
        "difficulty": "easy", "hidden": False, "months": [11, 12, 1, 2, 3, 4],
        "tags": ["beach", "island", "adventure", "nature"],
        "desc": "Swaraj Dweep offers powder-white Radhanagar Beach, coral snorkeling at Elephant Beach, and turquoise Andaman lagoons.",
        "source": "https://www.andamantourism.gov.in/",
        "attractions": [
            ("Radhanagar Beach", "beach", 11.9846, 92.9508, 180, 0),
            ("Elephant Beach Coral Reef", "beach", 12.0089, 92.9442, 180, 0),
            ("Kalapathar Beach", "beach", 11.9690, 93.0124, 90, 0),
        ],
        "crowd": "moderate",
    },
    # ── NORTHEAST INDIA ──────────────────────────────────────────────
    {
        "name": "Ziro Valley", "slug": "ziro-valley", "state": "Arunachal Pradesh", "region": "Northeast India",
        "type": "cultural", "lat": 27.5449, "lon": 93.8196, "days": 4, "budget": 200000,
        "difficulty": "moderate", "hidden": True, "months": [3, 4, 5, 9, 10, 11],
        "tags": ["cultural", "hidden_gem", "nature", "mountain"],
        "desc": "UNESCO-tentative plateau valley of the Apatani tribe, fringed by pine ridges, paddy fields, and cool mountain hospitality (ILP required).",
        "source": "https://arunachaltourism.com/",
        "attractions": [
            ("Hong Apatani Village", "market", 27.5356, 93.8294, 120, 0),
            ("Kile Pakho Viewpoint", "viewpoint", 27.5620, 93.8124, 90, 0),
            ("Tarin Fish Farm", "lake", 27.5712, 93.8165, 60, 0),
        ],
        "crowd": "very_low",
    },
    {
        "name": "Tawang", "slug": "tawang", "state": "Arunachal Pradesh", "region": "Northeast India",
        "type": "mountain", "lat": 27.5861, "lon": 91.8594, "days": 5, "budget": 250000,
        "difficulty": "hard", "hidden": True, "months": [3, 4, 5, 9, 10, 11],
        "tags": ["mountain", "cultural", "hidden_gem", "adventure", "lake"],
        "desc": "Eastern Himalayan sanctuary home to India's largest monastery, high-altitude Sela Pass, and glacial alpine lakes (ILP required).",
        "source": "https://arunachaltourism.com/",
        "attractions": [
            ("Tawang Monastery", "temple", 27.5866, 91.8576, 120, 0),
            ("Sela Pass", "viewpoint", 27.5034, 92.1045, 90, 0),
            ("Nuranang (Jang) Waterfall", "waterfall", 27.5891, 91.9840, 90, 0),
        ],
        "crowd": "very_low",
    },
    {
        "name": "Kaziranga", "slug": "kaziranga", "state": "Assam", "region": "Northeast India",
        "type": "wildlife", "lat": 26.5775, "lon": 93.1711, "days": 3, "budget": 240000,
        "difficulty": "easy", "hidden": False, "months": [11, 12, 1, 2, 3, 4],
        "tags": ["wildlife", "nature", "family"],
        "desc": "UNESCO World Heritage grassland park hosting the majority of the world's greater one-horned rhinoceros population.",
        "source": "https://tourism.assam.gov.in/",
        "attractions": [
            ("Central Range (Kohora) Jeep Safari", "wildlife", 26.5895, 93.3688, 180, 10000),
            ("Orchid & Biodiversity Park", "park", 26.5824, 93.3510, 90, 10000),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Majuli", "slug": "majuli", "state": "Assam", "region": "Northeast India",
        "type": "cultural", "lat": 26.9547, "lon": 94.1667, "days": 2, "budget": 140000,
        "difficulty": "easy", "hidden": True, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["cultural", "hidden_gem", "nature", "budget"],
        "desc": "One of the world's largest river islands in the Brahmaputra, famed for Vaishnavite Satra monasteries, mask-making, and ferry life.",
        "source": "https://tourism.assam.gov.in/",
        "attractions": [
            ("Kamalabari & Auniati Satras", "temple", 26.9399, 94.1680, 120, 0),
            ("Samaguri Satra Mask Craft Village", "market", 26.9822, 94.1951, 90, 0),
        ],
        "crowd": "very_low",
    },
    {
        "name": "Gangtok", "slug": "gangtok", "state": "Sikkim", "region": "Northeast India",
        "type": "hill_station", "lat": 27.3389, "lon": 88.6065, "days": 4, "budget": 230000,
        "difficulty": "easy", "hidden": False, "months": [3, 4, 5, 10, 11, 12],
        "tags": ["mountain", "cultural", "nature", "lake"],
        "desc": "Clean Himalayan capital with Kanchenjunga viewpoints, Rumtek Monastery, and permit-based excursions to Tsomgo Lake.",
        "source": "https://www.sikkimtourism.gov.in/",
        "attractions": [
            ("Tsomgo (Changu) Lake", "lake", 27.3742, 88.7631, 180, 0),
            ("Rumtek Monastery", "temple", 27.2886, 88.5615, 90, 2000),
            ("MG Marg Promenade", "market", 27.3292, 88.6138, 90, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Dzukou Valley", "slug": "dzukou-valley", "state": "Nagaland", "region": "Northeast India",
        "type": "trekking", "lat": 25.5579, "lon": 94.0725, "days": 3, "budget": 170000,
        "difficulty": "hard", "hidden": True, "months": [6, 7, 10, 11],
        "tags": ["trekking", "nature", "hidden_gem", "mountain", "adventure"],
        "desc": "Emerald bamboo valley on the Nagaland-Manipur border known for seasonal Dzukou lilies and sweeping misty hills (ILP required).",
        "source": "https://tourism.nagaland.gov.in/",
        "attractions": [
            ("Dzukou Valley Viewpoint", "trek", 25.5579, 94.0725, 300, 10000),
            ("Kisama Heritage Village", "museum", 25.6054, 94.1157, 120, 2000),
        ],
        "crowd": "very_low",
    },
    # ── WEST INDIA ───────────────────────────────────────────────────
    {
        "name": "Udaipur", "slug": "udaipur", "state": "Rajasthan", "region": "West India",
        "type": "historical", "lat": 24.5854, "lon": 73.7125, "days": 3, "budget": 220000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["historical", "lake", "cultural", "heritage"],
        "desc": "City of Lakes set against the Aravalli hills with City Palace, Lake Pichola sunsets, and romantic haveli guesthouses.",
        "source": "https://www.tourism.rajasthan.gov.in/",
        "attractions": [
            ("City Palace Udaipur", "monument", 24.5764, 73.6835, 150, 40000),
            ("Lake Pichola & Ambrai Ghat", "lake", 24.5798, 73.6795, 90, 0),
            ("Sajjangarh Monsoon Palace", "viewpoint", 24.5936, 73.6392, 90, 11000),
        ],
        "crowd": "high",
    },
    {
        "name": "Jaisalmer", "slug": "jaisalmer", "state": "Rajasthan", "region": "West India",
        "type": "desert", "lat": 26.9157, "lon": 70.9083, "days": 3, "budget": 200000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["desert", "historical", "cultural", "adventure"],
        "desc": "The Golden City featuring a living sandstone fort, intricately carved havelis, and Thar Desert dunes at Sam and Khuri.",
        "source": "https://www.tourism.rajasthan.gov.in/",
        "attractions": [
            ("Jaisalmer Fort (Sonar Quila)", "fort", 26.9124, 70.9122, 150, 0),
            ("Patwon Ki Haveli", "monument", 26.9163, 70.9143, 75, 10000),
            ("Gadisar Lake", "lake", 26.9061, 70.9228, 60, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Jodhpur", "slug": "jodhpur", "state": "Rajasthan", "region": "West India",
        "type": "historical", "lat": 26.2389, "lon": 73.0243, "days": 2, "budget": 170000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["historical", "fort", "cultural", "budget"],
        "desc": "The Blue City beneath imposing Mehrangarh Fort, stepwells, vibrant spice bazaars, and desert heritage lanes.",
        "source": "https://www.tourism.rajasthan.gov.in/",
        "attractions": [
            ("Mehrangarh Fort", "fort", 26.2981, 73.0186, 180, 20000),
            ("Jaswant Thada", "monument", 26.3042, 73.0252, 60, 3000),
            ("Toorji Ka Jhalra Stepwell", "monument", 26.2966, 73.0245, 45, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "South Goa", "slug": "south-goa", "state": "Goa", "region": "West India",
        "type": "beach", "lat": 15.0100, "lon": 74.0232, "days": 4, "budget": 230000,
        "difficulty": "easy", "hidden": False, "months": [11, 12, 1, 2, 3],
        "tags": ["beach", "nature", "budget", "hidden_gem"],
        "desc": "Calm crescent beaches like Palolem, Agonda, and Cola framed by palms, affordable beach huts, and Cabo de Rama cliffs.",
        "source": "https://goatourism.gov.in/",
        "attractions": [
            ("Palolem Beach", "beach", 15.0100, 74.0232, 180, 0),
            ("Cabo de Rama Fort", "fort", 15.0878, 73.9218, 90, 0),
            ("Agonda Beach", "beach", 15.0445, 73.9873, 150, 0),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Rann of Kutch", "slug": "rann-of-kutch", "state": "Gujarat", "region": "West India",
        "type": "desert", "lat": 23.7337, "lon": 69.8597, "days": 3, "budget": 220000,
        "difficulty": "easy", "hidden": True, "months": [11, 12, 1, 2],
        "tags": ["desert", "cultural", "hidden_gem", "nature"],
        "desc": "Vast white salt marsh sparkling under winter moonlight, paired with Kutchi handicraft villages, Dholavira ruins, and Kala Dungar.",
        "source": "https://www.gujarattourism.com/",
        "attractions": [
            ("White Rann Sunset Point", "viewpoint", 23.8315, 69.5270, 150, 10000),
            ("Kala Dungar (Black Hill)", "viewpoint", 23.9222, 69.8224, 90, 0),
            ("Dholavira Harappan Site", "monument", 23.8861, 70.2124, 180, 2500),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Mahabaleshwar", "slug": "mahabaleshwar", "state": "Maharashtra", "region": "West India",
        "type": "hill_station", "lat": 17.9237, "lon": 73.6586, "days": 2, "budget": 190000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3, 4, 5],
        "tags": ["mountain", "nature", "waterfall", "family"],
        "desc": "Sahyadri plateau hill town famous for Venna Lake, Arthur's Seat cliffs, Pratapgad Fort, and fresh strawberry farms.",
        "source": "https://www.maharashtratourism.gov.in/",
        "attractions": [
            ("Arthur's Seat Viewpoint", "viewpoint", 17.9598, 73.6435, 90, 0),
            ("Pratapgad Fort", "fort", 17.9344, 73.5806, 150, 0),
            ("Venna Lake", "lake", 17.9301, 73.6630, 90, 0),
        ],
        "crowd": "high",
    },
    {
        "name": "Bhandardara", "slug": "bhandardara", "state": "Maharashtra", "region": "West India",
        "type": "waterfall", "lat": 19.5467, "lon": 73.7575, "days": 2, "budget": 150000,
        "difficulty": "moderate", "hidden": True, "months": [6, 7, 8, 9, 10, 11, 12],
        "tags": ["waterfall", "lake", "hidden_gem", "trekking", "budget"],
        "desc": "Quiet Sahyadri lakeside getaway with Randha Falls, Arthur Lake camping, and Kalsubai Peak access.",
        "source": "https://www.maharashtratourism.gov.in/",
        "attractions": [
            ("Randha Falls", "waterfall", 19.5326, 73.7703, 60, 0),
            ("Arthur Lake Shore", "lake", 19.5419, 73.7385, 120, 0),
            ("Wilson Dam", "monument", 19.5471, 73.7591, 45, 0),
        ],
        "crowd": "low",
    },
    # ── CENTRAL INDIA ────────────────────────────────────────────────
    {
        "name": "Khajuraho", "slug": "khajuraho", "state": "Madhya Pradesh", "region": "Central India",
        "type": "historical", "lat": 24.8318, "lon": 79.9199, "days": 2, "budget": 170000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["historical", "heritage", "cultural", "waterfall"],
        "desc": "UNESCO Chandela temple complex celebrated for intricate medieval sandstone sculptures and nearby Raneh Canyon Falls.",
        "source": "https://www.mptourism.com/",
        "attractions": [
            ("Western Group of Temples", "temple", 24.8531, 79.9219, 180, 4000),
            ("Raneh Falls Canyon", "waterfall", 24.8886, 80.0238, 90, 2500),
        ],
        "crowd": "moderate",
    },
    {
        "name": "Pachmarhi", "slug": "pachmarhi", "state": "Madhya Pradesh", "region": "Central India",
        "type": "hill_station", "lat": 22.4674, "lon": 78.4346, "days": 3, "budget": 160000,
        "difficulty": "easy", "hidden": True, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["nature", "waterfall", "hidden_gem", "mountain", "budget"],
        "desc": "Madhya Pradesh's sole hill station inside Satpura Biosphere Reserve with Bee Falls, sandstone caves, and Dhoopgarh sunset peak.",
        "source": "https://www.mptourism.com/",
        "attractions": [
            ("Bee Falls", "waterfall", 22.4697, 78.4044, 120, 1500),
            ("Dhoopgarh Sunset Point", "viewpoint", 22.4488, 78.3720, 90, 0),
            ("Pandav Caves", "cave", 22.4596, 78.4272, 60, 0),
        ],
        "crowd": "low",
    },
    {
        "name": "Orchha", "slug": "orchha", "state": "Madhya Pradesh", "region": "Central India",
        "type": "historical", "lat": 25.3519, "lon": 78.6419, "days": 2, "budget": 140000,
        "difficulty": "easy", "hidden": True, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["historical", "heritage", "hidden_gem", "budget", "cultural"],
        "desc": "Sleepy Bundela kingdom town along the Betwa River lined with grand palaces, riverside cenotaphs, and calm lanes.",
        "source": "https://www.mptourism.com/",
        "attractions": [
            ("Orchha Fort Complex", "fort", 25.3518, 78.6438, 150, 2000),
            ("Chhatris (Cenotaphs) Betwa River", "monument", 25.3446, 78.6458, 90, 0),
            ("Ram Raja Temple", "temple", 25.3526, 78.6409, 60, 0),
        ],
        "crowd": "low",
    },
    {
        "name": "Kanha National Park", "slug": "kanha", "state": "Madhya Pradesh", "region": "Central India",
        "type": "wildlife", "lat": 22.3345, "lon": 80.6115, "days": 3, "budget": 270000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3, 4, 5],
        "tags": ["wildlife", "nature", "family"],
        "desc": "Vast sal-and-bamboo meadows in central India inspiring The Jungle Book, stronghold of the barasingha and Bengal tiger.",
        "source": "https://www.mptourism.com/",
        "attractions": [
            ("Kanha Core Zone Safari", "wildlife", 22.3345, 80.6115, 240, 25000),
            ("Bamni Dadar Sunset Point", "viewpoint", 22.2886, 80.6063, 90, 0),
        ],
        "crowd": "moderate",
    },
    # ── EAST INDIA ───────────────────────────────────────────────────
    {
        "name": "Darjeeling", "slug": "darjeeling", "state": "West Bengal", "region": "East India",
        "type": "hill_station", "lat": 27.0410, "lon": 88.2663, "days": 3, "budget": 190000,
        "difficulty": "easy", "hidden": False, "months": [3, 4, 5, 10, 11, 12],
        "tags": ["mountain", "nature", "cultural", "budget"],
        "desc": "Iconic Eastern Himalayan tea town with Tiger Hill sunrise over Kanchenjunga, Batasia Loop, and UNESCO Toy Train heritage.",
        "source": "https://wbtourism.gov.in/",
        "attractions": [
            ("Tiger Hill Sunrise Point", "viewpoint", 26.9949, 88.2845, 90, 5000),
            ("Batasia Loop & War Memorial", "viewpoint", 27.0186, 88.2484, 60, 2000),
            ("Happy Valley Tea Estate", "park", 27.0528, 88.2535, 90, 10000),
        ],
        "crowd": "high",
    },
    {
        "name": "Sundarbans", "slug": "sundarbans", "state": "West Bengal", "region": "East India",
        "type": "wildlife", "lat": 21.9497, "lon": 89.1833, "days": 3, "budget": 190000,
        "difficulty": "easy", "hidden": True, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["wildlife", "nature", "hidden_gem", "budget"],
        "desc": "World's largest mangrove delta and UNESCO biosphere reserve explored via riverboats through tidal creeks and watchtowers.",
        "source": "https://wbtourism.gov.in/",
        "attractions": [
            ("Sajnekhali Watchtower", "wildlife", 22.1257, 88.8287, 120, 6000),
            ("Sudhanyakhali Creek Safari", "wildlife", 22.1016, 88.8027, 180, 0),
        ],
        "crowd": "low",
    },
    {
        "name": "Puri & Konark", "slug": "puri-konark", "state": "Odisha", "region": "East India",
        "type": "cultural", "lat": 19.8135, "lon": 85.8312, "days": 3, "budget": 160000,
        "difficulty": "easy", "hidden": False, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["beach", "historical", "pilgrimage", "budget", "heritage"],
        "desc": "Sacred coastal stretch linking Jagannath Temple, Golden Beach, the UNESCO Konark Sun Temple, and Chilika dolphin lagoon.",
        "source": "https://odishatourism.gov.in/",
        "attractions": [
            ("Konark Sun Temple", "temple", 19.8876, 86.0945, 120, 4000),
            ("Puri Golden Beach", "beach", 19.7983, 85.8249, 120, 0),
            ("Chilika Lake (Satapada)", "lake", 19.6695, 85.4391, 180, 0),
        ],
        "crowd": "high",
    },
    {
        "name": "Daringbadi", "slug": "daringbadi", "state": "Odisha", "region": "East India",
        "type": "hill_station", "lat": 19.9080, "lon": 84.1337, "days": 2, "budget": 140000,
        "difficulty": "easy", "hidden": True, "months": [10, 11, 12, 1, 2],
        "tags": ["nature", "hidden_gem", "waterfall", "budget", "mountain"],
        "desc": "Uncrowded Eastern Ghats hill town called the 'Kashmir of Odisha', known for pine forests, coffee gardens, and cool winter mornings.",
        "source": "https://odishatourism.gov.in/",
        "attractions": [
            ("Midubanda Waterfall", "waterfall", 19.8861, 84.1120, 90, 0),
            ("Hill View Park & Pine Forest", "park", 19.9070, 84.1380, 90, 2000),
        ],
        "crowd": "very_low",
    },
    {
        "name": "Netarhat", "slug": "netarhat", "state": "Jharkhand", "region": "East India",
        "type": "hill_station", "lat": 23.4716, "lon": 84.2673, "days": 2, "budget": 130000,
        "difficulty": "easy", "hidden": True, "months": [10, 11, 12, 1, 2, 3],
        "tags": ["nature", "hidden_gem", "waterfall", "budget"],
        "desc": "Quiet forested plateau nicknamed 'Queen of Chotanagpur', prized for Magnolia sunrise/sunset viewpoints and nearby Lodh Falls.",
        "source": "https://tourism.jharkhand.gov.in/",
        "attractions": [
            ("Magnolia Sunset Point", "viewpoint", 23.4480, 84.2360, 90, 0),
            ("Upper Ghaghri Falls", "waterfall", 23.4890, 84.2940, 90, 0),
        ],
        "crowd": "very_low",
    },
]


def _build_seasonal(spec: Dict[str, Any]) -> List[Dict[str, Any]]:
    best = set(spec["months"])
    base_crowd = spec["crowd"]
    out = []
    for m in range(1, 13):
        if m in best:
            crowd = base_crowd
            summary = "Favorable weather window; comfortable sightseeing conditions (seasonal estimate)."
            risk = None
            access = "accessible"
        elif m in (7, 8) and spec["type"] in ("mountain", "trekking", "hill_station", "waterfall"):
            crowd = "very_low"
            summary = "Monsoon rainfall likely; check road and trail advisories (seasonal estimate)."
            risk = "Heavy rainfall or slippery trails possible."
            access = "restricted" if spec["difficulty"] == "hard" else "accessible_with_caution"
        else:
            crowd = "low" if base_crowd in ("high", "very_high") else "very_low"
            summary = "Off-peak season; warmer or wetter than peak months (seasonal estimate)."
            risk = "Check local weather forecast before travel."
            access = "accessible"
        out.append({
            "month": m,
            "weather_summary": summary,
            "crowd_level": crowd,
            "crowd_evidence": "historical_seasonal",
            "accessibility_status": access,
            "risk_notes": risk,
        })
    return out


def _build_transport_estimates(spec: Dict[str, Any]) -> Dict[str, Dict[str, int]]:
    # Indicative sample estimates per hub (marked `estimated` in DB)
    base_daily = spec["budget"]
    is_remote = spec["region"] == "Northeast India" or spec["type"] == "island"
    if is_remote:
        delhi_t = {"flight": 650000, "duration_flight": 240}
        blr_t = {"flight": 750000, "duration_flight": 300}
        kol_t = {"train": 110000, "flight": 380000, "duration_train": 1320, "duration_flight": 135}
    elif spec["region"] == "South India":
        delhi_t = {"train": 180000, "flight": 520000, "duration_train": 1920, "duration_flight": 165}
        blr_t = {"bus": 65000, "train": 45000, "duration_bus": 420, "duration_train": 450}
        kol_t = {"train": 160000, "flight": 480000, "duration_train": 1500, "duration_flight": 150}
    elif spec["region"] == "West India":
        delhi_t = {"train": 110000, "bus": 120000, "flight": 420000, "duration_train": 780, "duration_flight": 100}
        blr_t = {"train": 150000, "flight": 450000, "duration_train": 1260, "duration_flight": 135}
        kol_t = {"train": 160000, "flight": 480000, "duration_train": 1560, "duration_flight": 160}
    elif spec["region"] == "East India":
        delhi_t = {"train": 130000, "flight": 450000, "duration_train": 1080, "duration_flight": 125}
        blr_t = {"train": 160000, "flight": 480000, "duration_train": 1680, "duration_flight": 155}
        kol_t = {"train": 50000, "bus": 60000, "duration_train": 480, "duration_bus": 540}
    else:
        delhi_t = {"train": 80000, "bus": 90000, "flight": 380000, "duration_train": 600, "duration_flight": 95}
        blr_t = {"train": 150000, "flight": 450000, "duration_train": 1440, "duration_flight": 140}
        kol_t = {"train": 120000, "flight": 420000, "duration_train": 1080, "duration_flight": 120}

    return {
        "transport_from_delhi": delhi_t,
        "transport_from_bangalore": blr_t,
        "transport_from_kolkata": kol_t,
        "budget_hint": base_daily,
    }


def build_extended_destinations() -> List[Dict[str, Any]]:
    destinations: List[Dict[str, Any]] = []
    for spec in _EXTENDED_SPECS:
        t_data = _build_transport_estimates(spec)
        room_price = max(60000, int(spec["budget"] * 0.55))
        hostel_price = max(35000, int(spec["budget"] * 0.25))
        attrs = []
        for a_name, a_cat, a_lat, a_lon, a_dur, a_fee in spec["attractions"]:
            fees = []
            if a_fee > 0:
                fees.append({
                    "fee_type": "entry",
                    "amount_paise": a_fee,
                    "applicable_group": "indian_adult",
                    "notes": "Indicative sample estimate; verify locally before visit.",
                })
            attrs.append({
                "name": a_name,
                "description": f"{a_name} in {spec['name']}, {spec['state']}.",
                "category": a_cat,
                "latitude": a_lat,
                "longitude": a_lon,
                "typical_visit_duration_minutes": a_dur,
                "opening_hours": {"open": "08:00", "close": "18:00"},
                "permit_required": "ILP" in spec["desc"] or "permit" in spec["desc"].lower(),
                "is_hidden_gem": spec["hidden"],
                "fees": fees,
            })

        destinations.append({
            "name": spec["name"],
            "slug": spec["slug"],
            "state": spec["state"],
            "region": spec["region"],
            "description": spec["desc"],
            "latitude": spec["lat"],
            "longitude": spec["lon"],
            "destination_type": spec["type"],
            "difficulty_level": spec["difficulty"],
            "average_daily_budget_paise": spec["budget"],
            "best_months": {"months": spec["months"]},
            "average_recommended_days": spec["days"],
            "seasonal_risks": {
                "note": "Check current weather and local road/permit advisories prior to travel."
            },
            "tags": spec["tags"],
            "is_hidden_gem": spec["hidden"],
            "image_url": None,
            "source_url": spec["source"],
            "attractions": attrs,
            "accommodations": [
                {
                    "name": f"Budget Hostel / Dorm ({spec['name']})",
                    "accommodation_type": "hostel",
                    "indicative_price_paise": hostel_price,
                    "occupancy_basis": "per_person",
                    "max_guests": 1,
                    "verification_status": "estimated",
                },
                {
                    "name": f"Family Homestay / Guesthouse ({spec['name']})",
                    "accommodation_type": "homestay",
                    "indicative_price_paise": room_price,
                    "occupancy_basis": "per_room_per_night",
                    "max_guests": 2,
                    "verification_status": "estimated",
                },
            ],
            "transport_from_delhi": t_data["transport_from_delhi"],
            "transport_from_bangalore": t_data["transport_from_bangalore"],
            "transport_from_kolkata": t_data["transport_from_kolkata"],
            "seasonal_conditions": _build_seasonal(spec),
        })
    return destinations


EXTENDED_DESTINATIONS: List[Dict[str, Any]] = build_extended_destinations()
