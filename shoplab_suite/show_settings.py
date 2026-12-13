from shoplab_suite.settings import settings

# Prints the settings a run would use, after every layer, as npm run
# settings in the TypeScript suite: uv run python -m
# shoplab_suite.show_settings. A setting no layer gives is left out, and
# a password prints as stars.
for name, value in settings.model_dump(exclude_none=True).items():
    print(f"SHOPLAB_{name.upper()}={value}")
