"""Line-by-line Python port of the MATLAB solver, used to cross-check it and to
record every iteration (the MATLAB script prints only the final state)."""
import numpy as np
BUS=np.array([[1,1.060,0,0,0,0,0],[2,1.045,0,40,0,20,10],[2,1.030,0,30,0,20,15],
              [3,1.000,0,0,0,50,30],[3,1.000,0,0,0,60,40]],float)
LINE=np.array([[1,2,.02,.06,.030],[1,3,.08,.24,.025],[2,3,.06,.18,.020],[2,4,.06,.18,.020],
               [2,5,.04,.12,.015],[3,4,.01,.03,.010],[4,5,.08,.24,.025]],float)
SBASE,TOL=100.0,1e-6

def solve(p5=60.0,q5=40.0,maxit=50):
    bus=BUS.copy(); bus[4,5:7]=p5,q5
    n=5; t=bus[:,0]
    ang=[i for i in range(n) if t[i]!=1]; pq=[i for i in range(n) if t[i]==3]
    V=bus[:,1].copy(); d=np.radians(bus[:,2])
    Ps=(bus[:,3]-bus[:,5])/SBASE; Qs=(bus[:,4]-bus[:,6])/SBASE
    Y=np.zeros((n,n),complex)
    for i,j,r,x,b2 in LINE:
        i,j=int(i)-1,int(j)-1; y=1/(r+1j*x)
        Y[i,i]+=y+1j*b2; Y[j,j]+=y+1j*b2; Y[i,j]-=y; Y[j,i]-=y
    G,B=Y.real,Y.imag; hist=[]
    for it in range(1,maxit+1):
        Vc=V*np.exp(1j*d); S=Vc*np.conj(Y@Vc); P,Q=S.real,S.imag
        mm=np.r_[Ps[ang]-P[ang],Qs[pq]-Q[pq]]
        h=dict(it=it,V=V.copy(),d=np.degrees(d),P=P.copy(),Q=Q.copy(),mm=mm,max=np.abs(mm).max())
        hist.append(h)
        if h['max']<TOL: break
        na,nv=len(ang),len(pq); J=np.zeros((na+nv,na+nv))
        for a,i in enumerate(ang):
            for b,k in enumerate(ang):
                th=d[i]-d[k]
                J[a,b]=-Q[i]-B[i,i]*V[i]**2 if i==k else V[i]*V[k]*(G[i,k]*np.sin(th)-B[i,k]*np.cos(th))
            for b,k in enumerate(pq):
                th=d[i]-d[k]
                J[a,na+b]=P[i]/V[i]+G[i,i]*V[i] if i==k else V[i]*(G[i,k]*np.cos(th)+B[i,k]*np.sin(th))
        for a,i in enumerate(pq):
            for b,k in enumerate(ang):
                th=d[i]-d[k]
                J[na+a,b]=P[i]-G[i,i]*V[i]**2 if i==k else -V[i]*V[k]*(G[i,k]*np.cos(th)+B[i,k]*np.sin(th))
            for b,k in enumerate(pq):
                th=d[i]-d[k]
                J[na+a,na+b]=Q[i]/V[i]-B[i,i]*V[i] if i==k else V[i]*(G[i,k]*np.sin(th)-B[i,k]*np.cos(th))
        dx=np.linalg.solve(J,mm); h['J']=J; h['dx']=dx
        d[ang]+=dx[:na]; V[pq]+=dx[na:]
    Vc=V*np.exp(1j*d); lines=[]
    for i,j,r,x,b2 in LINE:
        i,j=int(i)-1,int(j)-1; y=1/(r+1j*x)
        sf=Vc[i]*np.conj((Vc[i]-Vc[j])*y+Vc[i]*1j*b2)*SBASE
        st=Vc[j]*np.conj((Vc[j]-Vc[i])*y+Vc[j]*1j*b2)*SBASE
        lines.append(dict(f=i+1,t=j+1,pf=sf.real,qf=sf.imag,pt=st.real,qt=st.imag,loss=(sf+st).real,qnet=(sf+st).imag))
    return dict(bus=bus,Y=Y,hist=hist,lines=lines,V=V,d=np.degrees(d),P=hist[-1]['P']*SBASE,Q=hist[-1]['Q']*SBASE,ang=ang,pq=pq)
