"""Official MCP Python SDK 2.4.1 test client only, not a KOINON runtime dependency."""
import asyncio,hashlib,importlib.metadata,json,sys,os
from pathlib import Path
from mcp import Client
from mcp.client.stdio import StdioServerParameters
installed=os.environ['KOINON_WHEEL_TARGET']
assert importlib.metadata.version('mcp')=='2.4.1'
async def run():
    server=StdioServerParameters(command=sys.executable,args=['-B','-m','koinon_commons.mcp_stdio_modern'],env={'PYTHONPATH':installed})
    async with Client(server,mode='auto',read_timeout_seconds=8) as c:
        print('protocol',c.protocol_version, 'server',c.server_info)
        assert c.protocol_version=='2026-07-28'
        tools=await c.list_tools();names=[x.name for x in tools.tools];assert len(names)==6
        sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
        manifest=json.dumps({'profile':'KOINON-TEXT-MANIFEST/0.1','files':[{'id':'a','bytes':3,'sha256':sha('abc')}]},sort_keys=True,separators=(',',':'))
        inputs=[
        ('json.validate',{'text':'{"b":2,"a":1}'},{'valid':True,'canonical':'{"a":1,"b":2}'}),
        ('json.compare',{'left':True,'right':1},{'equal':False}),
        ('sha256.utf8',{'text':'abc'},{'sha256':sha('abc'),'byte_length':3}),
        ('sha256.verify',{'text':'abc','expected_sha256':'0'*64},{'matches':False,'actual_sha256':sha('abc'),'byte_length':3}),
        ('rational.calculate',{'op':'add','left':{'num':1,'den':3},'right':{'num':1,'den':6}},{'num':1,'den':2}),
        ('manifest.verify_texts',{'manifest_text':manifest,'expected_manifest_sha256':sha(manifest),'observed':[{'id':'a','text':'abc'}]},{'matches':True,'missing_ids':[],'unexpected_ids':[],'changed':[],'manifest_sha256':sha(manifest),'observed_count':1,'source_authenticated':False,'scientific_truth_established':False})]
        for name,arg,expected in inputs:
            r=await c.call_tool(name,arg)
            assert not r.is_error and r.structured_content=={'ok':True,'result':expected},(name,r)
        r=await c.call_tool('rational.calculate',{'op':'divide','left':{'num':1,'den':2},'right':{'num':0,'den':1}})
        assert r.is_error and r.structured_content=={'ok':False,'error':'DIVIDE_BY_ZERO'}
        r=await c.call_tool('manifest.verify_texts',{'manifest_text':manifest,'expected_manifest_sha256':'0'*64,'observed':[]})
        assert r.is_error and r.structured_content=={'ok':False,'error':'MANIFEST_PIN_MISMATCH'}
        print(json.dumps({'official_sdk':importlib.metadata.version('mcp'),'modern_protocol':c.protocol_version,'tools':names,'six_successful_calls':True,'two_rejected_inputs':True,'server_identity':c.server_info.name}))
    legacy=StdioServerParameters(command=sys.executable,args=['-B','-m','koinon_commons.mcp_stdio'],env={'PYTHONPATH':installed})
    async with Client(legacy,mode='auto',read_timeout_seconds=8) as c:
        print('fallback protocol',c.protocol_version)
        assert c.protocol_version=='2025-11-25'
        t=await c.list_tools();assert len(t.tools)==6
        r=await c.call_tool('rational.calculate',{'op':'add','left':{'num':1,'den':3},'right':{'num':1,'den':6}})
        assert r.structured_content=={'ok':True,'result':{'num':1,'den':2}}
        print(json.dumps({'legacy_fallback':True,'protocol':c.protocol_version,'tools':len(t.tools)}))
asyncio.run(run())
