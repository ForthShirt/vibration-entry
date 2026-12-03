import os,json,math
I=os.environ.get('MAKEFUN_INPUT_DIR','/input');O=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
def analyze(ts,vs):
    n=len(ts)
    if n<15:return("insufficient_data",None)
    span=ts[-1]-ts[0]
    if span<14:return("insufficient_data",None)
    floor=min(vs);max_v=max(vs)
    if max_v<=floor*1.5:return("no_change",None)
    # spike_recovery: sharp peak then values come back down
    max_idx=vs.index(max_v)
    if 0<max_idx<n-1 and max_v>floor*3:
        post=vs[max_idx+1:]
        if post and max(post)<max_v*0.5:
            return("spike_recovery",ts[max_idx])
    # step_stable: abrupt jump then stays elevated
    best_i=None;best_score=0
    for i in range(2,n-2):
        pre=vs[:i];post=vs[i:]
        pa=sum(pre)/len(pre);po=sum(post)/len(post)
        if pa>0 and po>pa*1.8 and po>max_v*0.6:
            score=(po/pa)*(len(post)/n)
            if score>best_score:best_score=score;best_i=i
    if best_i is not None:
        return("step_stable",ts[best_i])
    # sustained_rise: consistent upward trend
    n4=max(1,n//4)
    first_avg=sum(vs[:n4])/n4;last_avg=sum(vs[-n4:])/n4
    if first_avg>0 and last_avg>first_avg*2.5:
        return("sustained_rise",ts[0])
    return("no_change",None)
for f in sorted(os.listdir(I)):
    if not f.endswith('.in'):continue
    data=json.load(open(os.path.join(I,f)))
    ts=data['timestamps'];vs=data['values']
    label,onset=analyze(ts,vs)
    out={"label":label,"onset_time":onset}
    os.makedirs(O,exist_ok=True)
    with open(os.path.join(O,f.replace('.in','.out')),'w') as fh:
        fh.write(json.dumps(out))
print('done')
