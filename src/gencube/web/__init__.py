"""GenCube local web interface: one workflow over the existing packages.

The interface calls the package functions and shows their results; it holds no analysis of its own.
It is a single-user tool for one computer: it binds to the local machine and has no login.
Everything it shows is analysis or a design on paper. Nothing has been tested on hardware.

Needs the ``web`` extra (starlette, jinja2, uvicorn, python-multipart) and the ``analysis`` extra.
"""

__all__ = ["create_app"]


def create_app(*args, **kwargs):
    from .app import create_app as _create

    return _create(*args, **kwargs)
