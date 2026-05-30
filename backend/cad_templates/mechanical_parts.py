# Flange with bolt holes
# result = (
#     cq.Workplane("XY")
#     .circle(60)           # outer diameter
#     .circle(30)           # inner hole
#     .extrude(10)
#     .faces(">Z")
#     .workplane()
#     .circle(50)           # bolt circle
#     .vertices(4)          # 4 holes
#     .circle(5)
#     .cutThruAll()
# )

# L-bracket
# result = (
#     cq.Workplane("XY")
#     .box(80, 80, 8)
#     .faces(">Z").workplane().box(8, 60, 60, combine="cut")
# )

# Gear blank
# result = (
#     cq.Workplane("XY")
#     .circle(50).extrude(15)
#     .faces(">Z").workplane().circle(10).cutThruAll()
# )
