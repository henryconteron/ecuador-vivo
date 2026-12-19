import importlib.util
from pathlib import Path
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))

spec = importlib.util.spec_from_file_location('fire_server', Path(__file__).resolve().parents[1] / 'scripts/fire_server.py')
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)


class FireServerTests(unittest.TestCase):
    def test_job_paths_are_fixed_and_hex_only(self):
        self.assertEqual(server.job_file('/api/fire/jobs/'+'a'*32).name,'status.json')
        for path in ['/api/fire/jobs/../secret','/api/fire/jobs/'+'a'*32+'?x=1',
                     '/api/fire/jobs/'+'g'*32,'/api/fire/jobs/'+'a'*33]:
            self.assertIsNone(server.job_file(path))

    def test_fixed_scenarios_do_not_expose_arbitrary_files(self):
        self.assertEqual(server.scenario_file('/api/fire/scenarios/era5-f025').name,'viewer.json')
        for path in ['/api/fire/scenarios/../../secret','/api/fire/scenarios/x','/api/fire/scenarios/era5-f025?file=x']:
            self.assertIsNone(server.scenario_file(path))

    def test_rejects_cross_site_requests_and_bad_host(self):
        self.assertTrue(server.allowed_request('127.0.0.1:8543', 'http://127.0.0.1:8543'))
        for host, origin in [('evil.example:8543', 'http://evil.example:8543'),
                             ('127.0.0.1:8543', 'null'), ('127.0.0.1:8543', None),
                             ('127.0.0.1:8543', 'http://localhost:8542')]:
            self.assertFalse(server.allowed_request(host, origin))

    def test_static_files_do_not_expose_runtime_or_repository(self):
        self.assertTrue(server.public_path('/incendios.html'))
        self.assertTrue(server.public_path('/assets/js/fire-workspace.js'))
        for path in ['/_local/fire-engine/site/x', '/.git/config', '/assets/../../.git/config',
                     '/assets/%2e%2e/%2e%2e/.git/config', '/scripts/fire_server.py']:
            self.assertFalse(server.public_path(path))


if __name__ == '__main__':
    unittest.main()
