def fastppml(d,xs,iters=200,tol=1e-10):
    y=d.n.values.astype(float); X=d[xs].values.astype(float); off=np.log(d.parcels.values)
    ui=pd.factorize(d.unit)[0]; ti=pd.factorize(d.tq)[0]
    ysu=np.bincount(ui,y); yst=np.bincount(ti,y)
    keep=(ysu[ui]>0)&(yst[ti]>0); y,X,off,ui,ti=y[keep],X[keep],off[keep],pd.factorize(ui[keep])[0],pd.factorize(ti[keep])[0]
    ysu=np.bincount(ui,y); yst=np.bincount(ti,y)
    b=np.zeros(X.shape[1]); a=np.zeros(ui.max()+1); g=np.zeros(ti.max()+1)
    for it in range(iters):
        for _ in range(3):
            e=np.exp(off+X@b+g[ti]); a=np.log(ysu/np.bincount(ui,e))
            e=np.exp(off+X@b+a[ui]); g=np.log(yst/np.bincount(ti,e))
        mu=np.exp(off+X@b+a[ui]+g[ti])
        # Newton step on b with FE partialled (weighted demeaning approx)
        W=mu; Xd=X.copy()
        for _ in range(10):
            for idx in (ui,ti):
                sw=np.bincount(idx,W)
                for j in range(X.shape[1]): Xd[:,j]-= (np.bincount(idx,W*Xd[:,j])/sw)[idx]
        grad=Xd.T@(y-mu); H=(Xd*W[:,None]).T@Xd; step=np.linalg.solve(H,grad); b=b+step
        if np.max(np.abs(step))<tol: break
    return b
t=time.time(); print(fastppml(panel(S,UU),X3), time.time()-t)
t=time.time(); print(fastppml(panel(Sm,UU),X3), time.time()-t)