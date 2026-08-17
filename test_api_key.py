from app.config import get_settings
settings = get_settings()
print(f'API Key: |{settings.YOUTUBE_API_KEY}|')
print(f'Is empty: {not settings.YOUTUBE_API_KEY}')
demo_key = "demo_key_for_local_run"
print(f'Is demo key: {settings.YOUTUBE_API_KEY == demo_key}')
