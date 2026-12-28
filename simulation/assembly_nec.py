"""NEC2 model with the wire geometry of the CAD assembly: diagonals 7.5 mm apart along the boom,
two wire ends from the loop corner to the BNC socket. Run: python assembly_nec.py 2m 70"""
import sys, numpy as np
from quad_nec import *
from PyNEC import nec_context
STR = dict(a=0.65e-3, b=1.25e-3, er=3.5)
B = {"2m": ((2135,2037,2009,2009),(0,324,588,970),(144,145,146)), "70": ((718,669,657,657),(0,126,203,360),(430,435,440))}
def asm(per, pos, freqs, wire, lead=0.0145, gap=0.006, dz=0.00375, nseg=15, scale=1.0, dscale=None):
    rad, Lp, sig = wire_model(wire); out=[]
    for f in freqs:
        c=nec_context(); g=c.get_geometry(); t=1; ft=None
        for li,(x,C) in enumerate(zip(pos,per)):
            x/=1000; C=C/1000*(dscale if (li==1 and dscale) else scale); R=C/(4*np.sqrt(2))
            E=(x-dz,R,0); N=(x+dz,0,R); W=(x-dz,-R,0); S=(x+dz,0,-R)
            if li==1:
                h=gap/2; Ea=(x-dz,R,h); Eb=(x-dz,R,-h); La=(x-dz-lead,R,h); Lb=(x-dz-lead,R,-h)
                for a_,b_,n in ((La,Ea,3),(Ea,N,nseg),(N,W,nseg),(W,S,nseg),(S,Eb,nseg),(Eb,Lb,3)):
                    g.wire(t,n,*a_,*b_,rad,1,1); t+=1
                g.wire(t,1,*Lb,*La,rad,1,1); ft=t; t+=1
            else:
                P=[E,N,W,S]
                for i in range(4): g.wire(t,nseg,*P[i],*P[(i+1)%4],rad,1,1); t+=1
        c.geometry_complete(0); c.gn_card(-1,0,0,0,0,0,0,0); c.ld_card(5,0,0,0,sig,0,0)
        if Lp: c.ld_card(2,0,0,0,0,Lp,0)
        c.fr_card(0,1,f,0); c.ex_card(0,ft,1,0,1,0,0,0,0,0); c.rp_card(0,1,2,0,5,0,0,90,0,1,180,0,0)
        z=c.get_input_parameters(0).get_impedance()[0]; G=c.get_radiation_pattern(0).get_gain()
        out.append((f,z,G[0][0],G[0][0]-G[0][1]))
    return out
if __name__=="__main__":
    for b in sys.argv[1:]:
        per,pos,fr=B[b]
        show(b+" ideal flat loops, stranded wire model", run(design(per,pos),fr,wire=STR))
        show(b+" assembly geometry, stranded wire model", asm(per,pos,fr,STR))
        show(b+" assembly geometry, earlier wire model ", asm(per,pos,fr,PVC1))
