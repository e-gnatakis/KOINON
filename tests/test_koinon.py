import json, hashlib, unittest
from pathlib import Path
from koinon_commons.core import evaluate

def ask(t, i): return json.loads(evaluate(json.dumps({'tool': t, 'input': i}).encode()))
class Utilities(unittest.TestCase):
    def test_validate(self):
        self.assertEqual(ask('json.validate', {'text':'{"z":2,"a":true}'}), {'ok':True,'result':{'valid':True,'canonical':'{"a":true,"z":2}'}})
    def test_invalid_json_cases(self):
        for s in ['{"x":1,"x":2}', '2.5', 'NaN', 'Infinity', '"\\ud800"', '[1,]', '['*18+'0'+']'*18, '9'*129]:
            with self.subTest(s=s): self.assertFalse(ask('json.validate',{'text':s})['ok'])
    def test_compare_types_and_order(self):
        for a,b,w in [({'a':1,'b':2},{'b':2,'a':1},True), (True,1,False), (None,False,False), ([1,2],[2,1],False), ('é','e\u0301',False)]:
            self.assertEqual(ask('json.compare',{'left':a,'right':b}),{'ok':True,'result':{'equal':w}})
    def test_hash_known_vector(self):
        self.assertEqual(ask('sha256.utf8',{'text':'abc'})['result'],{'sha256':'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad','byte_length':3})
        s='Δία'; self.assertEqual(ask('sha256.utf8',{'text':s})['result'], {'sha256':hashlib.sha256(s.encode()).hexdigest(),'byte_length':6})
    def test_rational_ops(self):
        for op,n,d in [('add',5,6),('subtract',-1,6),('multiply',1,6),('divide',2,3)]:
            self.assertEqual(ask('rational.calculate',{'op':op,'left':{'num':1,'den':3},'right':{'num':1,'den':2}}),{'ok':True,'result':{'num':n,'den':d}})
        self.assertEqual(ask('rational.calculate',{'op':'add','left':{'num':2,'den':-4},'right':{'num':1,'den':2}})['result'], {'num':0,'den':1})
    def test_rational_negatives(self):
        good={'num':1,'den':2}
        for op,a,b in [('add',{'num':True,'den':2},good),('add',{'num':1,'den':0},good),('divide',good,{'num':0,'den':3}),('multiply',{'num':10**127,'den':1},{'num':10**127,'den':1}),('pow',good,good),('add',dict(good,extra=1),good)]:
            self.assertFalse(ask('rational.calculate',{'op':op,'left':a,'right':b})['ok'])
    def test_limits_and_envelope(self):
        for raw in [b'\xff', b'x'*16385, b'{}', b'{"tool":"json.compare","tool":"sha256.utf8","input":{}}', b'['*2000+b'0'+b']'*2000, b'null', b'{"tool":"sha256.utf8","input":{"text":"x","extra":1}}']:
            self.assertFalse(json.loads(evaluate(raw))['ok'])
        self.assertFalse(ask('json.compare',{'left':[0]*1024,'right':[]})['ok'])
        self.assertFalse(ask('sha256.utf8',{'text':'a'*4097})['ok'])
        self.assertFalse(ask('exec',{'code':'print(123)'})['ok'])
    def test_determinism(self):
        r=b'{"tool":"json.compare","input":{"right":true,"left":1}}'
        self.assertEqual(evaluate(r),b'{"ok":true,"result":{"equal":false}}'); self.assertEqual(evaluate(r),evaluate(r))
    def test_manifest(self):
        m=json.loads(Path(__file__).parent.parent.joinpath('src/koinon_commons/manifest.json').read_text()); self.assertEqual({x['id'] for x in m['tools']},{'json.validate','json.compare','sha256.utf8','rational.calculate','sha256.verify','manifest.verify_texts'})
if __name__=='__main__': unittest.main()
