"""Generate original vector diagrams for the paper.

With NumPy 2.5 and Matplotlib 3.11: python figures.py [output_directory]
The views of the fourteen-facet polytope use the exact output of upper.py.
The schematic pictures do not enter the numerical proofs.
"""
import json,sys
from fractions import Fraction as F
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
mpl.rcParams.update({'font.family':'DejaVu Serif','mathtext.fontset':'cm',
                     'pdf.fonttype':42,'ps.fonttype':42,'font.size':9,
                     'axes.linewidth':.65,'axes.edgecolor':'#536574'})
import matplotlib.pyplot as plt
from matplotlib.patches import Arc,Polygon,Circle,Rectangle
HERE=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'figures'
OUT.mkdir(parents=True,exist_ok=True)
ink='#14354c'
quiet='#607789'
teal='#007c76'
orange='#a24818'
ice='#d6ebe9'
blue='#dce6f1'
cream='#fae5ca'

def finish(fig,name):
    fig.savefig(OUT/(name+'.pdf'),bbox_inches='tight',pad_inches=.025,
                metadata={'Creator':'Matplotlib','CreationDate':None,'ModDate':None})
    plt.close(fig)
    print(name,flush=True)
def canvas(ax,xlim,ylim):
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
def label(ax,x,y,s,color=ink,size=10,**kw):
    ax.text(x,y,s,color=color,ha='center',va='center',fontsize=size,**kw)
def point(ax,p,c=ink,r=12):
    ax.scatter(*p,s=r,c=c,zorder=7,edgecolor='white',linewidth=.35)
def line(ax,a,b,c=quiet,w=.75,sty='-'):
    ax.plot([a[0],b[0]],[a[1],b[1]],lw=w,color=c,ls=sty,solid_capstyle='round')
def arrow(ax,a,b,c=ink):
    ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','color':c,
                'shrinkA':0,'shrinkB':0,'lw':.8,'mutation_scale':8})

def turn():
    fig,(a,b)=plt.subplots(1,2,figsize=(6.2,2.33),gridspec_kw={'wspace':.055})
    canvas(a,(-.65,1.16),(-.17,.86))
    o=np.zeros(2)
    angles=np.arange(5)*np.pi/5
    q=np.c_[np.cos(angles),np.sin(angles)]*(np.cos(np.pi/5)**np.arange(5))[:,None]
    a.add_patch(Arc((.5,0),1,1,theta1=0,theta2=180,ec='#91acb5',lw=.62,ls='--'))
    arrow(a,(1.04,0),(-.626,0),ink)
    label(a,-.58,-.089,r'$-e$')
    for p in q[1:]:
        line(a,p,o,quiet,.62)
    line(a,q[-1],(q[-1,0],0),orange,.9,'--')
    offsets=[(.016,-.078),(.091,.034),(.0,.089),(-.079,.041),(-.064,.00)]
    for n,p in enumerate(q):
        if n:line(a,q[n-1],p,teal,1.45)
        point(a,p,teal if n not in (0,4) else ink)
        label(a,*(p+offsets[n]),[r'$e$',r'$q_1$',r'$q_2$',r'$q_3$',r'$f$'][n])
    point(a,o,r=9)
    label(a,.02,-.083,r'$0$')
    a.add_patch(Arc((0,0),.52,.52,theta1=0,theta2=36,ec=orange,lw=.9))
    label(a,.40,.115,r'$\pi/5$',orange,9)
    label(a,-.23,-.082,r'$b$',orange)
    canvas(b,(-2.24,1.48),(-1.36,1.36))
    A=np.array([-2.,0.])
    B=np.array([-.58,.26])
    P=np.array([A,[1,-1.19],[1,1.19]])
    Z=np.array([1.,-.95])
    for r,col in [(1.,'#f0f4f7'),(.49,'#d2ece8'),(.29,'#93d4c9'),(.13,'#54b0a3')]:
        b.add_patch(Polygon(B+r*(P-B),fc=col,ec=ink if r==1 else teal,lw=1 if r==1 else .6))
    for p in P:line(b,B,p,quiet,.47,':')
    point(b,A)
    label(b,-2.13,-.09,r'$A$')
    point(b,Z)
    label(b,1.13,-.96,r'$Z$')
    point(b,B)
    line(b,(-.72,.69),B,ink,.5)
    label(b,-.74,.80,r'$B$')
    line(b,B,Z,orange,.92)
    for r in [.13,.29,.49]:
        point(b,B+r*(Z-B),orange,7)
    label(b,.67,.80,r'$P$')
    label(b,1.22,.05,r'$e\cdot X=1$',quiet,9,rotation=90)
    finish(fig,'turn')

def upper_view():
    r=json.loads((HERE/'upper.json').read_bytes())
    q=np.array([[float(F(x)) for x in row['q']] for row in r['facets']])
    q/=np.linalg.norm(q,axis=1).max()
    n=q[10]
    t=np.array([0,-n[2],n[1]])
    U=np.c_[q@t,-q@n]
    polys=[]
    for i,v in enumerate(U):
        corners=[]
        for j,w in enumerate(U):
            A=np.array([v,w])
            if i==j or abs(np.linalg.det(A))<1e-11:continue
            x=np.linalg.solve(A,np.ones(2))
            if (U@x).max()<=1+1e-10:corners.append(x)
        if len(corners)==2:polys.append((i,*corners))
    fig,(a,b)=plt.subplots(1,2,figsize=(6.1,2.85),gridspec_kw={'wspace':.085})
    canvas(a,(-2.19,2.04),(-1.51,2.39))
    canvas(b,(-.998,.99),(-1.32,.69))
    o=np.zeros(2)
    pts=sorted([x for _,p,v in polys for x in [p,v]],key=lambda p:np.arctan2(p[1],p[0]))
    a.add_patch(Polygon(pts,fc='#f0f5f7',ec='none'))
    for i,x,y in polys:line(a,x,y,ink,1.)
    line(a,(-2.02,-1),(1.93,-1),'#7b8d95',.65)
    _,x,y=next(z for z in polys if z[0]==10)
    line(a,x,y,teal,2.4)
    line(a,(0,0),(0,-1),quiet,.85,'--')
    point(a,(0,-1),teal,16)
    point(a,(0,0),ink,15)
    label(a,-.146,.10,r'$g$')
    label(a,.0,-1.25,r'$F_{11}$',teal,10)
    for i,x,y in polys:
        if np.linalg.norm(x-y)>.22 and i!=10:
            loc=(x+y)*.5+.19*U[i]/np.linalg.norm(U[i])
            if i in (9,11):loc+=np.array([.095 if i==9 else -.095,.113])
            label(a,*loc,str(i+1),quiet,7)
    for j in [0,1]:
        arms=[[11,12,2,4,1,9],[11,10,14,8,6,7,5,3,13]][j]
        c=(teal,ink)[j]
        for u,v in zip(arms[1:],arms):
            p=U[u-1]
            q=U[v-1]
            arrow(b,p+.025*(q-p)/np.linalg.norm(q-p),q-.023*(q-p)/np.linalg.norm(q-p),c)
    line(b,(-.89,0),(.89,0),'#bbccd1',.55,':')
    line(b,(0,-1.0),(0,.60),'#bbccd1',.55,':')
    point(b,o,quiet,9)
    label(b,-.066,-.066,r'$0$',quiet,9)
    offsets={2:(-.084,-.027),4:(-.078,.017),9:(-.066,.071),1:(-.078,.035),12:(-.09,-.052),
             3:(.026,.084),5:(.06,.066),7:(.082,.045),6:(.082,.01),8:(.076,-.01),14:(.10,-.016),
             10:(.09,-.038),11:(0,-.121),13:(-.141,.08)}
    for i,p in enumerate(U,1):
        col=orange if i==13 else teal if i in [1,2,4,9,11,12] else ink
        point(b,p,col,17 if i in (11,13) else 12)
        label(b,*(p+offsets[i]),{11:r'$q_{11}=e$',13:r'$q_{13}=f$'}.get(i,str(i)),col,9 if i in [11,13] else 7)
    finish(fig,'example')

def section():
    # Polygon centroid from the signed triangle formula.
    v=np.array([[-2.22,.86],[-.83,-1.0],[.36,-1.17],[1.75,-.58],[1.75,.39],[.21,1.18]])
    w=np.roll(v,-1,axis=0)
    det=v[:,0]*w[:,1]-v[:,1]*w[:,0]
    cen=(det@(v+w))/(3*sum(det))
    v=v-cen
    v[:,0]/=max(v[:,0])
    v[:,1]*=.86
    def clip(P,k,s=1,cut=0):
        r=[]
        for a,b in zip(P,np.roll(P,-1,axis=0)):
            if s*(a[k]-cut)>=0:r.append(a)
            if (a[k]-cut)*(b[k]-cut)<0:
                r.append(a+(b-a)*(cut-a[k])/(b[k]-a[k]))
        return np.array(r)
    def intercepts(k):
        h=clip(v,k)
        return sorted(a[1-k] for a in h if abs(a[k])<1.e-10)
    A=-intercepts(1)[0]
    Z=intercepts(0)
    fig=plt.figure(figsize=(6.24,2.78))
    a=fig.add_axes([0,.04,.533,.91])
    canvas(a,(-1.67,1.345),(-1.23,1.26))
    for t,s in enumerate([1,-1]):
        vv=clip(v,1,s)
        tail=clip(vv,0,-1,-A)
        light,deep=[(ice,teal),(blue,ink)][t]
        a.add_patch(Polygon(vv,fc=light,ec='none'))
        if len(tail)>2:
            a.add_patch(Polygon(tail,fc=cream,ec=orange,lw=.6))
        height=Z[1-t]
        p=vv/[1,height]
        b=fig.add_axes([.559,.517-.511*t,.439,.48])
        canvas(b,(-1.65,1.355),(-.24,1.265))
        b.add_patch(Polygon(p,fc=light,ec=deep,lw=1.1))
        if len(tail)>2:
            b.add_patch(Polygon(tail/[1,height],fc=cream,ec=orange,lw=.8))
        arrow(b,(-1.43,0),(1.30,0),quiet)
        arrow(b,(0,-.075),(0,1.247),quiet)
        for q in ((-A,0),(0,1),(1,0)):point(b,q,ink,10)
        label(b,.115,1.18,r'$u$',quiet,9)
        label(b,1.24,-.114,r'$x$',quiet,9)
        label(b,-A,-.153,r'$-A$',ink,9)
        label(b,1,-.147,r'$1$',ink,9)
        label(b,-.115,1.115,r'$1$',ink,9)
        label(b,-.39,.403,[r'$K_+$',r'$K_-$'][t],deep,11)
        label(b,.52,.326,[r'$z/Z_+$',r'$-z/Z_-$'][t],deep,8)
    a.add_patch(Polygon(v,fc='none',ec=ink,lw=1.1))
    line(a,(1,-1.07),(1,1.06),orange,.86,'--')
    label(a,.995,1.155,r'$x=1$',orange,9)
    arrow(a,(-1.53,0),(1.304,0),quiet)
    arrow(a,(0,-1.12),(0,1.19),quiet)
    for q in ((-A,0),(1,0),(0,0),(0,Z[0]),(0,Z[1])):point(a,q,ink,11)
    label(a,-A-.125,-.12,r'$-A$')
    label(a,1.085,-.129,r'$1$')
    label(a,1.285,-.104,r'$x$',quiet,9)
    label(a,.092,1.155,r'$z$',quiet,9)
    label(a,-.139,Z[1]+.086,r'$Z_+$')
    label(a,-.192,Z[0]-.119,r'$-Z_-$')
    label(a,-.099,-.11,r'$0$',quiet,9)
    label(a,-.556,.427,r'$L$',teal,13)
    finish(fig,'section')


if __name__ == '__main__':
    upper_view()
    turn()
    section()
