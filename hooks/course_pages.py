"""
Courses: auto-generated overview pages and prev/next links that stay inside a course.

A course is any folder two levels down (docs/<Area>/<Course>/) that holds two
or more pages. For each one without its own index.md, this hook adds a virtual
index.md, the course overview: a list of links to every page of the course,
grouped by subsection, in .pages order.

Prev/next links (shown by Material's navigation.footer) run
overview -> first page -> ... -> last page and stop at the course's edges.
Pages outside a course (misc, single-page courses) get none.

Each course page also gets page.meta['course_title'] and ['course_url'], which
overrides/main.html uses for the "Notes / <Course>" line above the content.
"""

import os

import yaml
from mkdocs.structure.files import File
from mkdocs.structure.nav import Section
from mkdocs.structure.pages import Page

_courses = {}  # course dir (src_uri prefix, e.g. "Math/Abstract_Algebra/") -> title


def _course_title(docs_dir, course_dir):
    pages_file = os.path.join(docs_dir, course_dir, '.pages')
    if os.path.exists(pages_file):
        with open(pages_file) as f:
            title = (yaml.safe_load(f) or {}).get('title')
        if title:
            return title
    title = os.path.basename(course_dir.rstrip('/')).replace('_', ' ').replace('-', ' ')
    return title.capitalize() if title.islower() else title  # same rule as MkDocs


def on_files(files, config):
    _courses.clear()
    counts = {}
    for f in files.documentation_pages():
        parts = f.src_uri.split('/')
        if len(parts) >= 3:
            course_dir = '/'.join(parts[:2]) + '/'
            counts.setdefault(course_dir, set()).add(f.src_uri)

    for course_dir, srcs in counts.items():
        if len(srcs) < 2:
            continue
        title = _course_title(config['docs_dir'], course_dir)
        _courses[course_dir] = title
        index_uri = course_dir + 'index.md'
        if index_uri not in srcs:
            files.append(File.generated(
                config, index_uri,
                content=f'---\nnumbering: false\n---\n\n# {title}\n'))
    return files


def _pages(section):
    for item in section.children:
        if isinstance(item, Page):
            yield item
        elif isinstance(item, Section):
            yield from _pages(item)


def _find_course_sections(items):
    for item in items:
        if isinstance(item, Section):
            first = next(_pages(item), None)
            if first is not None:
                course_dir = '/'.join(first.file.src_uri.split('/')[:2]) + '/'
                if course_dir in _courses and first.file.src_uri.count('/') >= 2 \
                        and _is_course_section(item, course_dir):
                    yield course_dir, item
                    continue
            yield from _find_course_sections(item.children)


def _is_course_section(section, course_dir):
    # The section for the course folder itself, not its area or a subsection.
    return all(p.file.src_uri.startswith(course_dir) for p in _pages(section)) and \
        (section.parent is None or not all(
            p.file.src_uri.startswith(course_dir) for p in _pages(section.parent)))


def on_nav(nav, config, files):
    for page in nav.pages:
        page.previous_page = page.next_page = None

    for course_dir, section in _find_course_sections(nav.items):
        index_uri = course_dir + 'index.md'
        index = next((p for p in section.children
                      if isinstance(p, Page) and p.file.src_uri == index_uri), None)
        if index is not None:  # overview first
            section.children.remove(index)
            section.children.insert(0, index)

        pages = list(_pages(section))
        for prev, nxt in zip(pages, pages[1:]):
            prev.next_page, nxt.previous_page = nxt, prev
        for p in pages:
            p._course = (course_dir, _courses[course_dir], index)
    return nav


def _render_list(section, page):
    out = []
    links = [i for i in section.children if isinstance(i, Page) and i is not page]
    if links:
        out.append('<ul>')
        out += [f'<li><a href="{p.file.url_relative_to(page.file)}">{p.title}</a></li>'
                for p in links]
        out.append('</ul>')
    for sub in (i for i in section.children if isinstance(i, Section)):
        out.append(f'<h2>{sub.title}</h2>')
        out += _render_list(sub, page)
    return out


def on_page_context(context, page, config, nav):
    course = getattr(page, '_course', None)
    if not course:
        return context
    course_dir, title, index = course
    page.meta['course_title'] = title
    if index is not None:
        page.meta['course_url'] = index.url
    if page is index:
        page.content += '\n'.join(_render_list(page.parent, page))
    return context
