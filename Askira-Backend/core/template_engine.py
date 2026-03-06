from django.template.backends.django import DjangoTemplates
from django.forms.renderers import TemplatesSetting


class AskiraTemplateEngine(DjangoTemplates):
    def __init__(self, dirs=None, app_dirs=False, context_processors=None, options=None):
        if options is None:
            options = {}

        # Get default renderer to extract built-in dirs
        default_renderer = TemplatesSetting()
        builtin_dirs = default_renderer.backend.engine.dirs

        # Add builtin_dirs to your custom dirs
        combined_dirs = (dirs or []) + list(builtin_dirs)

        options.update({
            'context_processors': context_processors or [],
        })

        super().__init__({
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': combined_dirs,
            'APP_DIRS': app_dirs,
            'OPTIONS': options,
        })

