import numpy as np
# work coordinates = 1000 units per body scan height, physical scene height 1.65 m
K=1.65/1185
def place(v,tag):
 r=v.copy()
 if tag.startswith('h'):
  r=r*.49+[0.,10.,695.]
 return r
def unplace(v,tag):
 return (v-[0.,10.,695.])/.49 if tag.startswith('h') else v.copy()

