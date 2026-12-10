import http.server
import os
import urllib.request
import urllib.error

PORT = 8000
GITHUB_PAT = os.environ.get(
    "GITHUB_Q",
    "testing",
)


class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/github-raw/"):
            target_url = "https://raw.githubusercontent.com/" + self.path[len("/github-raw/"):]
            req = urllib.request.Request(
                target_url,
                headers={
                    "Authorization": f"Bearer {GITHUB_Q}",
                    "Accept": "application/json, application/yaml, text/plain",
                },
            )
            try:
                with urllib.request.urlopen(req) as resp:
                    body = resp.read()
                    self.send_response(resp.status)
                    self.send_header("Content-Type", resp.headers.get("Content-Type", "text/plain"))
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(body)
            except urllib.error.HTTPError as e:
                self.send_response(e.code)
                self.end_headers()
                self.wfile.write(e.read())
        else:
            super().do_GET()


if __name__ == "__main__":
    with http.server.ThreadingHTTPServer(("", PORT), ProxyHandler) as httpd:
        print(f"Serving at http://localhost:{PORT}")
        httpd.serve_forever()
