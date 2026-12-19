#!/usr/bin/env python3
"""Generate the static pages from data.json. No dependencies: `python3 build.py`."""
import json
from pathlib import Path
from html import escape as e

ROOT = Path(__file__).parent
D = json.loads((ROOT / "data.json").read_text())
TABS = [("", "Overview"), ("research/", "Research"), ("experience/", "Experience"),
        ("travels/", "Travels"), ("everything/", "Everything")]


def page(slug, title, body, extra_head="", extra_tail=""):
    depth = slug.count("/")
    up = "../" * depth
    tabs = "".join(
        f'<a href="{up}{s}"{" aria-current=page" if s == slug else ""}>{n}</a>' for s, n in TABS)
    full = f"{title} · {D['name']}" if slug else D["name"]
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{e(D['tagline'])}">
  <meta name="author" content="{e(D['name'])}">
  <title>{e(full)}</title>
  <link rel="canonical" href="https://kaviru2.github.io/{slug}">
  <link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
  <meta property="og:title" content="{e(full)}">
  <meta property="og:description" content="{e(D['tagline'])}">
  <meta property="og:url" content="https://kaviru2.github.io/{slug}">
  <meta property="og:type" content="profile">
  <link rel="stylesheet" href="{up}styles.css">{extra_head}
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="masthead"><div class="inner">
    <a class="brand" href="{up}">{e(D['name'])}<small>{e(D['role_short'])}</small></a>
    <nav class="tabs" aria-label="Sections">{tabs}</nav>
  </div></header>
  <div class="wrap">
    <main id="main">
{body}
    </main>
    <footer><span>Last updated {e(D['updated'])}</span><span>Plain HTML, no trackers. <a href="https://github.com/kaviru2/kaviru2.github.io">Source</a></span></footer>
  </div>{extra_tail}
</body>
</html>
"""
    out = ROOT / slug / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)


def pub_li(p):
    authors = ", ".join(f"<strong>{e(a)}</strong>" if a == D["name"] else e(a) for a in p["authors"])
    links = "".join(f'<a href="{e(u)}">{e(k)}</a>' for k, u in p["links"].items())
    return (f'<li data-kind="{p["kind"]}" data-topic="{" ".join(p["topics"])}">'
            f'<span class="tag">{e(p["label"])}</span><span class="title">{e(p["title"])}</span><br>'
            f'<span class="authors">{authors}</span><br><em>{e(p["venue"])}</em> '
            f'<span class="item-links">{links}</span></li>')


def dated(items):
    rows = []
    for it in items:
        head = f"<strong>{e(it['org'])}</strong>" + (f", {e(it['place'])}" if it.get("place") else "")
        rows.append(f'<li><span class="date">{e(it["when"])}</span><div>{head}<br>'
                    f'<span class="desc">{e(it["role"])}. {e(it["text"])}</span></div></li>')
    return '<ul class="dated">' + "".join(rows) + "</ul>"


# ---------- Overview ----------
pubs = D["publications"]
trips = D["travels"]
countries = sorted({p["country"] for t in trips for p in t["places"] if p.get("kind") != "transit"})
places = [p for t in trips for p in t["places"] if p.get("kind") != "transit"]
links = "".join(f'<li><a href="{e(u)}">{e(k)}</a></li>' for k, u in D["links"].items())
news = "".join(f'<li><span class="date">{e(n["when"])}</span><div>{n["html"]}</div></li>' for n in D["news"])
peer = sum(p["kind"] == "peer" for p in pubs)
overview = f"""
      <section class="hero">
        <div>
          <h1>{e(D['name'])}</h1>
          <p class="lede">{e(D['tagline'])}</p>
          {''.join(f'<p>{x}</p>' for x in D['about'])}
          <ul class="chips">{links}</ul>
        </div>
        <div class="photo" aria-hidden="true">KH</div>
      </section>
      <div class="now"><b>Now</b>{D['now']}</div>

      <h2>At a glance</h2>
      <div class="cards">
        <a class="card" href="research/"><div class="k">{len(pubs)}</div><div class="t">Papers &amp; reports</div><div class="d">{peer} peer-reviewed · agent recovery, rollback, concurrency</div><span class="go">Research →</span></a>
        <a class="card" href="experience/"><div class="k">{len(D['experience'])}</div><div class="t">Roles</div><div class="d">SYNRA (Japan), WSO2 Research, PhonicsMaker</div><span class="go">Experience →</span></a>
        <a class="card" href="travels/"><div class="k">{len(countries)}</div><div class="t">Countries visited</div><div class="d">{len(places)} places on the map</div><span class="go">Travels →</span></a>
      </div>

      <h2>News</h2>
      <ul class="dated">{news}</ul>

      <h2>Selected work</h2>
      <ul class="work">{''.join(pub_li(p) for p in pubs if p.get('selected'))}</ul>
      <p style="margin-top:10px"><a href="research/">All research →</a></p>
"""
page("", "Overview", overview)

# ---------- Research ----------
topics = sorted({t for p in pubs for t in p["topics"]})
btns = '<button type="button" aria-pressed="true" data-f="all">All</button>' + "".join(
    f'<button type="button" aria-pressed="false" data-f="{t}">{e(D["topic_names"][t])}</button>' for t in topics)
research = f"""
      <h1>Research</h1>
      <p class="lede">{e(D['research_intro'])}</p>
      <div class="cards">{''.join(f'<div class="card"><div class="t">{e(D["topic_names"][t])}</div><div class="d">{e(D["topic_blurbs"][t])}</div></div>' for t in topics)}</div>
      <h2>Publications</h2>
      <div class="filters" role="group" aria-label="Filter by topic">{btns}</div>
      <p class="sub">Peer-reviewed</p>
      <ul class="work" data-list>{''.join(pub_li(p) for p in pubs if p['kind'] == 'peer')}</ul>
      <p class="sub">Preprints and reports</p>
      <ul class="work" data-list>{''.join(pub_li(p) for p in pubs if p['kind'] != 'peer')}</ul>
"""
filter_js = """
  <script>
  document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{
    document.querySelectorAll('.filters button').forEach(x=>x.setAttribute('aria-pressed',x===b));
    const f=b.dataset.f;
    document.querySelectorAll('[data-list] li').forEach(li=>{li.hidden=!(f==='all'||li.dataset.topic.split(' ').includes(f));});
  }));
  </script>"""
page("research/", "Research", research, extra_tail=filter_js)

# ---------- Experience ----------
service = "".join(f"<li>{e(s)}</li>" for s in D["service"])
experience = f"""
      <h1>Experience</h1>
      <p class="lede">Industry research, engineering, and community work.</p>
      <h2>Work</h2>
      {dated(D['experience'])}
      <h2>Education</h2>
      {dated(D['education'])}
      <h2>Service and awards</h2>
      <ul class="plain">{service}</ul>
"""
page("experience/", "Experience", experience)

# ---------- Travels ----------
trip_cards = []
for i, t in enumerate(trips):
    pl = "".join(f"<li>{e(p['name'])}" + (f" <span class='desc'>· {e(p['note'])}</span>" if p.get("note") else "") + "</li>" for p in t["places"])
    trip_cards.append(f'<article class="trip" data-trip="{i}"><h3>{e(t["title"])}</h3>'
                      f'<div class="when">{e(t["when"])}</div><p style="margin:6px 0 0">{e(t["story"])}</p><ul>{pl}</ul>'
                      f'<p style="margin:8px 0 0"><a href="#map" data-focus="{i}">Show on map</a></p></article>')
gallery = D.get("photos") or []
gal_html = ('<div class="gallery">' + "".join(
    f'<figure><img loading="lazy" src="../{e(g["src"])}" alt="{e(g["alt"])}"><figcaption>{e(g["caption"])}</figcaption></figure>' for g in gallery) + "</div>"
            ) if gallery else '<div class="empty">Photos coming soon.</div>'
travels = f"""
      <h1>Travels</h1>
      <p class="lede">{e(D['travel_intro'])}</p>
      <div class="cards" style="margin-bottom:14px">
        <div class="card"><div class="k">{len(countries)}</div><div class="d">countries: {e(', '.join(countries))}</div></div>
        <div class="card"><div class="k">{len(places)}</div><div class="d">places visited</div></div>
      </div>
      <div id="map" role="region" aria-label="Map of places visited"></div>
      <div class="legend"><span><i class="dot" style="background:#c2410c"></i>Visited</span><span>Scroll or pinch to zoom · click a number to expand</span></div>
      <h2>Trips</h2>
      {''.join(trip_cards)}
      <h2>Photos</h2>
      {gal_html}
"""
leaflet_head = """
  <link rel="stylesheet" href="https://unpkg.com/maplibre-gl@5.24.2/dist/maplibre-gl.css" integrity="sha384-uTttxo/aOKbdE5RlD/SPzSDoDmNvGlUYPjONi2MN/b7c9HPSvW07OIuyP7uL6jxK" crossorigin="anonymous">"""
map_js = """
  <script src="https://unpkg.com/maplibre-gl@5.24.2/dist/maplibre-gl.js" integrity="sha384-X6kbdejl82fAIaiA17OIV7LfhWyT6rQvwuUjE6h1+vcrMM+DMjVkzy6lgHDrNksF" crossorigin="anonymous"></script>
  <script>
  const TRIPS=%s;
  const feats=[];TRIPS.forEach((t,i)=>t.places.forEach(p=>feats.push({type:'Feature',geometry:{type:'Point',coordinates:[p.lng,p.lat]},properties:{name:p.name,trip:i,title:t.title,when:t.when,note:p.note||''}})));
  function bounds(fs){const b=new maplibregl.LngLatBounds();fs.forEach(f=>b.extend(f.geometry.coordinates));return b;}
  const map=new maplibregl.Map({container:'map',style:'https://tiles.openfreemap.org/styles/liberty',bounds:bounds(feats),fitBoundsOptions:{padding:40},scrollZoom:true,dragRotate:false,pitchWithRotate:false,attributionControl:{compact:true}});
  map.touchZoomRotate.disableRotation();
  map.addControl(new maplibregl.NavigationControl({showCompass:false}),'top-right');
  map.addControl(new maplibregl.FullscreenControl(),'top-right');
  map.on('load',()=>{
    map.getStyle().layers.forEach(l=>{if(l.layout&&l.layout['text-field'])map.setLayoutProperty(l.id,'text-field',['coalesce',['get','name:en'],['get','name_en'],['get','name']]);});
    map.addSource('pl',{type:'geojson',data:{type:'FeatureCollection',features:feats},cluster:true,clusterRadius:36,clusterMaxZoom:7});
    map.addLayer({id:'cl',type:'circle',source:'pl',filter:['has','point_count'],paint:{'circle-color':'#c2410c','circle-opacity':.9,'circle-radius':['step',['get','point_count'],13,5,17,15,22],'circle-stroke-color':'#fff','circle-stroke-width':2}});
    map.addLayer({id:'cn',type:'symbol',source:'pl',filter:['has','point_count'],layout:{'text-field':['get','point_count_abbreviated'],'text-size':12,'text-font':['Noto Sans Bold']},paint:{'text-color':'#fff'}});
    map.addLayer({id:'pt',type:'circle',source:'pl',filter:['!',['has','point_count']],paint:{'circle-color':'#c2410c','circle-radius':6,'circle-stroke-color':'#fff','circle-stroke-width':2}});
    map.addLayer({id:'lb',type:'symbol',source:'pl',filter:['!',['has','point_count']],minzoom:6,layout:{'text-field':['get','name'],'text-size':12,'text-offset':[0,1.1],'text-anchor':'top','text-font':['Noto Sans Regular']},paint:{'text-color':'#7c2d12','text-halo-color':'#fff','text-halo-width':1.5}});
    map.on('click','cl',async e=>{const f=e.features[0];const z=await map.getSource('pl').getClusterExpansionZoom(f.properties.cluster_id);map.easeTo({center:f.geometry.coordinates,zoom:z+0.5});});
    map.on('click','pt',e=>{const p=e.features[0].properties;new maplibregl.Popup({offset:10}).setLngLat(e.features[0].geometry.coordinates).setHTML('<b>'+p.name+'</b><br>'+p.title+' · '+p.when+(p.note?'<br>'+p.note:'')).addTo(map);});
    ['cl','pt'].forEach(id=>{map.on('mouseenter',id,()=>map.getCanvas().style.cursor='pointer');map.on('mouseleave',id,()=>map.getCanvas().style.cursor='');});
  });
  document.querySelectorAll('[data-focus]').forEach(a=>a.addEventListener('click',()=>{map.fitBounds(bounds(feats.filter(f=>f.properties.trip==+a.dataset.focus)),{padding:50,maxZoom:10});document.getElementById('map').scrollIntoView({behavior:'smooth',block:'center'});}));
  </script>""" % json.dumps(trips)
page("travels/", "Travels", travels, extra_head=leaflet_head, extra_tail=map_js)

# ---------- Everything ----------
groups_html = ""
for g in D["everything"]:
    cards = "".join(f'<a class="card" href="{e(c["href"])}"><div class="t">{e(c["title"])}</div><div class="d">{e(c["desc"])}</div></a>' for c in g["items"])
    groups_html += f'<h2>{e(g["group"])}</h2><div class="cards">{cards}</div>'
page("everything/", "Everything", f"""
      <h1>Everything</h1>
      <p class="lede">One index of the site and the work it links to.</p>
      {groups_html}
""")

# sitemap
urls = "".join(f"<url><loc>https://kaviru2.github.io/{s}</loc></url>" for s, _ in TABS)
(ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
print("built", [s or "/" for s, _ in TABS])
