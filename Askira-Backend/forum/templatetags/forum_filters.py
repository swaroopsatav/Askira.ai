from django import template

register = template.Library()

@register.filter
def get_range(value):
    """
    Generate a range of numbers from 1 to the given value.
    
    Usage:
    {% for i in total_pages|get_range %}
        {{ i }}
    {% endfor %}
    """
    return range(1, int(value) + 1)