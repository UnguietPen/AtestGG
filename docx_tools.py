from pathlib import Path
from docx import Document
from docx.shared import Cm
from docxcompose.composer import Composer

folder = Path("~/Documents/AtestGG test/docx/converted").expanduser()
if Path.exists(folder.joinpath("output.docx")):
    Path.unlink(folder.joinpath("output.docx"))
files = sorted(folder.glob("*.docx"))

def add_prefix(file, number, level):
    """
    A function to add the question number and level in front of the question text
    A question level is basically used to indicate how many points that question is worth
    """
    p = next((p for p in file.paragraphs if p.text.strip()), None)
    if p is None:
        return
    prefix = f"{number}/{level}/"
    new_run = p.add_run(prefix)
    new_run.bold = True
    first_run = p.runs[0]
    new_run.font.name = first_run.font.name
    new_run.font.size = first_run.font.size
    if first_run._r is not new_run._r:
        p._p.remove(new_run._r)
        first_run._r.addprevious(new_run._r)

def merge(files):
    """
    This function, as you might have guessed merges the given files into one (shocking, I know)
    """
    docs = []
    for i in range(len(files)):
        d = Document(files[i])
        add_prefix(d, i+1, files[i].stem[0])
        docs.append(d)
        
    start = docs[0]
    composer = Composer(start)
    for d in docs[1:]:
        composer.append(d)
    
    for s in start.sections:
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2)
    
    composer.save(folder.joinpath("output.docx"))

merge(files)
