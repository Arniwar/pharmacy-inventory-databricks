import nbformat,os,sys
from nbclient import NotebookClient
from pathlib import Path
os.environ['PATH']=str(Path(sys.executable).parent)+os.pathsep+os.environ['PATH']
p='FarmaXarxa.ipynb'
n=nbformat.read(p,4)
def progress(cell,cell_index,**kw):
    print(cell_index,cell.source.splitlines()[0],flush=True)
client=NotebookClient(n,timeout=240,kernel_name='python3',on_cell_start=progress)
client.execute()
nbformat.write(n,p)
print("OK")
