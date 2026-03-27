import json
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

TODOS_FILE = 'todos.json'

def load_todos():
    if not os.path.exists(TODOS_FILE):
        return []
    with open(TODOS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_todos(todos):
    with open(TODOS_FILE, 'w', encoding='utf-8') as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # 로그 출력 억제

    def do_GET(self):
        if self.path == '/todos':
            todos = load_todos()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(todos).encode())
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == '/todos':
            length = int(self.headers['Content-Length'])
            body = json.loads(self.rfile.read(length))
            todos = load_todos()
            todos.append(body)
            save_todos(todos)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(body).encode())

    def do_PUT(self):
        if self.path.startswith('/todos/'):
            todo_id = int(self.path.split('/')[-1])
            length = int(self.headers['Content-Length'])
            body = json.loads(self.rfile.read(length))
            todos = load_todos()
            for t in todos:
                if t['id'] == todo_id:
                    t['done'] = body['done']
                    break
            save_todos(todos)
            self.send_response(200)
            self.end_headers()

    def do_DELETE(self):
        if self.path.startswith('/todos/'):
            todo_id = int(self.path.split('/')[-1])
            todos = load_todos()
            todos = [t for t in todos if t['id'] != todo_id]
            save_todos(todos)
            self.send_response(200)
            self.end_headers()

if __name__ == '__main__':
    port = 8000
    print(f'서버 실행 중: http://localhost:{port}')
    HTTPServer(('', port), Handler).serve_forever()
