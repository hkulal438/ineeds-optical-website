import re
# -*- coding: utf-8 -*-
"""
iNeeds Opticals — static site generator.
Run:  python build.py
Edit store details in STORES below (or content in the page functions) and re-run.
Writes: *.html, stores/<slug>/index.html (one page per store), assets/stores.js, and the forwards in branches/
"""
import json, os, re, html

# ---- Domain setup -----------------------------------------------------------
# One website: every page and all store pages (/stores/<slug>/) -> Vercel project 'ineeds-optical' -> later ineedsopticals.com
# The old branch website (folder branches/, Vercel project 'ineeds-branches') only forwards its links here.
# Until the domain is hosted, the site runs on its vercel.app address (DOMAIN_LIVE = False).
DOMAIN = 'ineedsopticals.com'
DOMAIN_LIVE = False
SITE = f'https://{DOMAIN}' if DOMAIN_LIVE else 'https://ineeds-optical.vercel.app'
def store_url(slug):
    return f'{SITE}/stores/{slug}/'
MAIN_WA = '918095428199'
MAIN_TEL = '+918095428199'

# ---- Search engines & analytics -------------------------------------------
# Google Search Console: paste the "content" value of the HTML-tag verification method.
GSC_VERIFY = ''
# Bing Webmaster Tools (optional): the "content" value of its meta-tag verification.
BING_VERIFY = ''
# Google Analytics 4: the Measurement ID, looks like G-XXXXXXXXXX
GA4_ID = ''

MAIN_TEL_TXT = '+91 80954 28199'
IG = 'https://www.instagram.com/chaithanya_ineeds/'
GOOGLE_SURATHKAL = 'https://maps.google.com/?cid=4826128417507577075'

# ---------------------------------------------------------------- stores
# wa: that branch's WhatsApp (country code + number, digits only). '' = use main number.
# exact: True when lat/lng/map are the store's verified Google listing; False = city-level, to be confirmed.
STORES = [
    dict(slug='surathkal', name='Surathkal', area='Surathkal, Mangaluru', region='Dakshina Kannada',
         address='Society Building, NH-66, Near Bus Stand, Surathkal, Mangaluru, Karnataka 575014',
         phone='+918095428199', phone_txt='+91 80954 28199', landline='0824 2478977', wa='918095428199',
         lat=12.9908419, lng=74.7996029, exact=True, maps=GOOGLE_SURATHKAL, since='2000',
         rating='4.9', reviews='143', clinic=True,
         note='Our Surathkal store opened in 2000 and is home to the iNeeds Clinic with consultant eye specialist Dr Ajay A. Kudva.'),
    dict(slug='bejai', name='Bejai Kapikad', area='Bejai Kapikad, Mangaluru', region='Dakshina Kannada', lat=12.8905, lng=74.8470,
         address='Poojan Palace, Bejai-Kuntikana Airport Road, Kapikad, Mangaluru, Karnataka',
         phone='+918147280877', phone_txt='+91 81472 80877', wa='918147280877', clinic=True,
         clinic_txt='Paediatric, diabetic and glaucoma speciality eye clinic.',
         note='Clinic and multi brand optical store with a paediatric, diabetic and glaucoma speciality eye clinic.'),
    dict(slug='car-street', name='Car Street', area='Car Street, Mangaluru', region='Dakshina Kannada', lat=12.8668, lng=74.8392,
         address='1st Floor, Prema Plaza, Opp. Shrivari Residency, Bhavanthi Street, Temple Square, Mangaluru, Karnataka 575001',
         phone='+919844274675', phone_txt='+91 98442 74675', wa='919844274675',
         note='Our Car Street store is S.R. iNeeds Multi Brand Optical Store, on the 1st floor of Prema Plaza.'),
    dict(slug='kadri', name='Kadri', area='Kadri, Mangaluru', region='Dakshina Kannada', lat=12.8853, lng=74.8552,
         address='Yenepoya Mall, near Canara Bank, Kadri Road, Mangaluru, Karnataka 575003',
         phone='+917892887713', phone_txt='+91 78928 87713', wa='917892887713'),
    dict(slug='kavoor', name='Kavoor', area='Kavoor, Mangaluru', region='Dakshina Kannada', lat=12.9226, lng=74.8560,
         mapq='Kavoor, Mangaluru, Karnataka'),   # area only until the client sends the address
    dict(slug='udupi', name='Udupi', area='Udupi', region='Udupi District', lat=13.3409, lng=74.7421,
         address='Mitra Hospital, Old Post Office Road, Udupi, Karnataka',
         mapq='Mitra Hospital, Old Post Office Road, Udupi, Karnataka',
         phone='+919880374225', phone_txt='+91 98803 74225', wa='919880374225',
         note='You will find us at Mitra Hospital on Old Post Office Road.'),
    dict(slug='manipal', name='Manipal', area='Manipal, Udupi', region='Udupi District', lat=13.3525, lng=74.7928,
         address='iNeeds Trendz, Opposite Union Bank of India, Madhav Nagar, Manipal, Karnataka',
         mapq='Madhav Nagar, Manipal, Karnataka 576104',   # "Trendz" makes Google show the Trends clothing shop
         phone='+919986644980', phone_txt='+91 99866 44980', wa='919986644980',
         note='Our Manipal store is iNeeds Trendz, opposite Union Bank of India in Madhav Nagar.'),
    dict(slug='padubidri', name='Padubidri', area='Padubidri, Udupi', region='Udupi District', lat=13.1390, lng=74.7690,
         address='Veena Complex, NH-66, Padubidri, Udupi District, Karnataka 574111',
         phone='+916364500377', phone_txt='+91 63645 00377', wa='916364500377', clinic=True,
         clinic_txt='Eye clinic and multi brand optical store under one roof.'),
    dict(slug='karkala', name='Karkala', area='Karkala', region='Udupi District', lat=13.2114, lng=74.9926,
         phone='+918073568264', phone_txt='+91 80735 68264', wa='918073568264'),
    dict(slug='kundapura', name='Kundapura', area='Kundapura', region='Udupi District', lat=13.6269, lng=74.6906, since='1994',
         address='C/o Vittal Nethralaya, Main Road, Kundapura, Udupi District, Karnataka 576201',
         mapq='Vittal Nethralaya, Main Road, Kundapura, Karnataka 576201',
         phone='+919964142277', phone_txt='+91 99641 42277', wa='919964142277',
         note='Kundapura is where it all began — iNeeds opened its very first store here in 1994.'),
    dict(slug='kundapura-titan', name='Kundapura Titan', area='Kundapura', region='Udupi District', lat=13.6312, lng=74.6938,
         address='MGM Building, Near Union Bank, Main Road, Kundapura, Udupi District, Karnataka 576201',
         mapq='Kundapura, Karnataka',   # Google does not know MGM Building
         phone='+919986439737', phone_txt='+91 99864 39737', wa='919986439737',
         note='This is our second store in Kundapura, in the MGM Building near Union Bank.'),
    dict(slug='hebri', name='Hebri', area='Hebri', region='Udupi District', lat=13.4652, lng=74.9870,
         address='Namratha Trade Center, Shimoga Road, Hebri, Udupi District, Karnataka',
         phone='+919141168427', phone_txt='+91 91411 68427', wa='919141168427'),
    dict(slug='kalasa', name='Kalasa', area='Kalasa', region='Chikkamagaluru District', lat=13.2386, lng=75.3553,
         phone='+917676196734', phone_txt='+91 76761 96734', wa='917676196734'),
]
for s in STORES:
    s.setdefault('address', '')
    s.setdefault('phone', MAIN_TEL); s.setdefault('phone_txt', MAIN_TEL_TXT); s.setdefault('landline', '')
    s.setdefault('wa', ''); s.setdefault('exact', False); s.setdefault('since', ''); s.setdefault('note', '')
    s.setdefault('rating', ''); s.setdefault('reviews', ''); s.setdefault('clinic', False)
    s.setdefault('hours', ''); s.setdefault('clinic_txt', 'Consultations with Dr Ajay A. Kudva, consultant eye specialist.')
    q = (s['mapq'] if s.get('mapq') else f"iNeeds Opticals {s['address']}" if s['address'] else f"i needs optical store {s['name']} Karnataka").replace(' ', '+').replace(',', '%2C')
    s.setdefault('maps', f'https://www.google.com/maps/search/?api=1&query={q}')
    s['dir'] = (f"https://www.google.com/maps/dir/?api=1&destination={s['lat']},{s['lng']}" if s['exact']
                else f'https://www.google.com/maps/dir/?api=1&destination={q}')
    s['embed'] = (f"https://maps.google.com/maps?q={s['lat']},{s['lng']}&z=17&output=embed" if s['exact']
                  else f"https://maps.google.com/maps?q={q}&z=13&output=embed")
REGIONS = ['Dakshina Kannada', 'Udupi District', 'Chikkamagaluru District']

# ---------------------------------------------------------------- icons
I = {
 'arrow': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 'chev': '<svg class="chev" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>',
 'pin': '<svg viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>',
 'pin-o': '<svg viewBox="0 0 24 24"><path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>',
 'phone-o': '<svg viewBox="0 0 24 24"><path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/></svg>',
 'clock-o': '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
 'star-o': '<svg viewBox="0 0 24 24"><path d="M12 3l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.4 6.8 19.1l1-5.8L3.5 9.2l5.9-.9z"/></svg>',
 'locate': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.5" fill="currentColor"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>',
 'wa': '<svg viewBox="0 0 32 32"><path d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.3.6 4.4 1.7 6.3L3 29l7.3-1.9c1.8 1 3.8 1.5 5.8 1.5 7 0 12.7-5.6 12.7-12.6S23 3 16 3zm0 23.1c-1.9 0-3.7-.5-5.3-1.4l-.4-.2-4.3 1.1 1.2-4.2-.3-.4a10.4 10.4 0 0 1-1.6-5.5C5.3 9.8 10.1 5.1 16 5.1s10.6 4.7 10.6 10.5S21.9 26.1 16 26.1zm5.8-7.9c-.3-.2-1.9-.9-2.2-1-.3-.1-.5-.2-.7.2-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.3-.5-2.6-1.6-1-.9-1.6-1.9-1.8-2.2-.2-.3 0-.5.1-.7l.5-.6c.2-.2.2-.4.3-.6.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.8s1.2 3.2 1.4 3.5c.2.2 2.4 3.6 5.8 5 .8.3 1.4.5 1.9.7.8.3 1.5.2 2.1.1.6-.1 1.9-.8 2.2-1.5.3-.8.3-1.4.2-1.5-.1-.2-.3-.3-.6-.4z"/></svg>',
 'ig': '<svg viewBox="0 0 24 24"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zm0 4.9a4.9 4.9 0 1 0 0 9.8 4.9 4.9 0 0 0 0-9.8zm0 8.1a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zm5.1-9.4a1.15 1.15 0 1 0 0 2.3 1.15 1.15 0 0 0 0-2.3z"/></svg>',
 'phone': '<svg viewBox="0 0 24 24"><path d="M6.6 10.8a15.5 15.5 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>',
 'mail': '<svg viewBox="0 0 24 24"><path d="M3 5h18v14H3z" fill="none" stroke="#fff" stroke-width="2"/><path d="m3 6 9 7 9-7" fill="none" stroke="#fff" stroke-width="2"/></svg>',
 # category icons (stroke)
 'c-rx': '<svg viewBox="0 0 32 32"><circle cx="9" cy="17" r="6"/><circle cx="23" cy="17" r="6"/><path d="M15 16q1-1.5 2 0M3 15l-1.5-3M29 15l1.5-3"/></svg>',
 'c-sun': '<svg viewBox="0 0 32 32"><path d="M3 13h11v3a5 5 0 0 1-5 5H8a5 5 0 0 1-5-5zM18 13h11v3a5 5 0 0 1-5 5h-1a5 5 0 0 1-5-5zM14 14h4"/><path d="M6 15.5 9 13M21 15.5 24 13"/></svg>',
 'c-trans': '<svg viewBox="0 0 32 32"><circle cx="16" cy="16" r="5"/><path d="M16 3v3M16 26v3M3 16h3M26 16h3M6.8 6.8l2.1 2.1M23.1 23.1l2.1 2.1M6.8 25.2l2.1-2.1M23.1 8.9l2.1-2.1"/><path d="M16 11v10" /></svg>',
 'c-myopia': '<svg viewBox="0 0 32 32"><path d="M2 16s5-8 14-8 14 8 14 8-5 8-14 8S2 16 2 16z"/><circle cx="16" cy="16" r="4.5"/><path d="M16 11.5v9"/></svg>',
 'c-contact': '<svg viewBox="0 0 32 32"><path d="M5 18c0-6 5-11 11-11s11 5 11 11"/><path d="M5 18c3 3 7 4 11 4s8-1 11-4"/><circle cx="16" cy="16" r="2"/></svg>',
 'c-brands': '<svg viewBox="0 0 32 32"><path d="M16 3l3.4 7 7.6 1.1-5.5 5.3 1.3 7.6L16 20.4 9.2 24l1.3-7.6L5 11.1 12.6 10z"/></svg>',
 'c-eye': '<svg viewBox="0 0 32 32"><path d="M2 16s5-8 14-8 14 8 14 8-5 8-14 8S2 16 2 16z"/><circle cx="16" cy="16" r="4"/></svg>',
 'c-shield': '<svg viewBox="0 0 32 32"><path d="M16 3 5 7v8c0 7 5 12 11 14 6-2 11-7 11-14V7z"/><path d="m11 16 3.5 3.5L21 13"/></svg>',
 'c-team': '<svg viewBox="0 0 32 32"><circle cx="11" cy="11" r="4"/><circle cx="22" cy="12" r="3"/><path d="M3 26c0-4.4 3.6-8 8-8s8 3.6 8 8M19 19.5c1-.3 2-.5 3-.5 3.9 0 7 3.1 7 7"/></svg>',
 'c-award': '<svg viewBox="0 0 32 32"><circle cx="16" cy="12" r="8"/><path d="m11 18.5-2 10.5 7-4 7 4-2-10.5"/></svg>',
 'c-store': '<svg viewBox="0 0 32 32"><path d="M4 12 6 5h20l2 7M4 12h24M4 12c0 2.2 1.8 4 4 4s4-1.8 4-4c0 2.2 1.8 4 4 4s4-1.8 4-4c0 2.2 1.8 4 4 4s4-1.8 4-4M6 16v11h20V16M13 27v-6h6v6"/></svg>',
 'c-heart': '<svg viewBox="0 0 32 32"><path d="M16 27S4 20 4 11.5A6.5 6.5 0 0 1 16 8a6.5 6.5 0 0 1 12 3.5C28 20 16 27 16 27z"/></svg>',
 'c-school': '<svg viewBox="0 0 32 32"><path d="M2 12 16 5l14 7-14 7z"/><path d="M8 15v7c3 3 13 3 16 0v-7M28 13v8"/></svg>',
 'c-factory': '<svg viewBox="0 0 32 32"><path d="M3 27V13l8 5v-5l8 5v-5l8 5v9zM3 27h26M8 22h3M15 22h3M22 22h3"/></svg>',
 'c-bank': '<svg viewBox="0 0 32 32"><path d="M3 12 16 5l13 7zM5 12v12M11 12v12M21 12v12M27 12v12M3 27h26"/></svg>',
 'c-hosp': '<svg viewBox="0 0 32 32"><rect x="5" y="5" width="22" height="22" rx="4"/><path d="M16 10v12M10 16h12"/></svg>',
 'c-cert': '<svg viewBox="0 0 32 32"><rect x="4" y="5" width="24" height="17" rx="2"/><path d="M9 11h14M9 15h8"/><circle cx="22" cy="22" r="4"/><path d="m20 25-1 4 3-1.5 3 1.5-1-4"/></svg>',
 'c-grad': '<svg viewBox="0 0 32 32"><path d="M2 12 16 5l14 7-14 7z"/><path d="M8 15v6c3 3 13 3 16 0v-6"/></svg>',
 'c-camp': '<svg viewBox="0 0 32 32"><path d="M4 26h24M7 26 16 6l9 20M16 6v20M11 26l5-8 5 8"/></svg>',
 'c-leaf': '<svg viewBox="0 0 32 32"><path d="M6 26C6 13 13 6 27 5c-1 14-8 21-21 21z"/><path d="M6 26 18 14"/></svg>',
 'c-video': '<svg viewBox="0 0 32 32"><rect x="3" y="8" width="20" height="16" rx="3"/><path d="m23 13 7-4v14l-7-4"/></svg>',
 'c-kid': '<svg viewBox="0 0 32 32"><circle cx="16" cy="9" r="4"/><path d="M9 28v-7l-3-4 5-3h10l5 3-3 4v7"/></svg>',
 'c-screen': '<svg viewBox="0 0 32 32"><rect x="3" y="5" width="26" height="17" rx="2"/><path d="M11 27h10M16 22v5"/></svg>',
 'c-smart': '<svg viewBox="0 0 32 32"><path d="M3 13h11v3a5 5 0 0 1-5 5H8a5 5 0 0 1-5-5zM18 13h11v3a5 5 0 0 1-5 5h-1a5 5 0 0 1-5-5zM14 14h4"/><circle cx="26" cy="9" r="2"/><path d="M26 4v1M29.5 6.5l-.7.7"/></svg>',
 'c-users': '<svg viewBox="0 0 32 32"><circle cx="16" cy="10" r="4"/><circle cx="7" cy="12" r="3"/><circle cx="25" cy="12" r="3"/><path d="M9 26c0-3.9 3.1-7 7-7s7 3.1 7 7M2 24c0-3 2.2-5 5-5 1 0 2 .3 2.8.8M30 24c0-3-2.2-5-5-5-1 0-2 .3-2.8.8"/></svg>',
 'c-hands': '<svg viewBox="0 0 32 32"><path d="m3 14 5-5 5 3 3-2 5 1 8 4M3 14l7 8 3-2 3 3 3-2 2 2 4-4 4-3M13 12l5 5"/></svg>',
}
def ic(name): return f'<span class="ic">{I[name]}</span>'

# ---------------------------------------------------------------- navigation
NAV = [
    ('Home', 'index.html', None),
    ('About', 'about.html', [('About iNeeds', 'about.html', ''), ('Our Legacy &amp; Journey', 'about.html#legacy', ''),
                             ('Why iNeeds?', 'why-ineeds.html', ''), ('Certifications &amp; Training', 'why-ineeds.html#training', ''),
                             ('Customer Testimonials', 'why-ineeds.html#reviews', '')]),
    ('Products', 'products.html', [('Rx Glasses', 'products.html#rx', 'Power glasses'), ('Rx Sunglasses', 'products.html#rx-sun', 'Sunglasses with power'),
                                   ('Sunglasses', 'products.html#sunglasses', 'Without power'), ('Transition Glasses', 'products.html#transition', 'Clear in, dark out'),
                                   ('Contact Lenses', 'products.html#contact', ''), ('Smart Glasses', 'products.html#smart', ''),
                                   ('Premium Lens Brands', 'products.html#lens-brands', ''), ('Myopia Control Lenses', 'myopia-control.html', 'For children')]),
    ('Locations', 'locations.html', 'STORES'),
    ('Doctors', 'doctors.html', [('Doctors &amp; Optometrists', 'doctors.html', ''), ('Hospital Associations', 'doctors.html#hospitals', '')]),
    ('Corporate', 'corporate.html', None),
    ('Gallery', 'gallery.html', [('Photos', 'gallery.html', ''), ('Videos', 'gallery.html#videos', ''), ('CSR &amp; Campaigns', 'gallery.html#csr', '')]),
    ('Contact', 'contact.html', None),
]

def esc(t): return html.escape(t, quote=True)

def header(R, active, store=None):
    li = []
    for name, href, sub in NAV:
        cls = ' class="active"' if active == href else ''
        if sub is None:
            li.append(f'<li><a href="{R}{href}"{cls}>{name}</a></li>')
            continue
        if sub == 'STORES':
            items = ''.join(f'<li><a href="{R}stores/{s["slug"]}/">{s["name"]}</a></li>' for s in STORES)
            items += f'<li style="grid-column:1/-1"><a href="{R}locations.html" style="color:var(--red);font-weight:500">All locations &amp; map →</a></li>'
            dd = f'<ul class="dd cols">{items}</ul>'
        else:
            dd = '<ul class="dd">' + ''.join(f'<li><a href="{R}{h}">{n}</a></li>' for n, h, x in sub) + '</ul>'
        li.append(f'<li><a href="{R}{href}"{cls}>{name} {I["chev"]}</a>{dd}</li>')
    tel, teltxt = (store['phone'], store['phone_txt']) if store else (MAIN_TEL, MAIN_TEL_TXT)
    wa = (store['wa'] or MAIN_WA) if store else MAIN_WA
    where = f'iNeeds {store["name"]} · part of 13 iNeeds stores' if store else '13 stores across coastal Karnataka'
    # mobile menu
    m = []
    for k, (name, href, sub) in enumerate(NAV):
        on = ' on' if active == href else ''
        if not sub:
            m.append(f'<li><a class="mi{on}" href="{R}{href}">{name}</a></li>')
            continue
        links = [(x["name"], f'stores/{x["slug"]}/') for x in STORES] if sub == 'STORES' else [(n, h) for n, h, x in sub]
        first = {'Products': 'All products', 'Locations': 'All stores &amp; map'}.get(name)
        if first: links.insert(0, (first, href))
        two = ' two' if sub == 'STORES' else ''
        m.append(f'<li><button type="button" class="mi{on}" aria-expanded="false" aria-controls="ms{k}">{name}<i class="mx" aria-hidden="true"></i></button>'
                 f'<div class="msub" id="ms{k}"><div class="msub-in{two}">' + ''.join(f'<a href="{R}{h}">{n}</a>' for n, h in links) + '</div></div></li>')
    return f'''<div class="curtain" id="curtain" aria-hidden="true"><svg viewBox="0 0 240 90"><circle cx="58" cy="50" r="34"/><circle cx="182" cy="50" r="34"/><path d="M92 47 Q120 30 148 47 M24 46 L6 28 M216 46 L234 28"/></svg></div>
<div class="cursor" id="cursor"></div>
<div class="topbar"><div class="wrap">
  <span><i class="dot"></i>{where}<span class="hide-s"> · Trusted since 1994</span></span>
  <span class="soc hide-s"><a href="tel:{tel}">{I["phone"]} {teltxt}</a><a href="https://wa.me/{wa}" target="_blank" rel="noopener">{I["wa"]} WhatsApp</a><a href="{IG}" target="_blank" rel="noopener">{I["ig"]} Instagram</a></span>
</div></div>
<header id="hdr">
  <nav class="wrap nav" aria-label="Main">
    <a href="{R}index.html" class="logo" aria-label="iNeeds Opticals home"><img src="{R}assets/logo.png" alt="iNeeds Opticals — i·needs Multi Brand Optical Store"></a>
    <ul class="menu">{''.join(li)}</ul>
    <div class="nav-cta">
      <a href="{R}locations.html" class="btn">Find a Store {I["arrow"]}</a>
      <button class="burger" id="burger" aria-label="Open menu" aria-expanded="false"><i></i><i></i></button>
    </div>
  </nav>
</header>
<div class="mnav" id="mnav"><ul class="mlist">{''.join(m)}</ul>
  <div class="mfoot"><a href="tel:{tel}">{teltxt}</a><a href="https://wa.me/{wa}" target="_blank" rel="noopener">WhatsApp us</a></div>
</div>'''

def footer(R, store=None):
    wa = (store['wa'] or MAIN_WA) if store else MAIN_WA
    tel, teltxt = (store['phone'], store['phone_txt']) if store else (MAIN_TEL, MAIN_TEL_TXT)
    stores = ''.join(f'<a href="{R}stores/{s["slug"]}/">{s["name"]}</a>' for s in STORES)
    addr = store['address'] if store and store['address'] else 'Society Building, NH-66,<br>Surathkal, Mangaluru 575014'
    amap = store['maps'] if store else GOOGLE_SURATHKAL
    return f'''<footer>
  <div class="wrap">
    <div class="fgrid">
      <div><div class="flogo"><img src="{R}assets/logo.png" alt="iNeeds Opticals"></div><p style="margin-top:1.3rem;max-width:34ch">A group of professional scientific opticians committed to excellence in eye care — trusted since 1994.</p>
        <div class="fsoc"><a class="s-ig" href="{IG}" target="_blank" rel="noopener" aria-label="iNeeds on Instagram">{I["ig"]}</a><a class="s-wa" href="https://wa.me/{wa}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">{I["wa"]}</a></div></div>
      <div><h5>Explore</h5><ul><li><a href="{R}about.html">About iNeeds</a></li><li><a href="{R}about.html#legacy">Our Legacy</a></li><li><a href="{R}why-ineeds.html">Why iNeeds?</a></li><li><a href="{R}doctors.html">Doctors</a></li><li><a href="{R}corporate.html">Corporate Services</a></li><li><a href="{R}gallery.html">Gallery &amp; CSR</a></li></ul></div>
      <div><h5>Products</h5><ul><li><a href="{R}products.html#rx">Rx Glasses</a></li><li><a href="{R}products.html#rx-sun">Rx Sunglasses</a></li><li><a href="{R}products.html#sunglasses">Sunglasses</a></li><li><a href="{R}products.html#transition">Transition Glasses</a></li><li><a href="{R}products.html#contact">Contact Lenses</a></li><li><a href="{R}myopia-control.html">Myopia Control</a></li><li><a href="{R}products.html#lens-brands">Lens Brands</a></li></ul></div>
      <div><h5>Our Stores</h5><div class="fstores">{stores}</div><p style="margin-top:.9rem"><a href="{R}locations.html" style="color:#fff">All locations →</a></p></div>
      <div><h5>Get in Touch</h5><ul><li><a href="tel:{tel}">{teltxt}</a></li><li><a href="{amap}" target="_blank" rel="noopener">{addr}</a></li><li><a href="{IG}" target="_blank" rel="noopener">Instagram: @chaithanya_ineeds</a></li><li><a href="{R}contact.html">Contact &amp; enquiries →</a></li></ul></div>
    </div>
    <div class="fbot"><span>© <span class="cy"></span> iNeeds Opticals · i·needs Multi Brand Optical Store. All rights reserved.</span><span>Certified Lenses · Expert Care · Trusted Since 1994</span></div>
  </div>
</footer>
<a class="wa" target="_blank" rel="noopener" aria-label="Chat on WhatsApp" href="https://wa.me/{wa}">{I["wa"]}</a>'''

def V(path):
    import hashlib
    try:
        return hashlib.md5(open(path, 'rb').read()).hexdigest()[:8]
    except OSError:
        return '1'


def cta_band(R, out, store=None):
    return ''  # band above the footer removed (client request)
    if out == 'contact.html':
        return ''
    if store:
        label, href, ext = f'Talk to our {store["name"]} team', f'https://wa.me/{store.get("wa") or MAIN_WA}', ' target="_blank" rel="noopener"'
    else:
        label, href, ext = 'Talk to our experts', f'{R}contact.html', ''
    return f'''<section class="cta2 cta2-solo" aria-label="Get in touch">
  <div class="cta2-red"><div class="cta2-in">
    <div class="cta2-tx"><small>{label}</small><h2>Need Our Services?</h2><p>Eye tests, frames, lenses &amp; contact lenses — 13 stores across coastal Karnataka.</p></div>
    <a class="cta2-btn" href="{href}"{ext}>Get in Touch{I["arrow"]}</a>
  </div></div>
</section>'''


PAGE_NAMES = {'about.html': 'About', 'why-ineeds.html': 'Why iNeeds', 'products.html': 'Products', 'myopia-control.html': 'Myopia Control',
              'locations.html': 'Locations', 'doctors.html': 'Doctors', 'corporate.html': 'Corporate', 'gallery.html': 'Gallery', 'contact.html': 'Contact'}

def head_extra(out, canon, title, desc, store):
    R = '../' * out.count('/')
    tags = [
        '<meta name="robots" content="index, follow, max-image-preview:large">',
        '<meta property="og:site_name" content="iNeeds Opticals"><meta property="og:locale" content="en_IN">',
        f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{SITE}/assets/img/store-surathkal.jpg">',
        '<meta name="geo.region" content="IN-KA"><meta name="geo.placename" content="' + (f'{store["area"]}, Karnataka' if store else 'Mangaluru, Udupi, Karnataka') + '">',
        '<meta name="format-detection" content="telephone=yes">',
        f'<link rel="apple-touch-icon" href="{R}assets/logo.png">',
        '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>',
    ]
    if store:
        tags.append(f'<meta name="geo.position" content="{store["lat"]};{store["lng"]}"><meta name="ICBM" content="{store["lat"]}, {store["lng"]}">')
    if out == 'index.html':
        tags.append(f'<link rel="preload" as="image" href="assets/img/hero-home.webp" imagesrcset="assets/img/hero-home.webp 1600w, assets/img/hero-home@2x.webp 3200w" imagesizes="100vw" fetchpriority="high">')
    if GSC_VERIFY: tags.append(f'<meta name="google-site-verification" content="{esc(GSC_VERIFY)}">')
    if BING_VERIFY: tags.append(f'<meta name="msvalidate.01" content="{esc(BING_VERIFY)}">')
    if GA4_ID:
        tags.append(f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>'
                    f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GA4_ID}",{{anonymize_ip:true}});</script>')
    # ---- structured data
    org = {"@type": "Organization", "@id": SITE + "/#org", "name": "iNeeds Opticals", "alternateName": "Chaithanya iNeeds Multi Brand Optical Store",
           "url": SITE + "/", "logo": SITE + "/assets/logo.png", "foundingDate": "1994", "telephone": MAIN_TEL, "sameAs": [IG],
           "areaServed": ["Mangaluru", "Udupi", "Manipal", "Surathkal", "Karkala", "Kundapura", "Padubidri", "Hebri", "Kalasa"]}
    graph = [org]
    if out == 'index.html':
        graph.append({"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "iNeeds Opticals", "publisher": {"@id": SITE + "/#org"}, "inLanguage": "en-IN"})
        for x in STORES:
            graph.append(optician(x))
    if store:
        graph.append(optician(store))
    if out != 'index.html':
        crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]
        if store:
            crumbs += [{"@type": "ListItem", "position": 2, "name": "Locations", "item": SITE + "/locations.html"},
                       {"@type": "ListItem", "position": 3, "name": f"iNeeds {store['name']}", "item": canon}]
        else:
            crumbs.append({"@type": "ListItem", "position": 2, "name": PAGE_NAMES.get(out, title), "item": canon})
        graph.append({"@type": "BreadcrumbList", "itemListElement": crumbs})
    return '\n'.join(tags) + '\n<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + '</script>'

def optician(x):
    url = store_url(x['slug'])
    d = {"@type": "Optician", "@id": url + "#store", "name": f"iNeeds Opticals {x['name']}", "url": url, "telephone": x['phone'],
         "image": SITE + "/assets/img/store-surathkal.jpg", "priceRange": "₹₹", "parentOrganization": {"@id": SITE + "/#org"},
         "geo": {"@type": "GeoCoordinates", "latitude": x['lat'], "longitude": x['lng']}, "hasMap": x['maps']}
    pin = re.search(r'\b(\d{6})\b', x['address'] or '')
    addr = {"@type": "PostalAddress", "addressLocality": x['area'].split(',')[0], "addressRegion": "Karnataka", "addressCountry": "IN"}
    if x['address']: addr["streetAddress"] = x['address']
    if pin: addr["postalCode"] = pin.group(1)
    d["address"] = addr
    return d

def page(out, title, desc, body, active='', store=None, loader=False, leaflet=False):
    depth = out.count('/')
    R = '../' * depth
    canon = store_url(store['slug']) if store else SITE + '/' + (out[:-10] if out.endswith('index.html') else out)
    lf_css = '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">' if leaflet else ''
    lf_js = '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>' if leaflet else ''
    ld = {"@context": "https://schema.org", "@type": "Optician",
          "name": f"iNeeds Opticals {store['name']}" if store else "iNeeds Opticals",
          "url": canon, "telephone": store['phone'] if store else MAIN_TEL, "image": SITE + '/assets/logo.png'}
    if store and store['address']:
        ld["address"] = {"@type": "PostalAddress", "streetAddress": store['address'], "addressCountry": "IN"}
    if store:
        ld["geo"] = {"@type": "GeoCoordinates", "latitude": store['lat'], "longitude": store['lng']}
    ldr = '' if not loader else f'''<div id="loader" aria-hidden="true"><div>
  <svg viewBox="0 0 240 90"><circle class="ln" cx="58" cy="50" r="34"/><circle class="ln" cx="182" cy="50" r="34" style="animation-delay:.12s"/><path class="ln" d="M92 47 Q120 30 148 47 M24 46 L6 28 M216 46 L234 28" style="animation-delay:.2s"/></svg>
  <p>Clearer vision for a better life…</p>
</div></div>'''
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/assets/img/store-surathkal.jpg">
<meta name="theme-color" content="#E30613">
<link rel="icon" href="{R}assets/logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&family=Playfair+Display:wght@600;700&family=Lexend:wght@300;400;500&display=swap" rel="stylesheet">
{lf_css}<link rel="stylesheet" href="{R}assets/site.css?v={V('assets/site.css')}"><link rel="stylesheet" href="{R}assets/pages.css?v={V('assets/pages.css')}">
<script>(function(d){{d.classList.add('js');try{{var n=performance.getEntriesByType('navigation')[0],t=n&&n.type,r=document.referrer,inside=r&&new URL(r).origin===location.origin;if(inside&&t!=='reload')d.classList.add('nocurtain')}}catch(e){{}}}})(document.documentElement)</script>
{head_extra(out, canon, title, desc, store)}
</head>
<body data-root="{R}">
{ldr}
{header(R, active, store)}
<main id="top">
{body}
</main>
{cta_band(R, out, store)}
{footer(R, store)}
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/ScrollTrigger.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.1.13/dist/lenis.min.js"></script>
{lf_js}<script src="{R}assets/stores.js?v={V('assets/stores.js')}"></script>
<script src="{R}assets/site.js?v={V('assets/site.js')}"></script>
</body>
</html>
'''
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    doc = re.sub(r'<img(?![^>]*decoding=)', '<img decoding="async"', doc)
    open(out, 'w', encoding='utf-8').write(doc)
    print('wrote', out)

# ---------------------------------------------------------------- shared blocks
def phero(R, crumbs, title, lead, media='', ctas='', cls='', extra=''):
    c = f'<a href="{R}index.html">Home</a>' + ''.join(f'<span>{x}</span>' for x in crumbs)
    m = f'<div class="pmedia{" " + cls if cls else ""}">{media}</div>' if media else ''
    return f'''<section class="phero{"" if media else " solo"}"><div class="wrap"><div>
  <nav class="crumbs" aria-label="Breadcrumb">{c}</nav>
  <h1>{title}</h1>
  <p class="lead">{lead}</p>
  {f'<div class="ctas">{ctas}</div>' if ctas else ''}{extra}
</div>{m}</div></section>'''

PH2 = {
    'About iNeeds': ('assets/img/store-team.jpg', 'The iNeeds store team welcoming customers', '62% center'),
    'Why iNeeds?': ('assets/img/train-lab-hero.webp', 'iNeeds team visiting a lens laboratory', '70% center'),
    'Products &amp; Lens Solutions': ('assets/img/hero-woman.jpg', 'Woman wearing glasses', '58% 30%'),
    'Our Locations': ('assets/img/store-front.webp', 'iNeeds Multi Brand Optical Store and Eye Clinic, Surathkal', '30% 62%'),
    'Gallery': ('assets/img/staff-visit.jpg', 'iNeeds team on a training visit', '55% center'),
    'Contact Us': ('assets/img/store-front.webp', 'iNeeds Multi Brand Optical Store and Eye Clinic, Surathkal', '30% 62%'),
    'Corporate &amp; Institutional Services': ('assets/img/staff-essilor.jpg', 'iNeeds team at EssilorLuxottica', '55% center'),
}

def phero2(R, crumbs, title, lead, media='', ctas='', cls='', extra='', art=''):
    tag = re.sub(r'<[^>]+>', '', crumbs[-1])
    img, alt, pos = PH2.get(tag, ('', '', '65% center'))
    if not img and media:
        m = re.search(r'src="([^"]+)"', media); a = re.search(r'alt="([^"]*)"', media)
        img, alt = (m.group(1) if m else ''), (a.group(1) if a else '')
        if img and not img.startswith('http'): img = R + img
    elif img:
        img = R + img
    right = art or (f'<div class="ph2-img{" ph2-store" if "store-front" in img else ""}"><img src="{img}" alt="{alt}" style="object-position:{pos}" fetchpriority="high"></div>' if img else '')
    return f'''<section class="ph2{" ph2-art-on" if art else ""}">{right}<div class="wrap"><div class="ph2-tx">
  <span class="ph2-tag">{tag}</span>
  <h1>{title}</h1>
  <p class="ph2-lead">{lead}</p>
  {f'<div class="ctas">{ctas}</div>' if ctas else ''}{extra}
</div></div></section>'''

def head(eyebrow, h2, lead='', center=False):
    if center:
        return f'<div class="center" style="margin-bottom:clamp(2.2rem,4vw,3.4rem)"><span class="eyebrow">{eyebrow}</span><h2 class="h2" data-split>{h2}</h2>{f"<p class=lead data-reveal>{lead}</p>" if lead else ""}</div>'
    return f'<div class="sec-head"><div><span class="eyebrow">{eyebrow}</span><h2 class="h2" data-split>{h2}</h2></div>{f"<p class=lead data-reveal>{lead}</p>" if lead else ""}</div>'

def band(R, h, p, ctas):
    return f'<section class="sec" style="padding-top:0"><div class="wrap"><div class="band" data-reveal><div><h2>{h}</h2><p>{p}</p></div><div class="ctas">{ctas}</div></div></div></section>'

def btn(href, text, line=False, ext=False):
    t = ' target="_blank" rel="noopener"' if ext else ''
    return f'<a href="{href}" class="btn{" btn-line" if line else ""}"{t}>{text} {I["arrow"]}</a>'

def book_form(R, store=None, title='Book an Appointment', h='Your clearest view <em>starts here.</em>'):
    pre = f' data-store="{store["slug"]}"' if store else ''
    tel, teltxt = (store['phone'], store['phone_txt']) if store else (MAIN_TEL, MAIN_TEL_TXT)
    return f'''<section class="book" id="book"><div class="wrap"><div class="book-box" data-reveal>
  <div style="position:relative"><span class="eyebrow">{title}</span><h2 class="h2">{h}</h2>
    <p class="lead">Tell us when you'd like to visit — your request opens in WhatsApp, ready to send to the store you choose.</p>
    <div class="contact"><span>Call: <a href="tel:{tel}">{teltxt}</a></span><span>Or walk into any of our 13 stores.</span></div></div>
  <form data-wa="Hi iNeeds, I'd like to book an appointment."{pre} novalidate>
    <label class="full">Your name<input name="name" data-label="Name" required autocomplete="name" placeholder="Full name"></label>
    <label>Phone<input name="phone" data-label="Phone" type="tel" required autocomplete="tel" placeholder="Mobile number" inputmode="tel"></label>
    <label>Preferred date<input name="date" data-label="Preferred date" type="date"></label>
    <label>Store<select name="store" data-label="Store"></select></label>
    <label>I'm interested in<select name="service" data-label="Interested in"><option>Eye test</option><option>Rx glasses (power glasses)</option><option>Rx sunglasses</option><option>Sunglasses</option><option>Transition glasses</option><option>Contact lenses</option><option>Myopia control lenses</option><option>Kids eyewear</option></select></label>
    <div class="full"><button class="btn" type="submit">Send on WhatsApp {I["arrow"]}</button></div>
    <small class="waNote"></small>
  </form></div></div></section>'''

def store_pins(R):
    out = []
    for reg in REGIONS:
        ss = [s for s in STORES if s['region'] == reg]
        out.append(f'<div class="region" data-reveal><h4>{reg}</h4><div class="pins">' + ''.join(
            f'<a class="pin" data-slug="{s["slug"]}" href="{R}stores/{s["slug"]}/">{I["pin"]}{s["name"]}</a>' for s in ss) + '</div></div>')
    return ''.join(out)

TBC = '<span class="tbc">To be confirmed</span>'
BRANDS_FRAMES = ['Ray-Ban', 'Oakley', 'Vogue', 'Emporio Armani', 'Maui Jim', 'Montblanc', 'BOSS', 'Carrera', 'Police', 'Silhouette', 'Tommy Hilfiger', 'Calvin Klein', 'DKNY', 'Lacoste', "Levi's", 'Polaroid', 'Fossil', 'ELLE', 'Esprit', 'Lee Cooper', 'French Connection', 'Charmant', 'Stepper', 'Nike', 'adidas', 'Puma']

def lens_logos(R):
    L = [('essilor', 'Essilor'), ('zeiss', 'ZEISS'), ('hoya', 'HOYA'), ('nova', 'Nova'), ('kodak', 'Kodak Lens'), ('coopervision', 'CooperVision'), ('alcon', 'Alcon')]
    return '<div class="logos">' + ''.join(f'<div data-reveal><img src="{R}assets/partners/{f}.png" alt="{n}" loading="lazy"></div>' for f, n in L) + \
        f'<div data-reveal><img src="{R}assets/img/logo-zeiss-partner.jpg" alt="ZEISS Vision Partner" loading="lazy"></div></div>'

def dealer_ads(R):
    A = [('ad-rayban', 'Ray-Ban prescription lenses at iNeeds'), ('ad-oakley', 'Oakley authentic prescription at iNeeds'), ('ad-crizal', 'Essilor Crizal Rock lenses at iNeeds'), ('ad-zeiss', 'ZEISS DuraVision Gold lenses at iNeeds')]
    return '<div class="ads">' + ''.join(f'<figure data-reveal><img src="{R}assets/img/{f}.jpg" alt="{a}" loading="lazy"></figure>' for f, a in A) + '</div>'

def glasses_guide(R, sec_cls='sec soft'):
    rows = [('c-sun', 'Sunglasses', 'No power', 'Always dark', 'For people who see clearly without glasses. Sun, style and UV protection.'),
            ('c-rx', 'Rx Sunglasses', 'Your power', 'Always dark', 'For people who wear power glasses and want clear vision in the sun.'),
            ('c-trans', 'Transition Glasses', 'With or without power', 'Clear indoors, dark outdoors', 'One pair for the whole day. No switching between glasses and sunglasses.')]
    cards = ''.join(f'''<div class="gx-c" data-reveal><span class="gx-ic">{I[i]}</span><h3>{t}</h3>
      <dl><div><dt>Power</dt><dd>{pw}</dd></div><div><dt>Tint</dt><dd>{tn}</dd></div></dl><p>{best}</p></div>''' for i, t, pw, tn, best in rows)
    steps = [('c-eye', 'Eye test', 'We check your eyes and measure your power.'),
             ('c-cert', 'Prescribed by an expert', 'An eye doctor or optometrist writes your Rx.'),
             ('c-rx', 'Lenses made for you', 'Glasses or sunglasses made to your power.')]
    st = ''.join(f'<li><span class="gx-ci">{I[i]}</span><div><b>{t}</b><small>{d}</small></div></li>' for i, t, d in steps)
    stats = [('c-users', '4,00,000+', 'Happy customers'), ('c-award', '30+', 'Years of eye care'), ('c-store', '13', 'Stores'), ('c-shield', '100%', 'Original brands')]
    sts = ''.join(f'<div><span class="gx-si">{I[i]}</span><div><b>{n}</b><small>{l}</small></div></div>' for i, n, l in stats)
    return f'''<section class="gx" id="which-glasses"><div class="wrap">
  <div class="gx-head"><div><span class="eyebrow">Which glasses do I need?</span>
    <h2 class="h2" data-split>Sunglasses, Rx sunglasses or <em>transition glasses?</em></h2></div>
    <p class="lead" data-reveal>Three kinds of glasses for the sun. Here is the simple difference, so you can pick the right pair.</p></div>
  <div class="gx-strip">{cards}</div>
  <div class="gx-rx" data-reveal>
    <figure class="gx-ph"><img src="{R}assets/img/hero-woman.jpg" alt="Woman wearing prescription glasses" loading="lazy"></figure>
    <div class="gx-about"><span class="eyebrow">Rx explained</span><h3>What does <em>Rx</em> mean?</h3>
      <p>Rx means prescription. It is your eye power, the number that tells us which lenses help you see clearly. Regular sunglasses have no power.</p>
      {btn(R + "contact.html#book", "Book an eye test")}</div>
    <div class="gx-how"><span class="eyebrow">How it works</span><ol>{st}</ol></div>
  </div>
  <div class="gx-stats" data-reveal>{sts}</div>
</div></section>'''

# ================================================================ HOME
def sections_from_old():
    s = open('src/home-sections.html', encoding='utf-8').read()
    parts = re.split(r'<!-- ([A-Z ]+) -->', s)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}

LANDMARKS = [('surathkal', 'Surathkal', 'Lighthouse, Surathkal'), ('manipal', 'Manipal', 'Manipal'), ('udupi', 'Udupi', 'Udupi Sri Krishna Temple'),
             ('mangaluru', 'Mangaluru', 'Light House Hill, Mangaluru')]

def home():
    R = ''
    old = sections_from_old()
    lm = ''.join(f'<a class="lm lm{i}" href="stores/{"bejai" if k == "mangaluru" else k}/" style="--i:{i}"><span class="ph"><img src="assets/img/land-{k}.jpg" alt="{a}"></span><span class="tag">{I["pin"]}{n}</span></a>'
                 for i, (k, n, a) in enumerate(LANDMARKS))
    stats = [('c-users', '400000', '4,00,000', '+', 'Customers'), ('c-rx', '2000', '2,000', '+', 'Designs'), ('c-award', '15', '15', '+', 'Awards'),
             ('c-store', '13', '13', '', 'Stores in 7 Cities'), ('c-hands', '1', '1', '', 'Trusted Brand')]
    st = ''.join(f'<li>{I[i]}<div><b><span class="num" data-to="{to}">{tx}</span>{p}</b><span>{lab}</span></div></li>' for i, to, tx, p, lab in stats)
    # Exact client-supplied hero image, with clickable hotspots (x, y, w, h in % of 1600x902)
    spots = [('stores/bejai/', 'Mangaluru', 4.1, 41.6, 10, 18), ('stores/padubidri/', 'Padubidri', 4.7, 62.6, 10, 16.2),
             ('stores/surathkal/', 'Surathkal', 11.6, 24.9, 10, 16.6), ('stores/manipal/', 'Manipal', 22.5, 15.5, 10, 17.7),
             ('stores/udupi/', 'Udupi', 34.4, 10, 9.4, 18.9), ('stores/kundapura/', 'Kundapura', 46.3, 8.3, 10.6, 19.4),
             ('stores/hebri/', 'Hebri', 60.3, 11.1, 9, 18.8), ('stores/karkala/', 'Karkala', 73.1, 18.3, 9.7, 18.3),
             ('stores/kalasa/', 'Kalasa', 84.7, 33.3, 10, 18.8), ('locations.html', 'Store map', 61, 41, 23, 39)]
    hs = ''.join(f'<a class="hs" href="{h}" aria-label="{n}" style="left:{x}%;top:{y}%;width:{w}%;height:{hh}%"></a>' for h, n, x, y, w, hh in spots)
    hero = f'''<section class="himg" id="hero">
  <h1 class="sr">iNeeds Opticals — 30+ years of eyecare across coastal Karnataka</h1>
  <div class="himg-in"><div class="himg-art">
    <img src="assets/img/hero-home.webp" srcset="assets/img/hero-home.webp 1600w, assets/img/hero-home@2x.webp 3200w" sizes="100vw" width="1600" height="902" alt="iNeeds Multi Brand Optical Store — 4,00,000+ customers, 2,000+ designs, 15+ awards, 30+ years. Stores in Mangaluru, Padubidri, Surathkal, Manipal, Udupi, Kundapura, Hebri, Karkala and Kalasa. Certified lenses, expert care, trusted since 1994." fetchpriority="high">
    {hs}
    <span class="hn" style="left:25.45%;top:47.4%;--w:8.7cqw" data-to="400000" aria-hidden="true"><b>0</b><i>+</i></span>
    <span class="hn" style="left:25.45%;top:54.4%;--w:6.1cqw" data-to="2000" aria-hidden="true"><b>0</b><i>+</i></span>
    <span class="hn" style="left:25.45%;top:62.2%;--w:3.3cqw" data-to="15" aria-hidden="true"><b>0</b><i>+</i></span>
    <span class="hn" style="left:25.45%;top:68.1%;--w:3.3cqw" data-to="13" aria-hidden="true"><b>0</b><i>+</i></span>
    <span class="hn" style="left:25.45%;top:73.7%;--w:1.05cqw" data-to="1" aria-hidden="true"><b>0</b></span>
  </div>
    <div class="hbar">
      <p class="htag"><span>Certified Lenses</span><span>Expert Care</span><span>Trusted Since 1994</span></p>
      <div class="hbtns">
        <button class="hb hb-red" data-near type="button">{I["pin"]}<span>Find a Store Near You</span>{I["arrow"]}</button>
        <a class="hb hb-line" href="locations.html">{I["c-store"]}<span>View All Locations</span></a>
      </div>
    </div>
  </div>
  <p id="nearOut" class="center" aria-live="polite"></p>
</section>'''
    cats = [('c-rx', 'Rx Glasses', 'Power glasses', 'products.html#rx'), ('c-sun', 'Rx Sunglasses', 'Sunglasses with your power', 'products.html#rx-sun'),
            ('c-sun', 'Sunglasses', 'Without power · UV protection', 'products.html#sunglasses'), ('c-trans', 'Transition Glasses', 'Clear indoors, sunglasses outdoors', 'products.html#transition'),
            ('c-myopia', 'Myopia Control Lenses', 'For growing eyes', 'myopia-control.html'), ('c-contact', 'Contact Lenses', 'Prescription &amp; cosmetic', 'products.html#contact'),
            ('c-smart', 'Smart Glasses', 'Ray-Ban | Meta', 'products.html#smart'), ('c-brands', 'Premium Lens Brands', 'ZEISS · Essilor · HOYA', 'products.html#lens-brands')]
    catrow = '<section class="cats cats-home"><div class="wrap"><div class="cats-head"><span class="eyebrow">Shop by category</span><h2 class="h2" data-split>Eyewear for <em>every need.</em></h2><p class="lead">From power glasses to sunglasses with your prescription — find the right pair, from the world’s leading brands.</p></div><div class="row">' + ''.join(
        f'<a class="cat" href="{h}" data-reveal>{ic(i)}<span class="tx"><b>{t}</b><small>{s}</small></span><span class="go">{I["arrow"]}</span></a>' for i, t, s, h in cats) + '</div></div></section>'

    loc = f'''<section class="sec" id="stores"><div class="wrap loc-home">
  <div class="mapart" data-reveal><img src="assets/img/map-coastal.png" alt="Map of iNeeds stores in coastal Karnataka" loading="lazy"><div class="cap"><b>13</b>stores · 7 cities</div></div>
  <div>
    <span class="eyebrow">Our Locations</span>
    <h2 class="h2" data-split>Find your <em>nearest iNeeds.</em></h2>
    <p class="lead" data-reveal>13 stores across Mangaluru and Udupi — each with trained opticians, accurate eye testing and authorised brands. Tap a store to open its own page with directions, contact and WhatsApp.</p>
    <div class="finder-bar" data-reveal><button class="btn" data-near type="button">Use my location {I["locate"]}</button>{btn("locations.html", "Store locator &amp; map", True)}</div>
    {store_pins(R)}
  </div>
</div></section>'''

    about = f'''<section class="sec soft"><div class="wrap split">
  <div class="media-wrap" data-reveal><div class="media-r"><img src="assets/img/brothers-expo.jpg" alt="The i·needs brothers at an international optical expo" data-parallax loading="lazy"></div></div>
  <div><span class="eyebrow">About iNeeds</span>
    <h2 class="h2" data-split>From one store in Kundapur to <em>13 across the coast.</em></h2>
    <p class="lead" data-reveal>iNeeds began in Kundapur in 1994 and opened in Surathkal in 2000. Three decades later, the family-run group of professional opticians cares for more than 4,00,000 customers — with comprehensive eye testing, quality lenses and authorised international and domestic brands.</p>
    <ul class="list-ticks two" data-reveal><li>Started in 1994 in Kundapur</li><li>13 stores in 7 cities</li><li>15+ awards</li><li>Factory-trained team</li></ul>
    <div class="finder-bar" data-reveal>{btn("about.html#legacy", "Our legacy")}{btn("why-ineeds.html", "Why iNeeds?", True)}</div>
  </div>
</div></section>'''

    why = [('c-shield', 'Only originals', 'Authorised dealer for Ray-Ban, Oakley, ZEISS and Essilor — no copies, no grey market.'),
           ('c-eye', 'Comprehensive eye testing', 'Accurate tests by trained optometrists, with a consultant eye specialist at our Surathkal clinic.'),
           ('c-cert', 'Certified lenses', 'Lenses from ZEISS, Essilor, HOYA and other makers opticians trust.'),
           ('c-team', 'Factory-trained team', 'Founders and staff train at lens and frame factories in India and abroad.'),
           ('c-store', '13 stores, one standard', 'The same guidance, products and after-sales care at every iNeeds store.'),
           ('c-heart', 'Care for every age', 'From a child’s first glasses to myopia control and progressive lenses.')]
    whyhtml = f'''<section class="sec"><div class="wrap">{head("Why iNeeds?", "Your eyes deserve <em>professional care,</em> not just a pair of spectacles.", "Trusted by 4,00,000+ customers and recognised with 15+ awards.")}
  <div class="cards">{''.join(f'<div class="card" data-reveal>{ic(i)}<h3>{t}</h3><p>{p}</p></div>' for i, t, p in why)}</div>
  <p style="margin-top:2rem" data-reveal>{btn("why-ineeds.html", "More reasons to choose iNeeds", True)}</p></div></section>'''

    myopia = f'''<section class="sec dark fp-red" style="background-color:var(--ink)"><div class="wrap split">
  <div><span class="eyebrow">Myopia Control Lenses</span><h2 class="h2" data-split>Is your child’s eyesight <em>getting worse every year?</em></h2>
    <p class="lead" data-reveal>Specially designed spectacle lenses can help slow the progression of short-sightedness in growing children. Our optometrists assess your child and explain whether myopia control lenses are right for them.</p>
    <div class="finder-bar" data-reveal>{btn("myopia-control.html", "Learn about myopia control")}<a href="#book" class="btn btn-glass">Book a child eye test</a></div></div>
  <div class="media-r media-kid" data-reveal><img src="assets/img/child-myopia.webp" alt="Smiling boy wearing glasses" loading="lazy"></div>
</div></section>'''

    doctors = f'''<section class="sec"><div class="wrap">{head("Doctors &amp; Optometrists", "Expert eyes <em>looking after yours.</em>", "Our clinic and stores bring together a consultant eye specialist and qualified optometrists.")}
  <div class="cards c2">
    <a class="card" href="doctors.html" data-reveal style="display:grid;grid-template-columns:120px 1fr;gap:1.4rem;align-items:center"><img src="assets/img/dr-ajay.jpg" alt="Dr Ajay A. Kudva" style="width:120px;height:120px;border-radius:50%;object-fit:cover;object-position:30% 20%" loading="lazy"><div><h3>Dr Ajay A. Kudva</h3><p>MBBS, MS (Ophtho) · Consultant Eye Specialist and Phacorefractive Surgeon · iNeeds Clinic, Surathkal</p><span class="more">View profile {I["arrow"]}</span></div></a>
    <a class="card" href="doctors.html#optometrists" data-reveal style="display:grid;grid-template-columns:120px 1fr;gap:1.4rem;align-items:center"><img src="assets/img/yogish.jpg" alt="H Yogish Nayak" style="width:120px;height:120px;border-radius:50%;object-fit:cover;object-position:50% 12%;background:#111" loading="lazy"><div><h3>H Yogish Nayak</h3><p>Optometrist &amp; Optician · iNeeds</p><span class="more">View profile {I["arrow"]}</span></div></a>
  </div></div></section>'''

    training = f'''<section class="sec soft"><div class="wrap split rev">
  <div class="media-wrap" data-reveal><div class="media-r"><img src="assets/img/staff-essilor.jpg" alt="iNeeds staff at an EssilorLuxottica training visit" loading="lazy" data-parallax></div></div>
  <div><span class="eyebrow">Certifications &amp; Training</span><h2 class="h2" data-split>Trained at the <em>factories that make your lenses.</em></h2>
    <p class="lead" data-reveal>Our founders and staff regularly visit lens and frame manufacturers — from CooperVision’s Centre of Innovation to EssilorLuxottica — so the advice you get in store is current and precise.</p>
    <div class="logos" style="grid-template-columns:repeat(3,1fr);margin-top:1.6rem" data-reveal><div><img src="assets/img/logo-essilor-experts.jpg" alt="Essilor Experts" loading="lazy"></div><div><img src="assets/img/logo-zeiss-partner.jpg" alt="ZEISS Vision Partner" loading="lazy"></div><div><img src="assets/img/logo-rayban.jpg" alt="Ray-Ban authorised" loading="lazy"></div></div>
    <p style="margin-top:1.6rem" data-reveal>{btn("why-ineeds.html#training", "See training &amp; certifications", True)}</p></div>
</div></section>'''

    reviews = f'''<section class="sec"><div class="wrap">{head("Customer Testimonials", "Loved by our <em>customers.</em>", "", True)}
  <div class="rating" data-reveal><div class="big">4.9</div><div><div class="stars">★★★★★</div><p style="font-size:.95rem;margin:.3rem 0">From 143 Google reviews of iNeeds Surathkal</p><div class="g">Selected Google reviews will appear here once approved by iNeeds.</div></div>
    <div style="margin-left:auto">{btn(GOOGLE_SURATHKAL, "Read reviews on Google", True, True)}</div></div></div></section>'''

    corp = band(R, 'Eye care for schools, companies &amp; institutions', 'Eye-screening camps, staff eyewear and student programmes — tailored for schools, colleges, industries, banks and hospitals.',
                btn('corporate.html', 'Corporate services') + f'<a class="btn btn-line" href="https://wa.me/{MAIN_WA}?text=' + 'Hi%20iNeeds%2C%20I%27d%20like%20to%20discuss%20a%20corporate%20or%20institutional%20eye-care%20programme.' + '" target="_blank" rel="noopener">Enquire on WhatsApp</a>')

    shop = old['SHOP BY CATEGORY'].replace('href="#stores"', 'href="products.html"').replace('href="#brands"', 'href="products.html#lens-brands"')
    shop = shop.replace('Shop by Category', 'Our Products &amp; Lens Solutions')
    brands = old['BRANDS'] + f'<section class="sec" style="padding-top:0"><div class="wrap">{head("Authorised Dealer For", "Go for <em>originals</em> at iNeeds.", "Don’t fall for imitation. Every frame and lens we sell comes from the brand or its authorised distributor.")}{dealer_ads(R)}</div></section>'
    faq = old['FAQ']
    journey = old['EYE TEST JOURNEY'].replace('href="#stores"', 'href="locations.html"')
    body = '\n'.join([hero, catrow, glasses_guide(R), loc, about, whyhtml, shop, journey, old['FOCUS LENS'], myopia, old['FRAME FINDER'], brands, doctors, training, reviews, corp, faq, book_form(R)])
    page('index.html', 'iNeeds Opticals | Optical Store in Mangaluru &amp; Udupi',
         'Eye testing, original branded glasses, sunglasses and contact lenses at 13 iNeeds Opticals stores in Mangaluru, Udupi and coastal Karnataka. Since 1994.',
         body, 'index.html', loader=True)

# ================================================================ ABOUT + LEGACY
def about():
    R = ''
    body = phero2(R, ['About iNeeds'], 'Thirty years of helping coastal Karnataka <em>see better.</em>',
                 'iNeeds is a family-run group of professional scientific opticians. Since 1994 we have paired careful eye testing with authorised international and domestic brands — and the right guidance for every customer.',
                 '<img src="assets/img/store-team.jpg" alt="The iNeeds Surathkal team welcoming customers">',
                 btn('#legacy', 'Our journey') + btn('locations.html', 'Visit a store', True),
                 extra='')
    body += f'''<section class="stats" aria-label="iNeeds in numbers"><div class="wrap">
  <div class="stat" data-reveal><b><span class="num" data-to="400000">4,00,000</span><sup>+</sup></b><span>Customers</span></div>
  <div class="stat" data-reveal><b><span class="num" data-to="2000">2,000</span><sup>+</sup></b><span>Frame designs</span></div>
  <div class="stat" data-reveal><b><span class="num" data-to="30">30</span><sup>+</sup></b><span>Years since 1994</span></div>
  <div class="stat" data-reveal><b><span class="num" data-to="15">15</span><sup>+</sup></b><span>Awards</span></div>
  <div class="stat" data-reveal><b><span class="num" data-to="13">13</span></b><span>Stores in 7 cities</span></div>
</div></section>
<section class="sec"><div class="wrap split">
  <div><span class="eyebrow">Who we are</span><h2 class="h2" data-split>We take care of <em>all your eye needs.</em></h2>
    <p class="lead" data-reveal>For over 30 years, iNeeds Multi Brand Optical Store has provided professional eye care across Udupi and Mangaluru through our 13 stores. We offer comprehensive eye testing, quality lenses and a wide range of authorised international and domestic brands in frames and sunglasses.</p>
    <p data-reveal style="margin-top:1rem;color:var(--ink-2)">Our trained team makes sure you get the right guidance, the right product and reliable after-sales service — because your eyes deserve professional care, not just a pair of spectacles.</p>
    <p class="quote" data-reveal style="margin-top:2rem">See Better, Look Better.</p></div>
  <div class="media-wrap" data-reveal><div class="media-r tall"><img src="assets/img/brothers.jpg" alt="The i·needs brothers" loading="lazy"></div></div>
</div></section>
<section class="sec soft" id="legacy"><div class="wrap">
  {head("Our Legacy &amp; Journey", "A family story, <em>three decades in the making.</em>", "From a single store in Kundapur to 13 stores in 7 cities — built on trust, precision and genuine products.", True)}
  <div class="princ" data-reveal style="margin-bottom:clamp(3rem,6vw,5rem)">
    <div><b>Family-run</b><p>The i·needs brothers still lead the business, visiting stores and factories themselves.</p></div>
    <div><b>Originals only</b><p>Authorised dealer for Ray-Ban, Oakley, ZEISS and Essilor — never imitations.</p></div>
    <div><b>Precision first</b><p>Comprehensive eye testing and certified lenses, with a consultant eye specialist at our clinic.</p></div>
    <div><b>Always learning</b><p>Regular factory visits and training for founders and staff, in India and abroad.</p></div>
  </div>
  <div class="tl"><span class="prog"></span>
    <div class="tli"><div class="tx"><span class="chip">The beginning</span><div class="yr">1994</div><h3>First store in Kundapur</h3><p>iNeeds opens its first optical store in Kundapur, with a simple promise — honest advice and genuine products.</p></div><div class="im"><img src="assets/img/map-coastal.png" alt="Map of the coastal belt where iNeeds grew" loading="lazy" style="object-fit:contain;background:#fff"></div></div>
    <div class="tli"><div class="tx"><span class="chip">Growing along the coast</span><div class="yr">2000</div><h3>Surathkal, Mangaluru</h3><p>The Surathkal store opens on NH-66 — later home to the iNeeds Clinic with consultant eye specialist Dr Ajay A. Kudva.</p></div><div class="im"><img src="assets/img/store-building.jpg" alt="Amrutha Saudha building, home of iNeeds Surathkal" loading="lazy"></div></div>
    <div class="tli"><div class="tx"><span class="chip">Expansion</span><div class="yr">13</div><h3>Stores in 7 cities</h3><p>iNeeds grows across Udupi and Dakshina Kannada — Manipal, Udupi, Padubidri, Karkala, Hebri, Mangaluru and more.</p></div><div class="im"><img src="assets/img/store-surathkal.jpg" alt="iNeeds store front" loading="lazy"></div></div>
    <div class="tli"><div class="tx"><span class="chip">Learning from the best</span><div class="yr">Global</div><h3>Factory visits &amp; training</h3><p>The founders visit lens and frame makers and international expos, and bring that knowledge back to every store.</p></div><div class="im"><img src="assets/img/train-factory.jpg" alt="iNeeds founders at a lens factory" loading="lazy"></div></div>
    <div class="tli"><div class="tx"><span class="chip">Celebration</span><div class="yr">25 yrs</div><h3>25 years at Surathkal</h3><p>Celebrating 25 years of excellence in eyecare at Surathkal — with thanks to every customer who trusted us.</p></div><div class="im contain"><img src="assets/img/store-team.jpg" alt="iNeeds Surathkal team celebrating 25 years" loading="lazy"></div></div>
    <div class="tli"><div class="tx"><span class="chip">Today</span><div class="yr">30+</div><h3>One trusted brand</h3><p>4,00,000+ customers, 2,000+ designs and 15+ awards — and the same personal care that started it all.</p></div><div class="im"><img src="assets/img/staff-groups.jpg" alt="The iNeeds team" loading="lazy"></div></div>
  </div>
</div></section>
<section class="sec"><div class="wrap">{head("The Founders", "The <em>i·needs brothers.</em>", "Hands-on leaders who still visit factories, expos and stores themselves.")}
  <div class="cards c2">
    <figure class="media-r" data-reveal style="aspect-ratio:16/10"><img src="assets/img/brothers-expo.jpg" alt="The i·needs brothers at an international optical exhibition" loading="lazy"></figure>
    <figure class="media-r" data-reveal style="aspect-ratio:16/10"><img src="assets/img/train-carrera.jpg" alt="iNeeds founders at a Carrera brand event" loading="lazy" style="object-position:50% 30%"></figure>
  </div></div></section>'''
    body += band(R, 'Come see the difference for yourself.', 'Visit any of our 13 stores for an eye test and expert advice.', btn('locations.html', 'Find your nearest store') + btn('why-ineeds.html', 'Why iNeeds?', True))
    page('about.html', 'About iNeeds Opticals — Our Legacy &amp; Journey since 1994', 'The story of iNeeds Opticals: started in Kundapur in 1994, Surathkal in 2000, and today 13 stores in 7 cities across coastal Karnataka.', body, 'about.html')

# ================================================================ WHY
def why():
    R = ''
    body = phero2(R, ['Why iNeeds?'], 'Your eyes deserve <em>professional care.</em>', 'Not just a pair of spectacles. Here is what makes iNeeds the trusted choice for 4,00,000+ customers across coastal Karnataka.',
                 '<img src="assets/img/staff-visit.jpg" alt="iNeeds team at a training visit">', btn('#training', 'Training &amp; certifications') + btn('locations.html', 'Find a store', True))
    rs = [('c-shield', 'Genuine, authorised products', 'We are authorised dealers for Ray-Ban, Oakley, Essilor and ZEISS. Every product comes with the brand’s warranty.'),
          ('c-eye', 'Comprehensive eye testing', 'Accurate refraction and eye-health checks by trained optometrists, using modern diagnostic equipment.'),
          ('c-hosp', 'Clinic with an eye specialist', 'Our Surathkal clinic offers consultations with Dr Ajay A. Kudva, consultant eye specialist and phacorefractive surgeon.'),
          ('c-cert', 'Certified lens partners', 'Essilor Experts and ZEISS Vision Partner — lenses fitted to the makers’ standards.'),
          ('c-team', 'Trained, friendly staff', 'Regular factory visits and product training keep our team’s advice accurate and up to date.'),
          ('c-store', '13 stores in 7 cities', 'Visit the store nearest you — the same standard and after-sales care everywhere.'),
          ('c-kid', 'For every member of the family', 'Kids’ frames, myopia control, progressives, contact lenses and sunglasses under one roof.'),
          ('c-award', '15+ awards', 'Recognised by brands and industry for excellence in optical retail.'),
          ('c-heart', 'Reliable after-sales service', 'Adjustments, repairs and guidance long after you leave the store.')]
    body += f'<section class="sec"><div class="wrap">{head("Reasons to choose us", "Precision, trust &amp; <em>a little bit of style.</em>")}<div class="cards">' + ''.join(
        f'<div class="card" data-reveal><span class="num-big">{k+1:02d}</span>{ic(i)}<h3>{t}</h3><p>{p}</p></div>' for k, (i, t, p) in enumerate(rs)) + '</div></div></section>'
    body += f'''<section class="sec soft"><div class="wrap split">
  <div><span class="eyebrow">Looking for original?</span><h2 class="h2" data-split>Don’t fall for imitation. <em>Go for original.</em></h2>
    <p class="lead" data-reveal>There is always someone who charges less. But fake or “first-copy” eyewear can distort vision and offer no real UV protection. Quality is remembered long after the price is forgotten.</p></div>
  <div class="compare" data-reveal><div><h4>Copies &amp; “70% off” deals</h4><ul><li>No brand warranty</li><li>Unknown lens quality</li><li>Doubtful UV protection</li><li>No after-sales support</li></ul></div>
    <div><h4>Originals at iNeeds</h4><ul><li>Authorised brand products</li><li>Certified lenses</li><li>Tested UV protection</li><li>Fitting &amp; after-sales care</li></ul></div></div>
</div></section>
<section class="sec" id="training"><div class="wrap">{head("Certifications &amp; Professional Training", "Trained at the <em>source.</em>", "Founders and staff at factory visits and training programmes with the world’s leading lens and eyewear makers.")}
  <div class="logos" style="margin-bottom:2.4rem"><div data-reveal><img src="assets/img/logo-essilor-experts.jpg" alt="Essilor Experts" loading="lazy"></div><div data-reveal><img src="assets/img/logo-zeiss-partner.jpg" alt="ZEISS Vision Partner" loading="lazy"></div><div data-reveal><img src="assets/img/logo-rayban.jpg" alt="Ray-Ban" loading="lazy"></div><div data-reveal><img src="assets/img/logo-oakley.jpg" alt="Oakley" loading="lazy"></div></div>
  <div class="masonry">
    <figure data-reveal><img src="assets/img/train-factory.jpg" alt="Founders in protective gear at a lens factory" loading="lazy"><figcaption>Founders at a lens factory</figcaption></figure>
    <figure data-reveal><img src="assets/img/train-coopervision.jpg" alt="At the CooperVision Centre of Innovation" loading="lazy"><figcaption>CooperVision Centre of Innovation</figcaption></figure>
    <figure data-reveal><img src="assets/img/staff-essilor.jpg" alt="Staff at EssilorLuxottica" loading="lazy"><figcaption>Staff training at EssilorLuxottica</figcaption></figure>
    <figure data-reveal><img src="assets/img/train-lab.jpg" alt="Team at a lens laboratory" loading="lazy"><figcaption>Lens laboratory visit</figcaption></figure>
    <figure data-reveal><img src="assets/img/staff-visit.jpg" alt="Staff factory visit" loading="lazy"><figcaption>Staff factory visit</figcaption></figure>
    <figure data-reveal><img src="assets/img/train-expo.jpg" alt="At an international optical expo" loading="lazy"><figcaption>International optical expo</figcaption></figure>
    <figure data-reveal><img src="assets/img/train-lab2.jpg" alt="Lens production line" loading="lazy"><figcaption>Lens production line</figcaption></figure>
    <figure data-reveal><img src="assets/img/staff-groups.jpg" alt="iNeeds staff training groups" loading="lazy"><figcaption>Our staff</figcaption></figure>
  </div>
  <p class="center" style="color:var(--mute);font-size:.88rem;margin-top:1rem" data-reveal>Training certificates and company certifications will be added here. {TBC}</p>
</div></section>
<section class="sec soft" id="reviews"><div class="wrap">{head("Customer Testimonials", "What our customers <em>say.</em>", "", True)}
  <div class="rating" data-reveal><div class="big">4.9</div><div><div class="stars">★★★★★</div><p style="font-size:.95rem;margin:.3rem 0">From 143 Google reviews of iNeeds Surathkal</p><div class="g">Approved customer reviews will be displayed here.</div></div><div style="margin-left:auto">{btn(GOOGLE_SURATHKAL, "Read on Google", True, True)}</div></div>
</div></section>'''
    body += band(R, 'Experience the iNeeds difference.', 'Book an eye test at the store nearest you.', btn('contact.html#book', 'Book an eye test') + btn('locations.html', 'Find a store', True))
    page('why-ineeds.html', 'Why Choose iNeeds Opticals | Expert Eye Care', 'Why choose iNeeds Opticals: authorised brands, comprehensive eye testing, certified lenses, factory-trained staff and 13 stores across coastal Karnataka.', body, 'about.html')

# ================================================================ PRODUCTS
def products():
    R = ''
    body = phero2(R, ['Products &amp; Lens Solutions'], 'Frames, lenses &amp; sunglasses — <em>only originals.</em>', 'Rx (power) glasses, Rx sunglasses, regular sunglasses, transition glasses, contact lenses, smart glasses and myopia control lenses — from the world’s leading brands.',
                 '<img src="https://images.unsplash.com/photo-1590526599411-42bcd63d50fe?auto=format&fit=crop&w=1200&q=78" alt="Eyeglasses on a table">', btn('#rx', 'Explore products') + btn('locations.html', 'Try in store', True))
    tabs = [('which-glasses', 'Which glasses?'), ('rx', 'Rx Glasses'), ('rx-sun', 'Rx Sunglasses'), ('sunglasses', 'Sunglasses'), ('transition', 'Transition Glasses'), ('contact', 'Contact Lenses'), ('smart', 'Smart Glasses'), ('myopia', 'Myopia Control'), ('lens-brands', 'Lens Brands'), ('frame-brands', 'Frame Brands')]
    body += '<div class="pnav"><div class="wrap">' + ''.join(f'<a href="#{a}">{b}</a>' for a, b in tabs) + '</div></div>'
    body += glasses_guide(R, 'sec prod')
    def prod(id_, num, eyebrow, h, p, ticks, media, rev=False, cls=''):
        t = '<ul class="list-ticks">' + ''.join(f'<li>{x}</li>' for x in ticks) + '</ul>' if ticks else ''
        return f'<section class="sec prod {cls}" id="{id_}"><div class="wrap split{" rev" if rev else ""}"><div><span class="num">{num}</span><br><span class="eyebrow">{eyebrow}</span><h2 class="h2" data-split>{h}</h2><p class="lead" data-reveal>{p}</p><div data-reveal>{t}</div></div><div data-reveal>{media}</div></div></section>'
    U = lambda i, w=1000: f'https://images.unsplash.com/{i}?auto=format&fit=crop&w={w}&q=78'
    body += prod('rx', '01', 'Rx Glasses · Power glasses', 'Glasses made to <em>your power.</em>', 'Rx means prescription. Your power is measured in an eye test and prescribed by an eye doctor (ophthalmologist) or optometrist — then we make lenses to that exact power, in any of our 2,000+ frame designs.',
                 ['Eye test by trained optometrists', 'Single vision, bifocal &amp; progressive lenses', 'Thin &amp; light high-index lenses', 'Blue-light and anti-reflective coatings', 'Kids’ frames that last'], f'<div class="media-r"><img src="{U("photo-1610013598025-8e6562cefc4e")}" alt="Woman wearing prescription glasses" loading="lazy" data-parallax></div>')
    body += prod('rx-sun', '02', 'Rx Sunglasses · Prescription sunglasses', 'Sunglasses <em>with your power.</em>', 'Regular sunglasses usually have no power — so if you wear power glasses, the world looks blurred through them. Rx sunglasses have your prescription built into dark, UV-protective lenses, so you see clearly in the sun.',
                 ['Your exact power in tinted or polarised lenses', 'Ray-Ban &amp; Oakley authentic prescription', 'Ideal for driving, travel and outdoors', '100% UV protection'], f'<div class="media-r contain" style="background:#fff"><img src="assets/img/ad-oakley.jpg" alt="Oakley authentic prescription" loading="lazy"></div>', True, 'soft')
    body += prod('sunglasses', '03', 'Sunglasses · Without power', 'Style with <em>real UV protection.</em>', 'Regular sunglasses have no power (plain dark lenses) — for people who see clearly without glasses. Original sunglasses from international brands, with tested UV protection, perfect fit and brand warranty.',
                 ['No power — plain UV-protective lenses', 'Ray-Ban, Oakley, Carrera, Police, Maui Jim', 'Polarised options for driving', 'Brand warranty on every pair'], f'<div class="media-r"><img src="{U("photo-1783697459692-2e0c1a28d5d8")}" alt="Woman wearing sunglasses" loading="lazy" data-parallax></div>')
    body += f'''<section class="sec prod soft" id="transition"><div class="wrap split rev"><div><span class="num">04</span><br><span class="eyebrow">Transition Glasses · Photochromic</span><h2 class="h2" data-split>Clear indoors, <em>sunglasses outdoors.</em></h2>
  <p class="lead" data-reveal>Transition lenses, also called photochromic lenses, are clear when you are inside. Step out into the sun and they darken on their own, becoming like sunglasses — then turn clear again when you come back in. One pair of glasses for the whole day.</p>
  <ul class="list-ticks" data-reveal><li>Clear indoors, dark in sunlight — automatically</li><li>Available with or without your power</li><li>Blocks 100% UVA &amp; UVB</li><li>No need to carry a second pair</li></ul></div>
  <div data-reveal><div class="tdemo"><img src="assets/img/photochromic-clear.webp" alt="Photochromic glasses with clear lenses indoors" loading="lazy" draggable="false"><div class="dark"><img src="assets/img/photochromic-sun.webp" alt="The same photochromic glasses turned dark in sunlight" loading="lazy" draggable="false"></div><span class="handle"></span><span class="lab l">Indoors · clear</span><span class="lab r">Outdoors · dark</span></div><p style="font-size:.8rem;color:var(--mute);margin-top:.6rem">Drag across the photo to see the lenses change.</p><figure class="pc-fig"><img src="assets/img/photochromic-compare.webp" width="882" height="590" alt="Regular lens stays clear in the sun, photochromic lens turns dark" loading="lazy"></figure></div></div></section>'''
    body += f'''<section class="sec prod" id="contact"><div class="wrap">{head("05 · Contact Lenses", "Prescription &amp; <em>cosmetic.</em>", "Daily, monthly and coloured contact lenses from CooperVision, Alcon and other trusted makers — with fitting and guidance for first-time wearers.")}
  <div class="cards c2"><figure class="media-r" data-reveal><img src="assets/img/contact-lens.jpg" alt="Putting in a contact lens" loading="lazy"></figure><figure class="media-r" data-reveal><img src="assets/img/lens-colours.jpg" alt="Coloured contact lens shades" loading="lazy"></figure></div></div></section>'''
    body += prod('smart', '06', 'Smart Glasses', 'Ray-Ban | Meta <em>AI glasses.</em>', 'Capture what you see and hear — take photos, record video, listen to music and take calls, hands-free. Ask in store for availability and prescription options.',
                 ['Photos &amp; video, hands-free', 'Open-ear audio &amp; calls', 'Available with prescription lenses'], f'<div class="tryon"><div class="ty-stage"><img src="assets/img/model-man.webp" width="1200" height="1125" alt="Man trying on Ray-Ban Meta glasses" loading="lazy"><img class="ty-g on" data-g="grey" src="assets/img/model-grey.webp" alt="" loading="lazy"><img class="ty-g" data-g="black" src="assets/img/model-black.webp" alt="" loading="lazy"><img class="ty-g" data-g="clear" src="assets/img/model-clear.webp" alt="" loading="lazy"><img class="ty-p" src="assets/img/meta-angle.webp" alt="" loading="lazy"><span class="ty-cap" aria-live="polite">Polarised grey lenses</span></div><p class="ty-h">Tap a pair to try it on him</p><div class="ty-row"><button type="button" data-try="grey" data-cap="Polarised grey lenses" aria-pressed="true"><img src="assets/img/meta-front.webp" alt="" loading="lazy"><span>Grey</span></button><button type="button" data-try="black" data-cap="Polarised black lenses" aria-pressed="false"><img src="assets/img/meta-black.webp" alt="" loading="lazy"><span>Black</span></button><button type="button" data-try="clear" data-cap="Light lenses" aria-pressed="false"><img src="assets/img/meta-light.webp" alt="" loading="lazy"><span>Light</span></button></div><p class="ty-h">See the frame from every side</p><div class="ty-row ty-4"><button type="button" data-view="assets/img/meta-angle.webp" data-cap="Camera on the front corner" aria-pressed="false"><img src="assets/img/meta-angle.webp" alt="" loading="lazy"><span>Angle</span></button><button type="button" data-view="assets/img/meta-side.webp" data-cap="Side view" aria-pressed="false"><img src="assets/img/meta-side.webp" alt="" loading="lazy"><span>Side</span></button><button type="button" data-view="assets/img/meta-back.webp" data-cap="Back view" aria-pressed="false"><img src="assets/img/meta-back.webp" alt="" loading="lazy"><span>Back</span></button><button type="button" data-view="assets/img/meta-folded.webp" data-cap="Folded view" aria-pressed="false"><img src="assets/img/meta-folded.webp" alt="" loading="lazy"><span>Folded</span></button></div></div>', True, 'soft')
    body += prod('myopia', '07', 'Myopia Control Lenses', 'Slowing short-sightedness <em>in children.</em>', 'Special spectacle lenses designed to help slow the progression of myopia in growing eyes.', ['Assessment by our optometrists', 'Lenses from leading makers', 'Regular follow-up checks'],
                 f'<div class="media-r media-kid"><img src="assets/img/child-myopia.webp" alt="Smiling boy wearing glasses" loading="lazy"></div><p style="margin-top:1rem">{btn("myopia-control.html", "Read the full guide")}</p>')
    body += f'<section class="sec prod soft" id="lens-brands"><div class="wrap">{head("08 · Premium &amp; Certified Lens Brands", "Lenses from the names <em>opticians trust.</em>", "Essilor Experts and ZEISS Vision Partner — plus HOYA, Nova, Kodak, CooperVision and Alcon.")}{lens_logos(R)}<div style="margin-top:2.4rem">{dealer_ads(R)}</div></div></section>'
    body += f'<section class="sec prod" id="frame-brands"><div class="wrap">{head("09 · Frame &amp; Sunglass Brands", "26 international brands, <em>under one roof.</em>")}<div class="brandgrid">' + ''.join(f'<span data-reveal>{b}</span>' for b in BRANDS_FRAMES) + '</div></div></section>'
    body += band(R, 'Try them on in store.', 'Our opticians will help you find the right frame and lens for your eyes and lifestyle.', btn('locations.html', 'Find a store') + btn('contact.html#book', 'Book an eye test', True))
    page('products.html', 'Glasses, Sunglasses &amp; Contact Lenses | iNeeds Opticals', 'Rx (power) glasses, Rx sunglasses (prescription sunglasses), sunglasses, transition glasses, contact lenses, smart glasses and myopia control lenses from authorised brands at iNeeds Opticals.', body, 'products.html')

# ================================================================ MYOPIA
def myopia():
    R = ''
    body = phero2(R, ['Products', 'Myopia Control Lenses'], 'Myopia control lenses <em>for growing eyes.</em>', 'Short-sightedness (myopia) in children often increases year after year. Myopia control lenses are specially designed spectacle lenses that can help slow that progression.',
                 ctas=btn('contact.html#book', 'Book a child eye test') + btn('#how', 'How it works', True),
                 art='<div class="ph2-img ph2-kid"><picture><source media="(max-width:900px)" srcset="assets/img/child-myopia.webp"><img src="assets/img/child-myopia-hero.webp" alt="Smiling boy wearing glasses" fetchpriority="high"></picture></div>')
    body += f'''<section class="sec"><div class="wrap split">
  <div><span class="eyebrow">What is myopia?</span><h2 class="h2" data-split>Clear up close, <em>blurry far away.</em></h2>
    <p class="lead" data-reveal>In myopia the eye grows slightly too long, so light focuses in front of the retina instead of on it. Distant objects — the classroom board, road signs — look blurred.</p>
    <ul class="list-ticks" data-reveal><li>Squinting or sitting close to the TV</li><li>Difficulty reading the board at school</li><li>Headaches or eye rubbing</li><li>Prescription increasing every year</li></ul></div>
  <div data-reveal><svg class="eye-ill" viewBox="0 0 520 300" fill="none" stroke-linecap="round">
    <ellipse cx="300" cy="150" rx="170" ry="120" stroke="#0E0E0E" stroke-width="3"/><ellipse cx="300" cy="150" rx="140" ry="120" stroke="#E7E7E7" stroke-width="2" stroke-dasharray="5 6"/>
    <path d="M140 110q-16 40 0 80" stroke="#0E0E0E" stroke-width="3"/><ellipse cx="160" cy="150" rx="14" ry="44" stroke="#E30613" stroke-width="3" fill="#fff1f1"/>
    <path class="ray" d="M10 100 L160 120 L420 150" stroke="#E30613" stroke-width="2"/><path class="ray" d="M10 200 L160 180 L420 150" stroke="#E30613" stroke-width="2"/>
    <circle cx="420" cy="150" r="7" fill="#E30613"/><path d="M470 60q30 90 0 180" stroke="#6B6B6B" stroke-width="3"/>
    <text x="400" y="128" font-family="Poppins" font-size="13" fill="#E30613">focus</text><text x="452" y="275" font-family="Poppins" font-size="13" fill="#6B6B6B">retina</text>
  </svg></div>
</div></section>
<section class="sec soft"><div class="wrap">{head("Why it matters", "Early care makes <em>a difference.</em>", "Slowing myopia during childhood helps keep vision more stable as your child grows.", True)}
  <div class="stat-row"><div data-reveal><b>Childhood</b><p>Myopia usually starts and progresses fastest during the school years.</p></div><div data-reveal><b>Screens</b><p>More near work and less time outdoors are linked with rising myopia in children.</p></div><div data-reveal><b>Check-ups</b><p>Regular eye tests catch changes early, when management can help most.</p></div></div>
</div></section>
<section class="sec" id="how"><div class="wrap">{head("How it works at iNeeds", "Four simple <em>steps.</em>")}
  <div class="steps-h"><div data-reveal><h4>Eye assessment</h4><p>A comprehensive eye test for your child by our optometrists.</p></div><div data-reveal><h4>Expert advice</h4><p>We explain whether myopia control lenses suit your child, and the options available.</p></div><div data-reveal><h4>Fitting</h4><p>Lenses fitted in a comfortable, durable frame your child will like wearing.</p></div><div data-reveal><h4>Follow-up</h4><p>Regular check-ups to track progress and update lenses when needed.</p></div></div>
  <p style="margin-top:2rem;font-size:.85rem;color:var(--mute)" data-reveal>Myopia control lenses help slow progression; they do not cure myopia, and results vary from child to child. Our optometrists will advise what is right for your child. Specific lens brands offered will be listed here. {TBC}</p>
</div></section>'''
    body += f'''<section class="sec soft"><div class="wrap faq-grid"><div><span class="eyebrow">Parents ask</span><h2 class="h2" data-split>Questions, <em>answered.</em></h2></div><div class="faqs" data-reveal>
  <div class="qa open"><button aria-expanded="true">At what age can my child start?<span class="pm"></span></button><div class="ans"><div><p>Our optometrists assess each child individually. Bring your child in for an eye test and we will advise based on their eyes and prescription history.</p></div></div></div>
  <div class="qa"><button aria-expanded="false">Do they look different from normal glasses?<span class="pm"></span></button><div class="ans"><div><p>No — myopia control lenses look like regular spectacle lenses and fit into normal frames.</p></div></div></div>
  <div class="qa"><button aria-expanded="false">How often should my child’s eyes be checked?<span class="pm"></span></button><div class="ans"><div><p>We usually recommend regular follow-ups so we can track progress; your optometrist will suggest the right interval.</p></div></div></div>
</div></div></section>'''
    body += band(R, 'Book an eye test for your child.', 'Find out whether myopia control lenses are right for them.', btn('contact.html#book', 'Book now') + btn('locations.html', 'Find a store', True))
    page('myopia-control.html', 'Myopia Control Lenses for Children | iNeeds Opticals', 'Myopia control spectacle lenses help slow the progression of short-sightedness in children. Book a child eye test at iNeeds Opticals.', body, 'products.html')

# ================================================================ LOCATIONS
def store_card(R, s):
    addr = esc(s['address']) if s['address'] else f'{s["area"]} &nbsp;{TBC}'
    hours = s['hours'] or f'Store timings {TBC}'
    return f'''<article class="scard" data-slug="{s["slug"]}" id="{s["slug"]}" data-reveal>
  <div class="top"><div><span class="reg">{s["region"]}</span><h3>iNeeds {s["name"]}</h3></div><span class="dist" hidden></span></div>
  <div class="meta"><div>{I["pin-o"]}<span>{addr}</span></div><div>{I["phone-o"]}<a href="tel:{s["phone"]}">{s["phone_txt"]}</a></div><div>{I["clock-o"]}<span>{hours}</span></div>{f'<div>{I["star-o"]}<span>{s["rating"]} ★ on Google ({s["reviews"]} reviews)</span></div>' if s["rating"] else ''}</div>
  <div class="acts"><a class="btn" href="{R}stores/{s["slug"]}/">Store page {I["arrow"]}</a><a class="btn btn-line" href="{s["dir"]}" target="_blank" rel="noopener">Directions</a><a class="btn btn-line" href="https://wa.me/{s["wa"] or MAIN_WA}" target="_blank" rel="noopener">WhatsApp</a></div>
</article>'''

def locations():
    R = ''
    body = phero2(R, ['Our Locations'], '13 stores across <em>coastal Karnataka.</em>', 'Find your nearest iNeeds store — with address, phone, timings, Google Maps directions and a link to each store’s own page.',
                 '<img src="assets/img/map-coastal.png" alt="Map of iNeeds store locations">', f'<button class="btn" data-near type="button">Find Stores Near Me {I["locate"]}</button>' + btn('#list', 'Browse all stores', True), 'contain')
    tabs = '<button class="ftab on" data-reg="all">All</button>' + ''.join(f'<button class="ftab" data-reg="{r}">{r}</button>' for r in REGIONS)
    body += f'''<section class="sec" id="list" style="padding-top:clamp(50px,6vw,80px)"><div class="wrap">
  <div class="nm" id="near-me">
    <div class="nm-head">
      <div><span class="eyebrow">Stores near you</span><h2 class="h2">Find the iNeeds store <em>nearest to you.</em></h2>
        <p class="nm-sub">Use your phone’s location, or type your town, area or PIN code.</p></div>
      <div class="nm-ctrl">
        <button class="btn nm-gps" id="nmGps" type="button"><span class="nm-spin" aria-hidden="true"></span>{I["locate"]}<span class="nm-gl">Find Stores Near Me</span></button>
        <span class="nm-or">or</span>
        <form class="nm-search" id="nmForm" role="search"><label class="sr-only" for="nmQ">Your town, area or PIN code</label>
          <input id="nmQ" type="search" placeholder="Town, area or PIN code" autocomplete="address-level2" enterkeyhint="search">
          <button class="nm-go" type="submit" aria-label="Search">{I["arrow"]}</button></form>
      </div>
    </div>
    <p class="nm-safe"><svg viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>Your location is used only on this page to find your nearest store. It is never saved or shared, and we only ask when you tap the button.</p>
    <p class="nm-status" id="nmStatus" role="status" aria-live="polite"></p>
    <div class="nm-results" id="nmResults" hidden></div>
  </div>
  <div class="loc-tools"><input id="q" type="search" placeholder="Search by town or area…" aria-label="Search stores">{tabs}</div>
  <div class="loc-layout"><div class="store-list" id="storeList">{''.join(store_card(R, s) for s in STORES)}</div><div id="storeMap" data-lenis-prevent role="region" aria-label="Map of iNeeds stores"></div></div>
  <p style="margin-top:1.6rem;font-size:.85rem;color:var(--mute)">Showing all {len(STORES)} stores. Some addresses and timings are still to be added. Map pins for stores marked “to be confirmed” show the town, not the exact shop.</p>
</div></section>'''
    body += book_form(R)
    page('locations.html', 'Optical Stores Near You | iNeeds Store Locator', 'Find your nearest iNeeds Opticals store: Surathkal, Mangaluru, Kavoor, Udupi, Manipal, Padubidri, Karkala, Kundapura, Hebri and Kalasa. Addresses, phone, directions and WhatsApp.', body, 'locations.html', leaflet=True)

# ================================================================ DOCTORS
def doctors():
    R = ''
    dsvc = ['Eye check-up', 'Cataract surgery', 'Glaucoma check', 'Diabetic eye care', 'Children’s eye care', 'Contact lenses', 'Computer glasses']
    sopts = ''.join(f'<option value="{x["wa"]}|{x["name"]}">iNeeds {x["name"]}</option>' for x in STORES)
    doc_art = f'''<div class="ph2-art" aria-hidden="false">
      <span class="ph2-bub b1">{I["c-eye"]}</span><span class="ph2-bub b2">{I["c-rx"]}</span><span class="ph2-ring"></span>
      <figure class="dc dc1"><img src="assets/img/cut-yogish.webp" alt="H Yogish Nayak, Optometrist and Optician" fetchpriority="high">
        <figcaption class="dh-badge"><b>H Yogish Nayak</b><span>Optometrist &amp; Optician</span></figcaption></figure>
      <figure class="dc dc2"><img src="assets/img/cut-ajay.webp" alt="Dr Ajay A. Kudva, Consultant Eye Specialist">
        <figcaption class="dh-badge"><b>Dr Ajay A. Kudva</b><span>Consultant Eye Specialist</span><em>MBBS, MS Ophthalmology</em></figcaption></figure>
    </div>'''
    doc_hero = f'''<section class="ph2 dhx"><div class="dhx-bg" role="img" aria-label="iNeeds eye doctors in the clinic"></div><div class="wrap"><div class="ph2-tx">
  <span class="ph2-tag">Doctors &amp; Optometrists</span>
  <h1>Expert eye care from <em>qualified professionals</em></h1>
  <p class="ph2-lead">A consultant eye specialist at the iNeeds Clinic, Surathkal, and trained optometrists across our stores, so every eye test and every pair of glasses is done right.</p>
  <ul class="dhx-pts"><li>{I["c-eye"]}<span><b>Eye specialist</b>MBBS, MS Ophthalmology</span></li><li>{I["c-rx"]}<span><b>Trained optometrists</b>At every iNeeds store</span></li></ul>
  <div class="ctas">{btn('#doctors', 'Meet our doctors')}<a class="btn btn-line" href="stores/surathkal/">Visit the clinic</a></div>
</div></div></section>'''
    body = doc_hero + f"""<section class="dh dh-bar"><div class="wrap">
  <form class="dh-find" id="dhFind" onsubmit="return false">
    <div class="dh-row">
      <label class="dh-f">{I["c-eye"]}<select id="dhSvc" aria-label="Choose a service"><option value="">Choose a service</option>{''.join(f'<option>{x}</option>' for x in dsvc)}</select></label>
      <label class="dh-f">{I["pin"]}<select id="dhStore" aria-label="Choose your nearest store"><option value="">Choose your nearest store</option>{sopts}</select></label>
      <button class="dh-go" type="submit" aria-label="Book on WhatsApp">{I["arrow"]}<span>Book</span></button>
    </div>
    <div class="dh-chips"><span>You may be looking for</span>{''.join(f'<button type="button" data-s="{x}">{x}</button>' for x in dsvc)}</div>
  </form>
</div></section>
<script>(function(){{var f=document.getElementById('dhFind');if(!f)return;var s=document.getElementById('dhSvc'),t=document.getElementById('dhStore');
f.querySelectorAll('.dh-chips button').forEach(function(b){{b.addEventListener('click',function(){{s.value=b.dataset.s;f.querySelectorAll('.dh-chips button').forEach(function(x){{x.classList.toggle('on',x===b)}});}})}});
s.addEventListener('change',function(){{f.querySelectorAll('.dh-chips button').forEach(function(x){{x.classList.toggle('on',x.dataset.s===s.value)}})}});
f.addEventListener('submit',function(){{var v=(t.value||'{MAIN_WA}|').split('|'),m='Hello iNeeds'+(v[1]?' '+v[1]:'')+', I would like to book '+(s.value?'a '+s.value.toLowerCase():'an eye check-up')+'.';window.open('https://wa.me/'+v[0]+'?text='+encodeURIComponent(m),'_blank','noopener');}});}})();</script>
"""
    svc = ['Comprehensive eye check-up', 'Phacoemulsification cataract surgery', 'Diabetic retinopathy screening &amp; management', 'Cornea clinic', 'Glaucoma evaluation', 'Oculoplasty', 'Paediatric ophthalmology', 'Medical retina', 'Refractive surgery', 'Non-contact tonometry', 'Indirect ophthalmoscopy / slit lamp', 'Anterior segment imaging']
    body += f'''<section class="sec" id="doctors"><div class="wrap">{head("Our Doctors", "iNeeds <em>Clinic,</em> Surathkal.", "Clinic &amp; multi brand optical store — Society Building, NH-66, near Service Bus Stand, Surathkal.")}
  <div class="person" data-reveal><div class="ph"><img src="assets/img/dr-ajay.jpg" alt="Dr Ajay A. Kudva" style="object-position:22% 30%" loading="lazy"></div>
    <div><h3>Dr Ajay A. Kudva</h3><p class="role">Consultant Eye Specialist &amp; Phacorefractive Surgeon</p><div class="quals"><span class="chip">MBBS</span><span class="chip">MS (Ophthalmology)</span><span class="chip">iNeeds Clinic · Surathkal</span></div>
      <p style="color:var(--ink-2)">Services available at the clinic:</p><ul class="list-ticks two">{''.join(f"<li>{x}</li>" for x in svc)}</ul>
      <p style="margin-top:1.4rem">{btn("stores/surathkal/", "Visit iNeeds Surathkal")}</p></div></div>
</div></section>
<section class="sec soft" id="optometrists"><div class="wrap">{head("Optometrists &amp; Opticians", "The team behind <em>every eye test.</em>")}
  <div class="person" data-reveal><div class="ph"><img src="assets/img/yogish.jpg" alt="H Yogish Nayak" loading="lazy"></div>
    <div><h3>H Yogish Nayak</h3><p class="role">Optometrist &amp; Optician</p><div class="quals"><span class="chip">Optometry</span><span class="chip">iNeeds</span></div>
      <p style="color:var(--ink-2)">“Your eyes deserve professional care, not just a pair of spectacles.” Yogish leads iNeeds’ focus on comprehensive eye testing, genuine products and reliable after-sales service across our stores.</p></div></div>
  <div class="cards" style="margin-top:18px"><div class="ghost" data-reveal><div><svg viewBox="0 0 32 32"><circle cx="16" cy="11" r="5"/><path d="M6 27c0-5.5 4.5-10 10-10s10 4.5 10 10"/></svg><b>More profiles coming soon</b>Optometrists from each store — qualifications, specialisations and photographs.</div></div>
    <div class="ghost" data-reveal><div><svg viewBox="0 0 32 32"><circle cx="16" cy="11" r="5"/><path d="M6 27c0-5.5 4.5-10 10-10s10 4.5 10 10"/></svg><b>Associated doctors</b>Visiting ophthalmologists and consultants.</div></div>
    <div class="ghost" data-reveal><div><svg viewBox="0 0 32 32"><circle cx="16" cy="11" r="5"/><path d="M6 27c0-5.5 4.5-10 10-10s10 4.5 10 10"/></svg><b>Your profile here</b>Designed to add new profiles easily.</div></div></div>
</div></section>
<section class="sec" id="hospitals"><div class="wrap">{head("Hospital &amp; Institutional Associations", "Working with <em>hospitals and institutions.</em>", "Partner hospitals, eye-care institutions and referral associations — logos and details shown subject to approval.")}
  <div class="cards c4">{''.join(f'<div class="ghost" data-reveal><div>{I["c-hosp"].replace("<svg", "<svg")}<b>Partner {k}</b>Logo &amp; association details {TBC}</div></div>' for k in range(1, 5))}</div>
</div></section>'''
    body += band(R, 'Book a consultation.', 'Eye check-ups at the iNeeds Clinic, Surathkal, and eye tests at all our stores.', btn('contact.html#book', 'Book an appointment') + btn(f'https://wa.me/{MAIN_WA}', 'WhatsApp us', True, True))
    page('doctors.html', 'Doctors, Optometrists &amp; Hospital Associations | iNeeds Opticals', 'Meet Dr Ajay A. Kudva, consultant eye specialist at the iNeeds Clinic, Surathkal, and the optometrists of iNeeds Opticals.', body, 'doctors.html')

# ================================================================ CORPORATE
def corporate():
    R = ''
    tiles = [('n1', 'train-carrera', 'Our team at a Carrera eyewear event'),
             ('n2', 'store-team', 'The iNeeds store team'),
             ('n3', 'train-factory', 'Training at a lens factory'),
             ('n4', 'staff-essilor', 'iNeeds team at EssilorLuxottica'),
             ('n5', 'train-coopervision', 'CooperVision Centre of Innovation visit'),
             ('n6', 'staff-visit', 'iNeeds team on a training visit'),
             ('n7', 'brothers-expo', 'iNeeds founders at an optical expo')]
    collage = ''.join(f'<figure class="cx-t cx-{c}" style="--d:{k * 90}ms"><img src="assets/img/{f}.jpg" alt="{a}" loading="eager"></figure>' for k, (c, f, a) in enumerate(tiles))
    body = phero2(R, ['Corporate &amp; Institutional Services'], 'Eye care for <em>your people.</em>', 'Eye-screening camps, staff eyewear programmes and student eye checks for schools, colleges, industries, banks, corporates and hospitals.', '', btn('#enquire', 'Send an enquiry') + btn(f'tel:{MAIN_TEL}', 'Call us', True))
    body += f'''<section class="cx-hero cx-below"><div class="wrap cx-in">
  <div class="cx-left">
    <span class="eyebrow">Our people</span>
    <h2 class="cx-h">Our team, <em>at your premises.</em></h2>
    <p class="cx-sub">From eye-screening camps to staff eyewear programmes, our trained team brings the same care you get in our stores.</p>
    <ul class="cx-pts"><li><b>13</b><span>Stores</span></li><li><b>30+</b><span>Years of care</span></li><li><b>On-site</b><span>Eye camps</span></li></ul>
  </div>
  <div class="cx-right" aria-label="iNeeds team photos">{collage}</div>
</div></section>
'''
    who = [('c-school', 'Schools &amp; colleges', 'Vision screening for students, early detection of myopia and affordable eyewear for children and staff.'),
           ('c-factory', 'Industries', 'On-site eye checks for workers, prescription and safety eyewear guidance, and follow-up at the nearest store.'),
           ('c-bank', 'Banks &amp; corporate companies', 'Eye checks for screen-heavy teams, computer glasses and staff eyewear plans.'),
           ('c-hosp', 'Hospitals &amp; doctors', 'Dispensing for patients after eye surgery, referral support and lens consultations.')]
    body += f'<section class="sec"><div class="wrap">{head("Who we work with", "Programmes for <em>every institution.</em>")}<div class="cards c4">' + ''.join(f'<div class="card" data-reveal>{ic(i)}<h3>{t}</h3><p>{p}</p></div>' for i, t, p in who) + '</div></div></section>'
    body += f'''<section class="sec soft"><div class="wrap split">
  <div><span class="eyebrow">What we offer</span><h2 class="h2" data-split>On-site camps, <em>in-store care.</em></h2>
    <ul class="list-ticks" data-reveal><li>Eye-screening camps at your premises</li><li>Group pricing on frames and lenses</li><li>Computer and blue-light lenses for office teams</li><li>Follow-up at any of our 13 stores</li><li>Awareness talks on eye health</li></ul>
    <p style="font-size:.85rem;color:var(--mute);margin-top:1.2rem">Programme details and pricing are agreed with each institution.</p></div>
  <div class="media-r" data-reveal><img src="assets/img/who-we-serve.jpg" alt="Families, students and professionals choosing eyewear" loading="lazy"></div>
</div></section>
<section class="sec" id="enquire"><div class="wrap"><div class="book-box" data-reveal>
  <div><span class="eyebrow">Collaborate with us</span><h2 class="h2">Plan an eye-care <em>programme.</em></h2><p class="lead">Tell us about your organisation — your enquiry opens in WhatsApp, ready to send to our team.</p></div>
  <form data-wa="Hi iNeeds, corporate / institutional enquiry:" novalidate>
    <label class="full">Organisation<input name="org" data-label="Organisation" required placeholder="School, company or hospital"></label>
    <label>Contact person<input name="name" data-label="Contact person" required autocomplete="name"></label>
    <label>Phone<input name="phone" data-label="Phone" type="tel" required inputmode="tel"></label>
    <label>Type<select name="type" data-label="Type"><option>School / college</option><option>Industry</option><option>Bank / corporate</option><option>Hospital / doctor</option><option>Other</option></select></label>
    <label>Approx. people<input name="size" data-label="Approx. people" inputmode="numeric"></label>
    <label class="full">Message<input name="msg" data-label="Message" placeholder="What would you like to arrange?"></label>
    <div class="full"><button class="btn" type="submit">Send enquiry on WhatsApp {I["arrow"]}</button></div><small class="waNote"></small>
  </form></div></div></section>'''
    page('corporate.html', 'Corporate &amp; Institutional Eye Care Services | iNeeds Opticals', 'Eye-screening camps and eyewear programmes for schools, colleges, industries, banks, corporates and hospitals from iNeeds Opticals.', body, 'corporate.html')

# ================================================================ GALLERY
def gallery():
    R = ''
    body = phero2(R, ['Gallery'], 'Moments from <em>the iNeeds family.</em>', 'Our stores, our people, our founders and our training — plus videos, campaigns and CSR.', '', btn('#photos', 'Photos') + btn('#videos', 'Videos', True) + btn('#csr', 'CSR &amp; campaigns', True))
    G = [('camps', 'camp-team', 'Health check-up camp at HPCL, Mangalore POL Terminal'), ('camps', 'camp-eyetest', 'Eye testing at the HPCL camp'), ('camps', 'camp-checkup', 'Staff health check-ups at the HPCL camp'),
         ('stores', 'store-surathkal', 'iNeeds Surathkal store front'), ('team', 'store-team', 'Our Surathkal team'), ('founders', 'brothers-expo', 'The i·needs brothers at an international expo'),
         ('stores', 'store-building', 'Amrutha Saudha, Surathkal'), ('training', 'train-factory', 'Founders at a lens factory'), ('team', 'staff-groups', 'Our staff'),
         ('training', 'train-coopervision', 'CooperVision Centre of Innovation'), ('founders', 'brothers', 'The i·needs brothers'), ('training', 'staff-essilor', 'Staff at EssilorLuxottica'),
         ('training', 'train-lab', 'Lens laboratory visit'), ('founders', 'yogish', 'H Yogish Nayak, Optometrist &amp; Optician'), ('training', 'train-carrera', 'At a Carrera event'),
         ('team', 'staff-visit', 'Staff factory visit'), ('training', 'train-expo', 'International optical expo'), ('training', 'train-lab3', 'Lens production'), ('training', 'train-lab4', 'Lens production line')]
    tabs = ''.join(f'<button class="ftab{" on" if k == "all" else ""}" data-f="{k}">{n}</button>' for k, n in [('all', 'All'), ('camps', 'Eye Check-up Camps'), ('stores', 'Stores'), ('team', 'Team'), ('founders', 'Founders'), ('training', 'Training')])
    body += f'<section class="sec" id="photos"><div class="wrap">{head("Photo Gallery", "Our stores &amp; <em>our people.</em>", "", True)}<div class="gtabs">{tabs}</div><div class="masonry">' + ''.join(
        f'<figure data-cat="{c}" data-reveal><img src="assets/img/{f}.jpg" alt="{a}" loading="lazy"><figcaption>{a}</figcaption></figure>' for c, f, a in G) + '</div></div></section>'
    body += '<div class="lb" id="lb" role="dialog" aria-label="Photo viewer"><div><img alt=""><p></p></div><button class="x" aria-label="Close">✕</button><button class="pv" aria-label="Previous">‹</button><button class="nx" aria-label="Next">›</button></div>'
    play = '<span class="play"><svg viewBox="0 0 24 24"><path d="M6 4l14 8-14 8z"/></svg></span>'
    body += f'''<section class="sec dark" id="videos" style="background-color:var(--ink)"><div class="wrap">{head("Videos", "Corporate &amp; <em>promotional videos.</em>", "Existing iNeeds videos will be embedded here, with room for new ones.")}
  <div class="videos"><div class="vid" data-reveal style="background-image:url(assets/img/store-team.jpg)"><div>{play}<b>Corporate video</b><small>To be added</small></div></div>
  <div class="vid" data-reveal style="background-image:url(assets/img/brothers-expo.jpg)"><div>{play}<b>Our journey</b><small>To be added</small></div></div>
  <div class="vid" data-reveal style="background-image:url(assets/img/staff-groups.jpg)"><div>{play}<b>Future videos</b><small>YouTube / Instagram</small></div></div></div></div></section>'''
    camps = [('c-camp', 'Eye-care awareness drives', 'Campaigns that remind families to get their eyes tested regularly — “We take care of all your eye needs.”'),
             ('c-shield', 'Go for originals', 'Our “Don’t fall for imitation” campaign helps customers spot fake and copy eyewear.'),
             ('c-eye', 'Free eye-screening camps', 'Screening camps for communities, schools and workplaces.'),
             ('c-leaf', 'Vocal for local', 'Proudly local — a coastal Karnataka business serving its own community since 1994.')]
    body += f'<section class="sec" id="csr"><div class="wrap">{head("CSR &amp; Campaigns", "Giving back to <em>our community.</em>", "Campaigns, events and awareness programmes — photos and details to be added by the iNeeds team.")}<div class="cards c4">' + ''.join(
        f'<div class="card" data-reveal>{ic(i)}<h3>{t}</h3><p>{p}</p></div>' for i, t, p in camps) + f'</div><p style="margin-top:1.6rem;font-size:.85rem;color:var(--mute)">CSR photographs and event descriptions {TBC}</p></div></section>'
    body += band(R, 'Follow iNeeds on Instagram.', 'New arrivals, offers and moments from our stores.', btn(IG, '@chaithanya_ineeds', False, True))
    page('gallery.html', 'Gallery, Videos &amp; CSR | iNeeds Opticals', 'Photos of iNeeds Opticals eye check-up camps, stores, team, founders and training, plus videos and CSR campaigns.', body, 'gallery.html')

# ================================================================ CONTACT
def contact():
    R = ''
    body = phero2(R, ['Contact Us'], 'We’re here <em>to help.</em>', 'Call, WhatsApp or visit any of our 13 stores. For a specific store, open its page for its own phone and WhatsApp.', '', btn('#book', 'Book an appointment') + btn('locations.html', 'Store locator', True))
    body += f'''<section class="sec"><div class="wrap"><div class="ccards">
  <a class="ccard" href="tel:{MAIN_TEL}" data-reveal><span class="ic">{I["phone"]}</span><small>Call</small><b>{MAIN_TEL_TXT}</b><span>Landline (Surathkal): 0824 2478977</span></a>
  <a class="ccard" href="https://wa.me/{MAIN_WA}" target="_blank" rel="noopener" data-reveal><span class="ic">{I["wa"]}</span><small>WhatsApp</small><b>Chat with us</b><span>Quick replies from our team</span></a>
  <a class="ccard" href="{GOOGLE_SURATHKAL}" target="_blank" rel="noopener" data-reveal><span class="ic">{I["pin"]}</span><small>Head store</small><b>iNeeds Surathkal</b><span>Society Building, NH-66, Near Service Bus Stop, Surathkal, Mangaluru 575014</span></a>
</div>
<div class="binfo" style="margin-top:22px"><div class="card" data-reveal style="padding:0;overflow:hidden;min-height:360px"><iframe title="iNeeds Surathkal on Google Maps" src="{STORES[0]["embed"]}" style="width:100%;height:100%;min-height:360px;border:0" loading="lazy"></iframe></div>
  <div class="card" data-reveal><h3>All our stores</h3><p style="margin-bottom:1rem">Pick a store for its address, phone, WhatsApp and directions.</p>{store_pins(R)}</div></div>
</div></section>'''
    body += book_form(R)
    page('contact.html', 'Contact iNeeds Opticals — Call, WhatsApp or Visit a Store', 'Contact iNeeds Opticals: call +91 80954 28199, WhatsApp, or visit one of 13 stores across Mangaluru and Udupi.', body, 'contact.html')

# ================================================================ BRANCH TEMPLATE
# Certificates: the Ray-Ban one is for every store. The others belong to one store only (key = slug).
CERT_ALL = [('cert-rayban', 'cert-rb', 'Ray-Ban Certified Store certificate, EssilorLuxottica', 'Ray-Ban Certified Store', 'Certified by EssilorLuxottica, the makers of Ray-Ban. Every Ray-Ban you buy here is genuine.')]
ZEISS = ('cert-zeiss-full', 'cert-zs', 'ZEISS Vision Partner certificate for Chaithanya I Needs, Surathkal', 'ZEISS Vision Partner')
CERT_STORE = {
    'surathkal': [ZEISS + ('Our Surathkal store is a certified partner for ZEISS precision lenses.',),
                  ('cert-testimonial', 'cert-ts', 'Testimonial certificate from Dr. Priya, ALC: I Need Opticals provides excellent-quality eyewear with superb service', 'Testimonial', 'From Dr. Priya, Subsidy Loan Consultant, ALC.')],
    'manipal': [   # iNeeds Trendz; three upright ones first, then three wide ones
        ('cert-essilor-appreciation', '', 'Essilor Certificate of Appreciation to I Needs Trendz for the Eyezen category, 2025', 'Essilor Certificate of Appreciation', 'For being a pioneer in building the Eyezen category in 2025.'),
        ('cert-essilor-letter', '', 'Essilor Experts Program welcome letter to Gajanana Nayak, I Needs Trendz', 'Essilor Experts Program', 'Welcome letter from Essilor to Gajanana Nayak of iNeeds Trendz.'),
        # the certificate ran June 2024 to May 2026: keep the years in the caption until a renewed one arrives
        ('cert-essilor-excellence', 'wide', 'Essilor Certificate of Excellence naming I Needs Trendz an Essilor Expert', 'Essilor Certificate of Excellence', 'iNeeds Trendz was certified as an Essilor Expert for 2024 to 2026.'),
        ('cert-vision-academy', 'wide', 'International Vision Academy certificate for Gajanana Nayak, Singapore, June 2015', 'International Vision Academy', 'Gajanana Nayak completed “Focus in on your Lens Business” in Singapore, 2015.'),
        ('cert-bausch-lomb', 'wide', 'Bausch + Lomb Elite Members 2014 certificate for I Needs Opticals', 'Bausch + Lomb Elite Member', 'Recognised as a Privileged Retailer of contact lenses and lens care in 2014.')],
    # the certificate itself is issued to Surathkal, so the caption says so
    'kundapura': [ZEISS + ('iNeeds is a ZEISS Vision Partner. Certificate issued to our Surathkal store.',)]}

def certs(R, s):
    items = CERT_ALL + CERT_STORE.get(s['slug'], [])
    fig = lambda f, c, alt: f'<div class="cert-ph {c}"><img src="{R}assets/img/{f}.webp" alt="{alt}" loading="lazy"></div>'
    if len(items) == 1:
        f, c, alt, t, p = items[0]
        return f'''<section class="sec" id="certifications"><div class="wrap cert-one">
  <div data-reveal>{fig(f, c, alt)}</div>
  <div><span class="eyebrow">Certifications</span><h2 class="h2" data-split>{t.replace("Certified Store", "<em>Certified Store.</em>")}</h2><p class="lead" data-reveal>{p}</p></div>
</div></section>'''
    cards = ''.join(f'<figure class="cert" data-reveal>{fig(f, c, alt)}<figcaption><h3>{t}</h3><p>{p}</p></figcaption></figure>' for f, c, alt, t, p in items)
    return f'<section class="sec" id="certifications"><div class="wrap">{head("Certifications", "Certified and <em>trusted.</em>", "Partnerships and recognition from names you know.")}<div class="certs c{len(items)}">{cards}</div></div></section>'

def branch(s):
    R = '../../'
    others = ''.join(f'<a class="pin" href="{R}stores/{o["slug"]}/">{I["pin"]}{o["name"]}</a>' for o in STORES if o['slug'] != s['slug'])
    addr = esc(s['address']) if s['address'] else f'{s["area"]} {TBC}'
    facts = [f'{I["pin-o"]}{s["area"]}', f'{I["clock-o"]}{s["hours"] or "Timings to be confirmed"}']
    if s['rating']: facts.append(f'{I["star-o"]}{s["rating"]} ★ · {s["reviews"]} Google reviews')
    if s['since']: facts.append(f'{I["star-o"]}Since {s["since"]}')
    wa = s['wa'] or MAIN_WA
    mapframe = f'<iframe title="iNeeds {s["name"]} on Google Maps" src="{s["embed"]}" loading="lazy"></iframe>'
    if s['slug'] == 'surathkal':
        art = f'<div class="ph2-img ph2-store"><img src="{R}assets/img/store-front.webp" alt="iNeeds Multi Brand Optical Store and Eye Clinic, Surathkal" style="object-position:30% 62%" fetchpriority="high"></div>'
    else:
        art = f'<div class="ph2-img ph2-map">{mapframe}</div>'
    body = phero2(R, [f'<a href="{R}locations.html">Locations</a>', f'iNeeds {s["name"]}'], f'iNeeds Opticals <em>{s["name"]}</em>',
                 (s['note'] + ' ' if s['note'] else '') + f'Comprehensive eye testing, authorised brands and expert guidance at our {s["name"]} store, part of the 13-store iNeeds family.',
                 '', f'<a class="btn" href="tel:{s["phone"]}">Call {s["phone_txt"]}</a><a class="btn btn-line" href="https://wa.me/{wa}" target="_blank" rel="noopener">WhatsApp</a><a class="btn btn-line" href="{s["dir"]}" target="_blank" rel="noopener">Directions</a>',
                 extra='<div class="facts">' + ''.join(f'<span>{f}</span>' for f in facts) + '</div>', art=art)
    if s['slug'] == 'surathkal':
        body += f'<section class="sec" style="padding-bottom:0"><div class="wrap"><div class="card bmap" data-reveal>{mapframe}</div></div></section>'
    services = [('c-eye', 'Eye testing', 'Comprehensive eye tests by trained optometrists.'), ('c-rx', 'Eyeglasses', 'Frames and prescription lenses for every age.'),
                ('c-sun', 'Rx Sunglasses &amp; sunglasses', 'Sunglasses with your power, or without power.'), ('c-trans', 'Transition glasses', 'Clear indoors, dark in the sun.'), ('c-contact', 'Contact lenses', 'Prescription and coloured lenses.'),
                ('c-myopia', 'Myopia control', 'Lenses that help slow myopia in children.'), ('c-heart', 'After-sales care', 'Adjustments, repairs and guidance.')]
    if s['clinic']: services.insert(1, ('c-hosp', 'Eye clinic', s['clinic_txt']))
    team = (f'<figure class="media-r" style="aspect-ratio:16/10" data-reveal><img src="{R}assets/img/store-team.jpg" alt="The iNeeds {s["name"]} team" loading="lazy"></figure>' if s['slug'] == 'surathkal'
            else f'<div class="ghost" data-reveal><div><svg viewBox="0 0 32 32"><circle cx="16" cy="11" r="5"/><path d="M6 27c0-5.5 4.5-10 10-10s10 4.5 10 10"/></svg><b>Store photos &amp; team</b>Photos of the {s["name"]} store and team will be added here.</div></div>')
    body += f'''<section class="sec"><div class="wrap binfo">
  <div class="card" data-reveal><span class="eyebrow">Store details</span><h3 style="margin:.8rem 0 1.4rem;font-size:1.8rem">iNeeds {s["name"]}</h3>
    <dl><dt>Address</dt><dd>{addr}</dd><dt>Phone</dt><dd><a href="tel:{s["phone"]}">{s["phone_txt"]}</a>{f" · {s['landline']}" if s['landline'] else ''}</dd>
    <dt>WhatsApp</dt><dd><a href="https://wa.me/{wa}" target="_blank" rel="noopener">Chat with this store</a>{'' if s['wa'] else ' <small style="color:var(--mute)">(main line until the store number is added)</small>'}</dd>
    <dt>Timings</dt><dd>{s["hours"] or TBC}</dd><dt>Maps</dt><dd><a href="{s["maps"]}" target="_blank" rel="noopener">Open in Google Maps ↗</a></dd></dl></div>
  <div>{team}</div>
</div></section>
<section class="sec soft"><div class="wrap">{head("At this store", f"Everything for your eyes in <em>{s['name']}.</em>")}<div class="cards">''' + ''.join(f'<div class="card" data-reveal>{ic(i)}<h3>{t}</h3><p>{p}</p></div>' for i, t, p in services) + f'''</div></div></section>
<section class="sec"><div class="wrap">{head("Authorised brands", "Only <em>originals.</em>", "Frames, sunglasses and lenses from authorised brands — available across iNeeds stores.")}{lens_logos(R)}</div></section>'''
    body += certs(R, s)
    body += book_form(R, s, f'Book at iNeeds {s["name"]}', f'Visit us in <em>{s["name"]}.</em>')
    body += f'<section class="sec" style="padding-top:0"><div class="wrap"><span class="eyebrow">Other iNeeds stores</span><h2 class="h2" style="font-size:clamp(1.8rem,3vw,2.6rem)">Visit another <em>branch.</em></h2><div class="others" style="margin-top:1.4rem">{others}</div><p style="margin-top:1.6rem">{btn(R + "index.html", "Back to Home", True)}</p></div></section>'
    page(f'stores/{s["slug"]}/index.html', f'iNeeds Opticals {s["name"]} | Optical Store &amp; Eye Test',
         f'iNeeds Opticals {s["name"]}: eye testing, eyeglasses, sunglasses and contact lenses in {s["area"]}. Call {s["phone_txt"]}, WhatsApp or get directions.', body, 'locations.html', store=s)

# ================================================================ build
if __name__ == '__main__':
    pub = [{k: s[k] for k in ('slug', 'name', 'area', 'region', 'address', 'phone', 'phone_txt', 'wa', 'lat', 'lng', 'exact', 'dir', 'maps', 'hours')} | {'url': f"/stores/{s['slug']}/"} for s in STORES]
    open('assets/stores.js', 'w', encoding='utf-8').write('/* generated by build.py — edit STORES there */\nwindow.INEEDS = ' + json.dumps({'main': MAIN_WA, 'stores': pub}, ensure_ascii=False, indent=1) + ';\n')
    home(); about(); why(); products(); myopia(); locations(); doctors(); corporate(); gallery(); contact()
    for s in STORES: branch(s)
    # sitemap
    urls = ['', 'about.html', 'why-ineeds.html', 'products.html', 'myopia-control.html', 'locations.html', 'doctors.html', 'corporate.html', 'gallery.html', 'contact.html'] + [f"stores/{x['slug']}/" for x in STORES]
    import datetime
    today = datetime.date.today().isoformat()
    pr = lambda u: '1.0' if u == '' else '0.9' if u in ('locations.html', 'products.html') else '0.8' if u.startswith('stores/') else '0.7'
    open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}/{u}</loc><lastmod>{today}</lastmod><priority>{pr(u)}</priority></url>\n' for u in urls) + '</urlset>\n')
    CLOSED = ['moodabidri']   # removed stores: old addresses go to the Locations page
    red = []
    for c in CLOSED:
        for src in (f"/stores/{c}", f"/stores/{c}/", f"/stores/{c}/:rest+"):
            red.append({"source": src, "destination": f"{SITE}/locations.html", "permanent": False})
    open('vercel.json', 'w').write(json.dumps({"redirects": red}, indent=1))
    # Old branch website: only forwards its links to the store pages here
    open('branches/index.html', 'w', encoding='utf-8').write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="robots" content="noindex"><title>iNeeds Opticals branches</title>
<meta http-equiv="refresh" content="0;url={SITE}/locations.html"><link rel="canonical" href="{SITE}/locations.html"></head>
<body><p><a href="{SITE}/locations.html">See all iNeeds stores</a></p><script>location.replace("{SITE}/locations.html")</script></body></html>
''')
    old = []
    for x in STORES:
        for src in (f"/{x['slug']}", f"/{x['slug']}/", f"/{x['slug']}/:rest+"):
            old.append({"source": src, "destination": store_url(x['slug']), "permanent": True})
    for c in CLOSED:
        for src in (f"/{c}", f"/{c}/", f"/{c}/:rest+"):
            old.append({"source": src, "destination": f"{SITE}/locations.html", "permanent": False})
    old.append({"source": "/", "destination": f"{SITE}/locations.html", "permanent": True})
    open('branches/vercel.json', 'w').write(json.dumps({"redirects": old}, indent=1))
    open('branches/.vercelignore', 'w').write('.vercel\n.env*\n.gitignore\n')
    open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    print('done')
