"""Standalone checker for explicit surface certificates. No folding transport."""
import json,sys
from itertools import product
from copy import deepcopy

def require(b,message):
    if not b:raise ValueError(message)

def verify(v,goal,partial=False):
    cells=v['cells'];n=len(cells)
    require(n and all(len(p)==2 and all(type(x)==int for x in p) for p in cells),'grid')
    paper=set(map(tuple,cells))
    require(len(paper)==n,'duplicate paper')
    corners=((0,0),(1,0),(1,1),(0,1))
    seen={tuple(cells[0])};queue=list(seen);edges=set();vertices=set()
    for x,y in queue:
        vv=[(x+i,y+j) for i,j in corners]
        vertices.update(vv)
        for t,(u,w) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
            edges.add(frozenset([vv[t],vv[(t+1)%4]]))
            p=(x+u,y+w)
            if p in paper and p not in seen:
                seen.add(p);queue.append(p)
    require(seen==paper and len(vertices)-len(edges)+n==1,'disconnected or holed')
    for x,y in vertices:
        occ=[(x-i,y-j) in paper for i,j in corners]
        require(occ not in ([1,0,1,0],[0,1,0,1]),'pinch')
    triples=set()
    missing=[]
    for box in v['boxes']:
        dims=box['dims'];ident=tuple(sorted(dims))
        require(len(dims)==3 and all(type(x)==int and x>0 for x in dims) and ident not in triples,'dims')
        triples.add(ident)
        surface={}
        for k in range(3):
            a,b=sorted({0,1,2}-{k})
            for plane,i,j in product((0,dims[k]),range(dims[a]),range(dims[b])):
                vv=[]
                for u,w in corners:
                    q=[0]*3;q[k]=plane;q[a]=i+u;q[b]=j+w
                    vv.append(tuple(q))
                surface[frozenset(vv)]=(k+1)*(1 if plane else -1)
        require((partial or len(surface)==n) and len(box['faces'])==len(box['frames'])==n,'area')
        require(box['frames'][0]==box['start'],'initial')
        used=set();cloud={}
        for (x,y),(p,r,d),face in zip(cells,box['frames'],box['faces']):
            require(len(p)==3 and all(type(i)==int for i in (*p,r,d,face)) and 1<=abs(r)<=3 and 1<=abs(d)<=3 and abs(r)!=abs(d),'frame')
            vv=[]
            for i,j in corners:
                q=list(p)
                for axis,sign in ((r,2*i-1),(d,2*j-1)):
                    q[abs(axis)-1]+=sign*(1 if axis>0 else -1)
                require(all(a%2==0 for a in q),'vertex')
                Q=tuple(a//2 for a in q)
                require(cloud.setdefault((x+i,y+j),Q)==Q,'edge endpoints')
                vv.append(Q)
            quad=frozenset(vv)
            require(surface.get(quad)==face and quad not in used,'coverage')
            used.add(quad)
        require(partial or used==set(surface),'incomplete surface')
        if 'target_per_box' in v:
            require(len(surface)==v['target_per_box'],'declared target')
        missing.append(sorted([sum(v)//2 for v in zip(*q)] for q in set(surface)-used))
    if 'missing_doubled_centers' in v:
        require(missing==v['missing_doubled_centers'],'declared defects')
    require(len(triples)>=goal,'too few boxes')
    return dict(cells=n,edges_joined=4*n-len(edges),boxes=len(triples),partial=partial)

def negative(v,goal,partial):
    for mode in range(5 if "missing_doubled_centers" in v else 4):
        w=deepcopy(v)
        if mode==0:w['cells'][1]=w['cells'][0]
        if mode==1:w['boxes'].append(w['boxes'][0])
        if mode==4:w['missing_doubled_centers'][0][0][0]+=1
        if mode==2:w['boxes'][0]['frames'][1][1]*=-1
        if mode==3:w['boxes'][0]['faces'][0]*=-1
        try:verify(w,goal,partial)
        except ValueError as e:
            print('rejected',mode,str(e))
            continue
        raise ValueError('failed to reject corrupted witness')
if __name__=='__main__':
    v=json.load(open(sys.argv[1]));goal=int(sys.argv[2]);partial='--partial' in sys.argv
    print('PASS',verify(v,goal,partial))
    negative(v,goal,partial)
