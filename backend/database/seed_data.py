import sys
import os
import random
from datetime import date, timedelta

# Ensure backend module is found
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from backend.database.db import SessionLocal, init_db
from backend.database.models import Transaction, Project, Listing, Amenity

def get_random_date(start_year=2020):
    start_date = date(start_year, 1, 1)
    end_date = date.today()
    return start_date + timedelta(days=random.randint(0, (end_date - start_date).days))

def seed_db():
    print("Initializing Database structure...")
    init_db()
    session = SessionLocal()

    if session.query(Transaction).first():
        print("Database already seeded. Exiting.")
        return

    print("Seeding mock data for DB1, DB2, DB3, DB4...")

    projects = [
        {"id": 1, "name": "VTP Bellissimo", "lat": 18.5913, "lng": 73.7389, "city": "Pune", "micro_market": "Hinjewadi"},
        {"id": 2, "name": "Godrej Nirvaan", "lat": 19.2307, "lng": 73.0076, "city": "Thane", "micro_market": "Kalyan"},
        {"id": 3, "name": "Kolte Patil Life Republic", "lat": 18.6186, "lng": 73.7229, "city": "Pune", "micro_market": "Hinjewadi"},
        {"id": 4, "name": "Puranik City Reserva", "lat": 18.6675, "lng": 73.7441, "city": "Pune", "micro_market": "Wakad"},
        {"id": 5, "name": "Jai Ganesh Vision", "lat": 18.6322, "lng": 73.7847, "city": "Pune", "micro_market": "Akurdi"},
    ]

    # Seed Projects (DB2)
    for p in projects:
        proj = Project(
            project_id=p["id"],
            project_name=p["name"],
            registered_project_name=f"{p['name']} RERA",
            city_name=p["city"],
            micro_market=p["micro_market"],
            project_latitude=p["lat"],
            project_longitude=p["lng"],
            total_units=random.randint(100, 1000),
            booked_units=random.randint(50, 900),
            organization_individual_name=f"{p['name'].split()[0]} Developers",
            project_registration_id=f"P{p['id']}90000{p['id']}",
            construction_status=random.choice(["Under Construction", "Completed"]),
            encumbrance_status="Clear",
            is_coordinate_manually_done="Yes",
            data_source="RERA",
            approval_status="Approved"
        )
        session.add(proj)

    # Seed Transactions (DB1)
    for p in projects:
        for _ in range(15): # 15 transactions per project
            is_dup = random.choice(["Yes", "No", "No", "No"])
            price_sqft = random.randint(6000, 12000)
            area = random.randint(600, 1500)
            txn = Transaction(
                project_id=p["id"],
                project_name=p["name"],
                city_name=p["city"],
                micro_market=p["micro_market"],
                project_latitude=p["lat"],
                project_longitude=p["lng"],
                transaction_date=get_random_date(2022),
                net_carpet_area_sq_m=area * 0.0929, # rough sqft to sqm
                gross_carpet_area_sq_ft=area,
                agreement_price=float(area * price_sqft),
                guideline_value=float(area * price_sqft * 0.8),
                price_per_sq_ft_gross_carpet=price_sqft,
                unit_configuration=random.choice(["1BHK", "2BHK", "3BHK", "4BHK"]),
                property_type="Apartment",
                is_duplicate=is_dup,
                sale_type=random.choice(["Primary", "Secondary"]),
                stamp_duty_paid=float(area * price_sqft * 0.07),
                registration_fee=30000,
                data_source="IGR",
                year=random.choice([2023, 2024, 2025])
            )
            session.add(txn)

    # Seed Listings (DB3)
    for p in projects:
        for _ in range(5):
            price_sqft = random.randint(6500, 13000)
            area = random.randint(600, 1500)
            ltype = random.choice(["sale", "rent"])
            ask_price = area * price_sqft if ltype == "sale" else (area * price_sqft) * 0.003
            
            lst = Listing(
                project_id=str(p["id"]),
                project_name=p["name"],
                city_name=p["city"],
                listing_type=ltype,
                property_type="Apartment",
                unit_configuration=random.choice(["1BHK", "2BHK", "3BHK", "4BHK"]),
                super_area=float(area),
                listing_price=int(ask_price),
                status="Active",
                furnishing_status=random.choice(["Furnished", "Unfurnished"]),
                project_latitude=p["lat"],
                project_longitude=p["lng"],
                data_source="MagicBricks",
                listing_date=get_random_date(2025)
            )
            session.add(lst)

    # Seed Amenities (DB4)
    amenities_data = [
        {"name": "Hinjewadi Phase 1 Metro", "cat": "metro_station", "oper": False},
        {"name": "Pune University", "cat": "college", "oper": True},
        {"name": "Aditya Birla Hospital", "cat": "hospital", "oper": True},
        {"name": "Infosys Circle", "cat": "it_park", "oper": True},
        {"name": "Phoenix Mall Wakad", "cat": "mall", "oper": True},
    ]

    for a in amenities_data:
        for p in projects: # add a nearby amenity variant for each project
             am = Amenity(
                 amenity_name=f"{a['name']} near {p['name']}",
                 city_name=p["city"],
                 amenity_latitude=p["lat"] + random.uniform(-0.02, 0.02),
                 amenity_longitude=p["lng"] + random.uniform(-0.02, 0.02),
                 amenity_category=a['cat'],
                 is_operational=a['oper'],
                 rating=random.uniform(3.5, 5.0),
                 importance_score=random.uniform(0.5, 1.0)
             )
             session.add(am)

    session.commit()
    print("Database seeding completed successfully.")

if __name__ == "__main__":
    seed_db()
