from django import template
register = template.Library()


@register.filter(name="if_exists")
def if_exists(value, array):
    return True if value in array else False
