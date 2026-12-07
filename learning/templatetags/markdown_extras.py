import bleach
import markdown
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

_ALLOWED_TAGS = set(bleach.sanitizer.ALLOWED_TAGS) | {
    "p", "br", "hr", "h1", "h2", "h3", "h4", "h5", "h6",
    "blockquote", "pre", "code", "strong", "em", "del", "ul", "ol", "li",
    "table", "thead", "tbody", "tr", "th", "td", "a"
}
_ALLOWED_ATTRIBUTES = {"a": ["href", "title", "rel"], "code": ["class"]}
_ALLOWED_PROTOCOLS = {"http", "https", "mailto"}

@register.filter

def render_markdown(value):
    """Render author Markdown to a deliberately restricted HTML subset."""
    if not value:
        return ""
    rendered = markdown.markdown(
        str(value),
        extensions=["extra", "sane_lists", "nl2br"],
        output_format="html5",
    )
    cleaned = bleach.clean(
        rendered,
        tags=_ALLOWED_TAGS,
        attributes=_ALLOWED_ATTRIBUTES,
        protocols=_ALLOWED_PROTOCOLS,
        strip=True,
    )
    return mark_safe(cleaned)
