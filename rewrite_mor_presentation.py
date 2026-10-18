from copy import deepcopy
from pathlib import Path
from pptx import Presentation

source = Path(r"C:\Users\Vladislav\Desktop\Проект_Сознание_Milestone1.pptx")
output = Path(r"C:\Users\Vladislav\Desktop\МОР_Milestone1.pptx")
prs = Presentation(source)

def set_paragraph(slide_no, shape_no, paragraph_no, text):
    paragraph = prs.slides[slide_no - 1].shapes[shape_no - 1].text_frame.paragraphs[paragraph_no - 1]
    if paragraph.runs:
        paragraph.runs[0].text = text
        for run in paragraph.runs[1:]:
            run.text = ""
    else:
        paragraph.add_run().text = text

def set_single(slide_no, shape_no, text):
    set_paragraph(slide_no, shape_no, 1, text)

# Slide 2. Keep the slide title unchanged.
set_single(2, 4, "Изометрическая action RPG, souls-like, одиночная игра")
set_single(2, 6, "Альтернативный 1349 год: город умирает от чумы, а Чумной Орден охотится за Спящей кровью")
set_single(2, 8, "Городской палач Ансельм, который выводит сестру Эльзу к Тихому Броду")

# Slide 3.
set_single(3, 4, "Ансельм, Эльза, мутировавшие, Чумной Орден, выжившие и Преследователь")
set_single(3, 7, "Освободить Эльзу и провести ее через город к переправе Тихий Брод")
set_single(3, 10, "Шесть связанных зон: камеры, катакомбы, улицы, дозор, болота и Тихий Брод")
set_single(3, 13, "Смерть Ансельма возвращает к жаровне и создает одного Преследователя у места гибели")

# Slide 4.
set_single(4, 7, "Оценка угрозы")
set_single(4, 8, "Выбор маршрута")
set_single(4, 9, "Бой или стелс")
set_single(4, 10, "Команда Эльзе")
set_paragraph(4, 11, 1, "Результат:")
set_paragraph(4, 11, 2, "открытый путь")
set_single(4, 12, "Смерть: жаровня и Преследователь")

# Slide 5.
for shape_no, label, description in [
    (2, "Передвижение", "WASD относительно камеры, перекат на Shift и присед удержанием Left Ctrl."),
    (3, "Бой", "ЛКМ запускает цепочку из трех ударов, ПКМ выполняет тяжелую атаку."),
    (4, "Щит", "Полностью блокирует фронтальный физический урон, но замедляет героя и тратит стамину."),
    (5, "Стелс", "Высокая трава и укрытия скрывают героя; бег, вода, стекло и удары создают шум."),
]:
    set_paragraph(5, shape_no, 1, label)
    set_paragraph(5, shape_no, 3, description)

# Slide 6.
for shape_no, label, description in [
    (2, "Стамина", "Единый ресурс для атак, переката и блока. При истощении герой теряет надежную защиту."),
    (3, "Сильные атаки", "Враг показывает круг, сектор или линию урона за 0.8-1.5 секунды. Игрок уходит за границу или блокирует."),
    (4, "Обнаружение", "ИИ меняет состояние: Calm, Suspicious, Alert. Враги реагируют на видимость и шум."),
    (5, "Способности Эльзы", "Камень отвлекает, кровавый след уводит мутантов, тайный проход открывает маршрут, импульс крови замедляет Орден."),
    (6, "Преследователь", "После смерти героя появляется один мини-босс с читаемыми атаками. Его можно победить или обойти."),
]:
    set_paragraph(6, shape_no, 1, label)
    set_paragraph(6, shape_no, 3, description)

# Slide 7.
set_paragraph(7, 2, 1, "Улицы города")
set_paragraph(7, 2, 3, "Патрули Ордена, выжившие и укрытия требуют выбрать момент для боя, обхода или команды Эльзе.")
set_paragraph(7, 3, 1, "Болота")
set_paragraph(7, 3, 3, "Мутанты идут на запах Эльзы. Высокая трава, шум и кровавый след меняют безопасный маршрут.")

# Slides 8-9. Keep their titles and replace all reference labels.
for shape_no, focus, game in [
    (3, "Читаемый бой и перекаты", "Dark Souls III"),
    (5, "Изометрический темп боя", "Hades"),
    (7, "Спутник и выбор маршрута", "A Plague Tale: Requiem"),
]:
    set_single(8, shape_no, focus)
    set_single(8, shape_no + 1, game)

for shape_no, focus, game in [
    (3, "Чума и мрачный город", "A Plague Tale: Innocence"),
    (5, "Религиозный dark fantasy", "Blasphemous"),
    (7, "Готические улицы и катакомбы", "Diablo IV"),
]:
    set_single(9, shape_no, focus)
    set_single(9, shape_no + 1, game)

# Slide 10. The template has four timeline blocks; the last block combines vertical slice, polish and release.
for shape_no, text in {
    3: "Дни 1-2",
    4: "Подготовка",
    5: "UE-проект, Git LFS, Content, блок-аут камер и тюремных камер.",
    7: "Дни 3-8",
    8: "Ядро игры",
    9: "Меч, щит, стамина, перекат, зоны атак и один враг.",
    11: "Дни 9-14",
    12: "Стелс и Эльза",
    13: "Присед, трава, укрытия, шум, мутанты, команды и инструменты Эльзы.",
    15: "Дни 15-30",
    16: "Вертикальный срез и релиз",
    17: "Шесть зон, сценарии, HUD, звук, VFX, баланс, оптимизация и Shipping-сборка.",
}.items():
    set_single(10, shape_no, text)

prs.save(output)
print(output)
