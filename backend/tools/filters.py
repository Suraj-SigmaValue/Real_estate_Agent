from backend.database.db import SessionLocal
from backend.database.models import Transaction, Project, Listing, Amenity
from sqlalchemy import or_

def _to_dict(obj):
    if not obj: return {}
    d = dict(obj.__dict__)
    d.pop('_sa_instance_state', None)
    return d

def filter_properties(
    projects: list = None,
    locations: list = None,
    cities: list = None,
    property_types: list = None,
    preferred_dbs: list = None
) -> dict:
    """Filter the database by combining multiple criteria.
    Accepts arrays of strings for projects, locations, cities, and property_types.
    Optionally filters only specific DB tables using preferred_dbs.
    """
    selected = set(preferred_dbs or ["transactions", "projects", "listings", "amenities"])

    session = SessionLocal()
    try:
        t_q = session.query(Transaction) if "transactions" in selected else None
        p_q = session.query(Project) if "projects" in selected else None
        l_q = session.query(Listing) if "listings" in selected else None
        a_q = session.query(Amenity) if "amenities" in selected else None

        used_filters = {"Preferred DBs": sorted(selected)}

        if projects:
            used_filters["Projects"] = projects
            if t_q is not None:
                t_q = t_q.filter(or_(*[Transaction.project_name.ilike(f'%{x}%') for x in projects]))
            if p_q is not None:
                p_q = p_q.filter(or_(*[Project.project_name.ilike(f'%{x}%') for x in projects]))
            if l_q is not None:
                l_q = l_q.filter(or_(*[Listing.project_name.ilike(f'%{x}%') for x in projects]))

        if locations:
            used_filters["Locations"] = locations
            if t_q is not None:
                t_q = t_q.filter(or_(*[Transaction.location_name.ilike(f'%{x}%') for x in locations]))
            if p_q is not None:
                p_q = p_q.filter(or_(*[Project.location_name.ilike(f'%{x}%') for x in locations]))
            if l_q is not None:
                l_q = l_q.filter(or_(*[Listing.location_name.ilike(f'%{x}%') for x in locations]))

        if cities:
            used_filters["Cities"] = cities
            if t_q is not None:
                t_q = t_q.filter(or_(*[Transaction.city_name.ilike(f'%{x}%') for x in cities]))
            if p_q is not None:
                p_q = p_q.filter(or_(*[Project.city_name.ilike(f'%{x}%') for x in cities]))
            if l_q is not None:
                l_q = l_q.filter(or_(*[Listing.city_name.ilike(f'%{x}%') for x in cities]))
            if a_q is not None:
                a_q = a_q.filter(or_(*[Amenity.city_name.ilike(f'%{x}%') for x in cities]))

        if property_types:
            used_filters["Property Types"] = property_types
            if t_q is not None:
                t_q = t_q.filter(or_(*[Transaction.property_type.ilike(f'%{x}%') for x in property_types]))
            if p_q is not None:
                p_q = p_q.filter(or_(*[Project.project_type.ilike(f'%{x}%') for x in property_types]))
            if l_q is not None:
                l_q = l_q.filter(or_(*[Listing.property_type.ilike(f'%{x}%') for x in property_types]))

        counts_dict = {}
        data_dict = {}
        if t_q is not None:
            t = t_q.limit(5).all()
            tc = t_q.count()
            counts_dict["transactions"] = f"{len(t)} shown out of {tc} total"
            data_dict["transactions"] = [_to_dict(x) for x in t]

        if p_q is not None:
            p = p_q.limit(5).all()
            pc = p_q.count()
            counts_dict["projects"] = f"{len(p)} shown out of {pc} total"
            data_dict["projects"] = [_to_dict(x) for x in p]

        if l_q is not None:
            l = l_q.limit(5).all()
            lc = l_q.count()
            counts_dict["listings"] = f"{len(l)} shown out of {lc} total"
            data_dict["listings"] = [_to_dict(x) for x in l]

        # Amenity table doesn't support project/location/property_type filters.
        if a_q is not None and not (projects or locations or property_types):
            a = a_q.limit(5).all()
            ac = a_q.count()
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
