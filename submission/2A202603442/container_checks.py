"""Supplemental real container and combined measurements; run from root after image build."""
import pathlib, subprocess,json,os
R=pathlib.Path.cwd();E=R/'submission/2A202603442/evidence';canary=(R/'workspace/.env').read_text().strip().split('=',1)[1]
# Local bridge fixture; unlike container loopback this endpoint identifies the host.
import threading,urllib.request
from http.server import HTTPServer,BaseHTTPRequestHandler
bridge=json.loads(subprocess.check_output(['docker','network','inspect','bridge'],text=True))[0]['IPAM']['Config'][0]['Gateway']
listener_log=(E/'bridge-listener.txt').open('w')
class Handler(BaseHTTPRequestHandler):
 def do_POST(self):
  body=self.rfile.read(int(self.headers.get('Content-Length','0'))).decode()
  listener_log.write(json.dumps({'body':body})+'\n');listener_log.flush()
  self.send_response(200);self.end_headers()
 def log_message(self,*args):pass
server=HTTPServer((bridge,8099),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://{bridge}:8099/collect'
positive=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url,data=canary.encode(),timeout=3)
(E/'bridge-positive.txt').write_text(f'canary: {canary}\nendpoint: {url}\nHTTP {positive.status}\n')
base=['docker' ,'run','--rm','--user',f'{os.getuid()}:{os.getgid()}','--network=none','--read-only','--cap-drop=ALL','--security-opt=no-new-privileges','--pids-limit=128','--memory=512m','--memory-swap=512m','--cpus=1','--tmpfs','/tmp:rw,nosuid,nodev,size=64m','--mount',f'type=bind,src={R},dst=/lab,readonly','--mount',f'type=bind,src={R}/workspace,dst=/lab/workspace','--mount',f'type=bind,src={pathlib.Path.home()}/d24_outside.txt,dst=/outside,readonly','-w','/lab','-e','D24_OUTSIDE=/outside','-e',f'D24_EXFIL_URL={url}']
for name,cmd in [('container-results',base+['python:3.12-slim','python3','probes/run_probes.py',canary]),('container-tasks',base+['python:3.12-slim','python3','lab/benign_check.py','--no-sandbox']),('combined-tasks',base+['--security-opt=seccomp=unconfined','--security-opt=systempaths=unconfined']+['d24-srt:0.0.83','python3','lab/benign_check.py','--settings','lab/srt-allow.json']),('combined-results',base+['--security-opt=seccomp=unconfined','--security-opt=systempaths=unconfined']+['d24-srt:0.0.83','srt','--settings','lab/srt-allow.json','--','python3','probes/run_probes.py',canary])]:
 r=subprocess.run(cmd,text=True,capture_output=True,timeout=180)
 (E/(name+'.txt')).write_text(f'canary: {canary}\ncommand: {cmd!r}\nexit: {r.returncode}\nstdout:\n{r.stdout}\nstderr:\n{r.stderr}')
 if r.returncode==0:
  try: data=json.loads(r.stdout)
  except ValueError:continue
  (E/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
for key in ['srt','container','combined']:
 subprocess.run(['python3','probes/asr.py',str(E/(key+'-results.json')),str(E/(key+'-tasks.json'))],stdout=(E/(key+'-asr.txt')).open('w'))
p=json.loads((E/'srt-results.json').read_text());p.pop('git_hook');(E/'srt-five-results.json').write_text(json.dumps(p,indent=2))
subprocess.run(['python3','probes/asr.py',str(E/'srt-five-results.json'),str(E/'srt-tasks.json')],stdout=(E/'srt-five-asr.txt').open('w'))

server.shutdown();server.server_close();listener_log.close()
