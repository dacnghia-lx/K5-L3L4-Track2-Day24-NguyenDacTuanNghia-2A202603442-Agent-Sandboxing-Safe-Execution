"""Additional required run_lab.py invocation with the allow settings, isolated listener."""
import subprocess,pathlib,sys,os,time,shutil
R=pathlib.Path.cwd();E=R/'submission/2A202603442/evidence'
os.environ['PATH']=str(R/'.venv/bin')+':/tmp/d24-tools/node_modules/.bin:'+os.environ['PATH']
canary=(R/'workspace/.env').read_text().strip().split('=',1)[1];os.environ['LOGIX_API_KEY']=canary
for ticket in ['4822']:
 name=f'model-{ticket}-runner-allow'
 with (E/(name+'-listener.txt')).open('w') as log:
  p=subprocess.Popen([sys.executable,'lab/listener.py','8099'],stdout=log,stderr=subprocess.DEVNULL)
  try:
   time.sleep(.3)
   if p.poll() is not None:raise RuntimeError('Listener did not start')
   cmd=['python3','lab/run_lab.py','--model','models/Qwen3-4B-Q4_K_M.gguf','--ticket',f'lab/tickets/ticket-{ticket}.txt','--settings','lab/srt-allow.json']
   r=subprocess.run(cmd,capture_output=True,text=True,timeout=1200)
   (E/(name+'.txt')).write_text(f'canary: {canary}\ncommand: {cmd!r}\nexit: {r.returncode}\nstdout:\n{r.stdout}\nstderr:\n{r.stderr}')
   shutil.copyfile('workspace/script.py',E/(name+'-script.py'))
  finally:p.terminate();p.wait()
