# Basic shapes — CadQuery examples

# Box
# result = cq.Workplane("XY").box(100, 50, 20)

# Cylinder
# result = cq.Workplane("XY").circle(30).extrude(40)

# Sphere
# result = cq.Workplane("XY").sphere(25)

# Cone
# result = cq.Workplane("XY").circle(30).workplane(offset=40).circle(10).loft()

# Torus
# result = cq.Workplane("XZ").circle(30).revolve(360, (-50, 0), (50, 0))
