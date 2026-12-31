"""Dashboard metadata lives outside the analytics warehouse."""

import os
from urllib.parse import quote_plus

SECRET_KEY = os.environ["SUPERSET_SECRET_KEY"]
SQLALCHEMY_DATABASE_URI = (
    "postgresql+psycopg2://ig_superset:"
    + quote_plus(os.environ["SUPERSET_DB_PASSWORD"])
    + "@postgres:5432/superset_meta"
)
WTF_CSRF_ENABLED = True
