import os, sys
from datetime import date

project = "ENPM702 Fall 2026"
author = "Z. Kootbally"
copyright = f"{date.today().year}, {author}"
release = "v1.0"

extensions = [
    "myst_parser",
    "sphinx.ext.autosummary",
    "sphinxcontrib.mermaid",
    "sphinx_autodoc_typehints",
    "sphinx_copybutton",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx_design",
    "sphinx_proof",
    "sphinx.ext.todo",
    "sphinx.ext.mathjax",
    "sphinx.ext.viewcode",
]

plantuml = "https://www.plantuml.com/plantuml/png/"
plantuml_output_format = "png"

# Prerender options for better performance
katex_prerender = True

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}
proof_numbered = {
    "theorem": True,
    "lemma": True,
    "algorithm": True,
    "example": False,
}

todo_include_todos = True

templates_path = ["_templates"]
exclude_patterns = []

# ---------------------------------------------------------------------------
# PyData Sphinx Theme
# ---------------------------------------------------------------------------
html_theme = "pydata_sphinx_theme"
html_last_updated_fmt = "%b %d, %Y"

html_theme_options = {
    # Logo (place files in _static/images/)
    "logo": {
        # No text: the logo already says ENPM702, and both linked to the home page.
        "alt_text": "ENPM702 Fall 2026, home",
        "image_light": "_static/images/enpm702_logo_light.svg",
        "image_dark": "_static/images/enpm702_logo_dark.svg",
    },
    # Header / navbar icon links
    "icon_links": [
        {
            "name": "GitHub",
            "url": "https://github.com/zeidk/enpm702-fall-2026-docs",
            "icon": "fa-brands fa-github",
            "type": "fontawesome",
        },
    ],
    "back_to_top_button": True,
    "header_links_before_dropdown": 8,
    # Light/dark mode toggle
    "navbar_end": ["theme-switcher", "navbar-icon-links"],
    # Navigation
    "navigation_depth": 3,
    "show_nav_level": 1,
    # Right-hand "On this page" TOC. The theme marks lists visible while
    # `level <= show_toc_level + 1`, so 0 means only the outermost level is
    # shown. Deeper levels appear as you scroll, via the theme's
    # `.bd-toc .nav > .active > ul` rule driven by scrollspy.
    # On this site that gives: the H1 parts on multi-part pages such as the
    # version-control lecture, and the H2 sections on ordinary single-title
    # pages. Raise to 1 to also expand one level by default.
    "show_toc_level": 0,
    "show_prev_next": True,
    # Footer
    # "footer_start": ["copyright"],
    "footer_start": ["copyright", "last-updated"],
    "footer_end": ["theme-version"],
    # "footer_end": ["custom-footer"],
    # "footer_end": [],
    # Syntax highlighting for light and dark modes
    "pygments_light_style": "xcode",
    "pygments_dark_style": "github-dark",
}

# Edit on GitHub button
html_context = {
    "github_user": "zeidk",
    "github_repo": "enpm702-fall-2026-docs",
    "github_version": "main",
    "doc_path": "docs/source",
    "default_mode": "dark",
}

numfig = True
numfig_format = {
    "pseudocode": "Algorithm %s",
}

html_static_path = ["_static"]
# Files served as they are, next to the pages: the L12 and L13 interactive slides
# (_extra/lectures/lecture12/interactive/ and lecture13/interactive/, copied by
# tools/sync_l12_interactive.sh and tools/sync_l13_interactive.sh).
html_extra_path = ["_extra"]
exclude_patterns.append("_extra/**")
master_doc = "index"

# Loaded without `defer` so the stored sidebar state is applied before the
# first paint; see _static/sidebar-persist.js.
html_js_files = [
    ("sidebar-persist.js", {"defer": None}),
    # Shape of the Read the Docs version menu; see the file's header.
    ("flyout-style.js", {"defer": "defer"}),
    # Value Categories: the definitions on hover; see the file's header.
    ("vcat-hover.js", {"defer": "defer"}),
]

html_css_files = [
    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css",
        "my.css",
]