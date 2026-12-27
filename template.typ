#let cover(num, title) = {
  set align(center)
  [Министерство науки и высшего образования Российской Федерации \
   Федеральное государственное автономное образовательное учреждение высшего образования \
   «СЕВЕРО-КАВКАЗСКИЙ ФЕДЕРАЛЬНЫЙ УНИВЕРСИТЕТ»]
  v(1.2cm)
  [Департамент цифровых, робототехнических систем и электроники \
   Институт перспективной инженерии]
  v(2cm)
  strong([ОТЧЕТ \
     ПО ЛАБОРАТОРНОЙ РАБОТЕ №#num \
     дисциплины «Тестирование и отладка программного обеспечения» \
     Тема: #title])
  v(2cm)
  grid(columns: (1fr, 1fr), [], align(left)[
    #set text(size: 12pt)
    Выполнил: \
    Шевченко Денис Александрович \
    4 курс, группа ПИЖ-б-о-23-2 \
    09.03.04 «Программная инженерия», \
    очная форма обучения \
    #v(.8em)
    #line(length: 100%) \
    #align(center)[(подпись)]
    Работу проверил: \
    Потапов Иван Романович \
    #v(.8em)
    #line(length: 100%) \
    #align(center)[(подпись)]
  ])
  v(2cm)
  align(left)[Отчет защищен с оценкой #box(width: 3cm, height: 1em, stroke: (bottom: 0.5pt))[] Дата защиты #box(width: 3cm, height: 1em, stroke: (bottom: 0.5pt))[]]
  v(.5cm)
  [Ставрополь, 2026 г.]
  pagebreak()
}
#let report(body) = {
  set page(paper: "a4", margin: (top: 2cm, bottom: 2cm, left: 3cm, right: 1.5cm), numbering: "1")
  set text(font: "Times New Roman", size: 13pt)
  set par(justify: true, leading: .64em, spacing: .55em)
  set heading(numbering: "1.1")
  show heading: set block(above: 13pt, below: 7pt)
  show raw: set text(font: "Consolas", size: 9pt)
  show raw.where(block: true): it => block(width: 100%, breakable: true, fill: luma(248), stroke: .5pt+luma(205), inset: 8pt, radius: 3pt, it)
  body
}
#let uml() = figure(image("/uml.svg", width: 100%), caption: [Диаграмма классов приложения])
