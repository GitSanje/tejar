from datetime import timedelta
from config.env import env


# ============================
# JWT AUTHENTICATION SETTINGS
# ============================


SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(
        minutes=env.int("JWT_ACCESS_TOKEN_LIFETIME_MINUTES", default=15)
    ),
    "REFRESH_TOKEN_LIFETIME": timedelta(
        days=env.int("JWT_REFRESH_TOKEN_LIFETIME_DAYS", default=7)
    ),
    
    # Token behavior
    "ROTATE_REFRESH_TOKENS": env.bool("JWT_ROTATE_REFRESH_TOKENS", default=True),
    "BLACKLIST_AFTER_ROTATION": env.bool("JWT_BLACKLIST_AFTER_ROTATION", default=True),
    
      # Authentication headers
    "AUTH_HEADER_TYPES": env.tuple(
        "JWT_AUTH_HEADER_TYPES", 
        default=("Bearer",)
    ),
    "AUTH_HEADER_NAME": env.str("JWT_AUTH_HEADER_NAME", default="HTTP_AUTHORIZATION"),
}