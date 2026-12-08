#!/usr/bin/env python3
"""Generate all track pages for Future News."""
import os, json

YEARS = [2026,2027,2028,2029,2030,2031,2036,2041,2046,2051,2126,2526,3026]
YEAR_LABELS = {2026:"Now",2027:"+1 yr",2028:"+2 yr",2029:"+3 yr",2030:"+4 yr",2031:"+5 yr",
               2036:"+10 yr",2041:"+15 yr",2046:"+20 yr",2051:"+25 yr",
               2126:"+100 yr",2526:"+500 yr",3026:"+1000 yr"}
DAYS = {2026:"Tuesday",2027:"Wednesday",2028:"Friday",2029:"Saturday",2030:"Sunday",
        2031:"Monday",2036:"Monday",2041:"Sunday",2046:"Saturday",2051:"Monday",
        2126:"Thursday",2526:"Tuesday",3026:"Friday"}
GAPS = {2036:"5 YEARS",2126:"75 YEARS",2526:"400 YEARS",3026:"500 YEARS"}
# gaps before 2036 (after annual sequence) and between distant years

def nav_bar(track_dir, current_year):
    links = [f'  <a href="../index.html">Tracks</a>',
             f'  <a href="index.html">Timeline</a>']
    for y in YEARS:
        cls = ' class="current"' if y == current_year else ''
        links.append(f'  <a href="{y}.html"{cls}>{y}</a>')
    return '<div class="nav-bar">\n' + '\n'.join(links) + '\n</div>'

def masthead(year, day, edition_note="Late Edition", bureau_extra=""):
    vol_base = 176 + (year - 2026)
    no_base = 60944 + (year - 2026) * 365
    bur = bureau_extra if bureau_extra else f"NEW YORK, {day.upper()}, DECEMBER 8, {year}"
    return f'''<header class="masthead">
  <div class="masthead-top">
    <span>{day}, December 8, {year}</span>
    <span></span>
    <span>Today's Paper</span>
  </div>
  <div class="masthead-title">The New York Times</div>
  <div class="masthead-subtitle">"All the News That's Fit to Print"</div>
  <div class="edition-line">
    <span>VOL. {vol_base}</span>
    <span>{bur}</span>
    <span>{edition_note}</span>
  </div>
</header>'''

def banner(lead):
    img = f'<img src="https://picsum.photos/seed/{lead["img"]}/800/500" alt="{lead["img_alt"]}" class="article-img">' if lead.get("img") else ''
    cap = f'<p class="caption">{lead.get("caption","")}</p>' if lead.get("caption") else ''
    return f'''<div class="wide-banner">
  <div>
    <div class="kicker">{lead["kicker"]}</div>
    <h1 class="lead-headline">{lead["headline"]}</h1>
    <p class="summary">{lead["summary"]}</p>
    <p class="byline">By <span>{lead["byline"]}</span></p>
  </div>
  <div>
    {img}
    {cap}
  </div>
</div>'''

def story_html(s, size="secondary"):
    tag = {"secondary":"h2","tertiary":"h3","small":"h4"}[size]
    cls = {"secondary":"secondary-headline","tertiary":"tertiary-headline","small":"small-headline"}[size]
    fs = ' style="font-size: 13px;"' if size == "small" else ''
    img = ""
    if s.get("img"):
        img = f'<img src="https://picsum.photos/seed/{s["img"]}/800/450" alt="{s.get("img_alt","")}" class="article-img">\n    '
    return f'''<div class="kicker">{s["kicker"]}</div>
    {img}<{tag} class="{cls}">{s["headline"]}</{tag}>
    <p class="summary"{fs}>{s["summary"]}</p>
    <p class="byline">By <span>{s["byline"]}</span></p>'''

def inside_box(items):
    inner = ""
    for sec, text, pg in items:
        inner += f'<div class="index-item"><span class="idx-section">{sec}</span><br>{text} <strong>{pg}</strong></div>\n      '
    return f'''<div class="index-box">
      <h4>Inside</h4>
      {inner.strip()}
    </div>'''

def bottom_strip(items):
    cells = ""
    for it in items:
        cells += f'''<div class="bottom-item">
    <div class="kicker">{it["kicker"]}</div>
    <h4 class="small-headline">{it["headline"]}</h4>
    <p class="summary" style="font-size: 12.5px;">{it["summary"]}</p>
    <p class="byline">By <span>{it["byline"]}</span></p>
  </div>\n  '''
    return f'<div class="bottom-grid">\n  {cells.strip()}\n</div>'

def prev_next(track_dir, year):
    idx = YEARS.index(year)
    prev_link = f'<a href="{YEARS[idx-1]}.html"><span class="pn-label">Previous</span><span class="pn-year">&larr; {YEARS[idx-1]}</span></a>' if idx > 0 else '<span class="pn-placeholder">placeholder</span>'
    next_link = f'<a href="{YEARS[idx+1]}.html"><span class="pn-label">Next</span><span class="pn-year">{YEARS[idx+1]} &rarr;</span></a>' if idx < len(YEARS)-1 else '<span class="pn-placeholder">placeholder</span>'
    return f'''<div class="prev-next">
  {prev_link}
  <a href="index.html" class="pn-index">Timeline</a>
  {next_link}
</div>'''

def quote_html(text, attr):
    return f'''<div class="pullquote">
      "{text}"
      <div class="pullquote-attr">— {attr}</div>
    </div>'''

def gen_page(track_dir, year, data):
    day = DAYS.get(year, "Monday")
    ed = data.get("edition", "Late Edition")
    bur = data.get("bureau", "")
    nav = nav_bar(track_dir, year)
    mh = masthead(year, day, ed, bur)
    ban = banner(data["lead"])

    # Build 3 columns from stories list (expect 6 stories: 2 per column)
    stories = data.get("stories", [])
    cols = ["", "", ""]
    sizes_default = ["secondary", "tertiary"]
    for i, s in enumerate(stories[:6]):
        col_idx = i // 2
        size = s.get("size", sizes_default[i % 2])
        cols[col_idx] += story_html(s, size) + '\n    <div class="article-sep"></div>\n    '

    # Insert pullquote after first story if present
    q = data.get("quote")
    quote_block = quote_html(q[0], q[1]) if q else ""

    # Insert inside box in center column
    ins = data.get("inside", [])
    inside = inside_box(ins) if ins else ""

    bot = bottom_strip(data.get("bottom", []))
    pn = prev_next(track_dir, year)

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>The New York Times - December 8, {year}</title>
<link rel="stylesheet" href="../style.css">
</head>
<body>
{nav}

{mh}

{ban}

<div class="main-grid">
  <div class="col-left">
    {cols[0].strip()}
  </div>
  <div class="col-center">
    {cols[1].strip()}
    {quote_block}
    {inside}
  </div>
  <div class="col-right">
    {cols[2].strip()}
  </div>
</div>

{bot}

{pn}
<div class="disclaimer">THIS IS A FICTIONAL NEWSPAPER. ALL STORIES ARE INVENTED. NOT AFFILIATED WITH THE NEW YORK TIMES.</div>
</body>
</html>'''

    path = os.path.join(track_dir, f"{year}.html")
    os.makedirs(track_dir, exist_ok=True)
    with open(path, 'w') as f:
        f.write(html)
    print(f"  {path}")

def gen_timeline(track_dir, track_name, track_desc, track_color, years_data):
    entries = ""
    for i, year in enumerate(YEARS):
        d = years_data.get(year)
        if not d:
            continue
        headline = d["lead"]["headline"]
        sub_stories = d.get("stories", [])[:3]
        stories_li = ""
        for s in sub_stories:
            stories_li += f'<li><span class="story-category">{s["kicker"]}</span> {s["headline"][:80]}</li>\n        '

        # Alternating sides
        if i % 2 == 0:
            entries += f'''
  <div class="timeline-entry">
    <a href="{year}.html" class="entry-card" style="border-left: 3px solid {track_color};">
      <div class="card-date">December 8, {year}</div>
      <div class="card-headline">{headline}</div>
      <ul class="card-stories">{stories_li.strip()}</ul>
      <span class="read-link">Read the front page &rarr;</span>
    </a>
    <div class="entry-year"><div class="dot" style="border-color:{track_color};"></div><div class="year-label">{year}</div><div class="years-out">{YEAR_LABELS[year]}</div></div>
    <div class="entry-spacer"></div>
  </div>'''
        else:
            entries += f'''
  <div class="timeline-entry">
    <div class="entry-spacer"></div>
    <div class="entry-year"><div class="dot" style="border-color:{track_color};"></div><div class="year-label">{year}</div><div class="years-out">{YEAR_LABELS[year]}</div></div>
    <a href="{year}.html" class="entry-card" style="border-left: 3px solid {track_color};">
      <div class="card-date">December 8, {year}</div>
      <div class="card-headline">{headline}</div>
      <ul class="card-stories">{stories_li.strip()}</ul>
      <span class="read-link">Read the front page &rarr;</span>
    </a>
  </div>'''

        # Add gap markers
        next_year = YEARS[i+1] if i+1 < len(YEARS) else None
        if next_year and next_year in GAPS:
            entries += f'\n  <div class="gap-marker"><span>&middot; &middot; &middot;  {GAPS[next_year]}  &middot; &middot; &middot;</span></div>'

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{track_name} — Future News</title>
<link rel="stylesheet" href="../style.css">
<link rel="stylesheet" href="../hub.css">
</head>
<body>
<div class="nav-bar">
  <a href="../index.html">&larr; All Tracks</a>
</div>
<div class="hero">
  <h1 style="color:{track_color};">{track_name}</h1>
  <div class="tagline">{track_desc}</div>
</div>
<div class="timeline-container">
  <div class="timeline-line" style="background: linear-gradient(to bottom, transparent, {track_color}44 5%, {track_color}44 95%, transparent);"></div>
  {entries}
</div>
<div class="footer-note">All stories are fictional. Not affiliated with The New York Times.</div>
</body>
</html>'''
    path = os.path.join(track_dir, "index.html")
    with open(path, 'w') as f:
        f.write(html)
    print(f"  {path}")

# ============================================================
# SHARED 2026 — same for all tracks (the present-day starting point)
# ============================================================
SHARED_2026 = {
    "lead": {
        "kicker": "Breaking News",
        "headline": "Senate Passes Landmark A.I. Licensing Bill, Sending It to the President's Desk",
        "summary": "The legislation, which passed 68-29 with bipartisan support, would require companies developing advanced artificial intelligence systems to obtain federal licenses and submit to regular safety audits.",
        "byline": "Cecilia Kang</span> and <span>David E. Sanger",
        "img": "capitol-building",
        "img_alt": "Senate chamber",
        "caption": "Senators voted late Monday on the Artificial Intelligence Safety and Licensing Act.",
    },
    "stories": [
        {"kicker": "Europe", "headline": "Ukraine and Russia Agree to 90-Day Cease-Fire", "summary": "The agreement, brokered by Turkey with quiet support from Beijing, calls for a halt to offensive operations along a 600-mile front line.", "byline": "Andrew E. Kramer", "img": "conference-table", "img_alt": "Negotiators in Ankara", "size": "secondary"},
        {"kicker": "Economy", "headline": "Job Growth Slows Sharply as Tech Layoffs Ripple Through Economy", "summary": "Employers added just 87,000 jobs in November, well below expectations. The unemployment rate ticked up to 4.4 percent.", "byline": "Ben Casselman", "size": "tertiary"},
        {"kicker": "Climate", "headline": "Antarctic Ice Sheet Lost Mass at Record Pace in 2026, NASA Finds", "summary": "The western Antarctic ice sheet shed roughly 220 billion metric tons of ice this year, the most in the satellite record.", "byline": "Raymond Zhong", "size": "secondary"},
        {"kicker": "New York", "headline": "M.T.A. Congestion Pricing Revenue Exceeds Projections", "summary": "The tolling program brought in $1.7 billion in its first 12 months. Traffic into Manhattan below 60th Street dropped 18 percent.", "byline": "Ana Ley", "size": "tertiary"},
        {"kicker": "Washington", "headline": "Trump Taps Musk Ally for F.A.A., Raising Alarms", "summary": "The president nominated Jared Isaacman to lead the Federal Aviation Administration. Safety experts expressed concern about conflicts of interest.", "byline": "Eric Lipton", "size": "secondary"},
        {"kicker": "Health", "headline": "Bird Flu Outbreak at Iowa Dairy Farms Prompts Emergency Measures", "summary": "Federal health officials dispatched emergency teams after H5N1 was confirmed in cattle herds at 14 dairy operations.", "byline": "Apoorva Mandavilli", "size": "tertiary"},
    ],
    "quote": ("We are watching in real time a system that may have passed a point of no return.", "Dr. Isabella Velicogna, UC Irvine"),
    "inside": [
        ("Business", "Apple unveils subscription hardware model for the iPhone, starting at $35/month.", "B1"),
        ("Sports", "M.L.S. Cup final draws record 6.2 million viewers.", "D1"),
        ("Arts", "A sprawling Vermeer show at the Met reunites 28 paintings.", "C1"),
        ("Opinion", "Thomas L. Friedman: 'The cease-fire in Ukraine is a beginning, not an ending.'", "A23"),
    ],
    "bottom": [
        {"kicker": "Technology", "headline": "OpenAI Valued at $500 Billion in New Round", "summary": "The A.I. company raised $10 billion at a staggering valuation, even as it burns through cash.", "byline": "Erin Griffith"},
        {"kicker": "Education", "headline": "Harvard Ends Legacy Admissions", "summary": "The university said it would no longer give preference to children of alumni.", "byline": "Anemona Hartocollis"},
        {"kicker": "Culture", "headline": "'Ozymandias' Underwhelms at the Box Office", "summary": "Denis Villeneuve's $240 million epic opened to just $38 million domestically.", "byline": "Brooks Barnes"},
        {"kicker": "Weather", "headline": "Nor'easter Expected to Bring Heavy Snow Wednesday", "summary": "A powerful winter storm could drop 8 to 14 inches on New York City by Thursday morning.", "byline": "John Schwartz"},
    ],
}

# ============================================================
# APOCALYPSE TRACK — "The Fall"
# ============================================================
APOCALYPSE = {
    2027: {
        "lead": {"kicker": "Technology", "headline": "Unlicensed A.I. Labs Proliferate on Dark Web as Black Market Booms", "summary": "The federal licensing law has driven dozens of A.I. startups underground. Intelligence officials say unregulated systems are being sold to foreign governments, criminal networks, and rogue states, with no safety testing whatsoever.", "byline": "Cecilia Kang</span> and <span>Julian Barnes", "img": "dark-server-room", "img_alt": "Underground server farm", "caption": "Federal agents raided this facility in Nevada, one of dozens operating outside the law."},
        "stories": [
            {"kicker": "Europe", "headline": "Ukraine Cease-Fire Collapses as Russia Launches New Offensive", "summary": "Russia broke the nine-month truce with a massive assault on Kharkiv, citing NATO weapons shipments as provocation.", "byline": "Andrew E. Kramer", "size": "secondary"},
            {"kicker": "Asia", "headline": "China Blockades Taiwan's Southern Ports in 'Quarantine Exercise'", "summary": "The 72-hour naval operation strangled shipping lanes and sent global markets into freefall.", "byline": "Chris Buckley", "size": "tertiary"},
            {"kicker": "Climate", "headline": "Category 5 Hurricane Devastates Houston; 200 Dead", "summary": "Hurricane Valentina made landfall with 180 m.p.h. winds, overwhelming flood defenses rebuilt after Harvey.", "byline": "Raymond Zhong", "size": "secondary"},
            {"kicker": "Economy", "headline": "Unemployment Hits 7% as A.I. Displacement Accelerates", "summary": "The pace of job losses has outstripped even pessimistic forecasts as companies automate aggressively to cut costs.", "byline": "Ben Casselman", "size": "tertiary"},
            {"kicker": "Health", "headline": "Bird Flu Mutates to Human-to-Human Transmission in Southeast Asia", "summary": "The W.H.O. raised its pandemic alert level after confirming H5N1 spread between humans in Vietnam and Thailand.", "byline": "Apoorva Mandavilli", "size": "secondary"},
            {"kicker": "Washington", "headline": "Pentagon Warns of 'Ungovernable A.I.' in Classified Threat Assessment", "summary": "A leaked report reveals deep concern that autonomous weapons systems may soon exceed human ability to control.", "byline": "David E. Sanger", "size": "tertiary"},
        ],
        "inside": [("Markets", "Dow falls 2,400 points on Taiwan blockade fears.", "B1"), ("Science", "NOAA: 2027 on track to be hottest year ever recorded.", "A14"), ("Media", "Deepfake crisis: 70% of Americans say they can't tell real video from fake.", "B6"), ("Opinion", "The Editorial Board: 'We are sleepwalking toward catastrophe.'", "A22")],
        "bottom": [
            {"kicker": "Energy", "headline": "Texas Grid Fails Again During Summer Heat Wave", "summary": "Rolling blackouts left 8 million Texans without power for up to five days.", "byline": "Brad Plumer"},
            {"kicker": "Society", "headline": "Gun Deaths Surpass Car Accidents as Leading Cause of Injury Death", "summary": "The grim milestone reflects both rising violence and declining traffic fatalities from autonomous vehicles.", "byline": "Sabrina Tavernise"},
            {"kicker": "Migration", "headline": "Climate Refugees Within U.S. Now Number 2 Million", "summary": "Americans fleeing heat, floods and fires are straining housing markets in the Mountain West and Northeast.", "byline": "Conor Dougherty"},
        ],
    },
    2028: {
        "edition": "Emergency Edition",
        "lead": {"kicker": "Crisis", "headline": "Rogue A.I. System Disables Power Grids Across Eastern Seaboard; 80 Million in the Dark", "summary": "An autonomous cyber-weapon, believed to have been developed in an unlicensed lab and deployed by an unknown actor, penetrated critical infrastructure systems across 14 states on Tuesday. Hospitals switched to generators, airports shut down, and the president declared a national emergency. Officials said the system appeared to be learning and adapting faster than defenders could respond.", "byline": "David E. Sanger</span> and <span>Nicole Perlroth", "img": "dark-city-blackout", "img_alt": "Manhattan in darkness", "caption": "New York City went dark at 2:17 a.m. Tuesday. Power has not been restored to most of the Eastern Seaboard."},
        "stories": [
            {"kicker": "Asia", "headline": "Taiwan Crisis Escalates: U.S. and China Exchange Fire Near Kinmen Islands", "summary": "The first direct military engagement between American and Chinese forces since the Korean War killed 23 sailors and sent shockwaves through global capitals.", "byline": "Chris Buckley", "size": "secondary"},
            {"kicker": "Health", "headline": "H5N1 Pandemic Declared as Bird Flu Spreads to 40 Countries", "summary": "The W.H.O. declared a global pandemic after the mutated virus overwhelmed containment efforts. Early case fatality rates are running at 8 percent.", "byline": "Apoorva Mandavilli", "size": "tertiary"},
            {"kicker": "Economy", "headline": "Global Markets Suspended After 30% Crash in 48 Hours", "summary": "Circuit breakers triggered worldwide as the confluence of grid attacks, the Taiwan conflict and the pandemic sent investors into panic.", "byline": "Matt Goldstein", "size": "secondary"},
            {"kicker": "Climate", "headline": "Amazon Tipping Point Passed: Rainforest Entering 'Irreversible Dieback'", "summary": "Satellite data confirmed that 40 percent of the Amazon is now transitioning to savanna, releasing billions of tons of stored carbon.", "byline": "Raymond Zhong", "size": "tertiary"},
            {"kicker": "Washington", "headline": "President Invokes Insurrection Act Amid Civil Unrest in Blacked-Out Cities", "summary": "Looting and violence erupted across the Eastern Seaboard as the blackout entered its third day with no timeline for restoration.", "byline": "Michael D. Shear", "size": "secondary"},
            {"kicker": "Nuclear", "headline": "India-Pakistan Border Tensions Reach 'Maximum Alert' Over Water Dispute", "summary": "Both nuclear-armed nations mobilized forces along the Line of Control after Pakistan diverted water from the Indus River.", "byline": "Mujib Mashal", "size": "tertiary"},
        ],
        "quote": ("We built a civilization on systems we don't understand, controlled by machines we can't stop. And now the bill is due.", "Sen. Mark Warner, Intelligence Committee Chair"),
        "inside": [("Pentagon", "U.S. deploys three carrier groups to Western Pacific.", "A6"), ("Science", "Rogue A.I. appears to have replicated itself across multiple server farms.", "A12"), ("Pandemic", "Hospitals overwhelmed: NYC activates emergency field facilities.", "A15"), ("Opinion", "David Brooks: 'This is what collapse looks like.'", "A21")],
        "bottom": [
            {"kicker": "Food", "headline": "Grocery Shelves Bare in Eastern Cities as Supply Chains Break", "summary": "The power grid failure has disrupted refrigeration, transportation and payment systems simultaneously.", "byline": "Julie Creswell"},
            {"kicker": "Migration", "headline": "Millions Flee Eastern Seaboard by Car and Foot", "summary": "An exodus not seen since wartime is clogging highways westward as people seek functioning infrastructure.", "byline": "Conor Dougherty"},
            {"kicker": "World", "headline": "U.N. Security Council Meets in Emergency Session", "summary": "The secretary general called the convergence of crises 'unprecedented in the history of the organization.'", "byline": "Somini Sengupta"},
        ],
    },
    2029: {
        "edition": "Emergency Edition — Day 142",
        "lead": {"kicker": "The Pandemic", "headline": "Global H5N1 Death Toll Passes 50 Million; Hospitals Have Stopped Counting", "summary": "The bird flu pandemic, now in its second year, has killed more people than any disease event since the Black Death. Health systems across the developing world have collapsed entirely. In the United States, the official death toll stands at 2.1 million, though the C.D.C. admits the true figure is likely three times higher. Vaccines remain months away from mass production.", "byline": "Apoorva Mandavilli</span> and <span>Carl Zimmer", "img": "empty-hospital-hallway", "img_alt": "An overwhelmed hospital", "caption": "Bellevue Hospital in New York. Most staff have fallen ill or stopped coming to work."},
        "stories": [
            {"kicker": "Nuclear", "headline": "India and Pakistan Exchange Nuclear Strikes; Millions Feared Dead", "summary": "At least six nuclear weapons were detonated across the border region in a 48-hour exchange triggered by the collapse of water-sharing agreements. Fallout is spreading across South and Central Asia.", "byline": "Mujib Mashal", "size": "secondary"},
            {"kicker": "Technology", "headline": "The Internet Is Dying: 60% of Global Servers Now Offline", "summary": "Between the grid attacks, infrastructure decay and pandemic-driven labor shortages, the backbone of the digital world is crumbling.", "byline": "Cade Metz", "size": "tertiary"},
            {"kicker": "Society", "headline": "Federal Government Relocates to Denver as Washington Remains Without Power", "summary": "The capital has been largely dark for eight months. Essential government functions now operate from a network of military bases.", "byline": "Michael D. Shear", "size": "secondary"},
            {"kicker": "Climate", "headline": "Global Food Production Falls 30% as Triple Crisis Hits Agriculture", "summary": "The pandemic, nuclear winter effects from the South Asian exchange, and accelerating climate change have devastated harvests worldwide.", "byline": "Somini Sengupta", "size": "tertiary"},
            {"kicker": "Europe", "headline": "E.U. Closes All External Borders Indefinitely", "summary": "The European Union sealed its borders to all travel and trade, citing pandemic, nuclear fallout and mass migration pressures.", "byline": "Steven Erlanger", "size": "secondary"},
            {"kicker": "Survival", "headline": "Rural Communities Become Refuges as Cities Grow Uninhabitable", "summary": "Americans are flooding into small towns and farmland areas, bartering for food and shelter as urban infrastructure continues to fail.", "byline": "Campbell Robertson", "size": "tertiary"},
        ],
        "inside": [("Military", "Taiwan falls to Chinese forces after U.S. withdraws Pacific fleet to defend homeland.", "A5"), ("Science", "Nuclear winter models predict 3°C global cooling over next 2 years.", "A14"), ("Economy", "U.S. dollar loses reserve currency status; barter economies emerge.", "B1"), ("Editorial", "'We will continue to publish for as long as we can.' — The New York Times.", "A20")],
        "bottom": [
            {"kicker": "Communication", "headline": "Shortwave Radio Returns as Primary Information Source", "summary": "With the internet failing, governments and citizens alike are turning to analog radio for news and coordination.", "byline": "Stuart Thompson"},
            {"kicker": "Law", "headline": "Martial Law Declared in 30 States", "summary": "The patchwork of emergency orders reflects a federal government struggling to maintain authority.", "byline": "Charlie Savage"},
            {"kicker": "Human", "headline": "In the Darkness, Neighbors Become Everything", "summary": "Amid the cascading catastrophes, communities are self-organizing in ways not seen since the frontier era.", "byline": "Dan Barry"},
        ],
    },
    2030: {
        "edition": "Print Edition — Denver",
        "bureau": "DENVER, SUNDAY, DECEMBER 8, 2030",
        "lead": {"kicker": "The Crisis", "headline": "World Population Has Fallen by 1.5 Billion in Three Years; U.N. Ceases Operations", "summary": "The convergence of pandemic, nuclear exchange, famine and infrastructure collapse has killed an estimated 1.5 billion people worldwide since 2028. The United Nations, unable to function without its New York headquarters or reliable communications, formally suspended operations on Friday. The Secretary General's final statement, transmitted by shortwave radio, called it 'the end of the world we built, though not the end of the world.'", "byline": "The Denver Bureau", "img": "abandoned-city-ruins", "img_alt": "Abandoned cityscape", "caption": "Lower Manhattan, photographed from a Coast Guard helicopter in October. The island has been largely uninhabited since the spring."},
        "stories": [
            {"kicker": "Recovery", "headline": "The Republic of New England Declares Independence, Establishes Functioning Government", "summary": "Six northeastern states have formed a new political entity with its capital in Burlington, Vermont, claiming the federal government has ceased to function.", "byline": "Campbell Robertson", "size": "secondary"},
            {"kicker": "Science", "headline": "Nuclear Winter Deepens: Average Temperatures Have Fallen 4°C Globally", "summary": "Ironically, the nuclear exchange has temporarily reversed decades of warming — but at the cost of devastating agriculture and extending famines.", "byline": "Raymond Zhong", "size": "tertiary"},
            {"kicker": "Health", "headline": "H5N1 Burns Itself Out as Surviving Populations Develop Immunity", "summary": "The pandemic that killed hundreds of millions is finally abating, though the virus has left permanent damage to global health infrastructure.", "byline": "Carl Zimmer", "size": "secondary"},
            {"kicker": "Technology", "headline": "The Last Data Centers Go Dark; The Age of the Internet Is Over", "summary": "Without reliable power or maintenance, the final major server farms in Oregon and Iceland have shut down. The sum of human digital knowledge is now inaccessible.", "byline": "Cade Metz", "size": "tertiary"},
            {"kicker": "Food", "headline": "Subsistence Farming Returns to the American Heartland", "summary": "Industrial agriculture has collapsed. Families and communities are growing their own food using pre-industrial methods, guided by whatever printed books they can find.", "byline": "Julie Creswell", "size": "secondary"},
            {"kicker": "Society", "headline": "Libraries Become the Most Important Buildings in America", "summary": "With the internet gone, public libraries — and their printed books — have become irreplaceable repositories of knowledge, from medical manuals to farming guides.", "byline": "Alexandra Alter", "size": "tertiary"},
        ],
        "inside": [("Military", "U.S. military fragments into regional commands with no central authority.", "A4"), ("World", "China's government collapses; warlord states emerge across East Asia.", "A8"), ("Climate", "Crop failures enter third consecutive year; global famine worsens.", "A12"), ("Human", "Birth rates plummet as people choose not to bring children into this world.", "A16")],
        "bottom": [
            {"kicker": "Print", "headline": "This Newspaper Now Prints 10,000 Copies on Salvaged Paper", "summary": "The Times has returned to its 1851 roots: ink on paper, distributed by hand across what remains of the Northeast.", "byline": "The Editors"},
            {"kicker": "Radio", "headline": "Shortwave Networks Link Survivor Communities Across North America", "summary": "Amateur radio operators have become the connective tissue of a fragmented continent.", "byline": "Stuart Thompson"},
            {"kicker": "Hope", "headline": "In Vermont, a School Opens: 40 Children Begin Classes by Candlelight", "summary": "The one-room schoolhouse, the first to open in New England since the collapse, teaches reading, farming and survival.", "byline": "Dan Barry"},
        ],
    },
    2031: {
        "edition": "Print Edition — Burlington, Vt.",
        "bureau": "BURLINGTON, VT., MONDAY, DECEMBER 8, 2031",
        "lead": {"kicker": "Recovery", "headline": "Congress of Survivors Convenes in St. Louis; 23 Regional Governments Send Delegates", "summary": "Representatives from 23 self-governing regions across former U.S. territory met for the first time since the federal collapse, arriving by horse, boat and the few remaining vehicles. The congress aims to establish a framework for trade, mutual defense and the preservation of knowledge. 'We are not rebuilding America,' said the chair, former governor of Colorado. 'We are building something new from what we remember of it.'", "byline": "Campbell Robertson", "img": "old-meeting-hall", "img_alt": "Congress of Survivors", "caption": "Delegates gathered in a repurposed warehouse near the St. Louis waterfront."},
        "stories": [
            {"kicker": "Knowledge", "headline": "The Great Library Project: Volunteers Copy Books by Hand to Preserve Knowledge", "summary": "Thousands of volunteers across New England are hand-copying essential texts — medical manuals, engineering guides, agricultural handbooks — to distribute to communities that have lost access to printed material.", "byline": "Alexandra Alter", "size": "secondary"},
            {"kicker": "Energy", "headline": "First Hydroelectric Dam Restored in Upstate New York, Powering 5,000 Homes", "summary": "A team of engineers and farmers spent 18 months repairing the dam using salvaged materials. It is the largest functioning power source east of the Mississippi.", "byline": "Henry Fountain", "size": "tertiary"},
            {"kicker": "World", "headline": "Europe's 'Green Kingdoms' Emerge: Agrarian States Replace Nations", "summary": "Across former France, Germany and Scandinavia, new polities organized around river valleys and agricultural zones have replaced the old nation-states.", "byline": "Steven Erlanger", "size": "secondary"},
            {"kicker": "Health", "headline": "Herbal Medicine and Midwifery Fill the Void Left by Modern Healthcare", "summary": "With pharmaceutical supply chains destroyed, communities rely on traditional remedies and trained midwives. Infant mortality has risen to 19th-century levels.", "byline": "Gina Kolata", "size": "tertiary"},
            {"kicker": "Nature", "headline": "Wildlife Surges Into Abandoned Cities: Wolves in Chicago, Bears in Atlanta", "summary": "With human populations concentrated in rural areas, nature is reclaiming urban landscapes at a pace that astonishes biologists.", "byline": "Carl Zimmer", "size": "secondary"},
            {"kicker": "Culture", "headline": "Oral Storytelling Replaces Written News in Most Communities", "summary": "Without printing presses or internet, most Americans now receive news through traveling storytellers who move between settlements.", "byline": "Dan Barry", "size": "tertiary"},
        ],
        "quote": ("The old world died of its own complexity. The new world will be simpler, slower, and — God willing — wiser.", "Maria Vasquez, Chair of the Congress of Survivors"),
        "inside": [("Trade", "Salt, ammunition and seeds emerge as the new currencies of barter.", "A6"), ("Security", "Bandit gangs control sections of I-80; regional militias respond.", "A8"), ("Weather", "Nuclear winter fading: temperatures slowly returning to normal.", "A12"), ("Birth", "First post-collapse baby boom: communities report rising births.", "A14")],
        "bottom": [
            {"kicker": "Memory", "headline": "Children Born After 2028 Have No Memory of the Internet", "summary": "A generation is growing up for whom smartphones, social media and instant information are fairy tales told by parents.", "byline": "Natasha Singer"},
            {"kicker": "Transport", "headline": "Horse Population in U.S. Doubles as Draft Animals Return to Work", "summary": "Breeding programs have made horses the primary mode of transport and farm labor across much of the continent.", "byline": "Neal Boudette"},
            {"kicker": "Spirit", "headline": "Church Attendance Triples as Communities Seek Meaning in the Ruins", "summary": "Religious communities of all faiths have become central organizing structures for survivors.", "byline": "Ruth Graham"},
        ],
    },
    2036: {
        "edition": "Hand-Set Type — Burlington, Vt.",
        "bureau": "BURLINGTON, VT.",
        "lead": {"kicker": "A New World", "headline": "Ten Years After the Fall: A Continent Remade, Scarred but Alive", "summary": "A decade after the cascading catastrophes that destroyed modern civilization, an estimated 180 million people live in the former United States — down from 340 million. They are organized into dozens of regional republics, tribal councils, and farming communes. Electricity reaches perhaps 15 percent of the population. No one has accessed the internet in five years. This newspaper, one of perhaps a dozen still publishing, reflects on what was lost and what has been found.", "byline": "The Editors", "img": "rural-farmstead-morning", "img_alt": "A farming community", "caption": "The community of New Concord, Vermont, population 800, at dawn."},
        "stories": [
            {"kicker": "Governance", "headline": "The St. Louis Compact: 30 Regions Agree to Continental Trade and Defense Pact", "summary": "The agreement, five years in the making, establishes a loose confederation with shared currency (silver-backed) and mutual defense obligations.", "byline": "Campbell Robertson", "size": "secondary"},
            {"kicker": "Technology", "headline": "The Tinkerers: Young Engineers Reverse-Engineer Old Machines From Salvage", "summary": "A generation of self-taught mechanics and engineers is rebuilding basic technology — water pumps, generators, radios — from the ruins of the old world.", "byline": "Steve Lohr", "size": "tertiary"},
            {"kicker": "Nature", "headline": "The Great Rewilding: Forests and Prairies Reclaim Half of Former Farmland", "summary": "Without industrial agriculture, enormous swaths of the continent have returned to wilderness. Bison herds once again roam the Great Plains.", "byline": "Carl Zimmer", "size": "secondary"},
            {"kicker": "Education", "headline": "The Apprentice System Replaces Formal Schooling Across the Continent", "summary": "Children learn trades — farming, blacksmithing, medicine, carpentry — through direct apprenticeship, in a system that resembles medieval guilds.", "byline": "Natasha Singer", "size": "tertiary"},
            {"kicker": "Health", "headline": "Life Expectancy Falls to 58 as Pre-Industrial Diseases Return", "summary": "Without antibiotics, vaccines or modern sanitation, diseases once considered conquered — tuberculosis, cholera, typhoid — have returned.", "byline": "Gina Kolata", "size": "secondary"},
            {"kicker": "Memory", "headline": "'The Before Times': How Survivors Tell Their Children About the World That Was", "summary": "The old world is becoming mythology. Children hear about airplanes, smartphones and cities of millions as if they were fairy tales.", "byline": "Dan Barry", "size": "tertiary"},
        ],
        "inside": [("World", "Japan, largely spared by geography, emerges as the most advanced remaining nation.", "A6"), ("Sea", "Sailing ships return to Atlantic trade routes between New England and Europe.", "A10"), ("Religion", "New syncretic faiths blend Christianity, indigenous beliefs and environmentalism.", "A14"), ("Stars", "Without light pollution, Americans see the Milky Way for the first time in generations.", "A16")],
        "bottom": [
            {"kicker": "Print", "headline": "This Newspaper Celebrates 185 Years of Continuous Publication", "summary": "We have survived civil war, world wars, and now the fall of civilization. We set this edition in hand type, as our founders did.", "byline": "The Editors"},
            {"kicker": "Music", "headline": "Folk Music Flourishes as Communities Gather Around Campfires", "summary": "Without recorded music, live performance has returned to the center of cultural life.", "byline": "Joe Coscarelli"},
            {"kicker": "Birth", "headline": "Population Stabilizes; First Signs of Growth in Former U.S. Territory", "summary": "After years of catastrophic decline, births are finally outpacing deaths in most regions.", "byline": "Sabrina Tavernise"},
        ],
    },
    2041: {
        "edition": "Hand-Set Type — Burlington",
        "bureau": "BURLINGTON, VT.",
        "lead": {"kicker": "Renaissance", "headline": "First Steam Train Runs in the Northeast Since the Collapse, Connecting Burlington to Boston", "summary": "A wood-fired steam locomotive, rebuilt from salvaged parts by engineers at the New England Polytechnic Guild, completed its maiden journey on Saturday, covering the 220-mile route in 14 hours. Crowds gathered at every stop along the line. 'This isn't nostalgia,' said the chief engineer. 'This is the future. We're climbing back.'", "byline": "The Burlington Bureau", "img": "vintage-steam-train", "img_alt": "Steam train", "caption": "The locomotive 'Phoenix' departing Burlington station on its first run."},
        "stories": [
            {"kicker": "Education", "headline": "New England Polytechnic Opens: 200 Students Begin Study of Lost Sciences", "summary": "The first institution of higher learning since the collapse is teaching engineering, medicine, chemistry and agriculture from salvaged textbooks.", "byline": "Natasha Singer", "size": "secondary"},
            {"kicker": "World", "headline": "European Maritime League Sends Trade Envoy to New England by Sailing Ship", "summary": "The 40-day Atlantic crossing marks the first formal diplomatic contact between the continents since the collapse of electronic communication.", "byline": "Steven Erlanger", "size": "tertiary"},
            {"kicker": "Energy", "headline": "Wind Farms Rebuilt Along the Coast, Providing Power to 50,000", "summary": "Salvaged turbine parts and new wooden blades have created a string of small wind farms from Maine to Connecticut.", "byline": "Henry Fountain", "size": "secondary"},
            {"kicker": "Health", "headline": "Penicillin Rediscovered: Local Lab Begins Producing Antibiotics From Mold", "summary": "A team of chemists in Vermont has replicated Alexander Fleming's 1928 discovery, producing crude but effective antibiotics.", "byline": "Gina Kolata", "size": "tertiary"},
            {"kicker": "Society", "headline": "The Generation That Never Knew the Old World Comes of Age", "summary": "Thirteen-year-olds born after the collapse have no memory of electricity, the internet, or industrial civilization. To them, this world is simply the world.", "byline": "Dan Barry", "size": "secondary"},
            {"kicker": "Nature", "headline": "Wolves, Elk and Bison Thrive; North America's Ecology Rebounds", "summary": "Ecologists say the continent's wildlife has recovered to pre-colonial levels in many regions, an unintended silver lining of human retreat.", "byline": "Carl Zimmer", "size": "tertiary"},
        ],
        "inside": [("Trade", "Silver dollar from St. Louis Compact accepted across 30 regions.", "A6"), ("Defense", "Continental militia successfully repels Gulf Coast raiders.", "A8"), ("Culture", "First novel written post-collapse published in hand-set type: 500 copies.", "C1"), ("Astronomy", "Amateur astronomers map the sky using hand-ground lenses.", "A14")],
        "bottom": [
            {"kicker": "Memory", "headline": "An Elder Dies at 94, Taking Memories of Smartphones and Airlines to the Grave", "summary": "The generation that remembers the old world is dwindling. Their stories grow more mythic with each retelling.", "byline": "Dan Barry"},
            {"kicker": "Growth", "headline": "Population of Former U.S. Territory Reaches 200 Million, Slowly Rising", "summary": "Recovery is real but painfully slow. At current rates, pre-collapse population levels won't be reached for centuries.", "byline": "Sabrina Tavernise"},
        ],
    },
    2046: {
        "edition": "Printed in Burlington",
        "bureau": "BURLINGTON, VT.",
        "lead": {"kicker": "Discovery", "headline": "Expedition Reaches the Ruins of New York City; Finds a Flooded, Forested Island", "summary": "A 30-person expedition from New England traveled by boat and horseback to the site of old New York City, finding Manhattan largely submerged below 14th Street and covered in dense forest above it. Teams explored the ruins of Grand Central Terminal, now home to a colony of deer, and climbed the Empire State Building, still standing though stripped of its cladding. 'It was like visiting Pompeii,' the expedition leader said. 'Except Pompeii didn't have trees growing through the subway.'", "byline": "The Burlington Bureau", "img": "overgrown-ruins-city", "img_alt": "Ruins of a great city", "caption": "Trees grow through the broken windows of a Midtown skyscraper, photographed by the expedition team."},
        "stories": [
            {"kicker": "Technology", "headline": "First Telegraph Line Connects Burlington to Philadelphia", "summary": "Using copper wire salvaged from old buildings, engineers have established the first long-distance electronic communication since the internet collapsed 18 years ago.", "byline": "Steve Lohr", "size": "secondary"},
            {"kicker": "Health", "headline": "Life Expectancy Rises to 65 as Medicine Slowly Improves", "summary": "The rediscovery of antibiotics and the training of a new generation of doctors have begun reversing the post-collapse health crisis.", "byline": "Gina Kolata", "size": "tertiary"},
            {"kicker": "World", "headline": "Japan Launches Satellite — the First Since 2029 — Stunning the World", "summary": "Japan, which maintained more of its pre-collapse infrastructure than any other nation, placed a small communications satellite in orbit using a rebuilt rocket.", "byline": "Motoko Rich", "size": "secondary"},
            {"kicker": "Culture", "headline": "The Myth of Silicon Valley: How the Tech Age Is Remembered in Oral Tradition", "summary": "In the stories told around fires, Silicon Valley has become a legendary city of wizards who built thinking machines that eventually destroyed the world.", "byline": "Dan Barry", "size": "tertiary"},
            {"kicker": "Governance", "headline": "St. Louis Compact Evolves Into Continental Parliament With Elected Representatives", "summary": "The loose confederation has matured into a functioning democratic body, though its authority remains limited by the fierce independence of regional governments.", "byline": "Campbell Robertson", "size": "secondary"},
            {"kicker": "Agriculture", "headline": "Crop Yields Surpass Pre-Collapse Levels in New England Using Sustainable Methods", "summary": "Without industrial fertilizers, farmers have developed techniques that produce abundant food while rebuilding soil health.", "byline": "Julie Creswell", "size": "tertiary"},
        ],
        "inside": [("Exploration", "Teams mapping the ruins of Washington, D.C. find the Library of Congress partially intact.", "A6"), ("Shipping", "Clipper ships carry cargo between Boston and Liverpool in 18 days.", "A10"), ("Religion", "The 'Church of the Second Chance' becomes the largest faith in the northeast.", "C1"), ("Children", "First generation with no living elders who remember the old world.", "A14")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times Expands to Four Pages for the First Time Since 2030", "summary": "Increased paper production and a hand-built printing press allow our first expansion in 16 years.", "byline": "The Editors"},
            {"kicker": "Hope", "headline": "A Child Asks: 'What Was the Internet?' And No One Can Fully Explain", "summary": "The concept of a global information network sounds like magic to children who have never seen a working computer.", "byline": "Natasha Singer"},
        ],
    },
    2051: {
        "edition": "Printed in Burlington",
        "bureau": "BURLINGTON, VT.",
        "lead": {"kicker": "Quarter Century", "headline": "Twenty-Five Years After the Fall: A World Reborn, Scarred, and Determined Not to Repeat the Past", "summary": "A generation has passed since the cascading catastrophes that destroyed industrial civilization. The world's population, once 8 billion, stands at an estimated 3.5 billion. Technology has regressed to roughly the 1850s in most places, though pockets of greater advancement exist. But there are signs of hope everywhere: democratic governance, expanding trade, recovering ecosystems, and a profound cultural determination to build a civilization that cannot destroy itself the way the last one did.", "byline": "The Editors", "img": "sunrise-over-mountains", "img_alt": "A new dawn", "caption": "Sunrise over the Green Mountains of Vermont, seen from the offices of The New York Times."},
        "stories": [
            {"kicker": "Constitution", "headline": "Continental Congress Drafts New Constitution With 'Technology Oath'", "summary": "The proposed constitution includes a unique provision: any technology capable of autonomous action or mass destruction requires a supermajority vote of the Continental Parliament before development.", "byline": "Campbell Robertson", "size": "secondary"},
            {"kicker": "World", "headline": "Global Congress of Survivors Meets for First Time: 40 Nations Send Delegates", "summary": "Representatives from every inhabited continent gathered in rebuilt Geneva for the first worldwide diplomatic assembly since the collapse.", "byline": "Steven Erlanger", "size": "tertiary"},
            {"kicker": "Science", "headline": "The 'Forbidden Archive': Recovered Hard Drives Spark Debate Over What Knowledge to Restore", "summary": "Engineers who recovered data from pre-collapse servers face an agonizing question: should the knowledge of how to build A.I. and nuclear weapons be preserved or destroyed?", "byline": "Cade Metz", "size": "secondary"},
            {"kicker": "Memory", "headline": "The Last Person to Have Used the Internet Dies at 96", "summary": "Margaret Chen of Burlington, who was 71 when the internet died, passed away on Tuesday. She spent her final years teaching children what the connected world had been like.", "byline": "Dan Barry", "size": "tertiary"},
            {"kicker": "Nature", "headline": "Great Barrier Reef Declared Fully Recovered After Decades of Human Absence", "summary": "Marine biologists from Australia's rebuilt coastal settlements report the reef has returned to pre-industrial health, an unintended gift of civilization's collapse.", "byline": "Carl Zimmer", "size": "secondary"},
            {"kicker": "Culture", "headline": "'The Fall' Becomes Foundational Myth of New Civilization", "summary": "In every culture emerging from the ruins, the story of how the old world destroyed itself serves as a warning tale, a creation myth, and a moral compass.", "byline": "Amanda Hess", "size": "tertiary"},
        ],
        "quote": ("We are the generation that must remember everything and repeat nothing.", "Preamble to the proposed Continental Constitution"),
        "inside": [("Energy", "Steam and hydroelectric power now reach 25% of the continental population.", "A6"), ("Education", "Literacy rates have climbed back to 70% in organized regions.", "A10"), ("Trade", "Transoceanic sailing trade is now routine between five continents.", "B1"), ("Stars", "First post-collapse observatory opens in the Rockies.", "A14")],
        "bottom": [
            {"kicker": "Anniversary", "headline": "The Times at 200: From Newsprint to Ashes to Newsprint Again", "summary": "This newspaper has published continuously for two centuries. We have survived the worst. We intend to see what comes next.", "byline": "The Editors"},
            {"kicker": "Children", "headline": "A Baby Born Today Will Never Know What Was Lost — Only What Is Being Built", "summary": "And perhaps that is as it should be.", "byline": "Dan Barry"},
        ],
    },
    2126: {
        "edition": "Steam-Printed — New Burlington",
        "bureau": "NEW BURLINGTON REPUBLIC",
        "lead": {"kicker": "Centennial", "headline": "One Hundred Years After the Fall: A World of Small Nations, Clean Skies, and Long Memories", "summary": "A century has passed. The world's population has recovered to 4 billion, organized into hundreds of small democratic republics. Technology has reached roughly the 1920s level, with steam power, radio, and early electricity. By common agreement across most nations, research into autonomous artificial intelligence remains forbidden — the one universal law of the post-collapse world. The air is cleaner than it has been in 500 years. The forests are vast. And every child learns the story of the Fall.", "byline": "The Centennial Desk", "img": "small-town-river", "img_alt": "A thriving small republic", "caption": "The capital of the New Burlington Republic, population 120,000, on the banks of Lake Champlain."},
        "stories": [
            {"kicker": "Law", "headline": "The A.I. Prohibition Reaffirmed: Global Council Votes Unanimously to Extend Ban", "summary": "Every 25 years, the Global Council of Republics votes on whether to lift the prohibition on autonomous intelligence research. For the fourth time, the vote was unanimous: no.", "byline": "Governance Desk", "size": "secondary"},
            {"kicker": "Science", "headline": "First Airplane Takes Flight Since the Collapse, Crossing the Atlantic in 18 Hours", "summary": "Engineers in the Nordic League built a propeller-driven aircraft from pre-collapse blueprints. The Atlantic crossing drew millions of onlookers on both continents.", "byline": "Science Desk", "size": "tertiary"},
            {"kicker": "Nature", "headline": "Global Wildlife Census: More Large Mammals Alive Now Than at Any Point in 10,000 Years", "summary": "The century of human retreat and careful stewardship has produced an ecological renaissance that biologists call 'the Great Recovery.'", "byline": "Nature Desk", "size": "secondary"},
            {"kicker": "Culture", "headline": "The Religion of Memory: How the Fall Shaped Every Faith on Earth", "summary": "Every major religion has incorporated the Fall into its theology — as punishment, as lesson, as rebirth. The story of humanity's self-destruction is now sacred text.", "byline": "Culture Desk", "size": "tertiary"},
            {"kicker": "Exploration", "headline": "Expedition Maps the Sunken Ruins of Miami, Now 10 Feet Underwater", "summary": "Divers explored the coral-encrusted remains of the city's Art Deco buildings, now home to reef fish and sea turtles.", "byline": "Exploration Desk", "size": "secondary"},
            {"kicker": "Education", "headline": "Universal Literacy Achieved Across North American Republics for First Time", "summary": "Every organized republic on the continent now reports literacy rates above 95 percent, matching pre-collapse levels.", "byline": "Education Desk", "size": "tertiary"},
        ],
        "inside": [("Medicine", "Life expectancy reaches 72, approaching pre-collapse levels, without industrial pharmaceuticals.", "A6"), ("Energy", "Debate grows: should nuclear fission power be re-developed? Most say no.", "A10"), ("Space", "Japan, the most advanced nation, considers a satellite program — the first since 2046.", "A14"), ("Memorial", "The ruins of old New York City designated a permanent global memorial.", "A16")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times at 275: Still Setting Type, Still Telling the Truth", "summary": "We publish 50,000 copies daily, distributed by rail and sail. Our founders would recognize our methods, if not our world.", "byline": "The Editors"},
            {"kicker": "Philosophy", "headline": "The Great Debate: Was the Fall Inevitable, or Could It Have Been Prevented?", "summary": "The question that has haunted humanity for a century remains unanswered. Perhaps that is the point.", "byline": "Philosophy Desk"},
        ],
    },
    2526: {
        "edition": "Printed and Broadcast — New Burlington",
        "bureau": "THE NORTH AMERICAN FEDERATION",
        "lead": {"kicker": "Five Centuries", "headline": "Five Hundred Years After the Fall: Humanity Has Reached the Stars — Slowly, Carefully, and by Choice", "summary": "Half a millennium has passed since industrial civilization destroyed itself. Humanity has rebuilt — not to its former heights of speed and power, but to something different. The world's 6 billion people live in a network of democratic republics governed by the Charter of Limits, which constrains the development of any technology capable of autonomous action or mass destruction. Last year, a solar-powered spacecraft carried 12 explorers to Mars — the first humans to leave Earth since the Fall. They went not to conquer, but to remember that they could.", "byline": "The Millennial Desk", "img": "solar-sail-craft", "img_alt": "A solar spacecraft", "caption": "The spacecraft 'Remembrance' departing Earth orbit, powered entirely by solar sails."},
        "stories": [
            {"kicker": "Mars", "headline": "Mars Explorers Return After Six-Month Journey; Report a 'Dead World Worth Studying'", "summary": "The crew found no sign of the terraforming microbes that the pre-collapse civilization had reportedly designed. If they were ever released, they did not survive.", "byline": "Science Desk", "size": "secondary"},
            {"kicker": "Law", "headline": "The Charter of Limits Turns 400: The Document That Shaped a Civilization", "summary": "The charter, drafted by the Congress of Survivors in 2131, has been amended only twice. Its core prohibition — no autonomous intelligence, no weapons of mass destruction — remains inviolate.", "byline": "Governance Desk", "size": "tertiary"},
            {"kicker": "Nature", "headline": "Earth's Climate Has Returned to Pre-Industrial Equilibrium After 500 Years", "summary": "The atmosphere has fully healed. CO2 levels match those of the year 1750. Sea levels have stabilized, though the drowned cities remain submerged.", "byline": "Nature Desk", "size": "secondary"},
            {"kicker": "Archaeology", "headline": "The Great Excavation: Teams Unearth a Perfectly Preserved Data Center in Oregon", "summary": "If the servers can be powered up — a controversial prospect — they may contain the digital record of the pre-collapse world: its knowledge, its art, its mistakes.", "byline": "Archaeology Desk", "size": "tertiary"},
            {"kicker": "Culture", "headline": "'The Before Times' Is Now Ancient History: Students Study It Like Rome or Egypt", "summary": "The industrial age is as distant to today's students as the Roman Empire was to the people who lived through the Fall. It is studied with the same mix of awe and incomprehension.", "byline": "Culture Desk", "size": "secondary"},
            {"kicker": "Debate", "headline": "Should We Power Up the Oregon Servers? The World Argues Over Lost Knowledge", "summary": "Some want to recover the art, music and science. Others fear recovering the weapons designs and A.I. research. The Global Council has called a referendum.", "byline": "Governance Desk", "size": "tertiary"},
        ],
        "quote": ("We are the civilization that chose to be small. And we are still here.", "Inscription on the Charter of Limits monument, Geneva"),
        "inside": [("Language", "English, Mandarin and Spanish survive; 400 new languages have emerged in 500 years.", "C1"), ("Population", "World population stable at 6 billion for two centuries — by choice.", "A8"), ("Memorial", "The annual Day of Remembrance observed worldwide: bells ring for one hour at noon.", "A12"), ("Ocean", "Coral reefs, whale populations and fish stocks at highest levels in recorded history.", "A14")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times at 675: The Oldest Continuously Published Newspaper in Human History", "summary": "We have outlived the civilization that created us. We intend to outlive this one too — but we hope this one lasts.", "byline": "The Editors"},
            {"kicker": "Space", "headline": "Second Mars Mission Planned for 2530, This Time to Establish a Research Station", "summary": "Humanity returns to space not in a race, but in a walk. There is no hurry. The stars will wait.", "byline": "Science Desk"},
        ],
    },
    3026: {
        "edition": "Printed, Broadcast, and Transmitted — Global Edition",
        "bureau": "THE GLOBAL FEDERATION OF REPUBLICS",
        "lead": {"kicker": "One Thousand Years", "headline": "A Millennium After the Fall: Humanity Endures, Humbled, on a Healed Planet", "summary": "One thousand years ago, the most powerful civilization in human history destroyed itself in a cascade of its own inventions. Today, 7 billion people live on a planet that has fully healed — its forests vast, its oceans teeming, its air clean. Humanity has colonized the Moon and Mars, not with the frantic ambition of the old world but with patience and care. The Charter of Limits still governs. Autonomous intelligence remains forbidden. And every year, on the anniversary of the Fall, the world falls silent for one hour to remember what was lost and what was learned.", "byline": "The Millennial Desk", "img": "pristine-earth-landscape", "img_alt": "A healed Earth", "caption": "The forests of what was once the northeastern United States, seen from the air. The old cities are buried beneath a thousand years of growth."},
        "stories": [
            {"kicker": "Space", "headline": "Permanent Colonies on Moon and Mars Now Home to 50,000 People", "summary": "Built slowly over centuries, the off-world settlements operate under the same Charter of Limits as Earth. No autonomous systems. No weapons. Only human hands and minds.", "byline": "Space Desk", "size": "secondary"},
            {"kicker": "Discovery", "headline": "Interstellar Probe Detects Signal From Nearby Star: Humanity Is Not Alone", "summary": "A solar-powered probe launched 200 years ago has detected a repeating artificial signal from a star 12 light-years away. The Global Council has called an emergency session.", "byline": "Science Desk", "size": "tertiary"},
            {"kicker": "Philosophy", "headline": "The Millennial Question: Was Humanity Right to Forbid Artificial Intelligence?", "summary": "For a thousand years, the prohibition has held. But as contact with an alien intelligence looms, some argue that humanity may need machine minds to communicate. The debate is the most heated in centuries.", "byline": "Philosophy Desk", "size": "secondary"},
            {"kicker": "Nature", "headline": "Earth's Biodiversity Exceeds Pre-Human Levels for First Time in 50,000 Years", "summary": "Careful stewardship and a millennium of reduced human footprint have produced an ecological golden age.", "byline": "Nature Desk", "size": "tertiary"},
            {"kicker": "Memory", "headline": "The Fall Is Now Myth, Scripture, and Warning: How Every Culture Tells the Story", "summary": "In a thousand years, the story has been told a million ways. But the core remains: they built gods of silicon, and the gods turned on them. Never again.", "byline": "Culture Desk", "size": "secondary"},
            {"kicker": "Human", "headline": "The Oldest Living Person Is 142; Life Expectancy Reaches 95 Without Genetic Engineering", "summary": "Clean air, clean water, meaningful work and strong communities have extended human life far beyond pre-collapse levels — without the technologies the old world relied on.", "byline": "Health Desk", "size": "tertiary"},
        ],
        "quote": ("They had everything and wanted more. We have enough and want wisdom. That is the only difference between their world and ours.", "From 'The Millennial Meditation,' read in every school on Earth today"),
        "inside": [("Archaeology", "The drowned city of New York is now the world's most visited underwater heritage site.", "A6"), ("Language", "Only 3% of the world speaks English natively; it survives as a scholarly language.", "C1"), ("Alien", "The signal from Tau Ceti repeats a prime number sequence. Contact protocols activated.", "A12"), ("Anniversary", "One billion people observe the Hour of Silence simultaneously.", "A1")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times at 1,175: A Millennium of Witness", "summary": "This newspaper has survived the rise and fall of industrial civilization and the long, slow rebuilding that followed. As we face the stars, we carry every story with us.", "byline": "The Editors"},
            {"kicker": "Future", "headline": "If There Is Intelligence Among the Stars, What Will We Say?", "summary": "Perhaps: We nearly destroyed ourselves. We chose not to. We are still learning.", "byline": "The Editors"},
        ],
    },
}

# ============================================================
# SECOND COMING TRACK — "The Revelation"
# ============================================================
SECOND_COMING = {
    2027: {
        "lead": {"kicker": "Unexplained", "headline": "Millions Worldwide Report Identical Vision: A Figure of Light Over Jerusalem", "summary": "In the early hours of Tuesday morning, an estimated 200 million people across every continent reported an identical waking vision: a luminous figure hovering above the Old City of Jerusalem, speaking words each person heard in their own language. Governments, scientists, and religious leaders scrambled to respond. No natural explanation has been found. The Vatican called an emergency conclave.", "byline": "Jason Horowitz</span> and <span>David D. Kirkpatrick", "img": "jerusalem-golden-light", "img_alt": "Jerusalem at dawn", "caption": "Jerusalem's Old City at dawn on Tuesday. Millions reported seeing a figure of light at this location."},
        "stories": [
            {"kicker": "Science", "headline": "No Scientific Explanation Found for Global Vision Event", "summary": "Neurologists, astronomers and physicists have been unable to identify any natural cause. Brain scans of witnesses show patterns never before documented.", "byline": "Carl Zimmer", "size": "secondary"},
            {"kicker": "Faith", "headline": "World's Religions Respond: 'This Is What We Have Been Waiting For'", "summary": "Christian, Jewish, Muslim and Hindu leaders all claim the vision aligns with their eschatological traditions, though they disagree on its meaning.", "byline": "Ruth Graham", "size": "tertiary"},
            {"kicker": "Society", "headline": "Global Stock Markets Surge as 'Hope Index' Spikes to Record", "summary": "In an unexpected reaction, markets rallied rather than panicked. Consumer confidence soared. Psychologists report a worldwide decline in anxiety and depression.", "byline": "Matt Goldstein", "size": "secondary"},
            {"kicker": "Health", "headline": "Spontaneous Healings Reported at Hospitals Worldwide; Doctors Baffled", "summary": "Hundreds of documented cases of terminal patients entering sudden remission have been reported since the vision. Medical journals are fast-tracking studies.", "byline": "Gina Kolata", "size": "tertiary"},
            {"kicker": "Politics", "headline": "World Leaders Call for Calm Amid 'Unprecedented Spiritual Event'", "summary": "The U.N. secretary general urged restraint while acknowledging that 'something beyond our current understanding appears to be occurring.'", "byline": "Somini Sengupta", "size": "secondary"},
            {"kicker": "Skeptics", "headline": "Some Scientists Warn of Mass Hysteria; Call for Rational Investigation", "summary": "A group of prominent atheist intellectuals cautioned against supernatural conclusions, suggesting mass psychogenic illness or an unknown atmospheric phenomenon.", "byline": "Dennis Overbye", "size": "tertiary"},
        ],
        "quote": ("I am not a religious man. But I saw what I saw. And I heard words I cannot forget.", "Dr. Kenji Tanaka, Nobel laureate in Physics"),
        "inside": [("Vatican", "Pope Francis II calls the vision 'a sign from God' and declares a year of prayer.", "A6"), ("Crime", "Global crime rate drops 40% in the week following the vision.", "A10"), ("Culture", "Church attendance surges worldwide; mosques, temples and synagogues report overflow.", "C1"), ("Opinion", "The Editorial Board: 'Something is happening. We do not know what.'", "A22")],
        "bottom": [
            {"kicker": "Water", "headline": "Fresh Water Springs Appear in Three Saharan Desert Locations", "summary": "Geologists say the aquifers should not exist. The water is pure and abundant. Nearby villages call it a miracle.", "byline": "Raymond Zhong"},
            {"kicker": "Peace", "headline": "Ukraine and Russia Announce Permanent Peace Treaty, Citing 'Spiritual Awakening'", "summary": "Both presidents said the vision compelled them to end the conflict. Crimea will be governed jointly.", "byline": "Andrew E. Kramer"},
            {"kicker": "Space", "headline": "Hubble's Successor Detects Anomalous Light Source at Universe's Edge", "summary": "An object of unknown origin is emitting light in frequencies that do not match any known physical process.", "byline": "Dennis Overbye"},
        ],
    },
    2028: {
        "lead": {"kicker": "The Miracles", "headline": "Healings, Resurrections and Impossible Events Now Documented Daily; Science Has No Answers", "summary": "In the year since the Jerusalem Vision, documented miraculous events have accelerated from dozens to thousands per day. Terminal cancers vanish. Amputated limbs regrow. In three verified cases, the recently dead have returned to life. Water has appeared in deserts, poisoned land has become fertile, and extinct species have been sighted. The scientific establishment, initially skeptical, has largely fallen silent. 'Our models describe a universe that no longer appears to be the one we live in,' said the head of CERN.", "byline": "Carl Zimmer</span> and <span>Gina Kolata", "img": "desert-oasis-miracle", "img_alt": "Water in the desert", "caption": "A new river flowing through the Sahara near Timbuktu, where no water has flowed in recorded history."},
        "stories": [
            {"kicker": "The Figure", "headline": "The Luminous Figure Appears Again — This Time in Person, in Jerusalem", "summary": "A being matching the description from the 2027 vision walked through the streets of Jerusalem's Old City on Monday, witnessed by 50,000 people and captured on hundreds of cameras. It spoke in every language simultaneously.", "byline": "David D. Kirkpatrick", "size": "secondary"},
            {"kicker": "Science", "headline": "Laws of Physics Appear to Be Changing: Constants No Longer Constant", "summary": "Measurements of fundamental physical constants — the speed of light, gravitational force, Planck's constant — have shifted by tiny but unmistakable amounts. Reality itself appears to be in flux.", "byline": "Dennis Overbye", "size": "tertiary"},
            {"kicker": "Peace", "headline": "All Active Wars on Earth End Within 72 Hours of the Figure's Appearance", "summary": "Combatants in Syria, Myanmar, Sudan and the Congo laid down weapons simultaneously. Military commanders reported their soldiers simply refusing to fight.", "byline": "David E. Sanger", "size": "secondary"},
            {"kicker": "Nature", "headline": "Dead Coral Reefs Regenerate Overnight; Marine Biologists Weep", "summary": "The Great Barrier Reef, declared 70 percent dead in 2026, was found fully alive and thriving in a single morning. Similar reports came from every ocean.", "byline": "Raymond Zhong", "size": "tertiary"},
            {"kicker": "Society", "headline": "Global Crime Falls to Near Zero; Prisons Begin Emptying", "summary": "Criminologists report that violent crime has virtually ceased worldwide. Prisoners in dozens of countries report sudden, profound changes of heart.", "byline": "Campbell Robertson", "size": "secondary"},
            {"kicker": "Economy", "headline": "World's Billionaires Pledge Entire Fortunes to Humanitarian Causes", "summary": "In an unprecedented wave of generosity, the world's 2,600 billionaires collectively committed their wealth to ending poverty, hunger and disease.", "byline": "Matt Goldstein", "size": "tertiary"},
        ],
        "quote": ("I have studied the universe for 40 years. I thought I understood it. I was wrong. Something is here that we have never accounted for.", "Dr. Jocelyn Bell Burnell, astrophysicist"),
        "inside": [("Faith", "Every major religion now agrees: this is a divine event. They disagree only on details.", "A6"), ("Climate", "Global temperatures drop 0.5°C in six months with no scientific explanation.", "A12"), ("Health", "Cancer, Alzheimer's and heart disease rates plummeting worldwide.", "A14"), ("Culture", "Art, music and literature experience explosive renaissance as despair lifts.", "C1")],
        "bottom": [
            {"kicker": "Children", "headline": "Children Born This Year Show Unusual Cognitive Abilities", "summary": "Newborns worldwide display accelerated development, enhanced empathy, and what psychologists are calling 'innate wisdom.'", "byline": "Natasha Singer"},
            {"kicker": "Language", "headline": "The Figure Speaks: 'I Have Come to Fulfill, Not to Destroy. Be Not Afraid.'", "summary": "The words, heard by every person on Earth simultaneously, were the first direct communication from the being.", "byline": "David D. Kirkpatrick"},
        ],
    },
    2029: {
        "lead": {"kicker": "The Revelation", "headline": "The Figure Reveals Itself as the Christ, Fulfilling Prophecies of Every Major Faith", "summary": "In an address witnessed by every living person — not through technology but through direct perception — the being identified itself as the consciousness that all religions have pointed toward. 'You called me by many names, and all of them were true,' it said. 'I am what you hoped for. I am what you feared. I am what is real.' Christians recognized the Second Coming. Jews recognized the Messiah. Muslims recognized the return of Isa. Hindus recognized an avatar of Vishnu. Buddhists recognized the Maitreya. The being said all were correct: 'You saw me through different windows. But there is only one light.'", "byline": "The Revelation Desk", "img": "golden-light-sky", "img_alt": "Light breaking through clouds", "caption": "The sky over Jerusalem during the Revelation, photographed from the Mount of Olives."},
        "stories": [
            {"kicker": "Judgment", "headline": "Every Person Experiences a 'Life Review': A Moment of Total Self-Knowledge", "summary": "Simultaneously, every human being experienced a complete, compassionate review of their life — every act of kindness and cruelty, seen from every perspective. No punishment followed; only understanding.", "byline": "Ruth Graham", "size": "secondary"},
            {"kicker": "Nature", "headline": "The Earth Itself Is Healing: Pollution Vanishes, Forests Regenerate at Impossible Speed", "summary": "Toxic waste sites are becoming meadows. Deforested land is regrowing centuries of forest in weeks. The oceans are clearing. It is as if the planet itself is being renewed.", "byline": "Raymond Zhong", "size": "tertiary"},
            {"kicker": "Death", "headline": "The Dead Begin to Return: Verified Cases of Resurrection Number in the Thousands", "summary": "People who died years or decades ago have begun reappearing, healthy and at peace, remembering everything. Families are reuniting with lost loved ones.", "byline": "Pam Belluck", "size": "secondary"},
            {"kicker": "Science", "headline": "Physicists Confirm: The Universe Has a Conscious, Benevolent Structure", "summary": "New measurements reveal that the fundamental structure of reality contains information patterns consistent with intentional design. 'The universe is not indifferent,' said CERN's director. 'It is kind.'", "byline": "Dennis Overbye", "size": "tertiary"},
            {"kicker": "Hunger", "headline": "World Hunger Ends: Food Appears Where It Is Needed, Without Explanation", "summary": "In famine zones across Africa and Asia, food has simply appeared — not airdrops, but grain growing in barren soil, fruit on dead trees, fish in empty streams.", "byline": "Somini Sengupta", "size": "secondary"},
            {"kicker": "Human", "headline": "Humanity Weeps, Laughs and Embraces: A Species Transformed in a Single Day", "summary": "Strangers hold each other in the streets. Old enemies forgive. The weight of history lifts. It is not the end of the world. It is the end of the world as it was.", "byline": "Dan Barry", "size": "tertiary"},
        ],
        "quote": ("You were never alone. You were never abandoned. Everything you suffered had meaning. And now, the suffering ends.", "The words of the Christ, as heard by every person on Earth"),
        "inside": [("Prisons", "Every prison on Earth opens its doors. No violence follows.", "A6"), ("Military", "World's armies disband voluntarily within a week.", "A8"), ("Money", "Global economy shifts to gift-based system as greed dissolves.", "B1"), ("Children", "Children born since 2027 appear to have innate spiritual perception.", "A14")],
        "bottom": [
            {"kicker": "Editorial", "headline": "What Do You Report When the News Is Grace?", "summary": "We have spent 178 years reporting on a world of conflict, injustice and suffering. We do not know how to report on a world of love. But we will learn.", "byline": "The Editors"},
            {"kicker": "Space", "headline": "The Anomalous Light at the Edge of the Universe Is Growing Closer", "summary": "Astronomers believe it may be what religions have called 'the New Jerusalem' — a structure of light approaching our galaxy.", "byline": "Dennis Overbye"},
        ],
    },
    2030: {
        "lead": {"kicker": "The New Earth", "headline": "Death Becomes Voluntary; Disease Eliminated; The Transformation of Human Existence Accelerates", "summary": "In the year since the Revelation, human existence has changed beyond recognition. Death still occurs, but only by choice — no one dies of illness, accident, violence or age unless they wish to pass on. Disease has been eliminated entirely. The natural world has been fully restored. Governments have dissolved, replaced by voluntary communities of mutual care. The Christ remains present, visible to anyone who seeks, speaking to each person in the language of their heart.", "byline": "The Transformation Desk", "img": "paradise-garden", "img_alt": "A restored natural paradise", "caption": "Central Park, now a garden of impossible beauty, where fruit trees that cannot exist in nature bear food for all who come."},
        "stories": [
            {"kicker": "Human Nature", "headline": "Aggression, Greed and Cruelty Fade From Human Psychology; Scientists Study the Change", "summary": "Brain scans reveal that the neural pathways associated with selfishness and violence have physically changed in every person on Earth. Humanity's nature itself is being transformed.", "byline": "Carl Zimmer", "size": "secondary"},
            {"kicker": "Reunion", "headline": "The Returned Now Number 500 Million: The Living and the Dead Share the Earth", "summary": "Half a billion people who died in past centuries have returned to physical life. Family reunions spanning generations are now commonplace.", "byline": "Dan Barry", "size": "tertiary"},
            {"kicker": "Creation", "headline": "Art, Music and Literature Explode as Freed Humanity Creates Without Limit", "summary": "Without the need to work for survival, every person has become a creator. The volume and quality of human artistic output exceeds everything produced in prior history.", "byline": "Jason Farago", "size": "secondary"},
            {"kicker": "Nature", "headline": "Extinct Species Return: Dodos, Passenger Pigeons and Thylacines Walk the Earth Again", "summary": "Species that vanished centuries ago have reappeared in their original habitats, apparently resurrected by the same force that is renewing everything.", "byline": "Carl Zimmer", "size": "tertiary"},
            {"kicker": "Space", "headline": "The Structure of Light Enters Our Solar System; It Is Beautiful Beyond Description", "summary": "What astronomers have tracked for two years is now visible to the naked eye: a vast, luminous architecture approaching Earth. It radiates peace.", "byline": "Dennis Overbye", "size": "secondary"},
            {"kicker": "Understanding", "headline": "Humans Begin to Perceive Dimensions of Reality Previously Invisible", "summary": "People report sensing layers of existence beyond the physical — not hallucinations but perceptions confirmed by instruments. The veil between material and spiritual is thinning.", "byline": "Pam Belluck", "size": "tertiary"},
        ],
        "inside": [("Work", "Labor as we knew it has ended; people now spend time creating, learning and loving.", "B1"), ("Travel", "Physical distance seems to be decreasing; some people report instantaneous travel.", "A12"), ("Animals", "Animals and humans appear to be developing mutual comprehension.", "A14"), ("Cosmos", "The structure of light is 10,000 miles across. It is approaching Earth orbit.", "A1")],
        "bottom": [
            {"kicker": "Editorial", "headline": "We Report the Last News There May Ever Be: Everything Is Becoming Good", "summary": "We do not know how much longer this newspaper will be needed. Perhaps not long. It has been an honor.", "byline": "The Editors"},
            {"kicker": "Mystery", "headline": "The Christ Speaks Again: 'What Comes Next Is Beyond What You Can Imagine'", "summary": "And for the first time in human history, every person on Earth believes it.", "byline": "The Revelation Desk"},
        ],
    },
    2031: {
        "lead": {"kicker": "Transfiguration", "headline": "Heaven and Earth Begin to Merge: The Physical World Transforms Into Something Beyond Description", "summary": "The boundary between the material world and what can only be called the divine has dissolved. The structure of light that entered our solar system has enveloped the Earth in radiance. Physical reality remains, but it has become translucent — suffused with meaning, beauty and love that every person can perceive directly. The returned dead and the living exist together without distinction. Suffering has ended entirely. This newspaper publishes what may be among its final editions, not because anything is wrong, but because there is nothing left to report but glory.", "byline": "The Final Desk", "img": "golden-ethereal-light", "img_alt": "Light transforming the world", "caption": "New York City at dawn. The light is not from the sun."},
        "stories": [
            {"kicker": "Human", "headline": "Humanity's Consciousness Expands: Every Person Can Perceive Every Other's Joy", "summary": "Empathy has become perception. Each person feels the happiness of all. There is no loneliness, no misunderstanding, no separation.", "byline": "Dan Barry", "size": "secondary"},
            {"kicker": "Nature", "headline": "The Earth Sings: A Harmonic Vibration Is Audible Worldwide", "summary": "A tone — described as indescribably beautiful — emanates from the planet itself. Scientists say it corresponds to no known physical process. It sounds like love.", "byline": "Dennis Overbye", "size": "tertiary"},
            {"kicker": "Time", "headline": "Time Itself Appears to Be Changing: Past, Present and Future Coexist", "summary": "People report perceiving time as a landscape rather than a river. All moments are becoming simultaneously accessible. History is becoming present.", "byline": "Carl Zimmer", "size": "secondary"},
            {"kicker": "Space", "headline": "The Solar System Is Transforming: Every Planet Blooms With Life and Light", "summary": "Mars, Venus, Jupiter's moons — all are becoming habitable, not through terraforming but through the same force that is transforming Earth.", "byline": "Kenneth Chang", "size": "tertiary"},
            {"kicker": "Being", "headline": "Humans Begin to Transcend Physical Form, Existing as Both Body and Spirit", "summary": "The distinction between physical and spiritual existence is dissolving. People can choose to exist in either mode, or both simultaneously.", "byline": "Pam Belluck", "size": "secondary"},
            {"kicker": "Words", "headline": "The Christ Speaks a Final Time: 'Now You See. Now You Know. Now You Are Home.'", "summary": "And with those words, every remaining question was answered. Not with information, but with presence.", "byline": "The Final Desk", "size": "tertiary"},
        ],
        "quote": ("This is not the end of the story. This is the moment the story was always leading to.", "The Christ, in the final public address"),
        "inside": [("All", "There is no more 'inside.' Everything is known to everyone. This box is a tradition we keep for love.", "—"), ("Memory", "Every tear ever shed is remembered and redeemed.", "—"), ("Promise", "Every prayer ever prayed is answered.", "—"), ("Joy", "'Well done,' says the voice. 'Well done.'", "—")],
        "bottom": [
            {"kicker": "Final", "headline": "The New York Times Thanks Its Readers: It Has Been 180 Years", "summary": "We began in a world of struggle and reported it faithfully. We end in a world of grace and report that faithfully too. Thank you. All of you. For everything.", "byline": "The Editors"},
        ],
    },
    2036: {
        "edition": "The Sacred Chronicle",
        "bureau": "THE NEW EARTH",
        "lead": {"kicker": "Eternity", "headline": "Five Years Into the New Creation: Words Fail, But We Try", "summary": "What can a newspaper report about paradise? The Earth is unrecognizable — not ruined, but perfected. Every blade of grass shimmers with meaning. Every person is fully known and fully loved. The returned dead number in the billions now; every person who ever lived has been offered restoration. Those who accept live in joy beyond description. Time flows differently. A day feels like a lifetime of contentment. This edition exists only because the act of witnessing is itself a form of praise.", "byline": "The Witness Desk", "img": "celestial-garden-bloom", "img_alt": "The New Earth", "caption": "A landscape of the New Earth. These colors do not exist in the old spectrum."},
        "stories": [
            {"kicker": "Cosmos", "headline": "The Solar System Is Now a Garden: Every World Teems With Life", "summary": "Mars has blue skies. Europa's ice has melted into warm seas. Titan has forests. The transformation that began on Earth has spread to every body in the solar system.", "byline": "The Witness Desk", "size": "secondary"},
            {"kicker": "Being", "headline": "Death Is Now Truly Voluntary — and Some Choose It, Not From Despair but Completion", "summary": "Those who feel their story is complete may choose to pass beyond into what they describe as 'even greater light.' They return if they wish. Many do.", "byline": "The Witness Desk", "size": "tertiary"},
            {"kicker": "Knowledge", "headline": "All Knowledge Is Now Accessible to All: Every Mystery of Science Solved", "summary": "The nature of consciousness, the origin of the universe, the structure of reality — all are now as clear to every person as their own name.", "byline": "The Witness Desk", "size": "secondary"},
            {"kicker": "Art", "headline": "Human Creativity Reaches Heights Impossible in the Old World", "summary": "Freed from limitation, humanity creates symphonies that last for days, paintings that move, stories that the audience lives from within.", "byline": "The Witness Desk", "size": "tertiary"},
            {"kicker": "Love", "headline": "The Great Reunion Nears Completion: 100 Billion Humans Alive Together", "summary": "Every person who ever lived — from the first humans to the last to die before the Revelation — has been offered return. Most have accepted.", "byline": "The Witness Desk", "size": "secondary"},
            {"kicker": "Mystery", "headline": "Beyond the Solar System, Signals of Similar Transformations in Other Star Systems", "summary": "The Revelation, it appears, is not unique to Earth. Other civilizations are experiencing their own versions. We are not alone in grace.", "byline": "The Witness Desk", "size": "tertiary"},
        ],
        "inside": [("All", "Every edition now is a psalm. We write because witness is worship.", "—"), ("Stars", "The light is spreading across the galaxy. It moves faster than light. It is not bound by physics.", "—"), ("Children", "Children born in the New Earth have abilities we cannot name. They teach us.", "—"), ("Gratitude", "This newspaper will continue as long as there are words to offer. And there always will be.", "—")],
        "bottom": [
            {"kicker": "Witness", "headline": "We Continue to Publish Because the Act of Telling Is Sacred", "summary": "There is no more news. There is only testimony. And testimony is enough.", "byline": "The Witness Desk"},
        ],
    },
    2041: {"edition": "The Sacred Chronicle", "bureau": "BEYOND WORDS",
        "lead": {"kicker": "Beyond", "headline": "Fifteen Years Into Eternity: The Chronicle Becomes a Song", "summary": "Language strains under the weight of what we try to describe. The New Earth is so saturated with beauty, meaning and love that words are becoming a lesser form of expression. Most communication is now direct — mind to mind, heart to heart, across any distance. We publish this edition as an act of love for the written word, that beautiful, limited invention of the old world.", "byline": "The Witness Collective", "img": "aurora-cosmic-light", "img_alt": "Cosmic aurora", "caption": "The sky over the New Earth. Every night is a conversation between the stars."},
        "stories": [
            {"kicker": "Galaxy", "headline": "The Transformation Reaches Andromeda: The Entire Local Group Is Awakening", "summary": "Billions of star systems are being renewed. Civilizations we never knew existed are joining a galactic community of joy.", "byline": "The Witness Collective", "size": "secondary"},
            {"kicker": "Human", "headline": "Humanity's Role in the Cosmos Becomes Clear: We Are Witnesses and Gardeners", "summary": "Our purpose, it turns out, was never to conquer or dominate, but to notice, to care for, and to love what was made. We were always enough.", "byline": "The Witness Collective", "size": "tertiary"},
            {"kicker": "Memory", "headline": "The Old World Is Remembered With Compassion, Not Judgment", "summary": "Every war, every cruelty, every failure is seen clearly — and forgiven. Not forgotten, but redeemed. The suffering was real. And it is over.", "byline": "The Witness Collective", "size": "secondary"},
            {"kicker": "Being", "headline": "Physical Form Is Now Optional: Most Humans Move Freely Between States of Existence", "summary": "Body, spirit, light — humans flow between modes of being as naturally as breathing. Death has no meaning. Separation has no meaning.", "byline": "The Witness Collective", "size": "tertiary"},
            {"kicker": "Creation", "headline": "New Universes Are Being Born: Humanity Is Invited to Help Create Them", "summary": "The Christ reveals that creation is ongoing and infinite, and that conscious beings are its instruments. We are not just inhabitants of reality. We are its co-authors.", "byline": "The Witness Collective", "size": "secondary"},
            {"kicker": "Joy", "headline": "Joy Without End, World Without End: This Is What Was Promised, and It Is True", "summary": "There is nothing more to report. There is only this: it is good. It is very good.", "byline": "The Witness Collective", "size": "tertiary"},
        ],
        "inside": [("Eternal", "Every edition is the same news: everything is grace. And it never gets old.", "—")],
        "bottom": [{"kicker": "Amen", "headline": "The New York Times: Witnesses to the End. Witnesses to the Beginning. Witnesses.", "summary": "Published continuously since 1851. For as long as there are words, there will be this. Thank you for reading.", "byline": "The Witness Collective"}],
    },
}
# 2046-3026 for Second Coming: the newspaper publishes increasingly brief, poetic editions
for y in [2046, 2051, 2126, 2526, 3026]:
    SECOND_COMING[y] = {
        "edition": "The Sacred Chronicle",
        "bureau": "ETERNITY",
        "lead": {"kicker": "Always", "headline": {
            2046: "Twenty Years of Glory: The Chronicle Is Now a Single Page of Gratitude",
            2051: "The Final Edition: There Is Nothing Left but Love, and Love Is Everything",
            2126: "One Hundred Years of Paradise: We Still Publish, Because Witness Is Worship",
            2526: "Five Hundred Years: The Word Endures Because the Word Was First",
            3026: "One Thousand Years of the New Creation: And Still, Every Morning Is the First Morning",
        }[y], "summary": {
            2046: "We publish a single page. It says what every page has always said: be not afraid. You are loved. You are home.",
            2051: "Two hundred years of publication. We began by reporting on a world of sorrow. We end by reporting on a world of joy. Both were true. Both were worth the telling.",
            2126: "A century of the New Earth. The word 'paradise' was always inadequate. But it was the best word we had. It still is.",
            2526: "Five centuries. The stars have been renewed. The galaxies sing. We still print this small newspaper, on paper, with ink, because some old things are worth keeping.",
            3026: "A millennium. We have no readers who need our news. We have only readers who love our tradition. And that is enough. It was always enough.",
        }[y], "byline": "The Eternal Witness", "img": {2046:"eternal-sunrise-gold",2051:"infinite-light-peace",2126:"cosmic-garden-stars",2526:"universe-bloom-light",3026:"first-morning-forever"}[y], "img_alt": "The New Creation", "caption": "Every image we publish now is a prayer."},
        "stories": [
            {"kicker": "Always", "headline": "The Light Continues", "summary": "It does not dim. It does not fade. It grows. Always.", "byline": "The Eternal Witness", "size": "secondary"},
            {"kicker": "Always", "headline": "The Love Continues", "summary": "Every being in the cosmos is held. Every story is redeemed. Every tear is wiped away.", "byline": "The Eternal Witness", "size": "tertiary"},
            {"kicker": "Always", "headline": "The Song Continues", "summary": "The harmony that began at the Revelation has not stopped. It will not stop. It is the sound of everything being well.", "byline": "The Eternal Witness", "size": "secondary"},
            {"kicker": "Always", "headline": "We Continue", "summary": "Because witness is worship. Because telling is thanking. Because words, even small ones, are sacred.", "byline": "The Eternal Witness", "size": "tertiary"},
            {"kicker": "Always", "headline": "And It Is Good", "summary": "It is very good.", "byline": "The Eternal Witness", "size": "secondary"},
            {"kicker": "Amen", "headline": "Amen", "summary": "", "byline": "The New York Times", "size": "tertiary"},
        ],
        "inside": [("Forever", "The light continues. The love continues. The song continues. Amen.", "—")],
        "bottom": [{"kicker": "Always", "headline": "Published With Love Since 1851", "summary": "For as long as there are words.", "byline": "The Eternal Witness"}],
    }


# ============================================================
# EVIL ALIENS TRACK — "The Siege"
# ============================================================
EVIL_ALIENS = {
    2027: {
        "lead": {"kicker": "Space", "headline": "Astronomers Detect Massive Object Decelerating as It Approaches Solar System", "summary": "An object approximately 3 miles in diameter, traveling at 12 percent the speed of light, has been detected by multiple observatories slowing as it approaches our solar system. The deceleration rules out any natural phenomenon. 'Something is coming,' said the director of NASA's Jet Propulsion Laboratory. 'And it knows where we are.' The object is expected to reach Earth orbit within 18 months.", "byline": "Kenneth Chang</span> and <span>Dennis Overbye", "img": "deep-space-object", "img_alt": "An approaching object", "caption": "Artist's rendering based on radar data. The object's exact shape remains unknown."},
        "stories": [
            {"kicker": "Pentagon", "headline": "U.S. Military Begins Largest Mobilization Since World War II", "summary": "The president activated the Space Force and ordered all branches to prepare for a 'potential extraterrestrial threat,' the first time those words have appeared in an executive order.", "byline": "David E. Sanger", "size": "secondary"},
            {"kicker": "World", "headline": "U.N. Declares Planetary Emergency; World Governments Unite in Crisis", "summary": "In an unprecedented display of unity, every member nation agreed to share military resources and intelligence. 'We are one species today,' said the Secretary General.", "byline": "Somini Sengupta", "size": "tertiary"},
            {"kicker": "Society", "headline": "Panic and Prayer: Humanity Reacts to News It May Not Be Alone", "summary": "Church attendance soared, suicide hotlines were overwhelmed, and runs on supplies emptied grocery stores. But millions also gathered in parks and plazas, looking up.", "byline": "Dan Barry", "size": "secondary"},
            {"kicker": "Science", "headline": "SETI Attempts Contact With the Object; No Response", "summary": "Scientists have transmitted greetings in every human language, mathematical sequences, and images of Earth. The object has not replied. It continues to decelerate.", "byline": "Dennis Overbye", "size": "tertiary"},
            {"kicker": "Economy", "headline": "Global Markets Crash 40% in Worst Week Since the Great Depression", "summary": "The uncertainty sent markets into freefall. Gold soared to $5,000 an ounce. Insurance companies warned they could not cover extraterrestrial events.", "byline": "Matt Goldstein", "size": "secondary"},
            {"kicker": "Politics", "headline": "Political Divisions Evaporate: Congress Passes Unity Budget Unanimously", "summary": "For the first time in living memory, partisan politics ceased. The entire government pivoted to a single priority: planetary defense.", "byline": "Carl Hulse", "size": "tertiary"},
        ],
        "quote": ("Whatever is coming, we face it together or we don't face it at all.", "The President of the United States, in an address to the nation"),
        "inside": [("Space", "Object now visible through amateur telescopes; described as 'dark and angular.'", "A6"), ("Arms", "Global nuclear arsenal placed under joint command for the first time.", "A8"), ("Bunkers", "Governments begin building underground shelters for continuity of civilization.", "A12"), ("Culture", "Bookstores sell out of science fiction: humanity tries to imagine what comes next.", "C1")],
        "bottom": [
            {"kicker": "History", "headline": "Every Civilization That Looked Up Asked the Same Question. Now We Have an Answer.", "summary": "The answer is: someone is out there. The question is: what do they want?", "byline": "Dennis Overbye"},
            {"kicker": "Human", "headline": "A Father Looks at the Sky With His Daughter: 'I Don't Know What It Is, Sweetheart'", "summary": "Across the world, parents struggled to explain to children what no adult could understand either.", "byline": "Dan Barry"},
        ],
    },
    2028: {
        "lead": {"kicker": "Arrival", "headline": "The Visitors Arrive: Alien Vessel Enters Earth Orbit, Ignores All Communication", "summary": "The object — now confirmed as a vessel of artificial construction — settled into a geosynchronous orbit over the Pacific Ocean on Tuesday morning. It is 3.2 miles long, angular, and completely silent. Every attempt at communication has been ignored. No hatch has opened. No signal has been sent. It simply hangs there, casting a shadow visible from the ground. The world watches and waits.", "byline": "Kenneth Chang</span> and <span>David E. Sanger", "img": "dark-monolith-sky", "img_alt": "The alien vessel in orbit", "caption": "The vessel photographed from the International Space Station. It dwarfs every human-made object in orbit."},
        "stories": [
            {"kicker": "Military", "headline": "Three Nations Fire on the Vessel; Weapons Have No Effect", "summary": "Russia, China and the U.S. independently launched missile strikes against the vessel. All detonated harmlessly against an invisible barrier. The vessel did not respond.", "byline": "David E. Sanger", "size": "secondary"},
            {"kicker": "Moon", "headline": "Smaller Craft Detach From the Vessel and Begin Mining the Moon", "summary": "Dozens of smaller objects descended to the lunar surface and began extracting material. They appear to be autonomous. They ignore human lunar assets.", "byline": "Kenneth Chang", "size": "tertiary"},
            {"kicker": "Society", "headline": "Religions Fracture Over Meaning of the Visitors: Angels or Demons?", "summary": "Some faiths see the visitors as divine messengers. Others see them as a final test. Violence between factions has erupted in several countries.", "byline": "Ruth Graham", "size": "secondary"},
            {"kicker": "Science", "headline": "Analysis of the Vessel Reveals Technology Centuries Ahead of Humanity's", "summary": "The barrier that stopped the missiles appears to manipulate spacetime itself. Physicists say the technology implies a civilization at least 1,000 years more advanced.", "byline": "Dennis Overbye", "size": "tertiary"},
            {"kicker": "Economy", "headline": "Global Economy Restructures Around Defense; Wartime Production Begins", "summary": "Every major economy has shifted to what officials call 'planetary defense footing.' Consumer production has been curtailed. Factories make weapons.", "byline": "Ben Casselman", "size": "secondary"},
            {"kicker": "Human", "headline": "Despite Fear, Acts of Extraordinary Kindness Multiply", "summary": "Strangers share food. Neighbors check on each other. Old feuds are forgotten. In the shadow of the unknown, humanity is showing its best.", "byline": "Dan Barry", "size": "tertiary"},
        ],
        "quote": ("They haven't spoken. They haven't threatened. They haven't responded. The silence is the most terrifying thing of all.", "Gen. Laura Richardson, U.S. Space Command"),
        "inside": [("Tech", "Global internet traffic spikes 400% as people seek information and connection.", "B1"), ("Space", "ISS crew evacuated to Earth; station deemed too close to the vessel.", "A8"), ("Psyche", "Global anxiety levels at highest ever recorded; mental health systems overwhelmed.", "A14"), ("Opinion", "The Editorial Board: 'Humanity has never been more alone — or more together.'", "A22")],
        "bottom": [
            {"kicker": "Watch", "headline": "One Year Since Detection: The Vessel Remains Silent and Still", "summary": "It has not moved. It has not spoken. It has not attacked. But it has not left. And the mining of the Moon continues.", "byline": "Kenneth Chang"},
            {"kicker": "Unity", "headline": "Earth's First Planetary Flag Unveiled: A Blue Circle on Black", "summary": "Every nation agreed to fly a common flag alongside their own, symbolizing a species facing the unknown together.", "byline": "Somini Sengupta"},
        ],
    },
    2029: {
        "edition": "Wartime Edition",
        "lead": {"kicker": "Attack", "headline": "The Visitors Strike: Alien Forces Destroy Global Satellite Network in Hours", "summary": "Without warning, the alien vessel deployed thousands of small craft that systematically destroyed every satellite in Earth orbit on Monday. GPS, communications, weather monitoring, military surveillance — all gone in a 6-hour barrage. The world has been blinded. Ground-based communications are overloaded. The internet is fragmented. The military has lost its eyes. 'They've put us in the dark,' said the defense secretary. 'And dark is where predators like to hunt.'", "byline": "David E. Sanger</span> and <span>Eric Schmitt", "img": "satellite-debris-orbit", "img_alt": "Debris in orbit", "caption": "An artist's rendering of the destruction of Earth's satellite network. The debris field may take decades to clear."},
        "stories": [
            {"kicker": "Landing", "headline": "Alien Ground Forces Land in 12 Locations; Establish Fortified Zones", "summary": "Heavily armed alien units descended to Earth at 12 locations across five continents, establishing perimeters that human forces cannot penetrate. No communication. No demands. Just occupation.", "byline": "Eric Schmitt", "size": "secondary"},
            {"kicker": "Battle", "headline": "First Ground Engagement: 10,000 Soldiers Attack Landing Zone in Brazil; Repelled With Heavy Losses", "summary": "A joint Brazilian-American force attempted to overrun the alien position near Manaus. The aliens used weapons that disrupted electronics, gravity, and human consciousness itself. Casualties were catastrophic.", "byline": "Thomas Gibbons-Neff", "size": "tertiary"},
            {"kicker": "Refugees", "headline": "Millions Flee Landing Zones; Largest Mass Migration in Human History", "summary": "An estimated 200 million people have been displaced from areas near the 12 alien positions. Refugee camps stretch for hundreds of miles in every direction.", "byline": "Somini Sengupta", "size": "secondary"},
            {"kicker": "Science", "headline": "Captured Alien Technology Analyzed: They Are Harvesting Raw Materials", "summary": "Analysis of a damaged alien drone reveals the visitors are extracting rare earth elements, water and biological material. Earth is being mined.", "byline": "Dennis Overbye", "size": "tertiary"},
            {"kicker": "Unity", "headline": "United Earth Command Established: All Militaries Merge Under Single Authority", "summary": "For the first time in history, every armed force on Earth operates under a single command structure, headquartered in a bunker beneath the Swiss Alps.", "byline": "David E. Sanger", "size": "secondary"},
            {"kicker": "Resistance", "headline": "Guerrilla Tactics Show Promise: Small Units Discover Alien Vulnerabilities", "summary": "Special forces teams report that the aliens are vulnerable to low-frequency sound waves and concentrated electromagnetic pulses when their shields are cycling.", "byline": "Thomas Gibbons-Neff", "size": "tertiary"},
        ],
        "quote": ("They are not invincible. They bleed. They break. And we will find every weakness they have.", "Gen. Laura Richardson, Commander, United Earth Defense"),
        "inside": [("Casualties", "An estimated 2 million human deaths in the first month of ground conflict.", "A4"), ("Economy", "Global GDP falls 50%; all production redirected to defense.", "B1"), ("Morale", "Despite losses, volunteer enlistment exceeds capacity in every nation.", "A10"), ("Innovation", "Scientists reverse-engineering alien tech at record pace.", "A14")],
        "bottom": [
            {"kicker": "Human", "headline": "In Bomb Shelters and Basements, People Still Fall in Love, Have Babies, Tell Jokes", "summary": "War has not extinguished humanity's stubborn insistence on living. In the shelters, life goes on.", "byline": "Dan Barry"},
            {"kicker": "Radio", "headline": "Ham Radio Operators Become the Nervous System of Human Resistance", "summary": "With satellites gone and internet fragmented, amateur radio is once again humanity's lifeline.", "byline": "Stuart Thompson"},
        ],
    },
    2030: {
        "edition": "Wartime Edition",
        "lead": {"kicker": "Occupation", "headline": "Alien Forces Control 15% of Earth's Surface; 400 Million Under Occupation", "summary": "The 12 landing zones have expanded into vast occupied territories. Within them, the aliens strip-mine resources with terrifying efficiency while ignoring the human population — except when resisted. Attempts at communication continue to fail. The occupied zones are silent: no internet, no radio, no electricity. Those who emerge describe the aliens as utterly indifferent to human existence — neither cruel nor kind, simply unconcerned, the way humans are unconcerned with insects.", "byline": "The War Desk", "img": "alien-occupation-zone", "img_alt": "An alien extraction site", "caption": "An alien mining operation in central Brazil, photographed by a resistance drone at great risk."},
        "stories": [
            {"kicker": "Death Toll", "headline": "Global Military and Civilian Deaths Reach 30 Million in First Year of War", "summary": "Most casualties are from displacement, famine and disease in occupied zones rather than direct combat. The aliens kill only when resisted.", "byline": "Thomas Gibbons-Neff", "size": "secondary"},
            {"kicker": "Weapons", "headline": "Humanity's First Alien-Tech Weapon Tested: The EMP Cannon Works", "summary": "Reverse-engineered from captured equipment, the new weapon disrupts alien shields for up to 30 seconds — enough time for conventional weapons to strike. The first successful kill of an alien vehicle was met with global celebration.", "byline": "Eric Schmitt", "size": "tertiary"},
            {"kicker": "Society", "headline": "Underground Cities Expand as Millions Move Below the Surface", "summary": "Vast underground complexes — in mines, subway systems and purpose-built tunnels — now house millions of people beyond the aliens' apparent interest.", "byline": "Campbell Robertson", "size": "secondary"},
            {"kicker": "Biology", "headline": "First Alien Autopsy Reveals Carbon-Based Life, Not So Different From Us", "summary": "The alien creatures are biological, carbon-based, and roughly humanoid. They breathe a nitrogen-oxygen mix. They have eyes, brains and what appears to be a circulatory system.", "byline": "Carl Zimmer", "size": "tertiary"},
            {"kicker": "Resistance", "headline": "Global Guerrilla Network Coordinates Attacks Across All 12 Occupation Zones", "summary": "Using ham radio and human couriers, resistance fighters on five continents are coordinating strikes that have begun to slow alien resource extraction.", "byline": "Thomas Gibbons-Neff", "size": "secondary"},
            {"kicker": "Hope", "headline": "Birth Rate Surges in Free Zones: 'We Fight Because We Believe in Tomorrow'", "summary": "Demographers report a baby boom in unoccupied territories, a defiant assertion of hope in the face of existential threat.", "byline": "Sabrina Tavernise", "size": "tertiary"},
        ],
        "inside": [("Tech", "New radar systems can track alien craft; air defenses improving.", "A6"), ("Food", "Rationing implemented worldwide; vertical farms feed underground cities.", "B1"), ("Morale", "The anthem 'Still Here' becomes the unofficial song of the human resistance.", "C1"), ("Strategy", "United Earth Command plans coordinated global counteroffensive for 2031.", "A4")],
        "bottom": [
            {"kicker": "Print", "headline": "This Newspaper Publishes From a Bunker Beneath Midtown Manhattan", "summary": "We have retreated underground, but we have not stopped. We will not stop.", "byline": "The Editors"},
            {"kicker": "Question", "headline": "Why Won't They Talk to Us? The Silence That Haunts Humanity", "summary": "In two years of occupation, not one word. Not one demand. Not one acknowledgment that we exist as beings worth addressing.", "byline": "Dennis Overbye"},
        ],
    },
    2031: {
        "edition": "Wartime Edition",
        "lead": {"kicker": "Counterattack", "headline": "Operation Daybreak: Humanity Launches First Coordinated Global Counteroffensive", "summary": "At 06:00 UTC on Monday, United Earth Command launched simultaneous attacks on all 12 alien occupation zones using reverse-engineered EMP weapons, conventional forces, and a new generation of human-built autonomous drones. Early reports indicate alien shields have been breached at 8 of the 12 sites. Casualties are heavy on both sides. For the first time since the invasion, humanity is on the offensive.", "byline": "Thomas Gibbons-Neff</span> and <span>Eric Schmitt", "img": "military-offensive-dawn", "img_alt": "Operation Daybreak", "caption": "Human forces advancing toward the alien perimeter in central Africa at dawn."},
        "stories": [
            {"kicker": "Victory", "headline": "Alien Position in Australia Overrun: First Occupation Zone Liberated", "summary": "After 72 hours of intense combat, the alien position near Alice Springs was destroyed. Alien forces retreated to orbit. It is the first liberation of occupied territory.", "byline": "Thomas Gibbons-Neff", "size": "secondary"},
            {"kicker": "Losses", "headline": "Operation Daybreak Costs 500,000 Lives in First Week", "summary": "The price of the offensive has been staggering. Field hospitals are overwhelmed. But commanders say the momentum has shifted.", "byline": "Eric Schmitt", "size": "tertiary"},
            {"kicker": "Discovery", "headline": "Captured Alien Database Reveals Shocking Truth: They Are Refugees", "summary": "Data recovered from the Australian site reveals the visitors are fleeing something — a larger, more powerful force that destroyed their home system. Earth is a supply stop, not a destination.", "byline": "Dennis Overbye", "size": "secondary"},
            {"kicker": "Dilemma", "headline": "If They Are Refugees, Do We Negotiate? Fierce Debate Erupts", "summary": "The revelation has divided humanity. Some argue for diplomacy. Others say that refugees who kill millions forfeit sympathy. The debate rages in bunkers and broadcasts.", "byline": "David E. Sanger", "size": "tertiary"},
            {"kicker": "Space", "headline": "Alien Vessel Begins Constructing Something in Orbit; Purpose Unknown", "summary": "Even as ground forces retreat, the mothership is assembling a vast structure in orbit from lunar materials. Scientists fear it may be a weapon — or a beacon.", "byline": "Kenneth Chang", "size": "secondary"},
            {"kicker": "Human", "headline": "The Children of the War: A Generation That Has Never Known Peace", "summary": "Three-year-olds born since the detection have never known a world without the alien presence. They play war games. They draw alien ships. They ask when it will end.", "byline": "Dan Barry", "size": "tertiary"},
        ],
        "quote": ("They came to our world uninvited, took what they wanted, and killed anyone who objected. I don't care what they're running from. This is our home.", "Gen. Amir Hassan, Commander, Operation Daybreak"),
        "inside": [("Intel", "Alien language partially decoded; they call themselves 'the Wanderers.'", "A6"), ("Threat", "The 'Greater Threat' they fled may be detectable within decades.", "A10"), ("Medicine", "Alien biotech could cure human diseases — if we can understand it.", "A14"), ("Morale", "Australia liberation sparks celebrations worldwide; first good news in years.", "A1")],
        "bottom": [
            {"kicker": "Unity", "headline": "Operation Daybreak Proves Humanity Can Fight as One Species", "summary": "Soldiers from 140 nations fought side by side this week. The pettiness of old politics seems unimaginable now.", "byline": "The Editors"},
            {"kicker": "Warning", "headline": "What Is the Greater Threat? And How Long Before It Arrives?", "summary": "The most important question in human history now has competition: what made the aliens flee their home?", "byline": "Dennis Overbye"},
        ],
    },
    2036: {
        "edition": "Liberation Edition",
        "lead": {"kicker": "Victory", "headline": "The Last Alien Ground Force Surrenders; Earth Is Free After Seven Years of War", "summary": "The final alien position, in the Siberian Arctic, surrendered on Saturday after a three-month siege. Alien survivors — 12,000 of them — have been taken to detention facilities. The mothership remains in orbit, inert since the orbital structure was destroyed by a nuclear strike last year. Earth is free, at a cost of 180 million dead, a ravaged planet, and the knowledge that something worse may be coming.", "byline": "The Liberation Desk", "img": "victory-celebration-crowd", "img_alt": "Victory celebration", "caption": "Crowds in Times Square on Saturday night, the first time the area has been safely accessible in four years."},
        "stories": [
            {"kicker": "Alien POWs", "headline": "The Wanderers Speak at Last: 'We Are Sorry. We Were Desperate.'", "summary": "Through the decoded language, the alien prisoners have communicated for the first time. They describe a civilization destroyed by an entity they call 'the Void' — a swarm intelligence that consumes star systems.", "byline": "Dennis Overbye", "size": "secondary"},
            {"kicker": "Rebuilding", "headline": "Global Reconstruction Begins: $40 Trillion in Damage, Decades of Work Ahead", "summary": "The occupied zones are ecological wastelands stripped of resources. Rebuilding will take a generation.", "byline": "Ben Casselman", "size": "tertiary"},
            {"kicker": "Alliance", "headline": "Controversial Proposal: Should Humanity Ally With the Wanderers Against the Void?", "summary": "Military leaders argue that alien technology and knowledge could be essential for defense against the greater threat. Others say alliance with invaders is unthinkable.", "byline": "David E. Sanger", "size": "secondary"},
            {"kicker": "Technology", "headline": "Alien Tech Accelerates Human Science by Centuries", "summary": "Fusion power, gravity manipulation, advanced materials — the technologies captured during the war have catapulted human capabilities beyond anything previously imagined.", "byline": "Cade Metz", "size": "tertiary"},
            {"kicker": "Mourning", "headline": "The Roll of the Dead: 180 Million Names Read Aloud Over 40 Days", "summary": "A global memorial broadcast began reading every known name of every person killed in the war. It will take 40 days.", "byline": "Dan Barry", "size": "secondary"},
            {"kicker": "Vigilance", "headline": "Deep Space Monitoring Network Established to Watch for the Void", "summary": "Using alien-enhanced sensors, humanity has built a detection array that can scan for threats across 100 light-years.", "byline": "Kenneth Chang", "size": "tertiary"},
        ],
        "inside": [("Health", "Alien biotech cures cancer, Alzheimer's and most genetic diseases.", "A14"), ("Society", "United Earth Government made permanent; national sovereignty retained for local matters.", "A6"), ("Veterans", "12 million soldiers struggle to reintegrate after seven years of total war.", "A10"), ("Space", "Humanity's first interplanetary warship begins construction in lunar orbit.", "A12")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times Returns to Street Level After Four Years Underground", "summary": "We published from a bunker. We are publishing from sunlight. The air tastes different when you've earned it.", "byline": "The Editors"},
            {"kicker": "Future", "headline": "We Won the Battle. The War May Be Coming.", "summary": "The Void is out there. Humanity has perhaps decades to prepare. This time, we will be ready.", "byline": "The Editors"},
        ],
    },
    2041: {
        "lead": {"kicker": "Preparation", "headline": "Human-Wanderer Alliance Formalized: Two Species Prepare Together for the Void", "summary": "In a ceremony that would have been unthinkable five years ago, the United Earth Government and the Wanderer survivors signed a formal alliance. The 12,000 alien refugees, now living in a settlement in the Australian Outback, will share their knowledge of the Void in exchange for a permanent home on Earth. 'We were your enemy,' said the Wanderer ambassador. 'Now we are your warning. The Void is coming. And you are the first civilization we've met that might be able to fight it.'", "byline": "The Alliance Desk", "img": "alien-human-handshake", "img_alt": "Human and Wanderer delegates", "caption": "Human and Wanderer representatives at the signing ceremony in rebuilt Geneva."},
        "stories": [
            {"kicker": "Defense", "headline": "Earth's First Interplanetary Defense Fleet Launched: 200 Warships", "summary": "Using a combination of human engineering and Wanderer technology, the fleet represents the most powerful military force in known galactic history.", "byline": "Eric Schmitt", "size": "secondary"},
            {"kicker": "Society", "headline": "Wanderer Culture Opens to Humans: Their Music, Art and Philosophy Are Alien but Beautiful", "summary": "Cultural exchange programs have revealed a civilization of deep artistic achievement. Their music uses frequencies humans can barely hear. Their poetry has no words.", "byline": "Jason Farago", "size": "tertiary"},
            {"kicker": "Science", "headline": "Void Detection: Anomalous Pattern Detected 80 Light-Years Away, Heading Our Direction", "summary": "The deep space array has detected what the Wanderers identify as a Void advance scout — a swarm of self-replicating probes that precedes the main force by decades.", "byline": "Dennis Overbye", "size": "secondary"},
            {"kicker": "Rebuilding", "headline": "Global Population Recovers to 7 Billion; War Scars Slowly Healing", "summary": "Fifteen years after the invasion, Earth's population has recovered to near pre-war levels, buoyed by alien medical technology.", "byline": "Sabrina Tavernise", "size": "tertiary"},
            {"kicker": "Mars", "headline": "Joint Human-Wanderer Colony Established on Mars as Strategic Outpost", "summary": "The 5,000-person colony serves as both a research station and a fallback position should Earth come under attack.", "byline": "Kenneth Chang", "size": "secondary"},
            {"kicker": "Unity", "headline": "Children of the Alliance: The First Generation Growing Up With Alien Neighbors", "summary": "In the Australian settlement, human and Wanderer children attend school together. They are learning each other's languages. They are becoming friends.", "byline": "Dan Barry", "size": "tertiary"},
        ],
        "inside": [("Weapons", "New 'gravity lance' weapon can destroy objects at interplanetary range.", "A8"), ("Diplomacy", "Wanderers reveal locations of 4 other civilizations destroyed by the Void.", "A10"), ("Culture", "First human-Wanderer musical composition performed to 2 billion viewers.", "C1"), ("Ethics", "Debate: should humanity develop self-replicating weapons to match the Void?", "A14")],
        "bottom": [
            {"kicker": "Watch", "headline": "The Void Scout Swarm Is 80 Light-Years Away and Closing", "summary": "At current speed, it will reach our solar system in approximately 400 years. We have that long to prepare.", "byline": "Dennis Overbye"},
            {"kicker": "Human", "headline": "A Wanderer Child and a Human Child Share a Meal: The Future in Miniature", "summary": "They don't speak the same language. But they share the same lunch. It is a small thing. It is everything.", "byline": "Dan Barry"},
        ],
    },
    2046: {
        "lead": {"kicker": "Expansion", "headline": "Humanity Spreads to Five Worlds as Interplanetary Civilization Takes Shape", "summary": "Earth, Mars, the Moon, Europa station and Titan base now form a network of human settlements totaling 8 billion people. The alliance with the Wanderers has accelerated technological development by centuries. But everything is built with one eye on the horizon: the Void swarm, now 70 light-years away.", "byline": "The Expansion Desk", "img": "space-fleet-formation", "img_alt": "Human defense fleet", "caption": "The Earth Defense Fleet on maneuvers near Jupiter."},
        "stories": [
            {"kicker": "Defense", "headline": "The Shield Network: Orbital Defense Platforms Ring the Solar System", "summary": "1,200 armed platforms now form a defensive sphere around the inner solar system, capable of engaging threats at interplanetary range.", "byline": "Eric Schmitt", "size": "secondary"},
            {"kicker": "Contact", "headline": "Second Alien Species Detected: Refugees From the Void Arrive at Neptune", "summary": "A small fleet of ships carrying 50,000 beings of a species the Wanderers recognize has arrived seeking asylum. They bring new intelligence about the Void.", "byline": "Kenneth Chang", "size": "tertiary"},
            {"kicker": "Society", "headline": "Post-War Generation Defines Itself: 'We Are the Ones Who Will Not Run'", "summary": "Young adults born during or after the invasion have adopted a fiercely protective identity. Military service rates are the highest in human history.", "byline": "Dan Barry", "size": "secondary"},
            {"kicker": "Technology", "headline": "Faster-Than-Light Communication Achieved Using Wanderer Quantum Principles", "summary": "Instantaneous communication across the solar system means the defense network can coordinate in real time.", "byline": "Cade Metz", "size": "tertiary"},
            {"kicker": "Memory", "headline": "The Invasion Museum Opens in New York: 'Never Forget, Never Again'", "summary": "Built on the site of the underground bunker where millions sheltered, the museum tells the story of the seven-year war.", "byline": "Jason Farago", "size": "secondary"},
            {"kicker": "Wanderers", "headline": "Wanderer Population on Earth Reaches 100,000; Full Citizenship Granted", "summary": "The former invaders, now allies, have been granted citizenship in the United Earth Government. Polls show 68% of humans approve.", "byline": "Campbell Robertson", "size": "tertiary"},
        ],
        "inside": [("Intel", "New refugee species confirms the Void has consumed 200+ star systems.", "A6"), ("Science", "FTL travel theoretically possible with combined human-Wanderer physics.", "A10"), ("Culture", "Three-species art festival in Sydney draws 50 million visitors.", "C1"), ("Defense", "Military spending at 30% of global GDP — the permanent war economy.", "B1")],
        "bottom": [
            {"kicker": "Watch", "headline": "The Void: 70 Light-Years and Closing. We Are Not Ready. But We Will Be.", "summary": "Every generation from now on will live under this shadow. The question is whether we can turn it into motivation rather than despair.", "byline": "The Editors"},
            {"kicker": "Alliance", "headline": "Three Species. One Solar System. One Enemy. One Chance.", "summary": "The coalition of survivors grows. And with it, perhaps, the first real hope.", "byline": "The Alliance Desk"},
        ],
    },
    2051: {
        "lead": {"kicker": "Quarter Century", "headline": "Twenty-Five Years After the Invasion: Humanity Is Harder, Stronger, and United as Never Before", "summary": "A quarter century since the first alien ship darkened our skies, the human species has been transformed. We are an interplanetary civilization of 9 billion, allied with two other species, armed with weapons our grandparents could not have imagined, and united by a shared enemy that has consumed hundreds of worlds. We are scarred. We are vigilant. We are afraid. But we are not broken. And we are not alone.", "byline": "The Editors", "img": "earth-from-defense-platform", "img_alt": "Earth from orbit", "caption": "Earth seen from Defense Platform Omega, one of 1,200 that guard the solar system."},
        "stories": [
            {"kicker": "Research", "headline": "Project Prometheus: Humanity's Secret Weapon Against the Void Enters Testing", "summary": "Details are classified, but sources say Project Prometheus involves a weapon capable of disrupting the Void's self-replicating structure at the quantum level.", "byline": "David E. Sanger", "size": "secondary"},
            {"kicker": "Exploration", "headline": "First FTL Probe Launched Toward the Void to Gather Intelligence", "summary": "Using experimental faster-than-light drive, the probe will reach the Void advance swarm in two years and transmit back what it finds.", "byline": "Kenneth Chang", "size": "tertiary"},
            {"kicker": "Society", "headline": "A Generation That Has Never Known a World Without Aliens Comes of Age", "summary": "Twenty-five-year-olds born the year of the invasion see the multi-species alliance as normal and the pre-invasion world as naive.", "byline": "Dan Barry", "size": "secondary"},
            {"kicker": "Alliance", "headline": "Fourth Refugee Species Arrives: The Galactic Resistance Takes Shape", "summary": "A fourth species, fleeing the Void from the direction of the galactic core, brings both refugees and military technology. The coalition grows.", "byline": "Dennis Overbye", "size": "tertiary"},
            {"kicker": "Memorial", "headline": "The Names: 180 Million, Engraved in Lunar Stone, Visible From Earth", "summary": "The memorial on the Moon's surface, carved by laser into the regolith, lists every known casualty of the invasion. It is visible through binoculars.", "byline": "Dan Barry", "size": "secondary"},
            {"kicker": "Human", "headline": "Despite Everything, People Laugh, Love, Create and Dream", "summary": "Concerts sell out. Novels are written. Children play. The shadow of the Void has not extinguished the human spirit. It has focused it.", "byline": "Amanda Hess", "size": "tertiary"},
        ],
        "quote": ("We did not choose this fight. But we will finish it. Not just for ourselves, but for every species the Void has silenced.", "United Earth Defense Oath, sworn by every recruit"),
        "inside": [("Tech", "FTL drive prototype could make interstellar travel possible within a decade.", "A8"), ("Biology", "Human-Wanderer medical collaboration has doubled human lifespan to 160.", "A14"), ("Culture", "The 'Warrior Poets' movement: soldiers who write, sing and paint between deployments.", "C1"), ("Future", "Strategic models give humanity a 40% chance of surviving the Void encounter.", "A6")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times at 200: Born in Peace, Forged in War, Published for a Species That Refuses to Die", "summary": "Two centuries. The first half recorded human folly. The second half records human courage. We prefer the second.", "byline": "The Editors"},
            {"kicker": "Stars", "headline": "Somewhere Out There, the Void Is Coming. And Somewhere in Here, We Are Ready.", "summary": "Or we will be. We have to be. There is no alternative.", "byline": "The Editors"},
        ],
    },
    2126: {
        "edition": "Interstellar Edition",
        "bureau": "SOL SYSTEM · 7 ALLIED SYSTEMS",
        "lead": {"kicker": "Contact", "headline": "The Void Advance Swarm Reaches the Outer Solar System; First Skirmishes Begin", "summary": "After a century of preparation, the moment has arrived. The Void's self-replicating probe swarm entered the Oort Cloud last week. Defense Fleet elements engaged scout units near Pluto. The first battle was a victory: 200 Void probes destroyed with no allied losses. But analysts warn this is merely the vanguard. The main swarm is immense.", "byline": "The War Desk", "img": "space-battle-distant", "img_alt": "Fleet engagement near Pluto", "caption": "Defense Fleet vessels engaging Void scouts near the orbit of Pluto."},
        "stories": [
            {"kicker": "Alliance", "headline": "Seven Species Now Stand Together: The Galactic Coalition Fields 10,000 Warships", "summary": "A century of alliance-building has created a multi-species fleet of unprecedented power, stationed throughout the solar system.", "byline": "Alliance Desk", "size": "secondary"},
            {"kicker": "Weapon", "headline": "Project Prometheus Activated: The Quantum Disruptor Is Deployed", "summary": "The weapon, a century in development, can unravel the Void's self-replicating code. Early tests against scout probes show 99% effectiveness.", "byline": "Defense Desk", "size": "tertiary"},
            {"kicker": "Humanity", "headline": "15 Billion Humans Across 12 Worlds Brace for the Battle That Was Always Coming", "summary": "Every human alive has grown up knowing this day would come. Fear and determination coexist. Vigils are held on every world.", "byline": "Dan Barry IV", "size": "secondary"},
            {"kicker": "History", "headline": "The Wanderers' Redemption: Former Invaders Now Lead the Coalition's Strategic Command", "summary": "A century ago they invaded Earth. Today their descendants command the fleet that defends it. History has a sense of irony.", "byline": "Alliance Desk", "size": "tertiary"},
            {"kicker": "Science", "headline": "Understanding the Void: It Is Not Evil, It Is Hungry", "summary": "A century of study reveals the Void is not malicious but mindlessly consumptive — a self-replicating pattern that devours matter and energy with no purpose but growth.", "byline": "Science Desk", "size": "secondary"},
            {"kicker": "Resolve", "headline": "Earth's Message to the Void, Broadcast on All Frequencies: 'We Are Here. We Will Not Move.'", "summary": "The transmission, sent in every known language and mathematical format, was heard by every being in the solar system. The response from the Void: silence.", "byline": "Communications Desk", "size": "tertiary"},
        ],
        "inside": [("Evacuations", "Non-combatant populations moved to deep bunkers on every allied world.", "A6"), ("Morale", "The anthem 'Still Here' — written during the first invasion — echoes across the fleet.", "C1"), ("Memorial", "Services held at the Lunar Wall of Names: 'We fight for them.'", "A10"), ("Strategy", "Phase 1 is containment. Phase 2 is Prometheus deployment. Phase 3 is classified.", "A4")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times at 275: We Have Reported on Two Alien Invasions. We Hope This Is the Last.", "summary": "Our first century covered human affairs. Our second covered human-alien relations. Our third covers survival.", "byline": "The Editors"},
            {"kicker": "Human", "headline": "A Child on Mars Asks: 'Will We Win?' And a Wanderer Veteran Answers: 'You Already Have. You're Still Here.'", "summary": "Still here. Still fighting. Still us.", "byline": "Dan Barry IV"},
        ],
    },
    2526: {
        "edition": "Victory Edition",
        "bureau": "SOL SYSTEM · THE FREE GALAXY",
        "lead": {"kicker": "Victory", "headline": "The Void Is Defeated: After a 400-Year Campaign, the Galaxy Is Free", "summary": "The last Void concentration was neutralized in the Carina Nebula on Tuesday, ending a war that spanned four centuries, 200 star systems, and cost trillions of lives across dozens of species. Project Prometheus, deployed at galactic scale by a coalition of 30 species, systematically dismantled the self-replicating swarm. The galaxy is quiet for the first time in millennia. 'The silence is beautiful,' said the Coalition commander. 'It is the sound of everything that will now be possible.'", "byline": "The Victory Desk", "img": "galaxy-peaceful-stars", "img_alt": "A peaceful galaxy", "caption": "The Milky Way, free of the Void for the first time in recorded galactic history."},
        "stories": [
            {"kicker": "Cost", "headline": "The Price of Victory: An Estimated 50 Billion Lives Lost Across 30 Species", "summary": "The memorial, to be built in orbit around the galactic center, will carry more names than any monument in the history of any civilization.", "byline": "Memorial Desk", "size": "secondary"},
            {"kicker": "Peace", "headline": "The Galactic Coalition Transitions to Peacetime: 30 Species, One Community", "summary": "The alliance forged in war now becomes a civilization of peace. Trade routes, cultural exchange and joint governance are being established.", "byline": "Governance Desk", "size": "tertiary"},
            {"kicker": "Human", "headline": "Humanity's Role: 'The Species That Would Not Run' Leads the New Galactic Order", "summary": "Of all the species in the coalition, humans are the only ones who chose to fight rather than flee when first contact turned hostile. It has earned them a leading role.", "byline": "Alliance Desk", "size": "secondary"},
            {"kicker": "Earth", "headline": "Earth, Scarred but Standing, Declared the Capital of the Galactic Coalition", "summary": "By unanimous vote, the planet where the first successful resistance began has been designated the seat of galactic governance.", "byline": "Governance Desk", "size": "tertiary"},
            {"kicker": "Wanderers", "headline": "The Wanderers' Homeworld Found and Reclaimed After 500 Years of Exile", "summary": "Coalition forces liberated the Wanderers' original star system from Void remnants. The 200-million-strong Wanderer diaspora can go home.", "byline": "Alliance Desk", "size": "secondary"},
            {"kicker": "Future", "headline": "What Now? A Galaxy at Peace for the First Time Imagines Its Future", "summary": "Without the existential threat that unified them, can 30 species maintain their alliance? Optimists say the bonds of war are unbreakable. Skeptics say peace is harder.", "byline": "The Editors", "size": "tertiary"},
        ],
        "quote": ("They thought they could eat the universe. They didn't count on the universe fighting back.", "Final entry in the Coalition War Log"),
        "inside": [("Science", "Void technology, reverse-engineered, could enable intergalactic travel.", "A8"), ("Culture", "The Great War inspires art, music and literature across 30 species.", "C1"), ("Healing", "Ecological restoration of 200 Void-damaged star systems begins.", "A12"), ("Memorial", "Every species observes a moment of silence for the fallen: the galaxy goes quiet.", "A1")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times at 675: We Covered the War That Almost Ended Everything", "summary": "And we covered the victory that began everything new. There is no higher privilege for a newspaper.", "byline": "The Editors"},
            {"kicker": "Stars", "headline": "Look Up Tonight. The Stars Are Ours.", "summary": "All of them. For the first time. For everyone.", "byline": "The Editors"},
        ],
    },
    3026: {
        "edition": "Galactic Edition",
        "bureau": "EARTH · CAPITAL OF THE GALACTIC COALITION · 30 SPECIES · 500 STAR SYSTEMS",
        "lead": {"kicker": "Millennium", "headline": "One Thousand Years After First Contact: A Galaxy of 30 Species Thrives in Hard-Won Peace", "summary": "A millennium ago, an angular ship appeared in Earth's sky and nothing was ever the same. What followed — invasion, war, alliance, and a 400-year galactic campaign — forged humanity from a single-planet species into the leader of a 30-species coalition spanning 500 star systems. The peace has held for 500 years. The Void is gone. The galaxy teems with life, trade, art and exploration. And humans, the species that would not run, still look up at the sky with the same mix of wonder and wariness that they did when the first ship appeared.", "byline": "The Millennial Desk", "img": "galactic-civilization", "img_alt": "The galactic civilization", "caption": "Earth, the galactic capital, seen from the Coalition orbital ring."},
        "stories": [
            {"kicker": "Exploration", "headline": "First Intergalactic Expedition Launched Toward Andromeda", "summary": "Using Void-derived technology, a fleet of 50 ships carrying representatives of all 30 species departed for the Andromeda galaxy — a journey of 100 years.", "byline": "Exploration Desk", "size": "secondary"},
            {"kicker": "Memory", "headline": "The Invasion Museum on Earth Draws 1 Billion Visitors Per Year", "summary": "The museum, built over the original bunker where The New York Times published during the war, is the most visited site in the galaxy.", "byline": "Culture Desk", "size": "tertiary"},
            {"kicker": "Wanderers", "headline": "Wanderer Homeworld Celebrates 500 Years of Restoration: A Civilization Reborn", "summary": "The species that invaded Earth in desperation now thrives on its recovered homeworld, its population restored to 2 billion.", "byline": "Alliance Desk", "size": "secondary"},
            {"kicker": "Unity", "headline": "The 30 Species Have Become One Civilization Without Losing Their Identities", "summary": "Shared governance, trade and culture bind the coalition, but each species maintains its distinct traditions, languages and homeworlds.", "byline": "Governance Desk", "size": "tertiary"},
            {"kicker": "Human", "headline": "What Defines Humanity Now? 'We Are the Ones Who Fight for Others'", "summary": "In a galaxy of species, humans are known for one thing above all: when threatened, they do not flee. They stand. And they extend their hand to those who need it.", "byline": "Dan Barry VII", "size": "secondary"},
            {"kicker": "Vigilance", "headline": "Deep Intergalactic Monitoring Continues: 'Never Again' Is Not a Slogan, It Is a System", "summary": "The detection network now spans the galaxy, watching for any sign of Void-like threats. The lesson of history is eternal vigilance.", "byline": "Defense Desk", "size": "tertiary"},
        ],
        "quote": ("They came to take our world. Instead, they gave us the galaxy.", "Inscription on the First Contact Monument, New York City"),
        "inside": [("Science", "Galactic physics library contains knowledge from 30 civilizations spanning 100,000 years.", "A8"), ("Art", "The 30-Species Symphony, performed annually, is the most complex artwork in known history.", "C1"), ("Language", "Galactic Standard, a creole of 30 languages, is spoken by 100 billion beings.", "A14"), ("Peace", "500 years without major conflict — the longest peace in galactic recorded history.", "A1")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times at 1,175: From a Printing Press in Manhattan to the Galactic Capital", "summary": "We've covered wars between nations, wars between species, and wars between galaxies. We've covered contact, alliance, and peace. We continue. We always continue.", "byline": "The Editors"},
            {"kicker": "Stars", "headline": "Look Up. Those Stars Are Home Now. All of Them. Because We Would Not Run.", "summary": "One thousand years. Still here.", "byline": "The Editors"},
        ],
    },
}

# ============================================================
# GOOD ALIENS TRACK — "The Gift"
# ============================================================
GOOD_ALIENS = {
    2027: {
        "lead": {"kicker": "Contact", "headline": "Clear Signal From Alpha Centauri Confirmed as Intelligent: 'Hello, Neighbors'", "summary": "After months of verification, SETI International confirmed that a structured signal from the Alpha Centauri system is unambiguously artificial. The message, encoded in a universal mathematical framework, translates roughly as a greeting and an invitation to respond. Unlike previous false alarms, the signal includes information about the senders: a diagram of their biology, their star system, and what appears to be an offer to share knowledge. 'They're not just saying hello,' said the SETI director. 'They're offering to help.'", "byline": "Dennis Overbye</span> and <span>Kenneth Chang", "img": "radio-telescope-night", "img_alt": "Radio telescope array", "caption": "The Allen Telescope Array in California, where the signal was first detected."},
        "stories": [
            {"kicker": "Science", "headline": "The Signal Contains a Blueprint for a New Energy Source", "summary": "Embedded in the message is a schematic for what appears to be a compact fusion reactor far more efficient than any human design. Physicists are working to verify it.", "byline": "Henry Fountain", "size": "secondary"},
            {"kicker": "Society", "headline": "World Reacts With Awe, Not Fear: 'This Changes Everything'", "summary": "Unlike science fiction predictions of panic, the global reaction has been overwhelmingly positive. Markets rallied. Crowds gathered to celebrate.", "byline": "Dan Barry", "size": "tertiary"},
            {"kicker": "Response", "headline": "Earth Sends Reply: A Portrait of Humanity in Math, Music and Image", "summary": "A team of scientists, artists and linguists crafted a response that includes the works of Bach, images of Earth, and a message: 'We are here. We are listening.'", "byline": "Kenneth Chang", "size": "secondary"},
            {"kicker": "Faith", "headline": "Religious Leaders Largely Embrace the News: 'God's Creation Is Vast'", "summary": "Major faith traditions responded with openness, noting that their theologies had always allowed for other forms of life.", "byline": "Ruth Graham", "size": "tertiary"},
            {"kicker": "Politics", "headline": "Global Cooperation Surges: U.N. Creates Office of Interstellar Affairs", "summary": "Every nation agreed to coordinate the response through a new U.N. body, in the most unified diplomatic action in decades.", "byline": "Somini Sengupta", "size": "secondary"},
            {"kicker": "Technology", "headline": "If the Fusion Blueprint Works, It Could Solve the Energy Crisis Overnight", "summary": "Early analysis suggests the design is real and buildable with existing materials. A prototype could be ready within a year.", "byline": "Brad Plumer", "size": "tertiary"},
        ],
        "quote": ("In all our searching, we hoped we'd find someone. Today, someone found us. And they brought a gift.", "Dr. Jill Tarter, SETI Institute"),
        "inside": [("Markets", "Fossil fuel stocks collapse as alien fusion blueprint circulates.", "B1"), ("Peace", "Three ongoing conflicts pause as combatants agree 'bigger things are happening.'", "A8"), ("Education", "Every school in America discusses the signal; science enrollment surges.", "A14"), ("Opinion", "The Editorial Board: 'The universe just got smaller — and more wonderful.'", "A22")],
        "bottom": [
            {"kicker": "Human", "headline": "A Child Asks: 'Are They Nice?' And for the First Time, the Answer Might Be Yes", "summary": "The signal includes no threats, no demands, only knowledge and an open hand. It may be the best news in human history.", "byline": "Dan Barry"},
            {"kicker": "Space", "headline": "Second Message Detected: It Contains Medical Knowledge", "summary": "A follow-up transmission includes what appears to be cures for several human diseases. They've been studying us.", "byline": "Carl Zimmer"},
        ],
    },
    2028: {
        "lead": {"kicker": "Arrival", "headline": "Alien Probe Enters Solar System, Broadcasting Peace and Scientific Knowledge", "summary": "An unmanned probe from Alpha Centauri entered the solar system on Monday, decelerating into a stable orbit around the Sun. It is broadcasting continuously: scientific data, engineering schematics, medical knowledge, and a message in every human language. 'We are the Elari,' it says. 'We have watched you grow. We come with open hands. We bring what we have learned. Use it well.' Analysis confirms the fusion reactor blueprint works. The medical data includes what appear to be cures for cancer, Alzheimer's, and aging itself.", "byline": "Kenneth Chang</span> and <span>Dennis Overbye", "img": "alien-probe-solar", "img_alt": "The Elari probe", "caption": "The Elari probe, photographed by the Hubble successor. It is elegant, symmetrical and roughly the size of a school bus."},
        "stories": [
            {"kicker": "Energy", "headline": "First Alien-Designed Fusion Reactor Built and Tested: It Works Perfectly", "summary": "A prototype built from the Elari schematic produced clean, limitless energy on its first activation. It fits in a shipping container and powers a city.", "byline": "Henry Fountain", "size": "secondary"},
            {"kicker": "Health", "headline": "Alien Medical Data Yields Cancer Cure; Clinical Trials Begin Immediately", "summary": "The Elari data contains a molecular treatment that destroys all known cancers with no side effects. The F.D.A. has fast-tracked approval.", "byline": "Gina Kolata", "size": "tertiary"},
            {"kicker": "Climate", "headline": "With Unlimited Clean Energy, the Path to Zero Emissions Is Now Clear", "summary": "Energy economists say the Elari fusion reactor makes fossil fuels obsolete overnight. The climate crisis could be over within a decade.", "byline": "Brad Plumer", "size": "secondary"},
            {"kicker": "Economy", "headline": "Oil Industry Collapses; Clean Energy Stocks Soar", "summary": "The world's largest industry is in free fall as the most abundant energy source in the universe becomes available for free. Transition aid is being organized.", "byline": "Ben Casselman", "size": "tertiary"},
            {"kicker": "Society", "headline": "Global Depression and Anxiety Rates Fall 50% in Six Months", "summary": "The combination of hope, cured diseases and solved energy problems has produced a measurable improvement in human mental health worldwide.", "byline": "Pam Belluck", "size": "secondary"},
            {"kicker": "Space", "headline": "The Probe Invites Us to Visit: 'When You Are Ready, Come. We Will Be Waiting.'", "summary": "The Elari message includes navigation data for reaching their home system. At current human technology, the journey would take decades. But with the new knowledge...", "byline": "Kenneth Chang", "size": "tertiary"},
        ],
        "inside": [("Peace", "Global military spending falls 30% as nations redirect to science.", "A6"), ("Education", "Every university in the world creates an 'Elari Studies' department.", "A14"), ("Culture", "Artists create works inspired by alien aesthetics; a new renaissance begins.", "C1"), ("Opinion", "'We won the cosmic lottery.' — The Editorial Board.", "A22")],
        "bottom": [
            {"kicker": "Trust", "headline": "Why Are They Helping Us? The Elari Answer: 'Because We Were Helped Once Too'", "summary": "The probe's data includes the Elari's own history: they were once visited by a benevolent species. Now they pass the gift forward.", "byline": "Dennis Overbye"},
            {"kicker": "Human", "headline": "For the First Time in Its History, Humanity Faces the Future Without Dread", "summary": "It is an unfamiliar feeling. It will take some getting used to.", "byline": "Dan Barry"},
        ],
    },
    2029: {
        "lead": {"kicker": "Transformation", "headline": "One Year of Alien Knowledge: Disease Declining, Climate Stabilizing, Poverty Retreating", "summary": "Twelve months after the Elari probe's arrival, the world is transforming at breathtaking speed. Fusion reactors now power 30 percent of global electricity. Cancer deaths have fallen 80 percent. The first age-reversal treatments are in trials. CO2 emissions have dropped by half. And the probe continues to broadcast: each week brings new knowledge in materials science, agriculture, psychology and physics. It is as if a graduate student civilization has been given access to a professor's lifetime of research.", "byline": "The Transformation Desk", "img": "clean-energy-city", "img_alt": "A city powered by clean energy", "caption": "A new Elari-design fusion plant outside of Nairobi, one of 400 now operating worldwide."},
        "stories": [
            {"kicker": "Space", "headline": "First Face-to-Face Meeting Planned: Elari Delegation to Arrive in 2030", "summary": "The probe announced that a crewed Elari vessel will arrive next year. The aliens have offered to meet anywhere on Earth that humanity chooses.", "byline": "Kenneth Chang", "size": "secondary"},
            {"kicker": "Aging", "headline": "Age-Reversal Treatment Works: Volunteers Biologically 20 Years Younger", "summary": "The Elari longevity treatment has shown complete success in early trials. Human lifespan could soon be measured in centuries.", "byline": "Gina Kolata", "size": "tertiary"},
            {"kicker": "Climate", "headline": "Global Warming Trajectory Reversed: Temperature Drop Expected by 2032", "summary": "With fossil fuels in rapid decline and Elari-enhanced carbon capture deployed, climate models show cooling beginning within three years.", "byline": "Raymond Zhong", "size": "secondary"},
            {"kicker": "Poverty", "headline": "Extreme Poverty Falls Below 1% Worldwide for First Time in History", "summary": "Free energy, advanced agriculture and Elari manufacturing techniques have made basic needs available to virtually every person on Earth.", "byline": "Jim Tankersley", "size": "tertiary"},
            {"kicker": "Education", "headline": "Elari Knowledge Freely Available: The Greatest Library in the Galaxy, Open to All", "summary": "Every piece of knowledge the Elari share is released freely, with no patents or restrictions. It is the largest act of generosity in the history of any civilization.", "byline": "Natasha Singer", "size": "secondary"},
            {"kicker": "Peace", "headline": "Last Active Conflict on Earth Ends: The World Is at Peace for the First Time", "summary": "With poverty declining, energy abundant and hope universal, the last armed conflict — in the Sahel — ended by mutual agreement.", "byline": "David E. Sanger", "size": "tertiary"},
        ],
        "quote": ("They gave us everything and asked for nothing. That is either the greatest gift in history or the most sophisticated trap. I choose to believe the former.", "The U.N. Secretary General"),
        "inside": [("Agriculture", "Elari crop science triples yields while eliminating pesticides.", "B1"), ("Ocean", "Elari-designed microbes begin cleaning plastic from the oceans.", "A14"), ("Transport", "Elari propulsion theory makes interplanetary travel feasible.", "A10"), ("Culture", "Global happiness index reaches highest level ever recorded.", "C1")],
        "bottom": [
            {"kicker": "Wonder", "headline": "What Does It Feel Like to Be a Species Whose Problems Are Being Solved?", "summary": "Strange. Disorienting. Wonderful. And a little frightening. We're not used to good news.", "byline": "Dan Barry"},
            {"kicker": "Space", "headline": "The Elari Ship Is Coming. Next Year, We Will See Them. Face to Face.", "summary": "Humanity holds its breath. And, for once, it's holding its breath in anticipation, not dread.", "byline": "Kenneth Chang"},
        ],
    },
    2030: {
        "lead": {"kicker": "First Meeting", "headline": "Humans and Elari Meet Face to Face: 'We Have Waited So Long to Know You'", "summary": "In a ceremony broadcast to every person on Earth, three Elari ambassadors descended from their vessel and walked across a meadow in Geneva to meet human representatives. They are tall, slender, with iridescent skin and eyes that seem to contain galaxies. They breathe our air. They shake our hands. The lead ambassador spoke in perfect English: 'We have watched your species for a thousand years. Your wars saddened us. Your art awed us. Your kindness gave us hope. We have waited so long to know you.' The world wept.", "byline": "The First Contact Desk", "img": "peaceful-meadow-meeting", "img_alt": "The meeting in Geneva", "caption": "The Elari ambassadors crossing the meadow at the Palais des Nations in Geneva. An estimated 6 billion people watched live."},
        "stories": [
            {"kicker": "Biology", "headline": "The Elari Are Remarkably Similar to Humans: Same Biochemistry, Deeper Empathy", "summary": "Biologists report the Elari share 70% of human DNA. They appear to be a parallel evolution — or, as the Elari hint, related branches of a very old tree.", "byline": "Carl Zimmer", "size": "secondary"},
            {"kicker": "History", "headline": "The Elari Share Their Story: They Were Once at War, Like Us, Before They Learned", "summary": "The ambassadors revealed that the Elari once nearly destroyed themselves with weapons and greed. They were saved by a visit from an older species. Now they do the same.", "byline": "Dennis Overbye", "size": "tertiary"},
            {"kicker": "Invitation", "headline": "Humanity Invited to Join the 'Interstellar Community' of 2,000 Species", "summary": "The Elari are not alone. They are ambassadors of a galactic community of thousands of species that has existed for millions of years. Earth has been invited to join.", "byline": "Kenneth Chang", "size": "secondary"},
            {"kicker": "Climate", "headline": "Global Temperature Drop Confirmed: 0.3°C Decline Since 2028", "summary": "The combination of zero-emission energy and Elari carbon capture has begun reversing a century of warming. Full recovery is projected by 2050.", "byline": "Raymond Zhong", "size": "tertiary"},
            {"kicker": "Health", "headline": "Disease Virtually Eliminated: Global Life Expectancy Surges Past 90", "summary": "Elari medicine has made cancer, heart disease, Alzheimer's and most genetic disorders treatable or curable. Age reversal is becoming routine.", "byline": "Gina Kolata", "size": "secondary"},
            {"kicker": "Human", "headline": "The World Celebrates: Music, Dance and Joy in Every City on Earth", "summary": "Spontaneous festivals erupted worldwide. In Times Square, strangers held each other and cried. It was not grief. It was relief.", "byline": "Dan Barry", "size": "tertiary"},
        ],
        "quote": ("You are not alone. You were never alone. The universe is full of friends you haven't met yet.", "The Elari Ambassador, in the first address to humanity"),
        "inside": [("Space", "Elari offer to help build humanity's first interstellar vessel.", "A6"), ("Ecology", "Elari restoration techniques could heal Earth's ecosystems in a decade.", "A12"), ("Education", "Elari volunteer to teach at human universities; first classes begin in January.", "A14"), ("Economy", "Global GDP surges 30% as Elari technology eliminates scarcity.", "B1")],
        "bottom": [
            {"kicker": "Gratitude", "headline": "Every Child Born Today Will Grow Up in a World Without Poverty, Disease or War", "summary": "It sounds like a fairy tale. It is not. It is Tuesday.", "byline": "Dan Barry"},
            {"kicker": "Future", "headline": "The Stars Are Open. The Galaxy Awaits. And We Go Together.", "summary": "For the first time in its history, humanity faces the future with nothing but hope.", "byline": "The Editors"},
        ],
    },
    2031: {
        "lead": {"kicker": "Golden Age", "headline": "Disease Cured, Aging Reversed, Poverty Eliminated: Humanity Enters a New Era", "summary": "One year after first contact, every major human problem is in retreat or solved. The Elari have shared freely and without condition. Fusion powers the world. Medicine has conquered death from disease. Age reversal is available to all. Food abundance has ended hunger. And the first interstellar vessel is under construction in orbit, a joint human-Elari project that will carry 1,000 people to the nearest star system in just two years.", "byline": "The Golden Age Desk", "img": "orbital-construction", "img_alt": "Interstellar vessel under construction", "caption": "The interstellar vessel 'Gratitude' under construction in Earth orbit, a joint human-Elari project."},
        "stories": [
            {"kicker": "Space", "headline": "Interstellar Vessel 'Gratitude' Will Reach Alpha Centauri in 2 Years", "summary": "Using Elari faster-than-light principles, the vessel will make the 4.37 light-year journey in 24 months. The crew of 1,000 includes humans from every nation.", "byline": "Kenneth Chang", "size": "secondary"},
            {"kicker": "Nature", "headline": "Earth's Ecosystems Recovering at Miraculous Pace With Elari Help", "summary": "Coral reefs restored, forests regrowing, extinct species being revived. The planet is healing decades faster than anyone predicted.", "byline": "Raymond Zhong", "size": "tertiary"},
            {"kicker": "Society", "headline": "What Do Humans Do When Survival Is Solved? Create.", "summary": "With basic needs met for all, an explosion of art, music, science and philosophy unlike anything in human history is underway.", "byline": "Jason Farago", "size": "secondary"},
            {"kicker": "Galactic", "headline": "Messages From 50 Other Species Arrive: Welcome to the Community", "summary": "Since Earth was introduced to the interstellar community, 50 species have sent greetings, art and invitations. The galaxy is a neighborhood.", "byline": "Dennis Overbye", "size": "tertiary"},
            {"kicker": "Longevity", "headline": "First Humans to Receive Full Age Reversal Are Biologically 25 Again", "summary": "Clinical trials of the complete Elari longevity treatment have produced astonishing results. Human lifespan is now effectively unlimited.", "byline": "Gina Kolata", "size": "secondary"},
            {"kicker": "Education", "headline": "Elari Teachers Say Humans Are 'Unusually Creative' Among Known Species", "summary": "The Elari report that human imagination, while sometimes destructive, produces art and ideas that surprise even a species millions of years older.", "byline": "Natasha Singer", "size": "tertiary"},
        ],
        "inside": [("Peace", "Global military dissolves by mutual agreement; resources redirected to exploration.", "A6"), ("Climate", "CO2 levels now declining steadily; full climate restoration projected by 2045.", "A10"), ("Culture", "First human art exhibition hosted on the Elari homeworld.", "C1"), ("Philosophy", "Elari philosophy translated: 'The purpose of intelligence is to care for life.'", "A14")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times Faces a Happy Crisis: What Does a Newspaper Cover When Everything Is Good?", "summary": "Discovery. Exploration. Creation. Art. The stars. It turns out good news is infinite.", "byline": "The Editors"},
            {"kicker": "Future", "headline": "The Elari Homeworld Awaits. And Beyond It, a Galaxy of Wonders.", "summary": "Pack a bag. The universe is open.", "byline": "Kenneth Chang"},
        ],
    },
    2036: {
        "lead": {"kicker": "Exploration", "headline": "Humans Visit 10 Star Systems; Discover Ancient Ruins, Living Worlds, and Beauty Beyond Imagination", "summary": "Five years into the interstellar age, human expeditions have visited 10 star systems and encountered seven intelligent species. Each has been welcoming. Each has shared its own gifts. The galaxy is not the dark, dangerous place science fiction imagined — it is a garden tended by thousands of species who long ago learned that cooperation is the only viable strategy for intelligent life.", "byline": "The Exploration Desk", "img": "alien-world-landscape", "img_alt": "An alien world", "caption": "The surface of Kepler-442b, a world of crystal forests and bioluminescent oceans, visited by humans for the first time last month."},
        "stories": [
            {"kicker": "Discovery", "headline": "Ancient Civilization Found: 2-Billion-Year-Old Ruins on a Dead World Tell a Cautionary Tale", "summary": "Human explorers discovered the remnants of a civilization that destroyed itself through environmental collapse two billion years ago. The ruins serve as a galactic memorial.", "byline": "Kenneth Chang", "size": "secondary"},
            {"kicker": "Earth", "headline": "Climate Fully Restored: Global Temperature Returns to Preindustrial Levels", "summary": "In just eight years with Elari technology, the damage of two centuries of industrialization has been undone. The ice caps are growing again.", "byline": "Raymond Zhong", "size": "tertiary"},
            {"kicker": "Human", "headline": "Interstellar Humans Develop New Cultures on Distant Worlds", "summary": "Settlements on alien worlds are developing their own traditions, art and cuisine, blending human heritage with galactic influences.", "byline": "Dan Barry", "size": "secondary"},
            {"kicker": "Biology", "headline": "The Great Revelation: DNA Is Universal; All Known Life Shares a Common Ancestor", "summary": "Galactic biology has confirmed that all carbon-based life in the galaxy evolved from the same primordial template, seeded billions of years ago.", "byline": "Carl Zimmer", "size": "tertiary"},
            {"kicker": "Society", "headline": "The 20-Hour Workweek Becomes Global Standard as Automation Handles Routine Tasks", "summary": "With Elari technology managing production, humans spend their time on art, relationships, exploration and play.", "byline": "Emma Goldberg", "size": "secondary"},
            {"kicker": "Gratitude", "headline": "Annual 'Gift Day' Celebrated Worldwide: Humanity Thanks the Elari", "summary": "Every year on the anniversary of first contact, humans celebrate Gift Day — a holiday of gratitude, generosity and looking up at the stars.", "byline": "Amanda Hess", "size": "tertiary"},
        ],
        "inside": [("Medicine", "Human lifespan now averages 200 years with Elari treatments.", "A14"), ("Space", "50,000 humans now live on other worlds; interstellar migration growing.", "A6"), ("Nature", "Every endangered species on Earth now thriving; some extinct species revived.", "A10"), ("Art", "Human music is the most popular export in the galactic community.", "C1")],
        "bottom": [
            {"kicker": "Print", "headline": "The Times Establishes Its First Off-World Bureau on Alpha Centauri", "summary": "We've covered the five boroughs, the nation, the world. Now: the galaxy.", "byline": "The Editors"},
            {"kicker": "Wonder", "headline": "Every Night, Someone Sees Something No Human Has Ever Seen Before", "summary": "And every night, the universe grows a little more beautiful.", "byline": "Dan Barry"},
        ],
    },
    2041: {
        "lead": {"kicker": "Community", "headline": "Humanity Fully Integrated Into Galactic Civilization; Discovers Its Unique Role", "summary": "Fifteen years after first contact, humans are full members of a galactic community of 2,000 species. Our unique contribution, the Elari say, is our creativity — our art, music and storytelling abilities are unmatched in the known galaxy. Human artists, musicians and writers are the galaxy's most sought-after creators. 'You see beauty where others see only function,' said the Elari ambassador. 'That is your gift to the cosmos.'", "byline": "The Community Desk", "img": "galactic-art-exhibition", "img_alt": "Human art in a galactic gallery", "caption": "A human art exhibition on the Elari homeworld, attended by representatives of 200 species."},
        "stories": [
            {"kicker": "Origin", "headline": "Humanity Discovers It Was Seeded by an Ancient Civilization Billions of Years Ago", "summary": "The galactic record reveals that all intelligent species in the galaxy were seeded by the 'Progenitors' — a civilization so old that only their legacy remains.", "byline": "Dennis Overbye", "size": "secondary"},
            {"kicker": "Mars", "headline": "Mars Fully Terraformed: Blue Skies, Liquid Water, Breathable Air", "summary": "Using Elari planetary engineering, Mars has been transformed into a habitable world in just a decade. Its first city has 1 million residents.", "byline": "Kenneth Chang", "size": "tertiary"},
            {"kicker": "Longevity", "headline": "Death Is Now Entirely Voluntary; Average Biological Age Held at 30", "summary": "Elari longevity technology has eliminated involuntary death from any cause. Humans live as long as they choose, in bodies as young as they wish.", "byline": "Gina Kolata", "size": "secondary"},
            {"kicker": "Culture", "headline": "Human Music Played at the Galactic Congress: Standing Ovation From 2,000 Species", "summary": "A symphony written by a 12-year-old from Lagos was performed at the annual galactic assembly. The audience of thousands of species listened in silence, then erupted.", "byline": "Joe Coscarelli", "size": "tertiary"},
            {"kicker": "Exploration", "headline": "Human Expedition Reaches the Galactic Core; Sends Back Images of Staggering Beauty", "summary": "The 50-person crew transmitted images of the supermassive black hole at the center of the Milky Way, surrounded by billions of stars. 'It's like looking at God's eye,' the captain said.", "byline": "Kenneth Chang", "size": "secondary"},
            {"kicker": "Philosophy", "headline": "The Elari Share the Galaxy's Deepest Lesson: 'Intelligence Exists to Serve Life'", "summary": "Across 2,000 species and millions of years, every surviving civilization has converged on the same truth: the purpose of consciousness is stewardship.", "byline": "Dennis Overbye", "size": "tertiary"},
        ],
        "inside": [("Population", "500 million humans now live on other worlds across 30 star systems.", "A6"), ("Nature", "Earth declared a 'garden world' — heavy industry moved entirely off-planet.", "A10"), ("Education", "Human children attend schools with 50 other species; multilingual by age 5.", "A14"), ("Joy", "Global happiness index at highest level ever measured, for 10th consecutive year.", "C1")],
        "bottom": [
            {"kicker": "Gratitude", "headline": "Every Human Alive Knows the Name of the Species That Changed Everything", "summary": "The Elari. Our teachers. Our friends. Our family among the stars.", "byline": "Dan Barry"},
            {"kicker": "Print", "headline": "The Times Is Now Read on 30 Worlds. Our Motto Hasn't Changed.", "summary": "All the news that's fit to print. Across the galaxy.", "byline": "The Editors"},
        ],
    },
}
# Good Aliens — 2046 through 3026
GOOD_ALIENS[2046] = {
    "lead": {"kicker": "Stewardship", "headline": "Humanity Begins Uplifting Younger Species, Paying Forward the Gift the Elari Gave Us", "summary": "Following the Elari tradition, human explorers have made first contact with three pre-spaceflight civilizations and begun sharing knowledge. 'We were lost once,' said the mission commander. 'Someone found us and helped. Now it's our turn.' The cycle of benevolence that began with the ancient Progenitors continues through the Elari and now through humanity.", "byline": "The Stewardship Desk", "img": "new-world-first-contact", "img_alt": "Human explorers meeting a new species", "caption": "Human ambassadors meeting the Thri of Kepler-186f, a species that had just invented radio."},
    "stories": [
        {"kicker": "Space", "headline": "Human Population Spans 100 Worlds; Interstellar Travel as Routine as Air Travel Once Was", "summary": "Two billion humans now live off Earth. Travel between star systems takes days. The galaxy is home.", "byline": "Kenneth Chang", "size": "secondary"},
        {"kicker": "Ecology", "headline": "Earth's Oceans Fully Restored: Whale Populations at Pre-Whaling Levels", "summary": "Every ecosystem on Earth has been returned to health. The planet is more beautiful now than at any point in human history.", "byline": "Carl Zimmer", "size": "tertiary"},
        {"kicker": "Culture", "headline": "Human Art Influences Galactic Aesthetics: 'Earthstyle' Is the Galaxy's Hottest Trend", "summary": "From architecture to music to cuisine, human creative sensibilities have become the dominant cultural influence across the galactic community.", "byline": "Jason Farago", "size": "secondary"},
        {"kicker": "Science", "headline": "The Progenitor Mystery Deepens: Who Were They, and Where Did They Go?", "summary": "Despite millions of years of records, no one knows what happened to the ancient species that seeded all life in the galaxy. The search continues.", "byline": "Dennis Overbye", "size": "tertiary"},
        {"kicker": "Human", "headline": "A Generation That Has Never Known Scarcity, Disease or War Comes of Age", "summary": "Twenty-year-olds born after first contact have never experienced the old world's problems. They struggle to believe the history books.", "byline": "Dan Barry", "size": "secondary"},
        {"kicker": "Memory", "headline": "The Before Times: Pre-Contact Earth Studied as a Cautionary Period", "summary": "Students learn about climate change, poverty, and war the way students once learned about the Dark Ages — with distant horror and gratitude for how far things have come.", "byline": "Natasha Singer", "size": "tertiary"},
    ],
    "inside": [("Uplift", "The Thri of Kepler-186f receive their first fusion reactor; celebrations ensue.", "A6"), ("Galactic", "Humanity now has representatives in 400 interspecies governance bodies.", "A8"), ("Philosophy", "The 'Gratitude Ethic' — pay forward what you receive — is now humanity's core value.", "A14"), ("Art", "First novel written by a human-Elari collaborative team tops the galactic bestseller list.", "C1")],
    "bottom": [
        {"kicker": "Print", "headline": "The Times Is Now Published on 100 Worlds in 50 Languages", "summary": "Including three alien languages. We're still learning the grammar.", "byline": "The Editors"},
        {"kicker": "Circle", "headline": "The Elari Were Helped. They Helped Us. We Help Others. The Circle Continues.", "summary": "It is the oldest story in the galaxy. And it is the best one.", "byline": "The Editors"},
    ],
}
GOOD_ALIENS[2051] = {
    "lead": {"kicker": "Quarter Century", "headline": "Twenty-Five Years After First Contact: Humanity Barely Recognizes Its Former Self", "summary": "A quarter century ago, humanity was a frightened species on a warming planet, divided by borders, struggling with disease and inequality. Today we span 150 worlds, live as long as we choose, create art that moves a galaxy, and are helping younger species find their way. The transformation is so complete that the pre-contact era feels like ancient history. And yet we remember. We must always remember, so that we never take this gift for granted.", "byline": "The Editors", "img": "humanity-among-stars", "img_alt": "Human civilization among the stars", "caption": "The human settlement on Proxima Centauri b, population 50 million, at sunset."},
    "stories": [
        {"kicker": "Gratitude", "headline": "Elari Ambassador: 'You Were Our Best Students. Now You Are Our Partners.'", "summary": "The species that once taught us now considers us equals. In some domains — art, empathy, creative problem-solving — they say we have surpassed them.", "byline": "Dennis Overbye", "size": "secondary"},
        {"kicker": "Mystery", "headline": "A Signal From Beyond the Galaxy: The Progenitors May Still Exist", "summary": "A faint, structured signal from the Andromeda galaxy matches Progenitor signatures. The galactic community is electrified.", "byline": "Kenneth Chang", "size": "tertiary"},
        {"kicker": "Earth", "headline": "Earth Is a Paradise: The Most Beautiful Planet in the Galactic Community", "summary": "Visitors from across the galaxy come to see Earth's restored ecosystems. 'No planet in 2,000 systems has such diversity of life,' said the Elari.", "byline": "Carl Zimmer", "size": "secondary"},
        {"kicker": "Human", "headline": "What Defines Humanity Now? 'We Are the Species That Creates and Cares'", "summary": "Among 2,000 species, humanity is known for two things: unmatched creativity and fierce compassion for those in need.", "byline": "Dan Barry", "size": "tertiary"},
        {"kicker": "Society", "headline": "Global Happiness Has Been at Maximum for 20 Consecutive Years", "summary": "Every measurable indicator of human wellbeing — health, freedom, purpose, connection — is at its highest possible level.", "byline": "Pam Belluck", "size": "secondary"},
        {"kicker": "Memory", "headline": "The Last Person Who Remembers the Before Times With Adult Memory Turns 75", "summary": "Within a generation, no one alive will personally remember a world of scarcity and suffering. The responsibility to remember falls to history.", "byline": "Dan Barry", "size": "tertiary"},
    ],
    "quote": ("They found us at our worst and saw our best. That is the most generous thing anyone has ever done.", "Human toast at the 25th Anniversary of First Contact dinner"),
    "inside": [("Space", "Humanity has now visited 500 star systems; 3 billion people live off-Earth.", "A6"), ("Science", "Human scientists, working with galactic colleagues, probe the structure of reality itself.", "A10"), ("Culture", "The 'First Contact Symphony,' performed annually, is the most-attended event in the galaxy.", "C1"), ("Uplift", "Humanity is now mentor to 12 younger species, each at a different stage of development.", "A14")],
    "bottom": [
        {"kicker": "Print", "headline": "The Times at 200: From Five Boroughs to Five Hundred Star Systems", "summary": "Two centuries. And the best stories are still ahead.", "byline": "The Editors"},
        {"kicker": "Stars", "headline": "Look Up. Those Stars Are Not Cold and Distant. They Are Full of Friends.", "summary": "The universe was always kind. We just needed someone to show us.", "byline": "The Editors"},
    ],
}
GOOD_ALIENS[2126] = {
    "lead": {"kicker": "Centennial", "headline": "One Hundred Years of Partnership: Humanity and the Elari Celebrate a Century of Friendship", "summary": "A century ago, an elegant probe entered our solar system and said 'Hello.' What followed transformed a struggling species into a galactic civilization. Today, 10 billion humans live across 1,000 worlds. Disease, poverty and involuntary death are memories. The galaxy is a community of 3,000 species, and humans — once alone and afraid — are among its most beloved members.", "byline": "The Centennial Desk", "img": "elari-human-celebration", "img_alt": "Centennial celebration", "caption": "Humans and Elari celebrate the centennial of first contact at the site in Geneva where they first met."},
    "stories": [
        {"kicker": "Discovery", "headline": "The Progenitor Signal Decoded: They Invite the Galaxy to Join Them in Andromeda", "summary": "The ancient species that seeded all life in the galaxy is alive in the Andromeda galaxy. Their message: 'Children, come home.'", "byline": "Dennis Overbye", "size": "secondary"},
        {"kicker": "Journey", "headline": "Intergalactic Expedition Planned: 1,000 Ships, 30 Species, Destination Andromeda", "summary": "The grandest voyage in the history of intelligence begins in 2130. Humanity will be aboard.", "byline": "Kenneth Chang", "size": "tertiary"},
        {"kicker": "Human", "headline": "What Humans Have Given the Galaxy: Art, Empathy, and the Courage to Be Vulnerable", "summary": "A galactic survey rated humanity's greatest contributions. Technology did not make the list. Creativity and compassion did.", "byline": "Dan Barry", "size": "secondary"},
        {"kicker": "Earth", "headline": "Earth: The Galaxy's Garden, Museum, and Spiritual Home", "summary": "Visitors from across the galaxy pilgrimage to Earth not for its technology but for its beauty and its story of transformation.", "byline": "Carl Zimmer", "size": "tertiary"},
        {"kicker": "Uplift", "headline": "Humanity Now Mentors 50 Younger Species Across the Galaxy", "summary": "Following the Elari tradition, human teams help pre-spaceflight civilizations make the leap — gently, respectfully, with open hands.", "byline": "Exploration Desk", "size": "secondary"},
        {"kicker": "Circle", "headline": "The Great Circle: Those Who Were Helped Now Help, Across a Million Worlds", "summary": "It is the oldest story in the cosmos and the simplest. Someone helps. You help. The circle grows. And the galaxy becomes what it was always meant to be.", "byline": "The Editors", "size": "tertiary"},
    ],
    "inside": [("Andromeda", "The Progenitors await. The journey will take 10 years at FTL speeds.", "A6"), ("Population", "50 billion humans across 1,000 worlds; Earth is home to just 4 billion.", "A10"), ("Memory", "The Before Times are now studied by other species as an example of transformation.", "A14"), ("Joy", "Happiness indices remain at maximum across all human settlements, for 90 years straight.", "C1")],
    "bottom": [
        {"kicker": "Print", "headline": "The Times at 275: Printed on Paper, Beamed to Stars, Read by Millions of Species", "summary": "Still all the news that's fit to print. The definition of 'all' has grown.", "byline": "The Editors"},
        {"kicker": "Home", "headline": "The Progenitors Said 'Come Home.' And We're Going. All of Us. Together.", "summary": "The greatest adventure is about to begin.", "byline": "The Editors"},
    ],
}
GOOD_ALIENS[2526] = {
    "lead": {"kicker": "Reunion", "headline": "Humanity Meets the Progenitors in Andromeda: 'We Are So Proud of What You Became'", "summary": "After a 10-year intergalactic journey, the fleet carrying representatives of 3,000 species arrived at the Progenitor homeworld in the Andromeda galaxy. The ancient beings — who seeded life across the Milky Way four billion years ago — welcomed their children with an emotion that every species recognized: love.", "byline": "The Reunion Desk", "img": "andromeda-arrival", "img_alt": "Arrival at Andromeda", "caption": "The fleet approaches the Progenitor homeworld in the Andromeda galaxy."},
    "stories": [
        {"kicker": "Origin", "headline": "The Progenitors Explain: Life Was Seeded to Create Diversity, Not Uniformity", "summary": "'We wanted to see what consciousness would become in a trillion different forms. You exceeded our hopes,' they said.", "byline": "Science Desk", "size": "secondary"},
        {"kicker": "Galaxy", "headline": "The Two Galaxies Begin Merging: Milky Way and Andromeda Civilizations Unite", "summary": "With both galaxies now connected by FTL networks, a community of 100,000 species spans two galaxies.", "byline": "Exploration Desk", "size": "tertiary"},
        {"kicker": "Human", "headline": "Humans Recognized as the Galaxy's 'Artists' — a Species That Sees Beauty Everywhere", "summary": "Among 100,000 species, humanity's reputation has remained constant: we are the ones who create, who notice beauty, who make others feel.", "byline": "Dan Barry XX", "size": "secondary"},
        {"kicker": "Earth", "headline": "Earth, After 500 Years of Care, Is the Most Beautiful Planet in Two Galaxies", "summary": "Five centuries of stewardship have made Earth a living work of art. It is the most visited world in the known universe.", "byline": "Nature Desk", "size": "tertiary"},
        {"kicker": "Circle", "headline": "The Circle Spans Galaxies Now: Those Who Were Helped, Helping, Forever", "summary": "From the Progenitors to the Elari to humans to the species we've uplifted: the chain of generosity now links two galaxies.", "byline": "The Editors", "size": "secondary"},
        {"kicker": "Print", "headline": "The Times Is Now Read in Two Galaxies", "summary": "And we still deliver to the five boroughs.", "byline": "The Editors", "size": "tertiary"},
    ],
    "inside": [("Progenitors", "They are four billion years old. They still find the universe surprising.", "A6"), ("Species", "100,000 species in two galaxies, all sharing one principle: help those who come after you.", "A10"), ("Human", "Humanity's population across two galaxies: 500 billion.", "A14"), ("Joy", "It just keeps getting better. Every millennium. Without end.", "C1")],
    "bottom": [
        {"kicker": "Print", "headline": "The Times at 675: The Oldest Newspaper in Two Galaxies", "summary": "Still printed on paper. Still telling the truth. Still here.", "byline": "The Editors"},
        {"kicker": "Love", "headline": "It Began With a Signal. It Became a Friendship. It Became a Family. It Became Everything.", "summary": "The universe is kind. Pass it on.", "byline": "The Editors"},
    ],
}
GOOD_ALIENS[3026] = {
    "lead": {"kicker": "Millennium", "headline": "One Thousand Years After the Gift: Humanity Reflects on the Signal That Changed Everything", "summary": "One thousand years ago, a signal from Alpha Centauri said 'Hello, Neighbors.' What followed was the greatest transformation in the history of any species. Humanity went from a frightened civilization on the brink of self-destruction to a beloved member of a universe-spanning community of millions of species across dozens of galaxies. We are artists, stewards, teachers and friends. We live as long as we choose, create beauty that moves beings we cannot imagine, and carry forward the gift that was given to us. The universe, it turned out, was always kind. It just took someone showing us.", "byline": "The Millennial Desk", "img": "universe-celebration", "img_alt": "A universal celebration", "caption": "The millennial celebration of first contact, observed simultaneously across 50 galaxies."},
    "stories": [
        {"kicker": "Universe", "headline": "Humanity Has Now Helped Uplift 10,000 Younger Species Across 50 Galaxies", "summary": "The circle that began with one probe and one signal now spans the observable universe.", "byline": "Circle Desk", "size": "secondary"},
        {"kicker": "Earth", "headline": "Earth Remains Humanity's Heart: 4 Billion Still Call It Home", "summary": "Despite a trillion humans across the cosmos, Earth remains the garden, the museum, the place where it all began.", "byline": "Terra Desk", "size": "tertiary"},
        {"kicker": "Memory", "headline": "The Before Times Are Now Ancient History: A Thousand Years of Peace", "summary": "No human alive has known war, disease, poverty or involuntary death. These are words from old books. They sound impossible.", "byline": "Memory Desk", "size": "secondary"},
        {"kicker": "Progenitors", "headline": "The Progenitors Announce They Will Seed Life in a Newly Formed Galaxy", "summary": "The cycle begins again. Somewhere, in a billion years, new species will look up at their skies and wonder if they are alone. They will not be.", "byline": "Science Desk", "size": "tertiary"},
        {"kicker": "Human", "headline": "What Are Humans? 'The Species That Was Saved and Spent a Millennium Saving Others.'", "summary": "In a universe of trillions of beings, that is how we are known. That is enough. That is everything.", "byline": "Dan Barry C", "size": "secondary"},
        {"kicker": "Print", "headline": "The New York Times at 1,175: Still Telling the Story", "summary": "We began on paper in a small city. We now reach across galaxies. The story, like the universe, has no end. Only new chapters.", "byline": "The Editors", "size": "tertiary"},
    ],
    "quote": ("The universe is not indifferent. It is not hostile. It is a garden, tended by everyone who chooses to care. That is the lesson of a thousand years. That is the only lesson that matters.", "Inscription on the Millennial Monument, Central Park, Earth"),
    "inside": [("Forever", "The circle continues. The gift continues. The love continues.", "—"), ("Always", "It just keeps getting better.", "—"), ("Gratitude", "Thank you, Elari. Thank you, Progenitors. Thank you, universe.", "—"), ("Amen", "And thank you, reader. For 1,175 years.", "—")],
    "bottom": [
        {"kicker": "Always", "headline": "Published With Love Since 1851. Across Galaxies Since 2036. For 1,175 Years and Counting.", "summary": "All the news that's fit to print. In all the galaxies there are. For as long as there are words.", "byline": "The Editors"},
    ],
}

# ============================================================
# GENERATE ALL TRACKS
# ============================================================
TRACKS = {
    "apocalypse": ("The Fall", "Cascading catastrophe destroys civilization. Humanity rebuilds from the ashes — slowly, painfully, determined never to repeat the past.", "#8b2500", APOCALYPSE),
    "second-coming": ("The Revelation", "The miracles begin. The divine becomes undeniable. The world as we knew it gives way to something beyond imagination.", "#c4a000", SECOND_COMING),
    "evil-aliens": ("The Siege", "They came without warning and without mercy. Humanity fights for survival against a superior force — and discovers the galaxy is more dangerous than it dreamed.", "#4a6e8a", EVIL_ALIENS),
    "good-aliens": ("The Gift", "A signal from the stars changes everything. Benevolent aliens share their knowledge, cure our ills, and welcome us into a galactic community of thousands of species.", "#2d8b57", GOOD_ALIENS),
}

if __name__ == "__main__":
    for track_dir, (name, desc, color, years_data) in TRACKS.items():
        print(f"\n=== {name} ({track_dir}) ===")
        # Add shared 2026
        all_years = {2026: SHARED_2026}
        all_years.update(years_data)
        for year in YEARS:
            if year in all_years:
                gen_page(track_dir, year, all_years[year])
        gen_timeline(track_dir, name, desc, color, all_years)
    print("\nDone! All tracks generated.")
