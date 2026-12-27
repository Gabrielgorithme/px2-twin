import sys; sys.path[:0]=['docs/handles/fold/grip_a']
import grip_a, importlib
import numpy as np
import links as LK, loads as Q
print(Q.__file__,'END option6/raised', Q.END, 'seat', Q.SEAT)
def run(tag):
    rows={}
    for k,v in Q.cases().items():
        r=Q.solve(*v); s=v[0]
        a,b=Q.pt_on_bow(Q.A,s),Q.pt_on_bow(Q.B,s); ua,ub=Q.unit(Q.A0-a),Q.unit(Q.B0-b)
        g=k.split()[0]+(' '+k.split()[1] if k[0]=='k' else '')
        q=rows.setdefault(g,{})
        # force of each pin on the short link: at A = -r[A]; at A0 = -(force on bow)= -r[A0]
        def mx(n,v_):
            if abs(v_)>abs(q.get(n,(0,))[0]) : q[n]=(round(float(v_)),k,r['mode'])
        fa=float(r['A']@ua); fb=float(r['FB0']@ub)
        mx('short pull' if fa>0 else 'short push',fa); mx('long pull (both)' if fb>0 else 'long push (both)',fb)
        mx('A total',np.linalg.norm(r['A'])); mx('A cross',np.sqrt(max(r['A']@r['A']-fa*fa,0))); mx('A0 total',np.linalg.norm(r['A0'])); mx('B0 total',np.linalg.norm(r['FB0']))
        mx('A0 pull at bow pin', float(-r['A0']@ua))
        mx('B0 cross (both)',np.sqrt(max(r['FB0']@r['FB0']-fb*fb,0)))
    print(tag)
    for g,q in rows.items(): print('  ',g,q)
run('as set'); Q.END=np.array([-284.2,-162.7]); run('raised toe')
