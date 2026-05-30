# Common CadQuery operations reference

# Extrude
# result = cq.Workplane("XY").rect(40, 20).extrude(15)

# Cut
# result = cq.Workplane("XY").box(50, 50, 20).faces(">Z").workplane().circle(10).cutThruAll()

# Fillet
# result = cq.Workplane("XY").box(40, 40, 20).edges("|Z").fillet(5)

# Chamfer
# result = cq.Workplane("XY").box(40, 40, 20).edges("|Z").chamfer(3)

# Revolve
# result = cq.Workplane("XZ").polyline([(0,0),(20,0),(20,30),(5,30),(5,10),(0,10)]).close().revolve(360, (0,0), (0,1))

# Loft
# result = cq.Workplane("XY").rect(40, 40).workplane(offset=30).rect(20, 20).loft()
