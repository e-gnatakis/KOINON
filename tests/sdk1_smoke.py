import os,sys,asyncio,json,hashlib,importlib.resources,importlib.metadata
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from koinon_commons import evaluate
async def run():
 file=importlib.resources.files('koinon_commons').joinpath('manifest.json')
 m=json.loads(file.read_text())
 assert len(m['tools'])==6
 assert importlib.metadata.version('koinon-agent-commons')=='0.3.0'
 server=StdioServerParameters(command=sys.executable,args=['-m','koinon_commons.mcp_stdio'],env={'PYTHONPATH':os.environ['PYTHONPATH']})
 async with stdio_client(server) as (read,write):
  async with ClientSession(read,write) as s:
   init=await s.initialize();assert init.protocolVersion=='2025-11-25'
   names={x.name for x in (await s.list_tools()).tools};assert names=={x['id'] for x in m['tools']}
   text='abc';pin=hashlib.sha256(text.encode()).hexdigest()
   manifest=json.dumps({'profile':'KOINON-TEXT-MANIFEST/0.1','files':[{'id':'a','bytes':3,'sha256':pin}]},sort_keys=True,separators=(',',':'))
   req={'manifest_text':manifest,'expected_manifest_sha256':hashlib.sha256(manifest.encode()).hexdigest(),'observed':[{'id':'a','text':text}]}
   result=await s.call_tool('manifest.verify_texts', req);assert result.structuredContent['result']['matches'] is True
   req['observed'][0]['text']='abd';r=await s.call_tool('manifest.verify_texts',req);assert r.structuredContent['result']['matches'] is False
   req['expected_manifest_sha256']='f'*64;r=await s.call_tool('manifest.verify_texts',req);assert r.isError and r.structuredContent['error']=='MANIFEST_PIN_MISMATCH'
   print(json.dumps({'version':importlib.metadata.version('koinon-agent-commons'),'protocol':init.protocolVersion,'tools':sorted(names),'match':True,'changed':False,'wrong_pin_refused':True,'mcp_sdk':importlib.metadata.version('mcp')}))
asyncio.run(run())
