"""D5 peržiūra (PANAUDOTA 2026-12-18 su --apply; template.html jau naujas, pakartotinai nebeleisti): iš dashboard/template.html padaro naujos navigacijos variantą.
Senas Command Center nekeičiamas. Peržiūra tik skaito (be žymų/db), kad žymos
nepatektų į kitą saugyklą, kurios W1 nemato.
  python3 dashboard/preview/make_preview.py            -> preview/command_center_v2.html (gyvi failai)
  python3 dashboard/preview/make_preview.py --embed OUT -> su įterptais duomenimis (tik vietinėms nuotraukoms)
"""
import json, sys, pathlib, re
D = pathlib.Path(__file__).resolve().parent.parent
tpl = (D / "template.html").read_text(encoding="utf-8")

def sub(old, new, count=1):
    global tpl
    n = tpl.count(old)
    if n != count:
        raise SystemExit(f"Nerasta tiksliai {count}x ({n}): {old[:70]!r}")
    tpl = tpl.replace(old, new)

# 1. Šiandien: be 14 d. testo, be tikslų ir analizės, žymės pereina į Darbai; įžvalgos -> Kryptis
sub("h+=c3+cRate+'<div class=\"tgrid\"><div class=\"tcol\">'+c1+c2+'</div><div class=\"tcol\">'+cL+c4+c6+'</div><div class=\"tfull\">'+c5+'</div></div>';",
    "h+=c3+'<div class=\"tgrid\"><div class=\"tcol\">'+c1+c2+'</div><div class=\"tcol\">'+c4+cL+'</div></div>';")
sub("""  // Žemiau: tikslai
  h+=sec("Mano tikslai", GOALS.length?'<div class="goals">'+GOALS.map(goalCard).join("")+'</div>'+'<div class="src" style="margin:8px 2px 0">Šaltinis: <code>01_EXECUTIVE_OFFICE/goals.md</code> · progreso rodikliai rodomi tik turint patikimų duomenų</div>'
       :'<div class="card"><div class="empty">Tikslai neįrašyti (<code>goals.md</code>).</div></div>');
  h+=workAnalysis(TODAY,dd);
  return h;
};""", """  if(c6) h+='<div class="dh" style="margin:12px 2px 0"><a data-goto="exec">Tavo žymės ir komentarai: '+fl.length+' →</a></div>';
  return h;
};""")
# žymės (c6) ir darbų analizė -> Darbai
sub("V.exec=function(){\n  var h='<h1>Executive Office</h1><div class=\"sub\">Darbai, delegavimas, terminai, sprendimai. Pildoma tik per pokalbį.</div>';",
    "V.exec=function(){\n  var h='<h1>Darbai</h1><div class=\"sub\">Darbai, delegavimas, terminai. Pildoma tik per pokalbį.</div>';\n"
    "  var NS=window.__RO.notes||{},fl=Object.keys(NS).map(function(k){return NS[k]}).filter(function(n){return n.flag||n.comment});\n"
    "  if(fl.length) h+=sec('Tavo žymės ir komentarai','<div class=\"card\">'+fl.map(function(n){return '<div class=\"item\" data-item=\"'+esc(n.key)+'\"><div class=\"t\">'+(n.flag?'⚑ ':'💬 ')+esc(n.title)+'</div><div class=\"x\">'+esc(n.comment||'')+'</div></div>'}).join('')+'</div>');")
# darbų analizė Darbų apačioje
m = re.search(r"(V\.exec=function\(\)\{.*?)(\n  return h;\n\};)", tpl, re.S)
tpl = tpl[:m.start(2)] + "\n  var TODAY=new Intl.DateTimeFormat(\"en-CA\",{timeZone:TZ}).format(NOW);h+=workAnalysis(TODAY,function(d){var m=/(\\d{4}-\\d{2}-\\d{2})/.exec(d||\"\");return m?Math.round((Date.parse(m[1])-Date.parse(TODAY))/864e5):null});" + tpl[m.start(2):]

# 2. Nauji vaizdai: Kryptis ir Futbolas
NEW_VIEWS = r'''
V.kryptis=function(){
  var R=D.radar||{},REAL=FIND.filter(function(f){return !f.test_run&&f.domain!=="INVEST"&&!f.duplicate_of});
  var ATT=R.attention||null;
  var h='<h1>Kryptis</h1><div class="sub">Tikslai ir su jais susiję signalai. Radar paieška kas trečiadienį 11:41.</div>';
  var todo=REAL.filter(function(f){return (ATT?ATT.indexOf(f.fingerprint)>=0:(f.priority==="P1"||f.priority==="P2"))&&!triOf(f)});
  if(todo.length) h+=sec("Reikia tavo sprendimo",'<div class="card">'+todo.map(function(f){return radarCard(f,true)}).join("")+'</div>',todo.length+" laukia");
  h+='<section class="sec"><div class="goals">'+GOALS.map(function(g){
    var sig=REAL.filter(function(f){return (g.domains||[]).indexOf(f.domain)>=0&&triOf(f)!=="no"}).sort(function(a,b){return (PRI[a.priority]||9)-(PRI[b.priority]||9)});
    var extra=sig.length?'<div class="gsig"><div class="gsigh">Radar · '+sig.length+' signalai</div>'+sig.slice(0,3).map(function(f){return '<div class="gsr" data-item="find:'+esc(f.fingerprint)+'"><span class="tag '+esc((f.priority||"").toLowerCase())+'">'+esc(f.priority||"–")+'</span><span>'+esc(f.title)+'</span></div>'}).join("")+(sig.length>3?'<a class="gsmore" data-goto="radar">Dar '+(sig.length-3)+' →</a>':'')+'</div>':'';
    return goalCard(g).replace(/<\/div>$/,extra+'</div>');
  }).join("")+'</div><div class="src" style="margin:8px 2px 0">Šaltinis: <code>goals.md</code> ir <code>findings.jsonl</code> · <a data-goto="radar">Visas Radar →</a></div></section>';
  var iv=D.reports&&D.reports.invest,br=D.reports&&D.reports.brief;
  h+=sec("Naujausios ataskaitos",'<div class="card">'+
    (br?'<div class="irow" data-item="rep:brief"><span class="il">Briefas</span><span class="it">'+esc(((br.lines||[]).filter(function(l,i){return i>0&&!/^Duomenys:/.test(l)})[0])||"")+'</span><span class="id">'+esc((br.date||"").slice(5))+'</span></div>':'')+
    (iv?'<div class="irow" data-item="rep:invest"><span class="il">Sekmadienio apžvalga</span><span class="it">'+esc((iv.lines||[])[0]||"")+'</span><span class="id">'+esc((iv.date||"").slice(5))+'</span></div>':'')+'</div>');
  return h;
};
var FUT_LINKS=[
  ["VFA mikrociklai","Savaitės planavimas ir krūviai · galima dalintis","https://claude.ai/artifact/RbwUrjGPPbjFE5x23zbKb2"],
  ["Žaidimo modelio matrica","Principai, fazės, rodikliai","https://claude.ai/artifact/6fWkzLu6B36TcE9vAcwFMT"],
  ["Individualūs planai (IDP)","Žaidėjų tobulėjimo planai","https://claude.ai/artifact/P12hCuprHJfNwbiwhinnh7"],
  ["Sezono apžvalga","Rezultatai ir išvados","https://claude.ai/artifact/Xe3hwpEr5HN1wFG7CF62z6"],
  ["Sezono vertinimas","Žaidimo modelio ir periodizacijos vertinimas","https://claude.ai/artifact/Ni1hMMUdakoG4xktS2PqTj"]];
V.futbolas=function(){
  var h='<h1>Futbolas</h1><div class="sub">VFA ir trenerio darbo įrankiai vienoje vietoje.</div>';
  var vt=(D.tasks||[]).filter(function(r){return !r._done&&r._zone==="VFA"}).map(function(r){var m=/(\d{4}-\d{2}-\d{2})/.exec(r["Terminas"]||"");r._k=m?m[1]:"9999";return r}).sort(function(a,b){return a._k<b._k?-1:a._k>b._k?1:0});
  h+=sec("Artimiausi VFA darbai",'<div class="card">'+(vt.length?vt.slice(0,5).map(function(r){return '<div class="item" data-item="task:'+esc(r.ID)+'"><div class="t">'+md(r["Užduotis"])+'</div><div class="x">'+esc(r["Terminas"]||"")+'</div></div>'}).join(""):'<div class="empty">Atvirų VFA darbų nėra.</div>')+'<div class="tfoot"><a data-goto="exec">Visi darbai →</a></div></div>');
  h+=sec("Įrankiai",'<div class="futg">'+FUT_LINKS.map(function(l){return '<a class="card futc" href="'+l[2]+'" target="_blank" rel="noopener noreferrer"><b>'+esc(l[0])+' ↗</b><span>'+esc(l[1])+'</span></a>'}).join("")+'</div>');
  var LU=libUnread();
  h+=sec("Trenerio skaitykla",'<div class="card"><div class="item" data-goto="library" style="cursor:pointer"><div class="t">📖 '+(LU.length?LU.length+' neperskaityti straipsniai':'Viskas perskaityta')+'</div><div class="x">Nauji kiekvieną sekmadienį 20:13 · po 2 per savaitę</div></div></div>');
  return h;
};
function sysFoot(){var SB=D.status_board||null;
  return '<footer class="sysfoot"><button data-goto="health"><span class="dot '+overall+'"></span>'+({ok:"Sistema veikia",warn:"Sistemai reikia dėmesio",bad:"Sistemoje klaidų"}[overall])+(SB?' · '+(SB.veikia||[]).length+' veikia':'')+' →</button><button data-goto="radar">Radar</button><button data-goto="library">Skaitykla</button></footer>';}
'''
sub("/* ---------- navigacija ---------- */", NEW_VIEWS + "\n/* ---------- navigacija ---------- */")

# 3. Navigacija: 5 skirtukai, Sistema – poraštėje
sub('''          ["exec","Executive","M4 6h16M4 12h16M4 18h10"],
          ["invest","Invest","M4 19V9m6 10V5m6 14v-7m4 7H2"],
          ["radar","Radar","M12 12m-9 0a9 9 0 1 0 18 0a9 9 0 1 0-18 0M12 12m-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0M12 12l6-6"],
          ["health","Sistema","M3 12h4l3-8 4 16 3-8h4"]];''',
'''          ["kryptis","Kryptis","M12 12m-9 0a9 9 0 1 0 18 0a9 9 0 1 0-18 0M12 12m-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0M12 12l6-6"],
          ["exec","Darbai","M4 6h16M4 12h16M4 18h10"],
          ["futbolas","Futbolas","M12 12m-9 0a9 9 0 1 0 18 0a9 9 0 1 0-18 0M12 3l3 5-3 4-3-4zM3 12l5 1M21 12l-5 1M8 20l1-7M16 20l-1-7"],
          ["invest","Investicijos","M4 19V9m6 10V5m6 14v-7m4 7H2"]];''')
sub('var LONG={library:"Skaitykla",overview:"Šiandien",exec:"Executive Office",invest:"Investment Desk",radar:"Opportunity Radar",health:"Sistema"};',
    'var LONG={library:"Skaitykla",overview:"Šiandien",kryptis:"Kryptis",exec:"Darbai",futbolas:"Futbolas",invest:"Investicijos",radar:"Radar",health:"Sistema"};')
sub("main.innerHTML=banner()+V[id]();", "main.innerHTML=banner()+'<div class=\"pvbar\">Naujos navigacijos peržiūra · tik skaitymas · žymėk senajame Command Center</div>'+V[id]()+sysFoot();")
sub("[].forEach.call(document.querySelectorAll(\"[data-tab]\"),function(b){b.setAttribute(\"aria-selected\",b.dataset.tab===id)});",
    "var tabOf={radar:\"kryptis\",library:\"futbolas\",health:\"\"};var tid=tabOf[id]!=null?tabOf[id]:id;[].forEach.call(document.querySelectorAll(\"[data-tab]\"),function(b){b.setAttribute(\"aria-selected\",b.dataset.tab===tid)});")
sub("var dot=t[0]===\"health\"&&overall!==\"ok\"?", "var dot=false?")

# 4. Stilius
CSS = """
.pvbar{margin:0 0 14px;padding:8px 12px;border-radius:10px;background:rgba(230,177,74,.10);color:var(--gold);font-size:12.5px}
.sysfoot{display:flex;flex-wrap:wrap;gap:8px;margin:28px 0 8px;padding-top:14px;border-top:1px solid rgba(255,255,255,.06)}
.sysfoot button{background:none;border:1px solid rgba(255,255,255,.08);color:var(--tx2);border-radius:999px;padding:6px 12px;font:inherit;font-size:12.5px;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.sysfoot .dot{width:7px;height:7px;box-shadow:none}
.gsig{margin-top:12px;padding-top:10px;border-top:1px solid rgba(255,255,255,.06)}
.gsigh{font-size:11.5px;color:var(--tx3);text-transform:uppercase;letter-spacing:.04em;margin-bottom:6px}
.gsr{display:flex;gap:8px;align-items:baseline;font-size:13px;padding:4px 0}
.gsmore{font-size:12.5px;color:var(--gold);cursor:pointer}
.futg{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
.futc{margin:0!important;display:flex;flex-direction:column;gap:4px;text-decoration:none;color:inherit}
.futc span{color:var(--tx3);font-size:12.5px}
"""
sub("</style>", CSS + "</style>")

APPLY = "--apply" in sys.argv  # „keičiam“ (2026-12-18): nauja navigacija tampa pagrindine
if APPLY:
    tpl = tpl.replace("'<div class=\"pvbar\">Naujos navigacijos peržiūra · tik skaitymas · žymėk senajame Command Center</div>'+", "")
else:
    # 5. Tik skaitymas: db neprijungiama
    sub("return claude.use(\"db\").then(function(db){", "return Promise.resolve(null).then(function(db){")

out = D / "preview" / "command_center_v2.html"
if APPLY:
    import shutil, datetime
    arch = D.parent / "archyvas" / "2026-12-18" / "dashboard_template_pries_keiciam.html"
    arch.parent.mkdir(parents=True, exist_ok=True)
    if not arch.exists():
        shutil.copy2(D / "template.html", arch)
    tmp = D / "template.html.tmp"
    tmp.write_text(tpl, encoding="utf-8"); tmp.replace(D / "template.html")
    print("APPLIED -> dashboard/template.html (senas: archyvas/2026-12-18/dashboard_template_pries_keiciam.html)")
    sys.exit(0)
if "--embed" in sys.argv:
    dj = json.loads((D / "data.json").read_text(encoding="utf-8"))
    data = dj["data"]
    p = data.get("portfolio")
    if p is not None and "--keep-money" not in sys.argv:
        data["portfolio"] = None  # Z2: sumos neįterpiamos
    js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    tpl = tpl.replace("/*__DATA__*/null", js(data)).replace("/*__STATUS__*/null", js(dj.get("status") or {}))
    out = pathlib.Path(sys.argv[sys.argv.index("--embed") + 1])
else:
    tpl = tpl.replace("/*__DATA__*/null", "null").replace("/*__STATUS__*/null", "null")
out.write_text(tpl, encoding="utf-8")
print("OK", out, len(tpl))
