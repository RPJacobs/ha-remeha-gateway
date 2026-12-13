from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"custom_components/remeha_gateway"))
from metrics import aggregate
a,b=aggregate([(-1,'flame','off'),(-1,'mode','3'),(-1,'gas','9'),(5,'ret','40'),(5,'flow','50'),(10,'flame','on'),(90,'ret','36'),(120,'flame','off'),(122,'flame','on'),(130,'flame','unavailable'),(150,'flame','on'),(155,'flame','off'),(170,'gas','9.14')],[0,100,200])
assert a['starts']==2 and a['short']==1 and a['avg']==1.83 and a['gas']==.14 and a['cover']==90
assert b[0]['starts']==1 and b[1]['starts']==1 and b[0]['avg']==None
assert aggregate([], [0,1])[0]['starts']==None
a,b=aggregate([(-4,'flame','on'),(-2,'mode','4'),(1,'flame','off'),(2,'flame','on'),(182,'flame','off')],[0,200])
assert a['starts']==1 and a['avg']==3 and a['short']==0 and a['cv']==0
print(a)
