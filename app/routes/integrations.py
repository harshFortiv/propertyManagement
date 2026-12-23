import os

from fastapi import APIRouter, Depends
from app.models.user import User
from app.routes.auth import require_super_admin


router = APIRouter(prefix="/api/integrations", tags=["integrations"])


INTEGRATION_VARIABLES = {
    "instagram": [
        "INSTAGRAM_APP_SECRET",
        "INSTAGRAM_VERIFY_TOKEN",
        "INSTAGRAM_ACCESS_TOKEN",
        "INSTAGRAM_GRAPH_API_VERSION",
        "INSTAGRAM_PAGE_ACCESS_TOKEN",
        "INSTAGRAM_PAGE_ID",
    ],
    "whatsapp": [
        "WHATSAPP_APP_SECRET",
        "WHATSAPP_VERIFY_TOKEN",
        "WHATSAPP_ACCESS_TOKEN",
        "WHATSAPP_PHONE_NUMBER_ID",
        "WHATSAPP_GRAPH_API_VERSION",
    ],
    "facebook": [
        "FACEBOOK_APP_SECRET",
        "FACEBOOK_VERIFY_TOKEN",
        "FACEBOOK_ACCESS_TOKEN",
        "FACEBOOK_GRAPH_API_VERSION",
        "FACEBOOK_PAGE_ACCESS_TOKEN",
        "FACEBOOK_PAGE_ID",
    ],
}


@router.get("/status")
def integration_status(
    user: User = Depends(require_super_admin),
):
    del user
    return {
        channel: {
            "configured": all(
                bool(os.getenv(variable))
                for variable in variables
                if variable not in {
                    "INSTAGRAM_GRAPH_API_VERSION",
                    "WHATSAPP_GRAPH_API_VERSION",
                    "FACEBOOK_GRAPH_API_VERSION",
                }
            ),
            "variables": {
                variable: bool(os.getenv(variable))
                for variable in variables
            },
        }
        for channel, variables in INTEGRATION_VARIABLES.items()
    }
