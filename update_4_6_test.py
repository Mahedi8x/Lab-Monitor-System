import docx
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = docx.Document('docs/LabGuard_Project_Report_Complete.docx')

def set_para(p, text, space_after=6, bold_prefix="", body_text=""):
    p.text = ""
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    if bold_prefix:
        r_b = p.add_run(bold_prefix)
        r_b.font.name = "Times New Roman"
        r_b.font.size = Pt(12)
        r_b.font.bold = True
        
    r_t = p.add_run(body_text if body_text else text)
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(12)

# Paragraph 214 is the main body paragraph of Section 4.6
# Let's see if we can split it or structure it cleanly with bullet points
p214_intro = (
    "Deploying Python applications across multiple lab computers typically requires manually installing the Python runtime and third-party libraries on every machine, which is tedious and exposes editable source code to students. "
    "To resolve this, standalone single-file executables (.exe) were created using PyInstaller. However, a default PyQt6 build generates an unnecessarily bloated executable (~72–78 MB) because it bundles unneeded libraries such as software OpenGL (opengl32sw.dll, 20.64 MB), Direct3D compilers (d3dcompiler_47.dll, 4.17 MB), PDF/QML engines, and 217 unused language translations (10.51 MB). "
    "To achieve a minimal footprint, a four-step packaging optimization pipeline was implemented in packaging/HSTU_Lab_Client.spec and packaging/HSTU_Lab_Server.spec:"
)

# We can update P214 with the intro, and check if we can format cleanly
set_para(doc.paragraphs[214], p214_intro, space_after=6)

# Check if there are paragraphs between 214 and 215
print("Current P214 updated.")
doc.save('docs/LabGuard_Project_Report_Complete.docx')
