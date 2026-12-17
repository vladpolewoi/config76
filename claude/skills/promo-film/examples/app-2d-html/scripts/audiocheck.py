import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import soundfile_shim as sf
A = os.path.join(os.path.dirname(__file__), '..', 'audio')
st = {b: sf.read(f'{A}/stem_{b}.wav')[0] for b in ['pad','pluck','bass','kick','hat','clap','sfx','bell']}
SR = 48000
mus = sum(st[b] for b in ['pad','pluck','bass','kick','hat','clap']); fx = st['sfx'] + st['bell']
def win(x, t, d=.25):
    a = int(t*SR); s = x[a:a+int(d*SR)]; return 20*np.log10(np.sqrt(np.mean(s**2))+1e-9)
for name, t in [('stamp',1.0),('riser end',3.75),('bell 4.0',4.0),('whoosh 7',6.75),('tick 7.75',7.75),('typing 9.0',9.0),('done',10.125),('gate',12.5),('settle',15.75),('outro',19.0),('whoosh 15',14.75)]:
    print(f'{name:11s} music {win(mus,t):6.1f}  fx {win(fx,t):6.1f}  diff {win(fx,t)-win(mus,t):5.1f}')
for b in st:
    s = st[b]; print(b, 'peak', round(20*np.log10(np.abs(s).max()+1e-9),1))
