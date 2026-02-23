"""
=============================================================================
API APP CONFIG (api/apps.py)
=============================================================================

CONCEPT: AppConfig tells Django how to load and label this app. name is the
Python path to the app; default_auto_field sets the default primary key type
for any models in this app (we have none, but Django expects this to be set).

WHY: Required for Django's app registry. The project's INSTALLED_APPS references
'api.apps.ApiConfig' so Django loads this config when the app is ready.
"""
from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'
