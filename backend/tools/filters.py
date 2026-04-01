from backend.database.db import SessionLocal
from backend.database.models import Transaction, Project, Listing, Amenity
from sqlalchemy import or_

def _to_dict(obj):
    if not obj: return {}
    d = dict(obj.__dict__)
    d.pop('_sa_instance_state', None)
    return d

def filter_properties(projects: list=None, locations: list=None, cities: list=None, property_types: list=None) -> dict:
    """Filter the database by combining multiple criteria.
    Accepts arrays of strings for projects, locations, cities, and property_types.
    """
    session = SessionLocal()
    try:
        t_q = session.query(Transaction)
        p_q = session.query(Project)
        l_q = session.query(Listing)
        a_q = session.query(Amenity)

        used_filters = {}

        if projects:
            used_filters["Projects"] = projects
            t_q = t_q.filter(or_(*[Transaction.project_name.ilike(f'%{x}%') for x in projects]))
            p_q = p_q.filter(or_(*[Project.project_name.ilike(f'%{x}%') for x in projects]))
            l_q = l_q.filter(or_(*[Listing.project_name.ilike(f'%{x}%') for x in projects]))

        if locations:
            used_filters["Locations"] = locations
            t_q = t_q.filter(or_(*[Transaction.location_name.ilike(f'%{x}%') for x in locations]))
            p_q = p_q.filter(or_(*[Project.location_name.ilike(f'%{x}%') for x in locations]))
            l_q = l_q.filter(or_(*[Listing.location_name.ilike(f'%{x}%') for x in locations]))

        if cities:
            used_filters["Cities"] = cities
            t_q = t_q.filter(or_(*[Transaction.city_name.ilike(f'%{x}%') for x in cities]))
            p_q = p_q.filter(or_(*[Project.city_name.ilike(f'%{x}%') for x in cities]))
            l_q = l_q.filter(or_(*[Listing.city_name.ilike(f'%{x}%') for x in cities]))
            a_q = a_q.filter(or_(*[Amenity.city_name.ilike(f'%{x}%') for x in cities]))

        if property_types:
            used_filters["Property Types"] = property_types
            t_q = t_q.filter(or_(*[Transaction.property_type.ilike(f'%{x}%') for x in property_types]))
            p_q = p_q.filter(or_(*[Project.project_type.ilike(f'%{x}%') for x in property_types]))
            l_q = l_q.filter(or_(*[Listing.property_type.ilike(f'%{x}%') for x in property_types]))

        t, p, l = t_q.limit(5).all(), p_q.limit(5).all(), l_q.limit(5).all()
        tc, pc, lc = t_q.count(), p_q.count(), l_q.count()

        counts_dict = {
            "transactions": f"{len(t)} shown out of {tc} total",
            "projects": f"{len(p)} shown out of {pc} total",
            "listings": f"{len(l)} shown out of {lc} total"
        }
        data_dict = {
            "transactions": [_to_dict(x) for x in t],
            "projects": [_to_dict(x) for x in p],
            "listings": [_to_dict(x) for x in l]
        }

        # Amenity tables don't have project/location/property_type schema. Only show amenity count if no unsupported filters are present
        if not (projects or locations or property_types):
            a, ac = a_q.limit(5).all(), a_q.count()
            counts_dict["amenities"] = f"{len(a)} shown out of {ac} total"
            data_dict["amenities"] = [_to_dict(x) for x in a]

        return {
            "filter_type": "multi_filter",
            "query": used_filters,
            "counts": counts_dict,
            "data": data_dict
        }
    finally:
        session.close()
