from typing import Any
import requests
import warnings
warnings.simplefilter('always')
warnings.formatwarning = lambda message, category, filename, lineno, line=None: (f"{category.__name__} : {message}\n\n")
import os

## LA FONCTION "API"
def api_correspondance(listcorr:Any,cxd:int,cy:int):
    """
    
    """
    # listcorr est un Element[str] mais j'arrive pas à faire du typing dessus...
    BUILD = ""
    dx = 0
    for item in listcorr:
        B = one_file(item.text,cxd+dx,cy)
        dx+=30 if item.get('short')=='true' else 40
        BUILD = BUILD+B
    return BUILD
##fin

def one_file(line,cxd:int,cy:int):
    """
    ATTENTION !
    On considère le nom du fichier sur l'IDFMwiki de la forme Fichier:logoXXXX.png
    où XXXX est le nom/numéro de la ligne (et XXXX = line)

    S'occupe de construire la partie du SVG propre aux correspondances

    RAPPEL !
    Si un problème a lieu, une erreur n'est pas levée, le code continue normalement
    Seul un warning est présenté.    
    """
    # Fast checking
    if line is None:
        return ""

    # Premier essai : le fichier est-il dans le cache ?
    if lookcache(line):
        pass # OK: fichier dans le cache

    # Second essai : téléchargement du fichier depuis l'IDFMwiki
    else:
        target_url = search_file(line)
        if target_url is None:
            warnings.warn("WARNING : Some correspondances are missing !",UserWarning)
            return ""
        else:
            if not(download_file(target_url)):
                warnings.warn("WARNING : Some correspondances are missing !",UserWarning)
                return ""

    # Le logo a été trouvé
    LOGO = f"cache/logo{line}.png"
    return f'<image x="{cxd-10}" y="{cy+10}" href="{LOGO}" width="40" height="18"/>\n'

####

def search_file(target:str)-> str|None:
    """
    Effectue une requête HTTP pour découvrir le nom du fichier du logo hébergé sur l'IDFMwiki

    On considère le nom du fichier de la forme Fichier:logoXXXX.png où XXXX est le nom/numéro de la ligne (et XXXX = target)
    """
    TARGET = f"https://idfmwiki.miraheze.org/wiki/Fichier:logo{target}.png"

    try:
        resp = requests.get(TARGET,headers={"User-Agent":"curl/8.23.0"})
        rawcontent = resp.content.decode("utf-8")
        pieces = rawcontent.split('<meta property="og:image')

        # Recherche du lien
        rawlink = None
        for elem in pieces:
            if 'content="https://static.wikitide.net/' in elem:
                rawlink = elem
                break
        if rawlink is None:
            raise Exception
        
        # à ce stade rawlink contient un truc du style 'content="https://static.wikitide.net/idfmwikiwiki/2/24/logo6414.png">\n'
        reallink = rawlink[len('  content="'):]
        reallink = reallink[:-3] # retire ce truc : ">\n

        if 'NoBG_logo_wiki.png' in reallink:
            warnings.warn(f"Not found logo for line {target} : make sure you correctly spelled your target.",ResourceWarning)
            return None
        else:
            return reallink
    except:
        warnings.warn(f"Request issue for line {target} : Something wrong happened while looking for the file name.",ResourceWarning)
        return None

def download_file(url:str):
    """
    Télécharge une image (en l'occurrence un logo) dans le dossier cache/
    url est une URL bien construite
    Renvoie True si le téléchargement s'est bien effectué
    """
    try:
        img_data = requests.get(url,headers={"User-Agent":"curl/8.23.0"},stream=True,timeout=15).content
        filename = url.split(':')[-1].split('/')[-1]
        with open(f"cache/{filename}",'wb') as file:
            file.write(img_data)
        return True
    except Exception as err:
        warnings.warn(f"Download issue : The request for {url} ends with an issue. No logo download then.\n{" ".join(err.args)}",
                      ImportWarning)
        return False

def lookcache(target:str)-> bool:
    """
    Cherche si le fichier du logo est déjà présent dans le cache (pour éviter les imports multiples du même fichier)
    et renvoie True si c'est le cas

    On considère le nom du fichier de la forme logoXXXX.png où XXXX est le nom/numéro de la ligne (et XXXX = target)
    """
    return os.path.isfile(os.path.join("cache",f"logo{target}.png"))

def trashcache()-> bool:
    """
    Vide le contenu du dossier cache/ après une exécution
    Renvoie True si le vidage a été correctement effectué
    """
    try:
        for file in os.listdir("cache"):
            path = os.path.join("cache",file)
            if os.path.isfile(path):
                os.remove(path)
        return True
    except:
        warnings.warn("Empty cache issue : Some cached files could not be deleted.",UserWarning)
        return False