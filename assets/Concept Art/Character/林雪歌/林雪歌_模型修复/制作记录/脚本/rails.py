"""Neighboring longitudinal rails with variable bow and transverse loop guides.
Independent implementation for this model. See https://github.com/riel-gab/hairmesh/blob/main/docs/workflow.md
"""
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from meshlib import lengths,seq,lens,unit,ring_points,ease
def strip(C,U,V,w,d,soft=.88,profile=1.,m=16,flat=0):
    n=len(C)
    outer=C+U*w[:,None]
    inner=C-U*w[:,None]
    bright=C+V*d[:,None]
    dark=C-V*d[:,None]
    guides=np.stack([inner,outer,bright,dark],axis=1)
    t=lengths(C)
    # Space corresponding anchors according to average arc length of the two edges
    # and the front/back ridges, with greater density in sharp bends.
    arc=np.mean(np.stack([lengths(g) for g in guides.transpose(1,0,2)]),0)
    curvature=lens(np.gradient(unit(np.gradient(C,axis=0)),axis=0))
    ds=lens(np.diff(C,axis=0))
    need=1+.9*np.clip((curvature[:-1]+curvature[1:])*.5-.075,0,.48)
    score=np.r_[0,(ds*need).cumsum()]
    target_t=np.interp(seq(n),.52*arc+.48*score/score[-1],t)
    # Preserve width at keys and ease spacing along the rails.
    G=CubicSpline(t,guides,bc_type='natural')(target_t)
    g0=G.copy()
    G[1:-1]=.83*g0[1:-1]+.085*(g0[2:]+g0[:-2])
    # Transverse positions along two bowed surfaces. The two rails are shared.
    a=ring_points(m,-np.pi/2)
    x=np.cos(a)
    side=(1-.40*soft)*x+.40*soft*(2/np.pi*np.arcsin(x))
    bulge=np.sign(np.sin(a))*np.maximum(0,1-side**2)**(.5+.23*soft)
    bend=(side*side)[None,:]*np.asarray(flat).reshape(-1,1)
    # Blend edge and crest guides, with taper to a tiny quad cap.
    w0=(1-side)[None,:]*.5;w1=(1+side)[None,:]*.5
    a0=bulge[None,:]-bend
    w2=np.where(bulge>=0,a0,0)
    w3=np.where(bulge<0,-a0,0)
    w0=w0-.5*(w2+w3);w1=w1-.5*(w2+w3)
    W=np.stack(np.broadcast_arrays(w0,w1,w2,w3),axis=-1)
    shape=np.einsum('nmk,nkc->nmc',W,G)
    return shape, G, target_t
def rail_meta(p):
    # Exposed curves are sampled from the final adjusted longitudinal edges.
    # Updating a control vertex affects that rail and the neighboring volume.
    n,m=p.params['shape']
    assert m%4==0 and len(p.v)==n*m+2
    idx=np.array([m*3//4,m//4,m//2,0])
    rails=p.v[:n*m].reshape(n,m,3)[:,idx].transpose(1,0,2).copy()
    col=np.arange(m)/(m/4)
    raw=np.maximum(0.,1-np.minimum(abs(np.arange(4)[:,None]-col),4.-abs(np.arange(4)[:,None]-col)))
    mat=raw[[3,1,2,0]].T
    mat=mat*mat*(3-2*mat)
    weights=np.vstack([np.tile(mat,(n,1)),np.full((2,4),.25)])
    rows=np.r_[np.repeat(np.arange(n),m),0,n-1]
    return rails,rows,weights
