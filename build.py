#!/usr/bin/env python3
"""Generate the static pages from data.json. No dependencies: `python3 build.py`."""
import json
import re
from pathlib import Path
from html import escape as e

ROOT = Path(__file__).parent
D = json.loads((ROOT / "data.json").read_text())
TABS = [("", "Overview"), ("research/", "Research"), ("experience/", "Experience"),
        ("travels/", "Travels"), ("everything/", "Everything")]
DESC = D["intro"].split(". ")[0] + "."

MAPLIBRE_CSS = ('<link rel="stylesheet" href="https://unpkg.com/maplibre-gl@5.24.2/dist/maplibre-gl.css" '
                'integrity="sha384-uTttxo/aOKbdE5RlD/SPzSDoDmNvGlUYPjONi2MN/b7c9HPSvW07OIuyP7uL6jxK" crossorigin="anonymous">')
MAPLIBRE_JS = ('<script src="https://unpkg.com/maplibre-gl@5.24.2/dist/maplibre-gl.js" '
               'integrity="sha384-X6kbdejl82fAIaiA17OIV7LfhWyT6rQvwuUjE6h1+vcrMM+DMjVkzy6lgHDrNksF" crossorigin="anonymous"></script>')


def page(slug, title, body, extra_head="", extra_tail=""):
    up = "../" * slug.count("/")
    tabs = "".join(f'<a href="{up}{s}"{" aria-current=page" if s == slug else ""}>{n}</a>' for s, n in TABS)
    full = f"{title} · {D['name']}" if slug else D["name"]
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{e(DESC)}">
  <meta name="author" content="{e(D['name'])}">
  <title>{e(full)}</title>
  <link rel="canonical" href="https://kaviru2.github.io/{slug}">
  <link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
  <meta property="og:title" content="{e(full)}">
  <meta property="og:description" content="{e(DESC)}">
  <meta property="og:url" content="https://kaviru2.github.io/{slug}">
  <meta property="og:type" content="profile">
  <meta property="og:image" content="https://kaviru2.github.io/og.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{e(D['name'])}: AI agents that can clean up after themselves">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preload" href="{up}fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{up}styles.css">{extra_head}
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="bar">
    <a class="who" href="{up}">{e(D['name']) if slug else ''}</a>
    <nav aria-label="Sections">{tabs}</nav>
  </header>
  <div class="wrap"><main id="main">
{body}
  </main></div>
  <footer><span>Updated {e(D['updated'])} · Colombo</span><span><a href="https://github.com/kaviru2/kaviru2.github.io">Source</a></span></footer>{extra_tail}
</body>
</html>
"""
    out = ROOT / slug / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)


def year(p):
    ys = re.findall(r"20\d\d", p["venue"])
    return max(ys) if ys else ""


def authors(p):
    return ", ".join(f"<b>{e(a)}</b>" if a == D["name"] else e(a) for a in p["authors"])


def ext(links):
    return "".join(f'<a href="{e(u)}">{e(k)}</a>' for k, u in links.items())


def cv_buttons(up, first_alt=False):
    out = []
    for i, c in enumerate(D["cv"]):
        cls = "btn" if (i == 0 and not first_alt) else "btn alt"
        out.append(f'<a class="{cls}" href="{up}{e(c["file"])}" download>{e(c["label"])} (PDF)</a>')
    return "".join(out)


def map_script(trips, el, interactive, link=None):
    """MapLibre + OpenFreeMap, English labels, clustered points."""
    return f"""
  {MAPLIBRE_JS}
  <script>
  (()=>{{
  const TRIPS={json.dumps(trips)}, INTERACTIVE={str(interactive).lower()};
  const feats=[];TRIPS.forEach((t,i)=>t.places.forEach(p=>feats.push({{type:'Feature',geometry:{{type:'Point',coordinates:[p.lng,p.lat]}},properties:{{name:p.name,trip:i,title:t.title,when:t.when,note:p.note||''}}}})));
  const bounds=fs=>{{const b=new maplibregl.LngLatBounds();fs.forEach(f=>b.extend(f.geometry.coordinates));return b;}};
  const map=new maplibregl.Map({{container:'{el}',style:'https://tiles.openfreemap.org/styles/positron',bounds:bounds(feats),fitBoundsOptions:{{padding:INTERACTIVE?50:28}},interactive:INTERACTIVE,dragRotate:false,pitchWithRotate:false,attributionControl:{{compact:true}}}});
  if(INTERACTIVE){{map.touchZoomRotate.disableRotation();map.addControl(new maplibregl.NavigationControl({{showCompass:false}}),'top-right');map.addControl(new maplibregl.FullscreenControl(),'top-right');}}
  map.on('load',()=>{{
    map.getStyle().layers.forEach(l=>{{if(l.layout&&l.layout['text-field'])map.setLayoutProperty(l.id,'text-field',['coalesce',['get','name:en'],['get','name_en'],['get','name']]);}});
    map.addSource('pl',{{type:'geojson',data:{{type:'FeatureCollection',features:feats}},cluster:true,clusterRadius:34,clusterMaxZoom:7}});
    map.addLayer({{id:'cl',type:'circle',source:'pl',filter:['has','point_count'],paint:{{'circle-color':'#2f5d50','circle-radius':['step',['get','point_count'],12,5,16,15,21],'circle-stroke-color':'#fdfcf8','circle-stroke-width':2}}}});
    map.addLayer({{id:'cn',type:'symbol',source:'pl',filter:['has','point_count'],layout:{{'text-field':['get','point_count_abbreviated'],'text-size':12,'text-font':['Noto Sans Bold']}},paint:{{'text-color':'#fff'}}}});
    map.addLayer({{id:'pt',type:'circle',source:'pl',filter:['!',['has','point_count']],paint:{{'circle-color':'#a8701c','circle-radius':5.5,'circle-stroke-color':'#fff','circle-stroke-width':2}}}});
    map.addLayer({{id:'lb',type:'symbol',source:'pl',filter:['!',['has','point_count']],minzoom:7,layout:{{'text-field':['get','name'],'text-size':12,'text-offset':[0,1],'text-anchor':'top','text-optional':true,'text-font':['Noto Sans Regular']}},paint:{{'text-color':'#5c3d0e','text-halo-color':'#fff','text-halo-width':1.5}}}});
    if(!INTERACTIVE) return;
    map.on('click','cl',async ev=>{{const f=ev.features[0];const z=await map.getSource('pl').getClusterExpansionZoom(f.properties.cluster_id);map.easeTo({{center:f.geometry.coordinates,zoom:z+0.5}});}});
    map.on('click','pt',ev=>{{const p=ev.features[0].properties;const d=document.createElement('div');const b=document.createElement('b');b.textContent=p.name;d.append(b,document.createElement('br'),p.title+' · '+p.when);if(p.note){{d.append(document.createElement('br'),p.note);}}new maplibregl.Popup({{offset:10}}).setLngLat(ev.features[0].geometry.coordinates).setDOMContent(d).addTo(map);}});
    ['cl','pt'].forEach(id=>{{map.on('mouseenter',id,()=>map.getCanvas().style.cursor='pointer');map.on('mouseleave',id,()=>map.getCanvas().style.cursor='');}});
  }});
  document.querySelectorAll('[data-focus]').forEach(a=>a.addEventListener('click',ev=>{{ev.preventDefault();map.fitBounds(bounds(feats.filter(f=>f.properties.trip==+a.dataset.focus)),{{padding:60,maxZoom:10}});document.getElementById('{el}').scrollIntoView({{behavior:'smooth',block:'center'}});}}));
  window.tripMap=map;
  }})();
  </script>"""


pubs = D["publications"]
trips = D["travels"]
places = [p for t in trips for p in t["places"]]
countries = sorted({p["country"] for p in places})
photos = D.get("photos") or []
links_html = "".join(f'<a href="{e(u)}">{e(k)}</a>' for k, u in D["links"].items())

# ---------- Overview ----------
if len(photos) >= 3:
    right = '<div class="collage">' + "".join(
        f'<figure class="print"><img src="{e(g["src"].replace("photos/", "photos/thumb/"))}" alt="{e(g["alt"])}"><figcaption class="cap">{e(g["caption"])}</figcaption></figure>'
        for g in photos[:3]) + "</div>"
    ov_head, ov_tail = "", ""
else:
    right = (f'<a class="print" href="travels/" aria-label="Open the travel map"><div id="minimap"></div>'
             f'<div class="cap">{len(countries)} countries, {len(places)} places so far</div></a>')
    ov_head, ov_tail = "\n  " + MAPLIBRE_CSS, map_script(trips, "minimap", False)

news = "".join(f'<li><div class="d">{e(n["when"])}</div>{n["html"]}</li>' for n in D["news"][:5])
selected = "".join(
    f'<li><div class="t"><a href="{e(next(iter(p["links"].values()), "research/"))}">{e(p["title"])}</a></div>'
    f'<div class="m"><span class="venue">{e(p["label"])}</span> · {authors(p)}</div></li>'
    for p in pubs if p.get("selected"))
overview = f"""
    <section class="hero" style="margin:0">
      <div>
        <h1>{e(D['name'])}</h1>
        <p class="intro">{e(D['intro'])}</p>
        {''.join(f'<p>{x}</p>' for x in D['about'])}
        <p class="hand">Right now: {e(D['now'])}</p>
        <div class="actions">{cv_buttons('')}</div>
        <div class="links">{links_html}</div>
      </div>
      {right}
    </section>
    <section class="cols">
      <div><h2>Lately</h2><ul class="list" style="margin-top:14px">{news}</ul></div>
      <div><h2>Papers to start with</h2><ul class="list" style="margin-top:14px">{selected}</ul>
        <a class="more" href="research/">All papers and preprints</a></div>
    </section>
"""
page("", "Overview", overview, extra_head=ov_head, extra_tail=ov_tail)

# ---------- Research ----------
topics = sorted({t for p in pubs for t in p["topics"]})
btns = '<button type="button" aria-pressed="true" data-f="all">All</button>' + "".join(
    f'<button type="button" aria-pressed="false" data-f="{t}">{e(D["topic_names"][t])}</button>' for t in topics)


def pub_row(p):
    return (f'<li data-topic="{" ".join(p["topics"])}"><div class="yr">{year(p)}</div><div>'
            f'<div class="t">{e(p["title"])}</div><div class="m">{authors(p)}</div>'
            f'<div class="m"><span class="venue">{e(p["venue"])}</span></div><div class="ext">{ext(p["links"])}</div></div></li>')


research = f"""
    <div class="page-head"><h1>Research</h1><p>{e(D['research_intro'])}</p></div>
    <div class="topics">{''.join(f'<div><h3>{e(D["topic_names"][t])}</h3><p>{e(D["topic_blurbs"][t])}</p></div>' for t in topics)}</div>
    <section>
      <h2>Papers</h2>
      <div class="filter" role="group" aria-label="Filter by topic" style="margin-top:12px">{btns}</div>
      <div class="group-title">Peer-reviewed</div>
      <ul class="list pubs" data-list>{''.join(pub_row(p) for p in pubs if p['kind'] == 'peer')}</ul>
      <div class="group-title">Preprints and reports</div>
      <ul class="list pubs" data-list>{''.join(pub_row(p) for p in pubs if p['kind'] != 'peer')}</ul>
    </section>
"""
filter_js = """
  <script>
  document.querySelectorAll('.filter button').forEach(b=>b.addEventListener('click',()=>{
    document.querySelectorAll('.filter button').forEach(x=>x.setAttribute('aria-pressed',x===b));
    const f=b.dataset.f;
    document.querySelectorAll('[data-list] li').forEach(li=>{li.hidden=!(f==='all'||li.dataset.topic.split(' ').includes(f));});
  }));
  </script>"""
page("research/", "Research", research, extra_tail=filter_js)


# ---------- Experience ----------
def timeline(items):
    return '<ul class="list timeline">' + "".join(
        f'<li><div class="d">{e(it["when"])}</div><div><span class="org">{e(it["org"])}</span>'
        + (f', {e(it["place"])}' if it.get("place") else "")
        + f'<div class="role">{e(it["role"])}</div><div class="m">{e(it["text"])}</div></div></li>' for it in items) + "</ul>"


experience = f"""
    <div class="page-head"><h1>Experience</h1><p>Research and engineering work, study, and the communities I've helped run.</p>
      <div class="actions">{cv_buttons('../')}</div>
      <p style="font-size:14px;color:var(--soft);margin-top:10px">The research CV leads with papers; the general CV leads with engineering work. Both updated {e(D['cv_updated'])}.</p>
    </div>
    <section><h2>Work</h2><div style="margin-top:14px">{timeline(D['experience'])}</div></section>
    <section><h2>Education</h2><div style="margin-top:14px">{timeline(D['education'])}</div></section>
    <section><h2>Service and awards</h2><ul class="plain" style="margin-top:14px">{''.join(f'<li>{e(s)}</li>' for s in D['service'])}</ul></section>
"""
page("experience/", "Experience", experience)

# ---------- Travels ----------
counts = [sum(1 for g in photos if g.get("trip") == i) for i in range(len(trips))]
trip_html = "".join(
    f'<div class="trip"><h3>{e(t["title"])}</h3><div class="when">{e(t["when"])}</div><p>{e(t["story"])}</p>'
    f'<div class="places">{e(", ".join(p["name"] for p in t["places"]))}</div>'
    f'<a class="more" href="#map" data-focus="{i}">Show on the map</a>'
    + (f'<a class="more" href="#photos" data-show="{i}">See {counts[i]} photos</a>' if counts[i] else '')
    + '</div>'
    for i, t in enumerate(trips))
def fig(g):
    w, h = g["w"], g["h"]
    cap, place = g["caption"].rsplit(". ", 1) if ". " in g["caption"] else (g["caption"], "")
    return (f'<figure class="print" data-trip="{g.get("trip", "")}"><a href="../{e(g["src"])}" class="zoom">'
            f'<img loading="lazy" decoding="async" src="../{e(g["src"].replace("photos/", "photos/thumb/"))}" width="{w}" height="{h}" alt="{e(g["alt"])}"></a>'
            f'<figcaption class="cap">{e(cap)}<small>{e(place).replace("Sri Lanka", "Sri&nbsp;Lanka")}</small></figcaption></figure>')
gfilter = ('<div class="filter" role="group" aria-label="Filter photos by trip"><button type="button" aria-pressed="true" data-t="all">All</button>'
           + "".join(f'<button type="button" aria-pressed="false" data-t="{i}">{e(t["title"].split(":")[0] if i != 3 else "East coast loop")} ({counts[i]})</button>'
                     for i, t in enumerate(trips) if counts[i]) + '</div>')
gal = (gfilter + '<div class="gallery" style="margin-top:22px">' + "".join(fig(g) for g in photos) + "</div>"
       + '<dialog id="lb" aria-label="Photo"><img alt=""><p class="lbcap"></p>'
         '<button type="button" class="lbx" aria-label="Close">×</button>'
         '<button type="button" class="lbp" aria-label="Previous">‹</button><button type="button" class="lbn" aria-label="Next">›</button></dialog>'
       ) if photos else '<p class="waiting">Photos are on their way.</p>'
gallery_js = """
  <script>
  (()=>{
  const figs=[...document.querySelectorAll('.gallery figure')],btns=[...document.querySelectorAll('[aria-label="Filter photos by trip"] button')];
  const show=t=>{btns.forEach(b=>b.setAttribute('aria-pressed',b.dataset.t===String(t)));figs.forEach(f=>f.hidden=!(t==='all'||f.dataset.trip===String(t)));};
  btns.forEach(b=>b.addEventListener('click',()=>show(b.dataset.t)));
  document.querySelectorAll('[data-show]').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault();show(a.dataset.show);document.getElementById('photos').scrollIntoView({behavior:'smooth'});}));
  document.querySelectorAll('[data-focus]').forEach(a=>a.addEventListener('click',()=>show(a.dataset.focus)));
  const lb=document.getElementById('lb'),im=lb.querySelector('img'),cap=lb.querySelector('.lbcap');let cur=0;
  const vis=()=>figs.filter(f=>!f.hidden);
  const open=f=>{const v=vis();cur=v.indexOf(f);const a=f.querySelector('a'),i=f.querySelector('img');im.src=a.href;im.alt=i.alt;cap.textContent=f.querySelector('figcaption').textContent.replace(/([a-z.])([A-Z])/,'$1 · $2');if(!lb.open)lb.showModal();};
  const step=d=>{const v=vis();open(v[(cur+d+v.length)%v.length]);};
  figs.forEach(f=>f.querySelector('a').addEventListener('click',ev=>{ev.preventDefault();open(f);}));
  lb.querySelector('.lbx').onclick=()=>lb.close();lb.querySelector('.lbp').onclick=()=>step(-1);lb.querySelector('.lbn').onclick=()=>step(1);
  lb.addEventListener('click',ev=>{if(ev.target===lb)lb.close();});
  lb.addEventListener('keydown',ev=>{if(ev.key==='ArrowLeft')step(-1);if(ev.key==='ArrowRight')step(1);});
  let x0=null;lb.addEventListener('touchstart',ev=>x0=ev.touches[0].clientX,{passive:true});lb.addEventListener('touchend',ev=>{if(x0===null)return;const dx=ev.changedTouches[0].clientX-x0;if(Math.abs(dx)>50)step(dx<0?1:-1);x0=null;});
  })();
  </script>"""
travels = f"""
    <div class="page-head"><h1>Travels</h1><p>{e(D['travel_intro'])}</p>
      <p class="hand">{len(countries)} countries ({e(', '.join(countries))}), {len(places)} places so far.</p></div>
    <div id="map" role="region" aria-label="Map of places visited"></div>
    <div class="map-note"><span>Click a green number to open it up, or an orange dot for the place.</span><a href="#" id="reset">Show everything</a></div>
    <section><h2>Trips</h2><div class="trips" style="margin-top:14px">{trip_html}</div></section>
    <section id="photos"><h2>Photos</h2><div style="margin-top:14px">{gal}</div></section>
"""
reset_js = "\n  <script>document.getElementById('reset').addEventListener('click',ev=>{ev.preventDefault();const b=new maplibregl.LngLatBounds();" \
           + json.dumps([[p["lng"], p["lat"]] for p in places]) + ".forEach(c=>b.extend(c));tripMap.fitBounds(b,{padding:50});});</script>"
page("travels/", "Travels", travels, extra_head="\n  " + MAPLIBRE_CSS, extra_tail=map_script(trips, "map", True) + reset_js + gallery_js)

# ---------- Everything ----------
groups = [dict(group=g["group"], items=list(g["items"])) for g in D["everything"]]
groups[0]["items"] += [{"title": c["label"], "desc": "PDF, updated " + D["cv_updated"], "href": "../" + c["file"]} for c in D["cv"]]
index = "".join(
    f'<div><h2>{e(g["group"])}</h2><ul style="margin-top:12px">'
    + "".join(f'<li><a href="{e(c["href"])}">{e(c["title"])}</a><span>{e(c["desc"])}</span></li>' for c in g["items"])
    + "</ul></div>" for g in groups)
page("everything/", "Everything", f"""
    <div class="page-head"><h1>Everything</h1><p>Every page here, and the code, data and documents they point to.</p></div>
    <div class="index">{index}</div>
""")

urls = "".join(f"<url><loc>https://kaviru2.github.io/{s}</loc></url>" for s, _ in TABS)
(ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
print("built", [s or "/" for s, _ in TABS])
