import pandas as pd, json
from pathlib import Path
src=Path('../ipl_parsed/ipl_parsed')
m=pd.read_csv(src/'matches.csv'); m['year']=pd.to_datetime(m.date).dt.year
valid=m.result.isna() & m.winner.notna() & m.toss_winner.notna() & m.team1.notna() & m.team2.notna() & m.team1.ne(m.team2)
valid=valid & (m.winner.eq(m.team1)|m.winner.eq(m.team2)) & (m.toss_winner.eq(m.team1)|m.toss_winner.eq(m.team2))
m=m[valid].copy()
d=pd.read_csv(src/'deliveries.csv',low_memory=False); d=d[d.super_over.astype(str).str.lower().eq('false')].copy(); dates=pd.read_csv(src/'matches.csv',usecols=['match_id','date']); dates['year']=pd.to_datetime(dates.date).dt.year; d=d.merge(dates[['match_id','year']],on='match_id',validate='many_to_one')
d['f']=(d.wides==0).astype(int); d['l']=((d.wides==0)&(d.noballs==0)).astype(int); d['dot']=((d.l==1)&(d.total_runs==0)).astype(int); d['br']=d.batter_runs+d.wides+d.noballs; d['w']=(d.player_out.eq(d.batter)&d.wicket_kind.isin(['caught','caught and bowled','bowled','lbw','stumped','hit wicket'])).astype(int)
p=d.groupby(['year','batter','bowler'],dropna=True).agg(f=('f','sum'),l=('l','sum'),r=('batter_runs','sum'),br=('br','sum'),dot=('dot','sum'),w=('w','sum'),m=('match_id','nunique')).reset_index()
a=d[['match_id','innings','year','batter','non_striker']].copy(); a['i']=range(len(a)); x=a[['match_id','innings','year','i','batter']].rename(columns={'batter':'player'}); y=a[['match_id','innings','year','i','non_striker']].rename(columns={'non_striker':'player'}); x=pd.concat([x,y]).dropna().sort_values(['match_id','innings','i'],kind='stable').drop_duplicates(['match_id','innings','player']); x['pos']=x.groupby(['match_id','innings']).cumcount()+1
positions=x.groupby(['year','player','pos']).size().reset_index(name='n')
annual=d.groupby('year').agg(l=('l','sum'),runs=('total_runs','sum'),dots=('dot','sum'),w=('w','sum')).reset_index()
matchcols=['year','team1','team2','venue','toss_winner','toss_decision','winner']
def records(df): return json.loads(df.to_json(orient='records'))
data={'matches':records(m[matchcols]),'pairs':records(p),'positions':records(positions),'annual':records(annual)}
Path('data.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
print('matches',len(m),'pairs',len(p),'bytes',Path('data.json').stat().st_size)
