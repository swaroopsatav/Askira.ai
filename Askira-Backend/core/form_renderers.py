from django.forms.renderers import DjangoTemplates
from django.template.backends.django import DjangoTemplates as DjangoTemplatesBackend
from django.template.loader import select_template
from django.utils.functional import cached_property
from pathlib import Path
import os




class AskiraTemplateEngine(DjangoTemplatesBackend):
    """
    Custom template engine for Askira that extends Django's default template engine.
    This engine ensures proper template loading and provides additional functionality.
    """

    def get_template(self, template_name):
        """
        Get a template by name, with improved error handling and fallback support.

        Args:
            template_name (str): The name of the template to load

        Returns:
            Template: The loaded template

        Raises:
            TemplateDoesNotExist: If the template cannot be found
        """
        from django.template.exceptions import TemplateDoesNotExist

        try:
            return super().get_template(template_name)
        except TemplateDoesNotExist as e:
            # Try to find the template in common locations
            try:
                template_dirs = []

                # Check in each app's templates directory if installed_apps is available
                if hasattr(self.engine, 'installed_apps'):
                    template_dirs.extend([
                        Path(app_config.path) / 'templates' 
                        for app_config in self.engine.installed_apps
                    ])

                # Check in project-level templates directory if dirs is not empty
                if hasattr(self.engine, 'dirs') and self.engine.dirs:
                    template_dirs.append(Path(self.engine.dirs[0]))

                # Filter out None values
                template_dirs = [d for d in template_dirs if d is not None]

                # Look for the template in each directory
                for template_dir in template_dirs:
                    template_path = template_dir / template_name
                    if template_path.exists():
                        return self.from_string(template_path.read_text())

                # If we get here, the template wasn't found
                raise
            except Exception:
                # Re-raise the original exception if our fallback fails
                raise e
