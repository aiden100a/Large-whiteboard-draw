import math

import numpy as np
import turtle
import re

import xml.etree.ElementTree as ET
from interp.basic_interp import *

from svg import transform
import svg.path


def cubic_bez(t, sx, sy, ex, ey, c1x, c1y, c2x, c2y):
    # thank you wikipedia I would have never figured this out
    p0 = np.array([sx, sy])
    p1 = np.array([c1x, c1y])
    p2 = np.array([c2x, c2y])
    p3 = np.array([ex, ey])

    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def quad_bez(t, sx, sy, ex, ey, cx, cy):
    p0 = np.array([sx, sy])
    p1 = np.array([cx, cy])
    p2 = np.array([ex, ey])

    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2


class basic_interp:
    def __init__(self, has_turle=False):

        self.pos = np.array([0, 0])
        self.pen = False

        self.transform_stack = []

        self.has_turt = has_turle
        self.tur = turtle.Turtle()
        if has_turle:
            self.screen = turtle.Screen()
            self.screen.setup()
            self.screen.tracer(0, 0)
            self.screen.setworldcoordinates(0, -1642, 9178, 2339)
            # self.tur.showturtle()
            self.tur.goto((0, 0))
            self.tur.penup()
            self.tur.speed(0)

    def pen_down(self):
        self.pen = True
        self.tur.pendown()

    def pen_up(self):
        self.pen = False
        self.tur.penup()

    def goto(self, x, y):

        x = float(np.squeeze(x))
        y = float(np.squeeze(y))

        self.pos = np.array([(x, y)])
        self.tur.goto((x, y))

    def end_turtle(self):
        # self.screen.update()
        turtle.exitonclick()

    def transform(self, x, y):
        p = np.array([x, y, 1])
        for i in self.transform_stack[::-1]:
            #print(i)
            if i is None:
                continue
            t = svg.transform.parse(i)
            p = t@p

        return p[0], p[1]

    def parse_d_path(self, path):
        pat = svg.path.parse_path(path)
        for i in pat:
            if type(i) == svg.path.Move:
                x, y = self.transform(i.end.real, i.end.imag)
                self.goto(x, y)
            elif type(i) == svg.path.Line:
                x, y = self.transform(i.start.real, i.start.imag)
                self.goto(x, y)
                self.pen_down()
                x, y = self.transform(i.end.real, i.end.imag)
                self.goto(x, y)
                self.pen_up()

            elif type(i) == svg.path.CubicBezier:

                pi = cubic_bez(0, i.start.real, i.start.imag, i.end.real, i.end.imag, i.control1.real, i.control1.imag,
                               i.control2.real, i.control2.imag)
                tx, ty = self.transform(pi[0], pi[1])
                self.goto(tx, ty)
                self.pen_down()
                for j in range(0, 101):
                    pp = cubic_bez(j / 100, i.start.real, i.start.imag, i.end.real, i.end.imag, i.control1.real,
                                   i.control1.imag, i.control2.real, i.control2.imag)
                    tx, ty = self.transform(pp[0], pp[1])
                    self.goto(tx, ty)
                self.pen_up()

            elif type(i) == svg.path.QuadraticBezier:

                pi = quad_bez(0, i.start.real, i.start.imag, i.end.real, i.end.imag, i.control.real, i.control.imag,
                              )
                tx, ty = self.transform(pi[0], pi[1])
                self.goto(tx, ty)

                self.pen_down()
                for j in range(0, 101):
                    pp = quad_bez(j / 100, i.start.real, i.start.imag, i.end.real, i.end.imag, i.control.real,
                                  i.control.imag)
                    tx, ty = self.transform(pp[0], pp[1])
                    self.goto(tx, ty)
                self.pen_up()

            else:
                pass

    def add_layer(self, transform=None):
        self.transform_stack.append(transform)

    def pop_layer(self):
        self.transform_stack.pop()

    def interp_svg(self, path):
        tree = ET.parse(path)
        root = tree.getroot()

        def recer(v: ET.Element):
            if "transform" in v.attrib:
                self.add_layer(v.attrib["transform"])


            for i in v:
                print(i)
                if i.tag == "{http://www.w3.org/2000/svg}" + "path":
                    self.add_layer(i.attrib.get("transform"))
                    self.parse_d_path(i.attrib.get("d"))
                    self.pop_layer()
                elif i.tag == "{http://www.w3.org/2000/svg}" + "use":
                    print(i.attrib)
                    self.parse_d_path(
                        root.find(".//*[@id='" + i.attrib["{http://www.w3.org/1999/xlink}href"][1:] + "']").attrib["d"])
                elif i.tag == "{http://www.w3.org/2000/svg}" + "g":
                        recer(i)
                else:
                    continue

            if "transform" in v.attrib:
                self.pop_layer()
        recer(root)
