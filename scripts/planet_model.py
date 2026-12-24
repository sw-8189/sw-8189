"""Build a closed, multi-part STL of the planet, moon, and ice belts."""
from math import cos, sin, pi, tau, sqrt
from struct import pack


def orient(point):
    x, y, z = point
    # Place the equator at the same tilt as the default camera on the website.
    y, z = y*sin(.30) + z*cos(.30), -y*cos(.30) + z*sin(.30)
    return (x*cos(.35) - y*sin(.35), x*sin(.35) + y*cos(.35), z)


def triangle(a, b, c):
    u = [y-x for x, y in zip(a,b)]
    v = [y-x for x, y in zip(a,c)]
    cross = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
    length = sqrt(sum(x*x for x in cross))
    unit = (x/length for x in cross)
    return pack("<12fH", *unit, *a, *b, *c, 0)


def bridge(lower, upper):
    for i in range(len(lower)):
        j = (i+1) % len(lower)
        yield triangle(lower[i], lower[j], upper[i])
        yield triangle(upper[i], lower[j], upper[j])


def sphere(radius, columns, rows, moon=False):
    def point(longitude, latitude):
        if moon:
            r = radius
        else:
            band = latitude + .035*sin(3*longitude+9*latitude)*cos(latitude)
            r = radius*(1 + (.007*sin(29*band) + .004*cos(51*band))*cos(latitude))
        x = r*cos(latitude)*cos(longitude)
        y = r*cos(latitude)*sin(longitude)
        z = r*sin(latitude)
        if moon:
            return x-1.38, y+.68, z+.95
        return orient((x,y,z*.967))

    bottom, top = point(0,-pi/2), point(0,pi/2)
    previous = None
    for j in range(1,rows):
        ring = [point(tau*i/columns, pi*j/rows-pi/2) for i in range(columns)]
        if previous is None:
            for i in range(columns):
                yield triangle(bottom, ring[(i+1)%columns], ring[i])
        else:
            yield from bridge(previous,ring)
        previous = ring
    for i in range(columns):
        yield triangle(previous[i], previous[(i+1)%columns], top)


def belt(inner, outer, height):
    section = [(outer,-height),(outer,height),(inner,height),(inner,-height)]
    loops = [[orient((r*cos(tau*i/160),r*sin(tau*i/160),z)) for i in range(160)]
             for r,z in section]
    for i in range(len(loops)):
        yield from bridge(loops[i], loops[(i+1)%len(loops)])


def render_model():
    faces = list(sphere(1,128,96))
    faces.extend(sphere(.092,40,24,moon=True))
    for inner, outer, height in [(1.19,1.36,.009),(1.39,1.66,.018),(1.71,1.91,.012),(1.97,1.99,.007)]:
        faces.extend(belt(inner,outer,height))
    return b"4vvvv | Ice rings".ljust(80,b" ") + pack("<I",len(faces)) + b"".join(faces)
