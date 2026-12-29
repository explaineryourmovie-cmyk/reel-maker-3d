from hair import *
def beard(p,n):
    z=p[:,2]; y=p[:,1]
    lo=ss(-z,-1.655,-1.60)*ss(z,1.528,1.55)*ss(-y,.02,.07); mouth=np.exp(-((p[:,0]/.034)**2+((z-1.606)/.011)**2)**2)*(y<-.13)
    return np.clip(lo*(1-mouth),0,1)*.9
def stubble(P): fuzz(P,26000,beard,.0008,.000022,plain('stub',(.10,.062,.042),.7))
