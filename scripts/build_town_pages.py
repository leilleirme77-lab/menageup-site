"""Build individually reviewed town pages and their local directory. Never publishes.

Editorial text: content/local-town-pages.json. Geographic selection: official
all commune centres within 20 km (straight line), without a population cutoff. The radius is
an editorial selection, not a promise about travel time or a branch location.
"""
from datetime import date
from pathlib import Path
import json
import os
import re
import xml.etree.ElementTree as ET
from urllib.parse import urlencode, quote

from build_guides import document, breadcrumbs, esc, image_tag
from seo_shared import with_sector_navigation
from harmonize_site import harmonize, home_networks
from select_towns import distance_km

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'https://menageup.fr'
HUB = '/nettoyage-autour-tournan/'
TODAY = date.fromisoformat(os.environ.get('MENAGEUP_CONTENT_DATE', date.today().isoformat())).isoformat()
VISUALS = {
    'commerce': ('assets/images/commerce-boutique-menageup-tenue.webp', 'Illustration de l’entretien d’un espace de vente'),
    'bureau': ('assets/images/commerce-boutique-menageup-tenue.webp', 'Illustration de nettoyage de locaux professionnels'),
    'copro': ('assets/images/nettoyage-copropriete-escalier-optimise.webp', 'Illustration de l’entretien d’un escalier de copropriété'),
    'logement': ('assets/images/menage-domicile-cuisine-optimise.webp', 'Illustration du ménage dans une cuisine'),
    'vitres': ('assets/images/vitres-professionnelles-menageup-tenue.webp', 'Illustration du nettoyage de surfaces vitrées'),
    'chantier': ('assets/images/grand-nettoyage-menageup-tenue.webp', 'Illustration d’une remise en propreté intérieure'),
    'debarras': ('assets/realisations/debarras-exterieur/apres.webp', 'Passage extérieur dégagé par MénageUp à Pontault-Combault'),
}
THEMES = {'commerce':'Commerces et vitrines','bureau':'Bureaux et locaux professionnels','copro':'Parties communes','logement':'Maisons et appartements','vitres':'Vitres et entretien intérieur','chantier':'Après travaux et emménagement','debarras':'Débarras et remise en propreté'}


def load():
    data = json.loads((ROOT/'content/local-town-pages.json').read_text(encoding='utf-8'))
    geo = json.loads((ROOT/'content/ciblage-tournan-20km.json').read_text(encoding='utf-8'))
    communes = {c['code']:c for c in geo['communes']}
    assert len(data) == len({p['slug'] for p in data})
    assert {p['code'] for p in data} == set(communes), 'Every selected commune must have its reviewed page'
    for p in data:
        assert re.fullmatch('[a-z0-9-]+',p['slug'])
        c = communes[p['code']]
        assert c['distance_km'] <= 20
        p.update(city=c['nom'], postal=c['codesPostaux'][0], postals=c['codesPostaux'], distance=c['distance_km'], department=c['code'][:2], population=c.get('population',0), coordinates=c['centre']['coordinates'])
        p['path']='/nettoyage-'+p['slug']+'/'
        p['title']='Nettoyage à '+p['city']+' ('+p['postal']+') | MénageUp'
        p['description']=f"Nettoyage à {p['city']} : {THEMES[p['theme']].lower()}. Préparez votre intervention avec MénageUp : tâches, accès et devis personnalisé."
        p['cta']='/?'+urlencode({'ville':p['city'],'source':p['path']})+'#devis'
        for _,_,link in p['details']:
            assert (ROOT/link.strip('/')/'index.html').is_file(), link
    return sorted(data, key=lambda p:p['distance'])


def nearby_pages(p, pages):
    return sorted((x for x in pages if x['code']!=p['code']), key=lambda x:distance_km(p['coordinates'],x['coordinates']))[:3]


def proof(p):
    if p['proof']=='pontault':
        city='Pontault-Combault'
        title='Un passage extérieur dégagé, en images.'
        text='Les encombrants ont été enlevés pour libérer cet accès à Pontault-Combault. Ces vues montrent le débarras réalisé ; elles ne présentent pas une rénovation du revêtement.'
        before,after='assets/realisations/debarras-exterieur/avant.webp','assets/realisations/debarras-exterieur/apres.webp'
        link='/realisations/debarras-exterieur-pontault-combault-77340/'
    else:
        city='Châtres'
        title='Un intérieur remis en propreté, avec le mobilier conservé.'
        text='Cette habitation à Châtres était restée inhabitée pendant six ans. Le grand nettoyage et la remise en ordre sont présentés dans notre dossier, avec les vues du séjour et de la cuisine.'
        before,after='assets/realisations/chatres-77610/cuisine-buffet-avant.webp','assets/realisations/chatres-77610/cuisine-apres.webp'
        link='/realisations/grand-nettoyage-chatres-77610/'
    pair=''.join(f'<figure>{image_tag(file, label+" notre intervention à "+city,"(max-width:700px) calc(100vw - 40px), 540px")}<figcaption><b>{label}</b> · {esc(city)}</figcaption></figure>' for file,label in [(before,'Avant'),(after,'Après')])
    return f'<section class="town-proof town-band"><div class="wrap town-section"><p class="eyebrow">Une réalisation MénageUp · {esc(city)}</p><h2>{esc(title)}</h2><p class="town-lead">{esc(text)}</p><div class="town-pair">{pair}</div><a class="town-text-link" href="{link}">Voir cette réalisation et son contexte ↗</a></div></section>'


def final_page(title,description,path,img,alt,crumbs,body,cta):
    html=with_sector_navigation(document(title,description,path,img,alt,crumbs,body,cta),path)
    html=html.replace(' aria-current="location"','').replace('</head>','<link rel="stylesheet" href="/assets/towns.css"><script defer src="/assets/towns.js"></script></head>')
    html=harmonize(html,path,home_networks())
    # Preserve the selected town in the shared header's quote button too.
    header_url='/?source='+quote(path,safe='')+'#devis'
    html=html.replace('href="'+esc(header_url)+'"','href="'+esc(cta)+'"')
    return html


def town_page(p,pages):
    city,cta,path=p['city'],p['cta'],p['path']
    img,alt=VISUALS[p['theme']]
    cards=''.join(f'<article class="town-need"><span class="town-number" aria-hidden="true">0{i+1}</span><h3>{esc(title)}</h3><p>{esc(text)}</p><a href="{link}">Détail de la prestation ↗</a></article>' for i,(title,text,link) in enumerate(p['details']))
    checklist=''.join('<li>'+esc(item)+'</li>' for item in p['checklist'])
    links=''.join(f'<a href="{x["path"]}">{esc(x["city"])}</a>' for x in nearby_pages(p,pages))
    review=''
    extra_link = '<p class="town-other">Pour vos espaces de travail, consultez aussi notre page dédiée au <a href="/nettoyage-bureaux-torcy/">nettoyage de bureaux à Torcy</a>.</p>' if p['code']=='77468' else ''
    if p['code']=='77350':
        r=next(r for r in json.loads((ROOT/'content/google-reviews.json').read_text(encoding='utf-8'))['reviews'] if r['id']=='loane-pais')
        review=f'<aside class="town-review"><p class="eyebrow">Un retour qui mentionne Ozoir</p><blockquote>{esc(r["text"])}</blockquote><p><b>{esc(r["author"])}</b> · Avis Google</p><a href="https://share.google/d4WL0FlPcgTL4Hdfk" target="_blank" rel="noopener noreferrer">Consulter la source ↗</a></aside>'
    # Different editorial emphasis and order, within the same brand system.
    image=image_tag(img,alt,'(max-width:850px) calc(100vw - 40px), 550px',True)
    caption='Réalisation MénageUp · Pontault-Combault (77340)' if p['theme']=='debarras' else alt+'.'
    crumbs=[('Accueil','/'),('Autour de Tournan',HUB),(city,path)]
    body=breadcrumbs(crumbs)+f'''<main id="contenu" class="town-page town--{p['theme']}">
<section class="wrap town-hero"><div class="town-hero-copy"><p class="eyebrow">{esc(city)} · {p['postal']}</p><h1>Nettoyage à {esc(city)}.</h1><p class="town-promise">{esc(p['headline'])}</p><p class="town-intro">{esc(p['intro'])}</p><div class="town-actions"><a class="btn" href="{esc(cta)}">Décrire mon besoin ↗</a><a href="#prestations">Explorer les prestations ↓</a></div></div><figure>{image}<figcaption>{esc(caption)}</figcaption></figure></section>
<section class="town-band"><div class="wrap town-context"><div><p class="eyebrow">Préparer votre intervention</p><h2>{esc(p['focus'])}</h2></div><div><p>{esc(p['context'])}</p><a class="town-source" href="{esc(p['source'])}">{'Voir notre dossier photo' if p['source'].startswith('/') else 'Le repère local : consulter la source'} ↗</a></div></div></section>
<section class="wrap town-section" id="prestations"><p class="eyebrow">Selon votre besoin</p><h2>{esc(THEMES[p['theme']])} à {esc(city)}.</h2><div class="town-needs">{cards}</div>{extra_link}<p class="town-other">Une autre demande à {esc(city)} ? <a href="/#services">Découvrez l’ensemble de nos prestations</a> ou décrivez-la dans votre demande de devis.</p></section>
{review}
{proof(p)}
<section class="wrap town-section town-prepare"><div><p class="eyebrow">Pour un devis précis</p><h2>Trois informations qui font avancer votre demande.</h2><p>Ajoutez des photos d’ensemble et des détails à traiter. Nous clarifions avec vous le périmètre, les conditions d’accès et la date avant de confirmer l’intervention.</p><ul>{checklist}</ul><a class="btn" href="{esc(cta)}">Préparer mon devis à {esc(city)} ↗</a></div><aside class="town-note"><span aria-hidden="true">↗</span><h3>Un contact jusqu’au bilan.</h3><p>Vous savez quelles tâches sont prévues. Si un point découvert sur place change le travail convenu, nous en parlons avec vous.</p><p>Après le passage, nous faisons le point sur le résultat et les photos de l’intervention.</p><a href="tel:+33648304965">06 48 30 49 65</a></aside></section>
<section class="wrap town-section town-questions"><p class="eyebrow">Votre question pratique</p><h2>{esc(p['question'])}</h2><p>{esc(p['answer'])}</p><details><summary>Comment confirmer une intervention à {esc(city)} ?</summary><p>Votre demande précise le lieu, les tâches et vos disponibilités. Nous convenons ensuite du devis et du créneau. Le siège de MénageUp est à La Houssaye-en-Brie ; cette page présente notre offre d’intervention à {esc(city)}.</p></details></section>
<section class="town-band"><nav class="wrap town-section town-related" aria-label="Autres secteurs"><h2>Votre projet se situe ailleurs ?</h2><div>{links}<a href="{HUB}">Toutes les villes autour de Tournan ↗</a></div></nav></section>
</main>'''
    if p.get('compact'):
        # A focused practical page: do not repeat the same answer in a card and FAQ.
        extra_cards=''.join(f'<a href="{link}"><strong>{esc(title)}</strong><span>{esc(text)}</span><b>Voir la prestation ↗</b></a>' for title,text,link in p['details'][1:])
        context_source='Voir notre dossier photo' if p['source'].startswith('/realisations/') else 'Consulter le repère local'
        body=breadcrumbs(crumbs)+f'''<main id="contenu" class="town-page town--{p['theme']}">
<section class="wrap town-hero"><div class="town-hero-copy"><p class="eyebrow">{esc(city)} · {p['postal']}</p><h1>Nettoyage à {esc(city)}.</h1><p class="town-promise">{esc(p['headline'])}</p><p class="town-intro">{esc(p['intro'])}</p><div class="town-actions"><a class="btn" href="{esc(cta)}">Décrire mon besoin ↗</a><a href="#prestations">Préparer le passage ↓</a></div></div><figure>{image}<figcaption>{esc(caption)}</figcaption></figure></section>
<section class="town-band" id="prestations"><div class="wrap town-practical"><article><p class="eyebrow">{esc(p['focus'])}</p><h2>{esc(p['question'])}</h2><p>{esc(p['answer'])}</p><a class="town-text-link" href="{p['details'][0][2]}">Les tâches de cette prestation ↗</a></article><aside><h3>Pour préparer votre devis</h3><ul>{checklist}</ul><p>Ajoutez des photos d’ensemble et des détails à traiter. Le périmètre et le créneau se confirment avec vous.</p><a class="btn" href="{esc(cta)}">Mon projet à {esc(city)} ↗</a></aside></div></section>
<section class="wrap town-section town-local-context"><p class="eyebrow">Votre lieu d’intervention</p><h2>Organiser votre passage à {esc(city)}.</h2><p>{esc(p['context'])}</p><a class="town-source" href="{esc(p['source'])}">{context_source} ↗</a><div class="town-complements">{extra_cards}</div><p class="town-other">Une autre prestation à {esc(city)} ? <a href="/#services">Découvrez tous nos services</a> : logement, locaux professionnels, copropriété, vitres, après-travaux et débarras.</p></section>
{proof(p)}
<section class="wrap town-section town-related"><p class="eyebrow">Le même contact dans votre secteur</p><h2>Votre projet se situe ailleurs ?</h2><div>{links}<a href="{HUB}">Toutes les communes autour de Tournan ↗</a></div><p class="town-other">MénageUp intervient sur rendez-vous. Notre siège est à La Houssaye-en-Brie ; cette page présente notre offre pour {esc(city)}.</p></section></main>'''
    return final_page(p['title'],p['description'],path,img,alt,crumbs,body,cta)


def hub_page(pages):
    # Keep priority towns first, then all remaining communes by proximity.
    ordered=sorted(pages,key=lambda p:(p['population']<=10000,p['distance']))
    cards=''.join(f'<li data-town-card data-department="{p["department"]}" data-search="{esc(p["city"]+" "+" ".join(p["postals"]))}"><a href="{p["path"]}"><small>{p["postal"]} · {esc(THEMES[p["theme"]])}</small><h3>{esc(p["city"])}</h3><p>{esc(p["headline"])}</p><span>Préparer mon intervention ↗</span></a></li>' for p in ordered)
    img='assets/realisations/chatres-77610/sejour-apres.webp'
    body=breadcrumbs([('Accueil','/'),('Autour de Tournan',HUB)])+f'''<main id="contenu" class="town-directory"><section class="wrap town-hero"><div><p class="eyebrow">Tournan et ses environs · 77, 94, 93</p><h1>Votre ville.<br>Votre besoin de nettoyage.</h1><p class="town-intro">Un commerce à entretenir, une maison à remettre en propreté, un immeuble à suivre : retrouvez les informations utiles à votre projet près de Tournan-en-Brie.</p><p>Choisissez votre commune pour découvrir les prestations, les points à préparer et des réalisations MénageUp.</p><div class="town-actions"><a class="btn" href="/nettoyage-tournan-en-brie/">Mon projet à Tournan ↗</a></div></div><figure>{image_tag(img,'Séjour après notre grand nettoyage à Châtres, près de Tournan','(max-width:850px) calc(100vw - 40px), 550px',True)}<figcaption>Réalisation MénageUp · Châtres (77610)</figcaption></figure></section>
<section class="wrap town-section" aria-labelledby="town-list-title"><p class="eyebrow">Trouver votre secteur</p><h2 id="town-list-title">Autour de Tournan-en-Brie.</h2><p class="town-lead">Retrouvez les informations utiles dans votre commune : tâches à prévoir, accès à organiser et exemples de réalisations. Votre ville n’apparaît pas ? Vous pouvez nous transmettre directement votre demande.</p><div class="town-filters" data-town-filters hidden><label for="town-search">Ville ou code postal<input id="town-search" type="search" placeholder="Ex. Ozoir ou 77330" autocomplete="off"></label><div role="group" aria-label="Filtrer par département"><button type="button" data-town-filter="all" aria-pressed="true">Toutes</button><button type="button" data-town-filter="77" aria-pressed="false">Seine-et-Marne</button><button type="button" data-town-filter="94" aria-pressed="false">Val-de-Marne</button><button type="button" data-town-filter="93" aria-pressed="false">Seine-Saint-Denis</button></div><p data-town-status role="status" aria-live="polite">{len(pages)} communes</p></div><ul class="town-directory-grid">{cards}</ul><p data-town-empty hidden>Aucune ville ne correspond à cette recherche. <a href="/?source=%2Fnettoyage-autour-tournan%2F#devis">Indiquez-nous directement votre commune.</a></p><details class="town-method"><summary>Les repères de cette zone</summary><p>Les communes présentées se situent dans un rayon de 20 km à vol d’oiseau entre les centres des communes, autour de Tournan-en-Brie. Repères vérifiés le 2 décembre 2026 à partir de l’<a href="https://geo.api.gouv.fr/decoupage-administratif/communes">API officielle des communes</a>. Cette distance n’est pas un temps de trajet. Le créneau et les modalités se confirment lors de votre demande.</p></details></section>
<section class="town-band"><div class="wrap town-section"><h2>Une commune plus petite ? Le même interlocuteur.</h2><p>Tournan-en-Brie, Gretz-Armainvilliers, Presles-en-Brie, Châtres ou La Houssaye-en-Brie : vous pouvez nous transmettre votre besoin sans attendre une page dédiée.</p><div class="town-actions"><a class="btn" href="/?source=%2Fnettoyage-autour-tournan%2F#devis">Décrire mon projet ↗</a><a href="/zones-intervention-seine-et-marne-77/">Tous nos secteurs en Seine-et-Marne</a></div></div></section></main>'''
    body=body.replace('Tournan et ses environs · 77, 94, 93','Tournan et ses environs · 77, 94, 93, 91')
    body=body.replace('Votre ville n’apparaît pas ? Vous pouvez nous transmettre directement votre demande.',f'{len(pages)} communes disposent de leur page. Cherchez votre ville ou son code postal pour trouver les informations et préparer votre demande.')
    body=body.replace('<button type="button" data-town-filter="93" aria-pressed="false">Seine-Saint-Denis</button>','<button type="button" data-town-filter="93" aria-pressed="false">Seine-Saint-Denis</button><button type="button" data-town-filter="91" aria-pressed="false">Essonne</button>')
    body=body.replace('</ul><p data-town-empty','</ul><button class="town-load-more" type="button" data-town-more hidden>Voir davantage de communes</button><p data-town-empty')
    body=body.replace('<h2>Une commune plus petite ? Le même interlocuteur.</h2><p>Tournan-en-Brie, Gretz-Armainvilliers, Presles-en-Brie, Châtres ou La Houssaye-en-Brie : vous pouvez nous transmettre votre besoin sans attendre une page dédiée.</p>','<h2>Un projet au-delà de ce secteur ?</h2><p>Vous pouvez aussi nous transmettre une demande dans une autre commune de Seine-et-Marne. Les tâches, les accès et le planning sont étudiés avant de confirmer l’intervention.</p>')
    return final_page('Nettoyage autour de Tournan-en-Brie : trouvez votre ville | MénageUp','Nettoyage, entretien de locaux et débarras autour de Tournan-en-Brie. Retrouvez votre commune et préparez une intervention adaptée avec MénageUp.',HUB,img,'Grand nettoyage MénageUp à Châtres',[('Accueil','/'),('Autour de Tournan',HUB)],body,'/?source=%2Fnettoyage-autour-tournan%2F#devis')


def main():
    pages=load()
    # Tournan keeps its comprehensive existing page, owned by build_local_pages.py.
    outputs={p['path']:(town_page(p,pages),VISUALS[p['theme']][0]) for p in pages if p['code']!='77470'}
    outputs[HUB]=(hub_page(pages),'assets/realisations/chatres-77610/sejour-apres.webp')
    ns='http://www.sitemaps.org/schemas/sitemap/0.9'
    ins='http://www.google.com/schemas/sitemap-image/1.1'
    ET.register_namespace('',ns); ET.register_namespace('image',ins)
    tree=ET.parse(ROOT/'sitemap.xml'); root=tree.getroot(); changed=[]
    for path,(html,img) in outputs.items():
        target=ROOT/path.strip('/')/'index.html'
        if target.is_file() and target.read_text(encoding='utf-8')==html: continue
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(html,encoding='utf-8',newline='\n'); changed.append(path)
        url=DOMAIN+path
        node=next((x for x in root if x.findtext('{'+ns+'}loc')==url),None)
        if node is None:
            node=ET.SubElement(root,'{'+ns+'}url'); ET.SubElement(node,'{'+ns+'}loc').text=url
        modified=node.find('{'+ns+'}lastmod')
        if modified is None: modified=ET.SubElement(node,'{'+ns+'}lastmod')
        modified.text=TODAY
        for old in node.findall('{'+ins+'}image'): node.remove(old)
        image=ET.SubElement(node,'{'+ins+'}image'); ET.SubElement(image,'{'+ins+'}loc').text=DOMAIN+'/'+img
    if changed:
        ET.indent(tree,space='  '); tree.write(ROOT/'sitemap.xml',encoding='UTF-8',xml_declaration=True)
    print(json.dumps({'pages':len(outputs),'changed':len(changed),'published':False}))


if __name__=='__main__': main()
