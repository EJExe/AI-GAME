from pptx import Presentation

prs = Presentation(r"C:\Users\Vladislav\Desktop\Проект_Сознание_Milestone1.pptx")
for si, slide in enumerate(prs.slides, 1):
    print(f"SLIDE {si}")
    for shi, shape in enumerate(slide.shapes, 1):
        if not getattr(shape, "has_text_frame", False):
            continue
        if not shape.text.strip():
            continue
        print(f" SHAPE {shi}")
        for pi, paragraph in enumerate(shape.text_frame.paragraphs, 1):
            print(f"  P{pi}: " + " || ".join(f"[{run.text}]" for run in paragraph.runs))
