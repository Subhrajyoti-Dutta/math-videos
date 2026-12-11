"""Cairo-compatible orthographic 3D surface with deterministic camera poses.

All mesh vertices, axes, ticks and peak markers share the same 3D coordinate
map. Camera orbit changes the projection only; numerical heights never change.
The connected-scene renderer stays in 2D, preserving its canonical handoffs.
"""
import numpy as np
from manim import VGroup,VMobject,Dot
from shared.components.visuals import math_label
from shared.core.layout import normalized_point
from shared.core.theme import load_theme
from shared.mathematics.log_derivative_surface import (
    HEIGHT_CAP,SIGMA_RANGE,T_RANGE,pole_locations,sample_surface,
)


def world(sigma,t,height):
    return np.stack(((np.asarray(sigma)+2.5)*.95,
                     np.asarray(t)*.115,np.asarray(height)*.245),axis=-1)


def project(points,angle):
    a=np.deg2rad(angle)
    e=np.deg2rad(31)
    x,y,z=np.moveaxis(np.asarray(points),-1,0)
    return np.stack((np.cos(a)*x-np.sin(a)*y,
                     np.sin(e)*(np.sin(a)*x+np.cos(a)*y)+np.cos(e)*z,
                     np.zeros_like(x)),axis=-1)


class PoleSurface(VGroup):
    def __init__(self,rho):
        super().__init__()
        th=load_theme()
        xs,ts,h=sample_surface(complex(rho))
        xx,tt=np.meshgrid(xs,ts)
        self.mesh=world(xx,tt,h)
        self.paths=[]
        self.labels=[]
        self.markers=[]
        # Fixed viewport for the entire orbit. Include the base and height
        # scale, reserve room for screen-facing tick and pole labels.
        lo,hi=SIGMA_RANGE
        bottom,top=T_RANGE
        frame=world(*np.asarray([[lo,bottom,0],[lo,bottom,HEIGHT_CAP],
                                 [lo,top,0],[hi,bottom,0],[hi,top,0]]).T)
        vertices=np.concatenate((self.mesh.reshape(-1,3),frame))
        projected=np.concatenate([project(vertices,a)
                                  for a in np.linspace(-34,-14,21)])
        low=projected.min(axis=0);high=projected.max(axis=0)
        self.scale_factor=min(10.9/(high[0]-low[0]),3.95/(high[1]-low[1]))
        self.offset=np.asarray(normalized_point(.5,.56))-(low+high)*.5*self.scale_factor

        def path(points,color,width,opacity=1,fill=0):
            obj=VMobject(stroke_color=color,stroke_width=width,stroke_opacity=opacity,
                         fill_color=color,fill_opacity=fill)
            self.paths.append((obj,np.asarray(points)))
            self.add(obj)
            return obj

        def segment(a,b,color,width=1,opacity=1):
            return path(world(*np.asarray([a,b]).T),color,width,opacity)

        def label(tex,xyz,offset,role="muted",size=.22):
            obj=math_label(tex).set_color(th[role])
            if obj.height>size:
                obj.scale_to_fit_height(size)
            self.labels.append((obj,world(*xyz),np.asarray(offset)))
            self.add(obj)

        # Three scaled axes, without a floor grid.
        for a,b in (((lo,bottom,0),(hi,bottom,0)),
                    ((lo,bottom,0),(lo,top,0)),
                    ((lo,bottom,0),(lo,bottom,HEIGHT_CAP))):
            segment(a,b,th["axes"],1.8)
        # Opaque, softly shaded surface strips. No wireframe overlay.
        # Depth-sort strips for each camera pose; use actual sampled heights.
        from manim import interpolate_color, ManimColor
        color=ManimColor(th["analytic_trend_real"])
        dark=ManimColor(th["panel"])
        self.strips=[]
        for j in range(len(ts)-1):
            strip=np.concatenate((self.mesh[j],self.mesh[j+1,::-1],self.mesh[j,:1]))
            tone=.58+.24*(.5+.5*np.cos(j*.17))
            obj=path(strip,interpolate_color(dark,color,tone),0,0,1)
            self.strips.append((obj,strip))
        # The critical line is a fixed real coordinate, not a new pole.
        # Draw its floor projection and the corresponding actual surface trace.
        critical=th["zeros_imaginary"]
        self.critical_floor=segment((.5,bottom,0),(.5,top,0),critical,2.4,.95)
        col=int(np.argmin(abs(xs-.5)))
        if not np.isclose(xs[col],.5):
            raise ValueError("Critical line missing from sampled grid")
        self.critical_trace=path(self.mesh[:,col],critical,2.1,.95)
        label(r"\Re(s)=\frac12",(.5,bottom,0),(0,-.48,0),"zeros_imaginary",.27)
        for x in (-6,-4,-2,0,1):
            label(str(x),(x,bottom,0),(0,-.17,0))
        for t in (-20,0,20):
            label(str(t),(lo,t,0),(-.28,0,0))
        for z in (6,12):
            segment((lo-.13,bottom,z),(lo+.13,bottom,z),th["axes"],1.3)
            label(str(z),(lo,bottom,z),(-.25,0,0))
        label(r"\sigma=\Re(s)",(hi,bottom,0),(.38,-.16,0),"text",.24)
        label(r"t=\Im(s)",(lo,top,0),(-.75,.15,0),"text",.24)

        # Mark the clipped tops, not a finite value at a singularity.
        for p,tex in zip(pole_locations(rho),("-6","-4","-2","1",r"\rho_1",r"\bar\rho_1",r"\rho_2",r"\bar\rho_2")):
            role="prime_arithmetic" if p==1 else "zeros_imaginary"
            xyz=world(p.real,p.imag,HEIGHT_CAP)
            dot=Dot(radius=.052,color=th[role])
            self.markers.append((dot,xyz))
            self.add(dot)
            label(tex,(p.real,p.imag,HEIGHT_CAP),(0,.19,0),role,.25)
        self.pose(-24)

    def pose(self,angle):
        def p(points):
            return project(points,angle)*self.scale_factor+self.offset
        for obj,points in self.paths:
            obj.set_points_as_corners(p(points))
        # Painter order: farthest strip first, labels and markers above.
        a=np.deg2rad(angle);e=np.deg2rad(31)
        def depth(item):
            x,y,z=item[1].mean(axis=0)
            return np.cos(e)*(np.sin(a)*x+np.cos(a)*y)-np.sin(e)*z
        for i,(obj,_) in enumerate(sorted(self.strips,key=depth,reverse=True)):
            obj.set_z_index(i+1)
        for obj,_ in self.paths:
            if obj is self.critical_floor or obj is self.critical_trace:
                obj.set_z_index(len(self.strips)+1)
        for obj,xyz in self.markers:
            obj.set_z_index(len(self.strips)+2)
            obj.move_to(p(xyz))
        for obj,xyz,offset in self.labels:
            obj.set_z_index(len(self.strips)+3)
            obj.move_to(p(xyz)+offset)
        return self
