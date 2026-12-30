"""Bounded stateless MCP 2026-07-28 stdio subset.
Separate from the frozen legacy adapter; no sessions, network, filesystem or logging.
Raw protocol tests only; no official SDK v2 or conformance claim.
"""
import json,sys
from decimal import Decimal, InvalidOperation
from .core import Invalid, MAX_BYTES, MAX_DEPTH, MAX_NODES, MAX_TEXT, MAX_INT, pairs, integer, forbidden, canonical, evaluate
from .mcp_stdio import TOOL_DEFS
VERSION='2026-07-28'
PREFIX='io.modelcontextprotocol/'
VER=PREFIX+'protocolVersion';CAP=PREFIX+'clientCapabilities';INFO=PREFIX+'clientInfo'
SERVER={PREFIX+'serverInfo':{'name':'KOINON-local','version':'0.3.0'}}
CACHE={'ttlMs':0,'cacheScope':'private'}
def wire_float(s):
    if len(s)>128:raise Invalid('NUMBER_LIMIT')
    try:d=Decimal(s)
    except InvalidOperation:raise Invalid('NUMBER_LIMIT') from None
    if not d.is_finite():raise Invalid('NONFINITE_NUMBER')
    return d
def wire_decode(raw):
    if type(raw) is not bytes or len(raw)>MAX_BYTES:raise Invalid('BYTE_LIMIT')
    try:q=json.loads(raw.decode('utf-8','strict'),object_pairs_hook=pairs,parse_int=integer,parse_float=wire_float,parse_constant=forbidden)
    except Invalid:raise
    except (UnicodeError,ValueError,RecursionError):raise Invalid('INVALID_JSON')
    stack=[(q,0)];n=0
    while stack:
        x,d=stack.pop();n+=1
        if n>MAX_NODES or d>MAX_DEPTH:raise Invalid('TREE_LIMIT')
        if type(x) is str:
            if len(x)>MAX_TEXT:raise Invalid('TEXT_LIMIT')
            try:x.encode('utf-8','strict')
            except UnicodeError:raise Invalid('INVALID_UNICODE')
        elif type(x) is dict:
            for k,v in x.items():stack.extend(((k,d+1),(v,d+1)))
        elif type(x) is list:stack.extend((v,d+1) for v in x)
        elif type(x) is int and abs(x)<=MAX_INT:pass
        elif type(x) is Decimal and x.is_finite():pass
        elif x is None or type(x) is bool:pass
        else:raise Invalid('INVALID_VALUE')
    return q
def contains_decimal(x):
    st=[x]
    while st:
        v=st.pop()
        if type(v) is Decimal:return True
        if type(v) is dict:st.extend(v.values())
        elif type(v) is list:st.extend(v)
    return False
def error(i,code,message,data=None):
    e={'code':code,'message':message}
    if data is not None:e['data']=data
    return {'jsonrpc':'2.0','id':i,'error':e}
def reply(i,result):
    return {'jsonrpc':'2.0','id':i,'result':{'resultType':'complete','_meta':SERVER,**result}}
def tools():
    return [{'name':name,'description':d,'inputSchema':s,'annotations':{'readOnlyHint':True,'openWorldHint':False,'idempotentHint':True,'destructiveHint':False}} for name,(d,s) in TOOL_DEFS.items()]
def handle(raw):
    try:q=wire_decode(raw)
    except Invalid:return error(None,-32700,'Invalid or over-limit JSON')
    if type(q) is not dict or set(q)-{'jsonrpc','id','method','params'} or q.get('jsonrpc')!='2.0' or type(q.get('method')) is not str:return error(None,-32600,'Invalid request')
    i=q.get('id');method=q['method']
    # Notifications never have a result. The bounded serial tool calls have already completed by the time the next line is read.
    if 'id' not in q:return None
    if type(i) not in (int,str):return error(None,-32600,'Invalid request ID')
    if method=='initialize':return error(i,-32601,'Use the separate legacy adapter or the 2026-07-28 stateless endpoint')
    p=q.get('params')
    if type(p) is not dict or type(p.get('_meta')) is not dict:return error(i,-32602,'Required request metadata missing or malformed')
    meta=p['_meta']
    if type(meta.get(VER)) is not str or type(meta.get(CAP)) is not dict:return error(i,-32602,'Required request metadata missing or malformed')
    if meta[VER]!=VERSION:return error(i,-32022,'Unsupported protocol version',{'supported':[VERSION],'requested':meta[VER]})
    if INFO in meta:
        info=meta[INFO]
        if type(info) is not dict or type(info.get('name')) is not str or type(info.get('version')) is not str:return error(i,-32602,'Invalid client info')
    if method=='server/discover':
        if set(p)!={'_meta'}:return error(i,-32602,'Unexpected discovery parameters')
        return reply(i,{'supportedVersions':[VERSION],'capabilities':{'tools':{'listChanged':False}},**CACHE})
    if method=='tools/list':
        if set(p)-{'_meta','cursor'} or 'cursor' in p:return error(i,-32602,'No pagination cursor is available')
        return reply(i,{'tools':tools(),**CACHE})
    if method=='tools/call':
        if set(p)-{'_meta','name','arguments'}:return error(i,-32602,'Unsupported or invalid tool-call parameters')
        name=p.get('name');args=p.get('arguments',{})
        if type(name) is not str or name not in TOOL_DEFS:return error(i,-32602,'Unknown tool')
        if type(args) is not dict:return error(i,-32602,'Arguments must be an object')
        result={'ok':False,'error':'NON_INTEGER_NUMBER'} if contains_decimal(args) else json.loads(evaluate(canonical({'tool':name,'input':args})))
        return reply(i,{'content':[{'type':'text','text':canonical(result).decode('utf-8')}],'structuredContent':result,'isError':not result['ok']})
    return error(i,-32601,'Method not found')
def serve(source,sink):
    while True:
        line=source.readline(MAX_BYTES+2)
        if not line:return
        if len(line)>MAX_BYTES+1 or not line.endswith(b'\n'):
            sink.write(canonical(error(None,-32700,'Invalid or over-limit frame'))+b'\n');sink.flush();return
        r=handle(line[:-1])
        if r is not None:sink.write(canonical(r)+b'\n');sink.flush()
def main():serve(sys.stdin.buffer,sys.stdout.buffer)
if __name__=='__main__':main()
