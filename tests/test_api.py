def sample():
    return {"title":"Andheri Test Homes","location":"Andheri West","price":22000000,"bhk":2,"carpet_area":800,
            "property_type":"Apartment","possession_date":"2026-09-30","amenities":["Parking","Gym"],"description":"Test listing"}

def test_health(client):
    assert client.get("/api/health").json()=={"status":"ok"}

def test_create_and_list_property(client):
    r=client.post("/api/properties",json=sample())
    assert r.status_code==200
    assert r.json()["title"]=="Andheri Test Homes"
    assert len(client.get("/api/properties").json())==1

def test_recommendations_and_lead_capture(client):
    client.post("/api/properties",json=sample())
    payload={"preferences":{"location":"Andheri West","budget_min":18000000,"budget_max":25000000,
        "bhk":2,"min_area":750,"property_type":"Apartment","possession":"2026-12-31","amenities":["Parking"]},
        "lead":{"name":"Test Buyer","email":"test@example.com","phone":"9999999999"}}
    result=client.post("/api/recommendations",json=payload)
    assert result.status_code==200
    body=result.json()
    assert body["count"]==1 and body["recommendations"][0]["score"]>80
    assert body["lead_id"] is not None
    assert len(client.get("/api/leads").json())==1

def test_csv_import(client):
    csv=b"title,location,price,bhk,carpet_area,property_type,possession_date,amenities\nCSV Home,Powai,15000000,2,760,Apartment,2026-10-31,Parking|Gym"
    import io
    response=client.post("/api/inventory/import",files={"file":("inventory.csv",io.BytesIO(csv),"text/csv")})
    assert response.status_code==200
    assert response.json()["created"]==1


def test_nlp_and_feedback_api(client):
    nlp = client.post("/api/nlp/extract", json={"text":"I need a 2 BHK in Mumbai under 1 crore"})
    assert nlp.status_code == 200
    assert nlp.json()["extracted_preferences"]["bhk"] == 2

    prop = client.post("/api/properties", json={"title":"Feedback Home","location":"Mumbai","price":9000000,"bhk":2,
        "carpet_area":800,"property_type":"Apartment","possession_date":"2026-12-31","amenities":["Parking"]})
    feedback = client.post("/api/feedback", json={"buyer_key":"buyer-1","property_id":prop.json()["id"],"status":"Interested"})
    assert feedback.status_code == 200
    assert client.get("/api/feedback", params={"buyer_key":"buyer-1"}).json()[0]["status"] == "interested"
