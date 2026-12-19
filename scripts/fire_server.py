"""Loopback-only fire laboratory. Same-origin calculations; no CORS or uploads.

Threat boundary: browser JSON -> bounded subprocess with fixed executable/script.
No arbitrary command, external fetch, persistent input, secrets or private files.
"""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import threading
import re
import uuid
from urllib.parse import unquote, urlsplit
from fire_zone_model import validate_zone,zone_grid

ROOT = Path(__file__).resolve().parents[1]
HOST = '127.0.0.1:8543'
ORIGIN = 'http://' + HOST
LOCK = threading.Lock()

def job_file(path):
    match=re.fullmatch(r'/api/fire/jobs/([0-9a-f]{32})',path)
    return ROOT/'_local/fire-jobs'/match[1]/'status.json' if match else None

def run_zone_job(job):
    folder=ROOT/'_local/fire-jobs'/job
    try:
        result=subprocess.run([str(ROOT/'_local/video-studio/.venv/Scripts/python.exe'),
                               str(ROOT/'scripts/fire_zone_job.py'),job],
                              capture_output=True,timeout=270,cwd=ROOT)
        (folder/'worker.log').write_bytes(result.stdout+result.stderr)
        state=json.loads((folder/'status.json').read_text(encoding='utf-8'))
        if state['state'] not in ('complete','failed'):raise ValueError('Incomplete job')
    except (OSError,ValueError,subprocess.TimeoutExpired):
        (folder/'status.json').write_text(json.dumps({'state':'failed',
            'message':'El cálculo local no terminó. Revisa WSL, conexión y registros; no hay resultado válido.'}),encoding='utf-8')
    finally:LOCK.release()

def scenario_file(path):
    paths={f'/api/fire/scenarios/{name}':ROOT/'_local/fire-scenarios'/name/'viewer.json'
           for name in ('era5-f025','era5-f050','era5-f075')}
    return paths.get(path)


def allowed_request(host, origin):
    return host == HOST and origin == ORIGIN


def public_path(url):
    name = unquote(urlsplit(url).path)
    if '\\' in name or any(p in ('.', '..') or p.startswith('.') for p in name.split('/') if p):
        return False
    candidate = (ROOT / name.lstrip('/')).resolve()
    if not candidate.is_relative_to(ROOT):
        return False
    return (candidate.parent == ROOT and candidate.suffix == '.html') or any(
        candidate.is_relative_to(ROOT / folder) for folder in ('assets', 'data/fire', 'documentation'))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def list_directory(self, path):
        self.send_error(403)
        return None

    def do_GET(self):
        job=job_file(self.path)
        if job is not None and self.headers.get('Host')==HOST:
            try:self.reply(200,json.loads(job.read_text(encoding='utf-8')))
            except (OSError,ValueError):self.reply(404,{'error':'Cálculo no encontrado'})
            return
        scenario=scenario_file(self.path)
        if scenario is not None and self.headers.get('Host') == HOST:
            try:self.reply(200,json.loads(scenario.read_text(encoding='utf-8')))
            except (OSError,ValueError):self.reply(503,{'error':'Escenario experimental no preparado'})
            return
        if self.path == '/api/fire/quito-fronts' and self.headers.get('Host') == HOST:
            try:
                self.reply(200,json.loads((ROOT / '_local/fire-landscapes/quito-forefire-sh1/viewer.json').read_text(encoding='utf-8')))
            except (OSError,ValueError):
                self.reply(503,{'error':'Caso espacial local no preparado'})
            return
        if self.headers.get('Host') != HOST or not public_path(self.path):
            self.send_error(403)
            return
        super().do_GET()

    def do_HEAD(self):
        if self.headers.get('Host') != HOST or not public_path(self.path):
            self.send_error(403)
            return
        super().do_HEAD()

    def reply(self, code, data):
        body = json.dumps(data, allow_nan=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path not in ('/api/fire/calculate','/api/fire/zone/preview','/api/fire/zone/run') or not allowed_request(
                self.headers.get('Host'), self.headers.get('Origin')):
            self.reply(403, {'error': 'Solicitud no permitida'})
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
        except ValueError:
            length = 0
        if not 1 <= length <= 4096 or self.headers.get('Content-Type') != 'application/json':
            self.reply(400, {'error': 'Se requiere JSON de hasta 4096 bytes'})
            return
        if self.path.startswith('/api/fire/zone/'):
            try:
                self.connection.settimeout(5)
                request=validate_zone(json.loads(self.rfile.read(length)))
            except (ValueError,OSError):
                self.reply(422,{'error':'Zona o parámetros inválidos. Revisa coordenadas, tamaño y distancia del inicio al borde.'})
                return
            if self.path.endswith('/preview'):
                self.reply(200,zone_grid(request));return
            if not LOCK.acquire(blocking=False):
                self.reply(429,{'error':'Ya hay un cálculo local en curso. Espera a que termine.'});return
            try:
                job=uuid.uuid4().hex;folder=ROOT/'_local/fire-jobs'/job;folder.mkdir(parents=True)
                (folder/'request.json').write_text(json.dumps(request,allow_nan=False),encoding='utf-8')
                (folder/'status.json').write_text(json.dumps({'state':'queued','message':'Preparando la zona elegida…'}),encoding='utf-8')
                threading.Thread(target=run_zone_job,args=(job,),daemon=True).start()
            except OSError:
                LOCK.release();self.reply(503,{'error':'No se pudo guardar el cálculo local.'});return
            self.reply(202,{'id':job,'status_url':'/api/fire/jobs/'+job});return
        if not LOCK.acquire(blocking=False):
            self.reply(429, {'error': 'Ya hay un cálculo local en curso'})
            return
        try:
            self.connection.settimeout(5)
            raw = self.rfile.read(length)
            result = subprocess.run([
                str(ROOT / '_local/fire-engine/runtime312/python/python.exe'), '-I',
                str(ROOT / 'scripts/fire_engine.py')], input=raw,
                capture_output=True, timeout=10, cwd=ROOT)
            if result.returncode:
                self.reply(422, {'error': 'Parámetros inválidos o motor no disponible'})
            else:
                self.reply(200, json.loads(result.stdout))
        except (OSError, ValueError, subprocess.TimeoutExpired):
            self.reply(503, {'error': 'No se pudo completar el cálculo local'})
        finally:
            LOCK.release()


if __name__ == '__main__':
    print(ORIGIN + '/incendios.html', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8543), Handler).serve_forever()
