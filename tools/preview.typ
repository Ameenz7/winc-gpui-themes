// Renders a preview card for every theme. Run through tools/preview.py.
#let themes = json(sys.inputs.at("data", default: "/previews/.data.json"))

#set page(width: 1180pt, height: auto, margin: 24pt, fill: rgb("#f4f4f5"))
#set text(font: "DejaVu Sans Mono", size: 9pt)

#let card(t) = {
  let c = t.colors
  let s = c.syntax
  let tok(key, body) = text(fill: rgb(s.at(key)), body)
  let plain(body) = text(fill: rgb(c.text), body)
  block(width: 100%, radius: 6pt, clip: true, stroke: 0.5pt + rgb("#d4d4d8"))[
    // title bar
    #block(width: 100%, fill: rgb(c.frame), inset: (x: 9pt, y: 6pt), below: 0pt)[
      #text(font: "DejaVu Sans", size: 9pt, weight: "bold", fill: rgb(c.text), t.name)
      #h(1fr)
      #box(width: 7pt, height: 7pt, radius: 4pt, fill: rgb(c.accent))
    ]
    // editor
    #block(width: 100%, fill: rgb(c.card), inset: (x: 9pt, y: 8pt), above: 0pt)[
      #set par(leading: 0.45em, spacing: 0.45em)
      #tok("comment", "// greet the user") \
      #tok("keyword", "fn") #tok("function", "greet")#plain("(name: ")#tok("type", "&str")#plain(") {") \
      #h(1.6em)#tok("keyword", "let") #plain("count = ")#tok("number", "42")#plain(";") \
      #h(1.6em)#box(fill: rgb(c.selection), outset: (y: 1.5pt))[#tok("function", "println!")#plain("(")#tok("string", "\"hi {name}\"")#plain(");")] \
      #plain("}")
    ]
  ]
}

#text(font: "DejaVu Sans", size: 15pt, weight: "bold")[gpui-kit Themes for Winc]
#h(8pt) #text(font: "DejaVu Sans", size: 10pt, fill: rgb("#71717a"))[#themes.len() themes]
#v(4pt)
#grid(
  columns: (1fr,) * 4,
  gutter: 12pt,
  ..themes.map(card),
)
