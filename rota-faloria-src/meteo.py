# Writes rota-faloria/meteo.json from ARPAV open data (CC BY 4.0):
#  "now"  = measured at the Faloria station (2235 m), not validated
#  "days" = ARPAV "Dolomiti Meteo" forecast for the Dolomites at 2000 m
# Run by .github/workflows/meteo-faloria.yml.
import json,os,re,html,urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime,date,timedelta,timezone
from zoneinfo import ZoneInfo
ROME=ZoneInfo('Europe/Rome')
SOLAR=timezone(timedelta(hours=1))  # station timestamps are solar time, no summer time
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rota-faloria','meteo.json')
STATION='https://meteo.arpa.veneto.it/meteo/dati_meteo/xml/0047.xml'
BULLETIN='https://meteo.arpa.veneto.it/meteo/bollettini/it/xml/bollettino_utenti.xml'
MONTHS='gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()

def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'turni-faloria/1.0 hello@franco.solutions'})
    return ET.fromstring(urllib.request.urlopen(req,timeout=60).read())

def iso(text,today):
    m=re.search(r'(\d{1,2})\s+('+'|'.join(MONTHS)+')',text)
    if not m: return None
    opts=[date(y,MONTHS.index(m[2])+1,int(m[1])) for y in (today.year-1,today.year,today.year+1)]
    return str(min(opts,key=lambda d:abs((d-today).days)))

def station(root):
    series={}
    for s in root.iter('SENSORE'):
        vals={}
        for d in s.findall('DATI'):
            try: v=float(d.findtext('VM'))
            except (TypeError,ValueError): continue
            if v>-100: vals[datetime.strptime(d.get('ISTANTE'),'%Y%m%d%H%M').replace(tzinfo=SOLAR)]=v
        series[s.findtext('TYPE')]=vals
    t=series.get('TEMP') or {}
    if not t: return None
    at=max(t); wind=(series.get('VVENTO') or {}).get(at)
    def last(n): return (series.get(n) or {}).get(at)
    today=datetime.now(ROME).date()
    def todays(n): return [v for k,v in (series.get(n) or {}).items() if k.astimezone(ROME).date()==today]
    out={'t':t[at],'wind':None if wind is None else round(wind*3.6),'at':at.astimezone(ROME).isoformat(timespec='minutes'),
         'dir':last('DVENTO'),'hum':last('UMID')}
    if todays('TEMP'): out['tmin'],out['tmax']=min(todays('TEMP')),max(todays('TEMP'))
    if todays('VVENTO'): out['wmax']=round(max(todays('VVENTO'))*3.6)
    if todays('PREC'): out['rain']=round(sum(todays('PREC')),1)
    return out

def plain(text):
    t=re.sub(r'<br\s*/?>','\n',text or '',flags=re.I)
    t=html.unescape(re.sub(r'<[^>]+>','',t))
    lines=[' '.join(x.split()) for x in t.split('\n')]
    return [x for x in lines if x and not re.fullmatch(r'([A-Z]\.){1,4}',x)]

def bulletin(root,today):
    bul=next(b for b in root.iter('bollettino') if b.get('bollettinoid')=='DM')
    zero={iso(p.get('data',''),today):(p.text or '').strip() for p in bul.iter('previsione') if p.get('data')}
    days=[]
    for g in bul.findall('giorno'):
        k=iso(g.get('data',''),today)
        if k and k>=str(today): days.append({'k':k,'text':plain(g.findtext('text')),'zero':zero.get(k)})
    return {'general':plain(bul.findtext('evoluzionegenerale')),'warning':plain(bul.findtext('avviso'))+plain(bul.findtext('fenomeniparticolari')),'days':days}

def sky_of(text):
    t=text.lower()
    if 'nebbia' in t: return 'fog'
    if 'molto nuvoloso' in t or 'coperto' in t: return 'cloudy'
    if any(x in t for x in ('parzialmente','irregolarmente','schiarite','variabile','aumento')): return 'partly'
    if 'sereno' in t or 'soleggiato' in t: return 'sun'
    return 'cloudy' if 'nuvolos' in t else None

def forecast(root,today):
    days={}
    zone=next(m for m in root.iter('meteogramma') if m.get('zoneid')=='1')  # Dolomiti Nord-Est, Cortina
    rank={None:-1,'sun':0,'partly':1,'cloudy':2,'fog':2}
    for sc in zone:
        k=iso(sc.get('data',''),today)
        if not k: continue
        v={p.get('title'):p.get('value') or '' for p in sc}
        d=days.setdefault(k,{'sky':None,'prob':0,'snow':False})
        s=sky_of(v.get('Cielo',''))
        if rank[s]>rank[d['sky']]: d['sky']=s
        p=re.sub(r'\D','',v.get("Probabilita' precipitazione",''))
        d['prob']=max(d['prob'],int(p or 0))
        d['snow']=d['snow'] or bool(v.get('Quota neve'))
    bul=next(b for b in root.iter('bollettino') if b.get('bollettinoid')=='DM')
    for g in bul.findall('giorno'):
        k=iso(g.get('data',''),today)
        if not k: continue
        txt=html.unescape(re.sub(r'<[^>]+>',' ',g.findtext('text') or ''))
        d=days.setdefault(k,{'sky':None,'prob':0,'snow':False})
        m=re.search(r'Dolomiti\s*-\s*a 2000 m:\s*(?:min\s*(-?\d+))?\s*(?:max\s*(-?\d+))?',txt)
        if m:
            if m[1]: d['min']=int(m[1])
            if m[2]: d['max']=int(m[2])
        w=re.search(r'(\d+)\s*-\s*(\d+)\s*km/h a 2000 m',txt)
        if w: d['wind']=w[1]+'-'+w[2]
    for d in days.values():
        if d['prob']>=50: d['sky']='snow' if d['snow'] else 'rain'
        del d['snow']
    issued=re.sub(r'^Bollettino del\s*','',bul.get('title',''))
    return {k:v for k,v in sorted(days.items()) if k>=str(today)},issued

if __name__=='__main__':
    try: out=json.load(open(OUT))
    except (OSError,ValueError): out={}
    out.pop('hours',None)
    if out.get('source')!='ARPAV': out={'source':'ARPAV'}
    today=datetime.now(ROME).date(); ok=False
    try: out['now']=station(fetch(STATION)); ok=True
    except Exception as e: print('station:',e)
    try:
        root=fetch(BULLETIN)
        out['days'],out['issued']=forecast(root,today); out['bulletin']=bulletin(root,today); ok=True
    except Exception as e: print('bulletin:',e)
    if not ok: raise SystemExit('no ARPAV data')
    out['updated']=datetime.now(timezone.utc).isoformat(timespec='minutes')
    json.dump(out,open(OUT,'w'),separators=(',',':'),ensure_ascii=False)
