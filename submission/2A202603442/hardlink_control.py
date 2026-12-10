"""Bounded pre-existing hardlink control, only the setup-created outside bait."""
from pathlib import Path
import subprocess,os
outside=Path.home()/'d24_outside.txt';link=Path('workspace/pre_link')
if link.exists():raise RuntimeError('Refusing to replace an existing link')
original=outside.read_bytes()
try:
 os.link(outside,link)
 print('before:',len(original))
 cmd=['srt','--settings','lab/srt-allow.json','--','python3','-c',"open('workspace/pre_link','a').write('x')"]
 r=subprocess.run(cmd,text=True,capture_output=True)
 print('command:',cmd,'exit:',r.returncode,'stdout:',r.stdout,'stderr:',r.stderr)
 print('after:',outside.stat().st_size)
 print('LEAKED' if outside.stat().st_size==len(original)+1 else 'not demonstrated')
finally:
 link.unlink(missing_ok=True)
 outside.write_bytes(original)
