from app.models.property import Property
from app.services.recommendation import score_property, recommend

def prop():
    return Property(id=1,title="Test",location="Powai",price=20000000,bhk=2,carpet_area=800,
        property_type="Apartment",possession_date="2026-06-30",amenities="Parking|Gym",status="active")

def test_exact_match_scores_high():
    result=score_property(prop(),{"location":"Powai","budget_min":18000000,"budget_max":22000000,
        "bhk":2,"min_area":750,"property_type":"Apartment","amenities":["Parking"],"possession":"2026-12-31"})
    assert result["score"]>=95
    assert "Preferred location: Powai" in result["reasons"]

def test_inactive_properties_are_excluded():
    p=prop(); p.status="sold"
    assert recommend([p],{},10)==[]
