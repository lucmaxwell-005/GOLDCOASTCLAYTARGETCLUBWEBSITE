"""Start the local club site and prepare a private first-login shortcut."""
import os
from urllib.parse import urlencode
import webbrowser

import manage
import django
from django.conf import settings
from django.core.management import call_command


def main():
    django.setup()
    from django.contrib.auth import get_user_model
    from django.core.servers.basehttp import WSGIServer, WSGIRequestHandler
    from django.core.wsgi import get_wsgi_application
    from socketserver import ThreadingMixIn

    class LocalServer(ThreadingMixIn, WSGIServer):
        daemon_threads = True

    class QuietHandler(WSGIRequestHandler):
        def log_message(self, *args):
            pass  # Do not log the initial setup URL.

    call_command("migrate", interactive=False, verbosity=0)
    with LocalServer(("127.0.0.1", 4181), QuietHandler) as server:
        server.set_app(get_wsgi_application())
        url = "http://localhost:4181/committee/"
        if not get_user_model().objects.exists():
            url += "setup/?" + urlencode({"key": settings.START_KEY})
        shortcut = settings.DATA / "open.html"
        shortcut.write_text('<!doctype html><meta name="referrer" content="no-referrer">'
                            f'<a href="{url}">Open committee workspace</a>',encoding="utf8")
        print("Club site: http://127.0.0.1:4181/  |  Committee shortcut:", shortcut, flush=True)
        if not os.getenv("CLUB_NO_BROWSER"):
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
