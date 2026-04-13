import os
import django
from django.test import Client

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "weatherwise.settings")
django.setup()

c = Client()
r = c.get("/dashboard/?city=London")
html = r.content.decode("utf-8")

print("status", r.status_code)
print("has_tempChart", 'id="tempChart"' in html)
print("has_weatherMap", 'id="weatherMap"' in html)
idx = html.find("const forecastData = JSON.parse(")
print("forecast_var_idx", idx)
print(html[idx:idx+260] if idx != -1 else "forecast var not found")
print("dashboard_js_ref", "weather/js/dashboard.js" in html)
