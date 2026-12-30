import copy, hashlib, json, unittest
from koinon_commons.core import evaluate, canonical

def h(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()
P=[{'id':'params.json','text':'{"seed":7}\n'},{'id':'result.txt','text':'1/2\n'}]
M={'profile':'KOINON-TEXT-MANIFEST/0.1','files':[{'id':i['id'],'bytes':len(i['text'].encode()),'sha256':h(i['text'])} for i in P]}
def req(m=M,obs=P,pin=None):
 t=canonical(m).decode();r={'manifest_text':t,'expected_manifest_sha256':h(t) if pin is None else pin,'observed':obs}
 return json.loads(evaluate(canonical({'tool':'manifest.verify_texts','input':r})))
class Manifest(unittest.TestCase):
 def test_match_exact_fixture(self):
  r=req(); self.assertTrue(r['result']['matches']);self.assertEqual(r['result']['manifest_sha256'],'3a58a75ed0bd0be88056530080bee92d042942718c55c2ab45e22bc3530560c1')
  self.assertFalse(r['result']['source_authenticated']);self.assertFalse(r['result']['scientific_truth_established'])
 def test_changed_same_size(self):
  o=copy.deepcopy(P);o[1]['text']='1/3\n';r=req(obs=o);self.assertEqual(r['result']['changed'],[{'id':'result.txt','size_matches':True,'sha256_matches':False}]);self.assertFalse(r['result']['matches'])
 def test_changed_size(self):
  o=copy.deepcopy(P);o[1]['text']='1234\n';r=req(obs=o);self.assertEqual(r['result']['changed'],[{'id':'result.txt','size_matches':False,'sha256_matches':False}])
 def test_sets(self):
  r=req(obs=[P[0],{'id':'extra.txt','text':'z'}])['result'];self.assertEqual(r['missing_ids'],['result.txt']);self.assertEqual(r['unexpected_ids'],['extra.txt']);self.assertFalse(r['matches'])
 def test_no_observations(self): self.assertEqual(req(obs=[])['result']['missing_ids'],['params.json','result.txt'])
 def test_order(self): self.assertEqual(req(obs=list(reversed(P))),req())
 def test_pins(self):
  other=copy.deepcopy(M);other['files'].reverse();self.assertEqual(req(other,pin=h(canonical(M).decode()))['error'],'MANIFEST_PIN_MISMATCH')
  self.assertEqual(req(pin='x')['error'],'INVALID_PIN')
 def test_duplicate_ids(self):
  m=copy.deepcopy(M);m['files'].append(m['files'][0]);self.assertEqual(req(m)['error'],'DUPLICATE_MANIFEST_ID')
  self.assertEqual(req(obs=P+[P[0]])['error'],'DUPLICATE_OBSERVED_ID')
 def test_invalid_shapes(self):
  for key,val,err in [('id','../etc','INVALID_MANIFEST_ID'),('id','😃','INVALID_MANIFEST_ID'),('bytes',True,'INVALID_MANIFEST_SIZE'),('bytes',-1,'INVALID_MANIFEST_SIZE'),('sha256','x','INVALID_PIN')]:
   m=copy.deepcopy(M);m['files'][0][key]=val;self.assertEqual(req(m)['error'],err)
  m=copy.deepcopy(M);m['files'][0]['extra']='x';self.assertEqual(req(m)['error'],'INVALID_FIELDS')
  m=copy.deepcopy(M);m['profile']='different';self.assertEqual(req(m)['error'],'INVALID_MANIFEST_PROFILE')
  self.assertEqual(req(obs=[{'id':'x','text':False}])['error'],'EXPECTED_TEXT')
 def test_unicode_raw(self):
  a='é';b='e\u0301';m={'profile':'KOINON-TEXT-MANIFEST/0.1','files':[{'id':'u','bytes':len(a.encode()),'sha256':h(a)}]}
  self.assertTrue(req(m,[{'id':'u','text':a}])['result']['matches'])
  self.assertFalse(req(m,[{'id':'u','text':b}])['result']['matches'])
 def test_count(self):
  m={'profile':'KOINON-TEXT-MANIFEST/0.1','files':[]};self.assertEqual(req(m)['error'],'MANIFEST_COUNT_LIMIT')
  self.assertEqual(req(obs=[{'id':str(i),'text':''} for i in range(33)])['error'],'MANIFEST_COUNT_LIMIT')
 def test_raw_duplicate_key_pinned(self):
  t='{"profile":"KOINON-TEXT-MANIFEST/0.1","profile":"KOINON-TEXT-MANIFEST/0.1","files":[]}'
  r=json.loads(evaluate(canonical({'tool':'manifest.verify_texts','input':{'manifest_text':t,'expected_manifest_sha256':h(t),'observed':[]}})));self.assertEqual(r['error'],'DUPLICATE_KEY')
