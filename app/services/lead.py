from app.integrations.website.service import WebsiteLeadService

def create_lead(db, payload):
    return WebsiteLeadService().create(db, payload)
