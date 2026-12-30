import json,unittest,io,sys,subprocess
from pathlib import Path
from koinon_commons.mcp_stdio_modern import VERSION,VER,CAP,INFO,handle,serve
from koinon_commons.core import canonical
from koinon_commons.mcp_stdio import TOOL_DEFS
def req(method,params=None,i=1,meta=None):
 return {'jsonrpc':'2.0','id':i,'method':method,'params':{'_meta':{VER:VERSION,CAP:{},INFO:{'name':'test','version':'1'}} if meta is None else meta,**(params or {})}}
def call(*args,**kwargs):return handle(canonical(req(*args,**kwargs)))
class Modern(unittest.TestCase):
 def test_discover(self):
  r=call('server/discover')['result'];self.assertEqual(r['supportedVersions'],[VERSION]);self.assertEqual(r['capabilities'],{'tools':{'listChanged':False}});self.assertEqual((r['resultType'],r['ttlMs'],r['cacheScope']),('complete',0,'private'))
  self.assertIn('io.modelcontextprotocol/serverInfo',r['_meta'])
 def test_stateless(self):
  r=call('tools/list')['result'];self.assertEqual([x['name'] for x in r['tools']],list(TOOL_DEFS));self.assertEqual((r['ttlMs'],r['cacheScope']), (0,'private'));self.assertNotIn('nextCursor',r)
  result=call('tools/call',{'name':'rational.calculate','arguments':{'op':'add','left':{'num':1,'den':3},'right':{'num':1,'den':6}}})['result'];self.assertEqual(result['structuredContent'],{'ok':True,'result':{'num':1,'den':2}});self.assertFalse(result['isError']);self.assertNotIn('ttlMs',result)
 def test_mismatch_valid_result(self):
  r=call('tools/call',{'name':'sha256.verify','arguments':{'text':'abc','expected_sha256':'0'*64}})['result'];self.assertFalse(r['isError']);self.assertFalse(r['structuredContent']['result']['matches'])
 def test_known_bad_tool_data(self):
  r=call('tools/call',{'name':'rational.calculate','arguments':{}})['result'];self.assertTrue(r['isError']);self.assertEqual(r['structuredContent']['error'],'INVALID_FIELDS')
 def test_versions(self):
  for method in ('server/discover','tools/list','tools/call'):
   r=call(method,meta={VER:'1900-01-01',CAP:{}})['error'];self.assertEqual(r['code'],-32022);self.assertEqual(r['data'],{'supported':[VERSION],'requested':'1900-01-01'})
 def test_metadata(self):
  for m in [{},{VER:VERSION},{CAP:{}},{VER:VERSION,CAP:False},{VER:VERSION,CAP:{},INFO:{'name':'x'}}]:
    self.assertEqual(call('tools/list',meta=m)['error']['code'],-32602)
  q=req('tools/list');q['params']['_meta']['opaque/example']=1.5;r=handle(json.dumps(q).encode());self.assertEqual(r['result']['resultType'],'complete');self.assertNotIn('opaque/example',str(r))
 def test_no_legacy(self):
  for m in ('initialize','ping','subscriptions/listen','resources/list','logging/setLevel','unknown'):
    self.assertEqual(call(m)['error']['code'],-32601)
 def test_unsupported_parameters(self):
  for p in ({'cursor':''},{'cursor':'x'},{'cursor':None}):self.assertEqual(call('tools/list',p)['error']['code'],-32602)
  self.assertEqual(call('tools/call',{'name':'exec'})['error']['code'],-32602)
  self.assertEqual(call('tools/call',{'name':'sha256.utf8','inputResponses':{}})['error']['code'],-32602)
 def test_decimal_tool_data(self):
  r=handle(json.dumps(req('tools/call',{'name':'json.compare','arguments':{'left':1.5,'right':1.5}})).encode())['result'];self.assertEqual(r['structuredContent']['error'],'NON_INTEGER_NUMBER');self.assertTrue(r['isError'])
 def test_no_notification_response(self):
  q=req('notifications/cancelled');del q['id'];self.assertIsNone(handle(canonical(q)))
 def test_raw_limits(self):
  for bad in [b'\xff',b'x'*16385,b'{"jsonrpc":"2.0","id":1,"id":2,"method":"server/discover"}',b'{"jsonrpc":"2.0","id":1,"method":"server/discover","params":{"_meta":{"x":NaN}}}']:self.assertEqual(handle(bad)['error']['code'],-32700)
  sink=io.BytesIO();serve(io.BytesIO(b'x'*17000+b'\n'+canonical(req('tools/list'))+b'\n'),sink);self.assertEqual(len(sink.getvalue().splitlines()),1)
 def test_extreme_exponent_must_not_kill_process(self):
  q=req('tools/list',i='bad');q['params']['_meta'][CAP]={'extensions':{'com.example/test':{'x':'REPLACE'}}}
  raw=json.dumps(q).replace('"REPLACE"','1e'+'9'*40).encode()+b'\n'+canonical(req('tools/list',i='good'))+b'\n'
  r=subprocess.run([sys.executable,'-B','-m','koinon_commons.mcp_stdio_modern'],input=raw,capture_output=True,check=True)
  self.assertEqual(r.stderr,b'');out=[json.loads(line) for line in r.stdout.splitlines()];self.assertEqual(out[0]['error']['code'],-32700);self.assertEqual(out[1]['id'],'good');self.assertEqual(out[1]['result']['resultType'],'complete')
 def test_subprocess(self):
  requests=[req('tools/list',i='a'),req('server/discover',i='b'),req('tools/call',{'name':'sha256.utf8','arguments':{'text':'abc'}},i='c')]
  raw=b''.join(canonical(q)+b'\n' for q in requests)
  r=subprocess.run([sys.executable,'-B','-m','koinon_commons.mcp_stdio_modern'],input=raw,capture_output=True,check=True)
  self.assertEqual(r.stderr,b'');out=[json.loads(line) for line in r.stdout.splitlines()];self.assertEqual([x['id'] for x in out],['a','b','c']);self.assertEqual(out[-1]['result']['structuredContent']['result']['byte_length'],3)
