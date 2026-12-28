from pathlib import Path
import zipfile,re,sys,subprocess
from urllib.parse import urlparse
url=sys.argv[1].rstrip('/')+'/'
assert urlparse(url).scheme=='https' and urlparse(url).hostname and not re.search(r'\s|[?#@]',url)
d=Path('dist')
d.mkdir(exist_ok=True)
src=Path('PokeCatch.user.js').read_text(encoding='utf-8')
version=re.search(r'@version\s+([0-9.]+)',src)[1]
for field,file in [('updateURL','PokeCatch.meta.js'),('downloadURL','PokeCatch.user.js')]:
    src,n=re.subn(r'(?m)^// @'+field+r'[^\n]*','// @'+field+'  '+url+file,src)
    assert n==1
script=d/'PokeCatch.user.js'
script.write_bytes(src.encode())
subprocess.run(['node','--check',str(script)],check=True)
(d/'PokeCatch.meta.js').write_bytes((src.split('// ==/UserScript==')[0]+'// ==/UserScript==\n').encode())
(d/'index.html').write_bytes(Path('template.html').read_bytes().replace(b'VERSION_HERE',version.encode()))
with zipfile.ZipFile(d/'PokeCatch.zip','w',zipfile.ZIP_DEFLATED) as z:
    z.write(script,script.name)
with zipfile.ZipFile(d/'PokeCatch.zip') as z:
    assert z.read(script.name)==script.read_bytes()
print(version)
