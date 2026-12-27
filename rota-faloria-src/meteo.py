# Writes rota-faloria/meteo.json: daily min/max and max wind at the Faloria upper station, 2123 m (source: MET Norway, CC BY 4.0).
# Run by .github/workflows/meteo-faloria.yml. Past hours of today are kept, so min/max cover the whole day.
import json,os,urllib.request
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
ROME=ZoneInfo('Europe/Rome')
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rota-faloria','meteo.json')
URL='https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=46.5323&lon=12.1730&altitude=2123'
req=urllib.request.Request(URL,headers={'User-Agent':'turni-faloria/1.0 hello@franco.solutions'})
series=json.load(urllib.request.urlopen(req,timeout=30))['properties']['timeseries']
try: hours=json.load(open(OUT))['hours']
except (OSError,ValueError,KeyError): hours={}
# hours: [temperature C, wind m/s]; older plain numbers were for another point, so drop them
hours={k:v for k,v in hours.items() if isinstance(v,list)}
for p in series:
    t=datetime.fromisoformat(p['time'].replace('Z','+00:00')).astimezone(ROME)
    d=p['data']['instant']['details']
    hours[t.strftime('%Y-%m-%dT%H')]=[d['air_temperature'],d['wind_speed']]
today=datetime.now(ROME).strftime('%Y-%m-%d')
hours={k:v for k,v in sorted(hours.items()) if k[:10]>=today}
days={}
for k,(v,w) in hours.items():
    kmh=round(w*3.6,1)
    d=days.setdefault(k[:10],{'min':v,'max':v,'wind':kmh}); d['min']=min(d['min'],v); d['max']=max(d['max'],v); d['wind']=max(d['wind'],kmh)
json.dump({'updated':datetime.now(timezone.utc).isoformat(timespec='minutes'),'days':days,'hours':hours},open(OUT,'w'),separators=(',',':'))
