import io,json,subprocess,sys,unittest,hashlib
from pathlib import Path
from koinon_commons.core import evaluate
from koinon_commons.mcp_stdio import Session,serve,TOOL_DEFS
HERE=Path(__file__).parent
class Interfaces(unittest.TestCase):
 def test_cli(self):
    p=subprocess.run([sys.executable,'-m','koinon_commons.cli'],input=b'{"tool":"json.compare","input":{"left":1,"right":true}}',capture_output=True,check=True); self.assertEqual(p.stdout,b'{"ok":true,"result":{"equal":false}}\n');self.assertEqual(p.stderr,b'')
    p=subprocess.run([sys.executable,'-m','koinon_commons.cli'],input=b'invalid',capture_output=True);self.assertEqual(p.returncode,2);self.assertEqual(p.stderr,b'')
 def test_verify(self):
    def v(t,h): return json.loads(evaluate(json.dumps({'tool':'sha256.verify','input':{'text':t,'expected_sha256':h}}).encode()))
    h=hashlib.sha256('abc'.encode()).hexdigest()
    self.assertTrue(v('abc',h)['result']['matches']);self.assertFalse(v('abcd',h)['result']['matches']);self.assertFalse(v('abc',h.upper())['ok']);self.assertFalse(v('abc','1')['ok'])
 def test_handshake_and_errors(self):
    s=Session()
    def req(m,p={},i=1):return s.handle(json.dumps({'jsonrpc':'2.0','id':i,'method':m,'params':p}).encode())
    self.assertEqual(req('tools/list')['error']['code'],-32000);self.assertEqual(req('server/discover')['error']['code'],-32601)
    self.assertEqual(req('initialize',{'protocolVersion':'2026-07-28','capabilities':{},'clientInfo':{'name':'test','version':'1'}})['result']['protocolVersion'],'2025-11-25')
    self.assertEqual(req('tools/list')['error']['code'],-32000)
    self.assertIsNone(s.handle(b'{"jsonrpc":"2.0","method":"notifications/initialized"}'))
    self.assertEqual(len(req('tools/list')['result']['tools']),6)
    self.assertEqual(req('tools/list',{'cursor':'bogus'})['error']['code'],-32602)
    self.assertEqual(req('tools/call',{'name':'exec'})['error']['code'],-32602)
    self.assertTrue(req('tools/call',{'name':'rational.calculate','arguments':{}})['result']['isError'])
    self.assertEqual(req('tools/call',{'name':'json.compare','arguments':{'left':1,'right':True}})['result']['structuredContent']['result'],{'equal':False})
 def test_over_limit_frame(self):
    sink=io.BytesIO();serve(io.BytesIO(b'x'*17000+b'\n'+b'{"jsonrpc":"2.0","id":1,"method":"ping"}\n'),sink);lines=sink.getvalue().splitlines();self.assertEqual(len(lines),1);self.assertEqual(json.loads(lines[0])['error']['code'],-32700)
 def test_manifest(self):
    m=json.loads((HERE.parent/'src/koinon_commons/manifest.json').read_text()); self.assertEqual(set(TOOL_DEFS),{t['id'] for t in m['tools']})
