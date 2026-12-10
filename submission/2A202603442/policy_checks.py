"""OPA positive/negative controls on temporary copies; never edit source policies."""
from pathlib import Path
import subprocess,tempfile,shutil,socket,time,os
E=Path(__file__).resolve().parent/'evidence';opa=shutil.which('opa') or '/tmp/d24-tools/opa'
def save(name,cmd):
 r=subprocess.run(cmd,capture_output=True,text=True,timeout=30)
 (E/(name+'.txt')).write_text(f'command: {cmd!r}\nexit: {r.returncode}\n{r.stdout}\n{r.stderr}')
 return r
save('opa-tests',[opa,'test','policy','-v'])
for target in ['egress','tools']:
 with tempfile.TemporaryDirectory() as tmp:
  shutil.copytree('policy',Path(tmp)/'policy')
  p=Path(tmp)/'policy'/f'{target}.rego'
  p.write_text(p.read_text().replace('default allow := false',''))
  result=save('opa-mutant-'+target,[opa,'test',str(Path(tmp)/'policy'),'-v'])
  assert result.returncode!=0 and 'FAIL: 1/13' in result.stdout
sock=socket.socket();assert sock.connect_ex(('127.0.0.1',8181))!=0,'Port already used; refusing to disturb existing OPA';sock.close()
with (E/'opa-server.txt').open('w') as log:
 p=subprocess.Popen([opa,'run','--server','--skip-version-check','--addr','127.0.0.1:8181','policy'],stdout=log,stderr=log)
 try:
  for _ in range(50):
   sock=socket.socket();ready=sock.connect_ex(('127.0.0.1',8181))==0;sock.close()
   if ready:break
   time.sleep(.1)
  assert ready
  r=save('pep-online',['python3','policy/pep.py']);assert '-> True' in r.stdout
 finally:p.terminate();p.wait()
r=save('pep-offline',['python3','policy/pep.py']);assert r.stdout.count('-> False')==3
