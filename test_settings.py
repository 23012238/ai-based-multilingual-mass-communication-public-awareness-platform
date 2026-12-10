from backend.app.config.settings import settings

print("USE_POSTGRES:", settings.USE_POSTGRES)
print("DATABASE_URL:", settings.DATABASE_URL)
print("Config class env_file:", getattr(settings.Config, 'env_file', None))
