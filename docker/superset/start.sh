#!/bin/sh
set -eu
superset db upgrade
superset init
python - <<'PY'
import os
from superset.app import create_app
from superset.extensions import appbuilder

with create_app().app_context():
    sm = appbuilder.sm
    if not sm.find_user(username="admin"):
        account = sm.add_user("admin", "ImpactGraph", "Admin", "admin@example.invalid",
                              sm.find_role("Admin"), os.environ["SUPERSET_ADMIN_PASSWORD"])
        if not account:
            raise RuntimeError("Superset account creation failed")
PY
exec gunicorn --bind 0.0.0.0:8088 --workers 2 --timeout 120 'superset.app:create_app()'
