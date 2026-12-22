from app.db.session import Base, engine, SessionLocal
from app.models import Property

SAMPLE = [
("Skyline Residences","Andheri West",22500000,2,820,"Apartment","2026-09-30","Parking|Gym|Pool|Security"),
("Greenwood Heights","Powai",19800000,2,790,"Apartment","2026-06-30","Parking|Garden|Security"),
("JVPD Elite Homes","Juhu",24500000,2,810,"Apartment","2027-03-31","Parking|Gym|Clubhouse"),
("Metro View","Goregaon East",15500000,2,760,"Apartment","2026-05-31","Parking|Gym|Metro Connectivity"),
("Harbour Point","Navi Mumbai",9800000,2,780,"Apartment","2026-04-30","Parking|Pool|Security"),
("Thane Central","Thane",12500000,3,1050,"Apartment","2026-12-31","Parking|Gym|Pool|Clubhouse"),
("Bandra Crest","Bandra West",38500000,3,1280,"Luxury Apartment","2027-06-30","Parking|Gym|Pool|Security|Concierge"),
("Powai Business Hub","Powai",32000000,0,1400,"Commercial","2026-08-31","Parking|Security|Power Backup"),
("South Mumbai Vista","Lower Parel",51000000,4,1750,"Luxury Apartment","2027-12-31","Parking|Gym|Pool|Garden|Concierge"),
("Andheri Starter","Andheri East",8900000,1,510,"Apartment","2026-03-31","Parking|Security|Metro Connectivity"),
]
def seed():
    Base.metadata.create_all(bind=engine)
    db=SessionLocal()
    try:
        if db.query(Property).count(): return
        for x in SAMPLE:
            db.add(Property(title=x[0],location=x[1],price=x[2],bhk=x[3],carpet_area=x[4],
                property_type=x[5],possession_date=x[6],amenities=x[7],description=f"Sample inventory listing in {x[1]}. Verify availability and final pricing with the sales team."))
        db.commit()
    finally: db.close()
if __name__ == "__main__": seed(); print("Sample property inventory ready.")
