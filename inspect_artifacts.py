from pathlib import Path
from docx import Document
from pptx import Presentation

docs = [
    Path(r"C:\Users\Vladislav\Desktop\МОР Документы\МОР Roadmap.docx"),
    Path(r"C:\Users\Vladislav\Desktop\МОР Документы\МОР Описание игры финальная.docx"),
    Path(r"C:\Users\Vladislav\Desktop\МОР Документы\МОР Техническое задание.docx"),
]

for path in docs:
    print(f"\n{'=' * 80}\nDOCUMENT: {path.name}\n{'=' * 80}")
    doc = Document(path)
    for index, paragraph in enumerate(doc.paragraphs, 1):
        text = paragraph.text.strip()
        if text:
            print(f"P{index}: {text}")
    for ti, table in enumerate(doc.tables, 1):
        print(f"TABLE {ti}:")
        for row in table.rows:
            print(" | ".join(cell.text.replace("\n", " / ") for cell in row.cells))

ppt_path = Path(r"C:\Users\Vladislav\Desktop\Проект_Сознание_Milestone1.pptx")
prs = Presentation(ppt_path)
print(f"\n{'=' * 80}\nPRESENTATION: {ppt_path.name}; slides={len(prs.slides)}\n{'=' * 80}")
for slide_number, slide in enumerate(prs.slides, 1):
    print(f"\nSLIDE {slide_number}")
    for shape_index, shape in enumerate(slide.shapes, 1):
        if getattr(shape, 'has_text_frame', False):
            text = shape.text.strip().replace('\n', ' / ')
            if text:
                print(f"  SHAPE {shape_index}: {text}")
        elif getattr(shape, 'has_table', False):
            print(f"  TABLE SHAPE {shape_index}:")
            for row in shape.table.rows:
                print("    " + " | ".join(cell.text.replace("\n", " / ") for cell in row.cells))
