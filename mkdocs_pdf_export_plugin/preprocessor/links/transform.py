import os
from urllib.parse import unquote, urljoin, urlsplit


# Resolve page links before adding the combined PDF destination namespace.
def transform_href(href: str, rel_url: str):
    link = urlsplit(href)
    if link.scheme or link.netloc:
        return href

    if link.path and not (
        link.path.endswith('/')
        or link.path.lower().endswith(('.html', '.htm'))
        or link.path in ('.', '..')
    ):
        # Keep downloads, images, and other non-page links unchanged.
        return href

    source_url = '/' + rel_url.lstrip('/')
    target_url = urlsplit(urljoin(source_url, href))
    target_page = target_url.path.lstrip('/')
    return '#' + transform_id(unquote(link.fragment), target_page)


# normalize id to foo/bar/section:id
def transform_id(id: str, rel_url: str):
    head, tail = os.path.split(rel_url)
    section, _ = os.path.splitext(tail)

    if len(head) > 0:
        head += '/'

    return '{}{}:{}'.format(head, section, id)
