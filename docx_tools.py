from pathlib import Path
from docx import Document
from docx.shared import Cm
from docxcompose.composer import Composer
from file_tools import get_level_old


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

def build_test(questions, output, header=None):
    """Builds tests from the provided question path's. The test starts with a header, if provided"""
    
    if not questions:
        raise ValueError("Nothing to build the test out of!")
    
    docs = [Document(header)] if header else []
    for n, path in enumerate(map(Path, questions), 1):
        d = Document(path)
        add_prefix(d, n, get_level_old(path.stem))
        docs.append(d)
    
    composer = Composer(docs[0])
    for d in docs[1:]:
        composer.append(d)
    
    for s in composer.doc.sections:
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2)
    
    composer.save(output)
