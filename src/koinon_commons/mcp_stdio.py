"""Bounded MCP legacy stdio subset, protocol 2025-11-25 only."""
import sys, json
from .core import decode, evaluate, canonical, Invalid, MAX_BYTES

PROTOCOL = '2025-11-25'
TEXT = {'type':'string','maxLength':4096}
INT = {'type':'integer'}
ANY = {}
RAT = {'type':'object','properties':{'num':INT,'den':INT},'required':['num','den'],'additionalProperties':False}
def schema(properties): return {'type':'object','properties':properties,'required':list(properties),'additionalProperties':False}
ID = {'type':'string','pattern':'^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$'}
PIN = {'type':'string','pattern':'^[0-9a-f]{64}$'}
TOOL_DEFS = {
    'json.validate': ('Validate a bounded integer-only JSON text.', schema({'text':TEXT})),
    'json.compare': ('Compare JSON values without type coercion.', schema({'left':ANY,'right':ANY})),
    'sha256.utf8': ('Hash caller-provided literal UTF-8 text.', schema({'text':TEXT})),
    'sha256.verify': ('Compare literal UTF-8 text against a supplied SHA-256 digest; not source authentication.', schema({'text':TEXT,'expected_sha256':{'type':'string','pattern':'^[0-9a-f]{64}$'}})),
    'manifest.verify_texts': ('Verify independently pinned small UTF-8 text manifest and exact observed ID set.', schema({'manifest_text':TEXT,'expected_manifest_sha256':PIN,'observed':{'type':'array','maxItems':32,'items':schema({'id':ID,'text':TEXT})}})),
    'rational.calculate': ('Compute a normalized exact rational result.',schema({'op':{'enum':['add','subtract','multiply','divide']},'left':RAT,'right':RAT}))
}

def error(i,code,message): return {'jsonrpc':'2.0','id':i,'error':{'code':code,'message':message}}
def reply(i,r): return {'jsonrpc':'2.0','id':i,'result':r}

class Session:
    def __init__(self): self.state = 'new'
    def handle(self, raw):
        try: q = decode(raw)
        except Invalid: return error(None,-32700,'Invalid or over-limit JSON')
        if type(q) is not dict or q.get('jsonrpc')!='2.0' or type(q.get('method')) is not str: return error(None,-32600,'Invalid request')
        has_id = 'id' in q; i=q.get('id'); m=q['method']; p=q.get('params',{})
        if has_id and type(i) not in (int,str): return error(None,-32600,'Invalid request ID')
        if not has_id:
            if m=='notifications/initialized' and self.state=='negotiated' and type(p) is dict: self.state='ready'
            return None
        if type(p) is not dict: return error(i,-32602,'Invalid params')
        if m=='ping': return reply(i,{})
        if m=='initialize':
            if self.state!='new' or type(p.get('protocolVersion')) is not str or type(p.get('capabilities')) is not dict or type(p.get('clientInfo')) is not dict: return error(i,-32602,'Invalid initialize params')
            c=p['clientInfo']
            if type(c.get('name')) is not str or type(c.get('version')) is not str: return error(i,-32602,'Invalid client info')
            self.state='negotiated'
            return reply(i,{'protocolVersion':PROTOCOL,'capabilities':{'tools':{'listChanged':False}},'serverInfo':{'name':'KOINON-local','version':'0.3.0'}})
        if m not in ('tools/list','tools/call'): return error(i,-32601,'Method not found')
        if self.state!='ready': return error(i,-32000,'Not initialized')
        if m=='tools/list':
            if p.get('cursor') is not None: return error(i,-32602,'No pagination cursor is available')
            return reply(i,{'tools':[{'name':name,'description':d,'inputSchema':s,'annotations':{'readOnlyHint':True,'openWorldHint':False,'idempotentHint':True,'destructiveHint':False}} for name,(d,s) in TOOL_DEFS.items()]})
        name=p.get('name')
        if type(name) is not str or name not in TOOL_DEFS: return error(i,-32602,'Unknown tool')
        args=p.get('arguments',{})
        if type(args) is not dict: return error(i,-32602,'Arguments must be an object')
        result=json.loads(evaluate(canonical({'tool':name,'input':args})))
        return reply(i,{'content':[{'type':'text','text':canonical(result).decode('utf-8')}],'structuredContent':result,'isError':not result['ok']})

def serve(source,sink):
    session=Session()
    while True:
        line=source.readline(MAX_BYTES+2)
        if not line: return
        if len(line)>MAX_BYTES+1 or not line.endswith(b'\n'):
            response=error(None,-32700,'Invalid or over-limit frame')
            sink.write(canonical(response)+b'\n');sink.flush();return
        r=session.handle(line[:-1])
        if r is not None: sink.write(canonical(r)+b'\n');sink.flush()
def main():
    serve(sys.stdin.buffer,sys.stdout.buffer)

if __name__=='__main__': main()
