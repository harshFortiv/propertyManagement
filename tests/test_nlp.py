from app.services.nlp.requirement_extractor import RequirementExtractor


def test_indian_currency_and_bhk_range():
    result = RequirementExtractor().extract("I need a 3 BHK apartment with a budget between 1.2 crore and 1.8 crore")
    prefs = result["extracted_preferences"]
    assert prefs["bhk"] == 3
    assert prefs["budget_min"] == 12_000_000
    assert prefs["budget_max"] == 18_000_000


def test_location_amenity_area_and_possession():
    result = RequirementExtractor().extract(
        "Looking in Gurgaon near Cyber City for at least 1200 sq ft with parking and gym before December 2027"
    )
    prefs = result["extracted_preferences"]
    assert prefs["location"] == "Gurgaon"
    assert prefs["locality"] == "Cyber City"
    assert prefs["min_area"] == 1200
    assert set(prefs["amenities"]) >= {"Parking", "Gym"}
    assert prefs["possession"] == "2027-12-31"
