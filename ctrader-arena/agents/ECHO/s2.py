from lib import *; from fam import *
rows=[]
def rec(tag,sid,od):
    s=stats(run(sid,od)); rows.append((tag,s))
for sid in (41,2518):
    nm=SPEC[sid]['name'][:4]; a=bars(sid).atr.median()
    # tight-stop ORB
    for (tz,r0,r1,e1,xh) in [("L",0,8,11,16),("L",0,7,10,16),("L",0,7,10,20),("L",3,8,11,17),("N",0,8,11,16)]:
        for slmax in (1.0,1.5,2.0,3.0):
            for tpm in (0,2,3):
                for tr in (0,1.0):
                    rec(f"{nm} ORB {tz}{r0}-{r1} e{e1} x{xh} slmax{slmax}ATR tp{tpm} tr{tr}",sid,orb(sid,tz,r0,r1,e1,xh,slm=1.0,slmin=0.75*a,slmax=slmax*a,tpm=tpm,trail=tr))
    # intraday Donchian
    for (tz,s0,s1,xh) in [("L",7,16,20),("L",7,12,16),("N",8,15,16.5),("N",9.5,15,16),("L",1,20,21)]:
        for n in (16,32,64):
            for k in (1.0,1.5,2.5):
                for tpm,tr in ((0,0),(2,0),(0,2.0),(3,0)):
                    rec(f"{nm} DON {tz}{s0}-{s1} x{xh} n{n} k{k} tp{tpm} tr{tr}",sid,donch(sid,tz,s0,s1,xh,n=n,k=k,tpm=tpm,trail=tr))
import pickle; pickle.dump(rows,open('/tmp/claude-0/s/941906715912/scratchpad/s2.pkl','wb'))
print(len(rows),'configs')
good=[(t,s) for t,s in rows if s['n_is']>=30 and s['pf_is']>=1.3 and s['net_is']>0]
good.sort(key=lambda x:-x[1]['net_is']/max(10,x[1]['dd']))
for t,s in good[:45]: print(f"{t:48s}| {fmt(s)}")
