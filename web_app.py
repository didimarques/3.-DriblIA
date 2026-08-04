import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(ROOT_DIR, 'frontend')

MATCH_STATE = {
    'players': [
        { 'id': 1, 'team': 'A', 'x': 10, 'y': 34, 'label': '1', 'color': '#facc15' },
        { 'id': 2, 'team': 'A', 'x': 20, 'y': 10, 'label': '2', 'color': '#facc15' },
        { 'id': 3, 'team': 'A', 'x': 20, 'y': 26, 'label': '3', 'color': '#facc15' },
        { 'id': 4, 'team': 'A', 'x': 20, 'y': 42, 'label': '4', 'color': '#facc15' },
        { 'id': 5, 'team': 'A', 'x': 20, 'y': 58, 'label': '5', 'color': '#facc15' },
        { 'id': 6, 'team': 'A', 'x': 35, 'y': 18, 'label': '6', 'color': '#facc15' },
        { 'id': 7, 'team': 'A', 'x': 35, 'y': 34, 'label': '7', 'color': '#facc15' },
        { 'id': 8, 'team': 'A', 'x': 35, 'y': 50, 'label': '8', 'color': '#facc15' },
        { 'id': 9, 'team': 'A', 'x': 48, 'y': 12, 'label': '9', 'color': '#facc15' },
        { 'id': 10, 'team': 'A', 'x': 48, 'y': 34, 'label': '10', 'color': '#facc15' },
        { 'id': 11, 'team': 'A', 'x': 48, 'y': 56, 'label': '11', 'color': '#facc15' },
        { 'id': 12, 'team': 'B', 'x': 95, 'y': 34, 'label': '1', 'color': '#38bdf8' },
        { 'id': 13, 'team': 'B', 'x': 85, 'y': 58, 'label': '2', 'color': '#38bdf8' },
        { 'id': 14, 'team': 'B', 'x': 85, 'y': 42, 'label': '3', 'color': '#38bdf8' },
        { 'id': 15, 'team': 'B', 'x': 85, 'y': 26, 'label': '4', 'color': '#38bdf8' },
        { 'id': 16, 'team': 'B', 'x': 85, 'y': 10, 'label': '5', 'color': '#38bdf8' },
        { 'id': 17, 'team': 'B', 'x': 70, 'y': 50, 'label': '6', 'color': '#38bdf8' },
        { 'id': 18, 'team': 'B', 'x': 70, 'y': 34, 'label': '7', 'color': '#38bdf8' },
        { 'id': 19, 'team': 'B', 'x': 70, 'y': 18, 'label': '8', 'color': '#38bdf8' },
        { 'id': 20, 'team': 'B', 'x': 57, 'y': 56, 'label': '9', 'color': '#38bdf8' },
        { 'id': 21, 'team': 'B', 'x': 57, 'y': 34, 'label': '10', 'color': '#38bdf8' },
        { 'id': 22, 'team': 'B', 'x': 57, 'y': 12, 'label': '11', 'color': '#38bdf8' },
    ],
    'updatedAt': '2026-08-04T00:00:00Z',
}


class MatchHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ('/', '/index.html'):
            self.serve_file('index.html', 'text/html; charset=utf-8')
            return

        if path == '/health':
            self.send_json({'status': 'ok'})
            return

        if path == '/api/match':
            self.send_json(MATCH_STATE)
            return

        relative_path = path.lstrip('/')
        if relative_path.startswith('src/') or relative_path.startswith('styles.css'):
            self.serve_file(relative_path, self.mime_type(relative_path))
            return

        self.send_error(404, 'Not Found')

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path != '/api/match/player-position':
            self.send_error(404, 'Not Found')
            return

        try:
            length = int(self.headers.get('Content-Length', '0'))
            body = self.rfile.read(length).decode('utf-8') if length else '{}'
            payload = json.loads(body or '{}')
        except Exception:
            self.send_json({'error': 'invalid json'}, status=400)
            return

        if payload.get('reset'):
            MATCH_STATE['players'] = [
                { 'id': 1, 'team': 'A', 'x': 10, 'y': 34, 'label': '1', 'color': '#facc15' },
                { 'id': 2, 'team': 'A', 'x': 20, 'y': 10, 'label': '2', 'color': '#facc15' },
                { 'id': 3, 'team': 'A', 'x': 20, 'y': 26, 'label': '3', 'color': '#facc15' },
                { 'id': 4, 'team': 'A', 'x': 20, 'y': 42, 'label': '4', 'color': '#facc15' },
                { 'id': 5, 'team': 'A', 'x': 20, 'y': 58, 'label': '5', 'color': '#facc15' },
                { 'id': 6, 'team': 'A', 'x': 35, 'y': 18, 'label': '6', 'color': '#facc15' },
                { 'id': 7, 'team': 'A', 'x': 35, 'y': 34, 'label': '7', 'color': '#facc15' },
                { 'id': 8, 'team': 'A', 'x': 35, 'y': 50, 'label': '8', 'color': '#facc15' },
                { 'id': 9, 'team': 'A', 'x': 48, 'y': 12, 'label': '9', 'color': '#facc15' },
                { 'id': 10, 'team': 'A', 'x': 48, 'y': 34, 'label': '10', 'color': '#facc15' },
                { 'id': 11, 'team': 'A', 'x': 48, 'y': 56, 'label': '11', 'color': '#facc15' },
                { 'id': 12, 'team': 'B', 'x': 95, 'y': 34, 'label': '1', 'color': '#38bdf8' },
                { 'id': 13, 'team': 'B', 'x': 85, 'y': 58, 'label': '2', 'color': '#38bdf8' },
                { 'id': 14, 'team': 'B', 'x': 85, 'y': 42, 'label': '3', 'color': '#38bdf8' },
                { 'id': 15, 'team': 'B', 'x': 85, 'y': 26, 'label': '4', 'color': '#38bdf8' },
                { 'id': 16, 'team': 'B', 'x': 85, 'y': 10, 'label': '5', 'color': '#38bdf8' },
                { 'id': 17, 'team': 'B', 'x': 70, 'y': 50, 'label': '6', 'color': '#38bdf8' },
                { 'id': 18, 'team': 'B', 'x': 70, 'y': 34, 'label': '7', 'color': '#38bdf8' },
                { 'id': 19, 'team': 'B', 'x': 70, 'y': 18, 'label': '8', 'color': '#38bdf8' },
                { 'id': 20, 'team': 'B', 'x': 57, 'y': 56, 'label': '9', 'color': '#38bdf8' },
                { 'id': 21, 'team': 'B', 'x': 57, 'y': 34, 'label': '10', 'color': '#38bdf8' },
                { 'id': 22, 'team': 'B', 'x': 57, 'y': 12, 'label': '11', 'color': '#38bdf8' },
            ]
            MATCH_STATE['updatedAt'] = __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            self.send_json(MATCH_STATE)
            return

        for player in MATCH_STATE['players']:
            if player['id'] == payload.get('id'):
                player['x'] = max(0, min(105, float(payload.get('x', player['x']))))
                player['y'] = max(0, min(68, float(payload.get('y', player['y']))))
                break

        MATCH_STATE['updatedAt'] = __import__('datetime').datetime.utcnow().isoformat() + 'Z'
        self.send_json(MATCH_STATE)

    def serve_file(self, relative_path, content_type):
        file_path = os.path.join(FRONTEND_DIR, relative_path)
        if not os.path.exists(file_path):
            self.send_error(404, 'Not Found')
            return
        with open(file_path, 'rb') as handle:
            content = handle.read()
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, payload, status=200):
        content = json.dumps(payload).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def mime_type(self, path):
        if path.endswith('.css'):
            return 'text/css; charset=utf-8'
        if path.endswith('.js'):
            return 'application/javascript; charset=utf-8'
        return 'text/plain; charset=utf-8'


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8000'))
    server = ThreadingHTTPServer(('0.0.0.0', port), MatchHandler)
    print(f'Frontend web disponível em http://localhost:{port}')
    server.serve_forever()
