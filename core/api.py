import requests
import warnings

def search_file(target:str)-> str|None:
    """
    Effectue une requête HTTP pour découvrir le nom du fichier du logo hébergé sur
    l'IDFMwiki

    On considère le nom du fichier de la forme Fichier:logoXXXX.png où XXXX est le nom/numéro de la ligne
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

        if '<p>Aucun fichier de ce nom n’existe.\n</p>' in reallink:
            warnings.warn(f"Not found logo for line {target} : make sure you correctly spelled your target.",ResourceWarning)
            return None
        else:
            return reallink
    except:
        warnings.warn(f"Request issue for line {target} : Something wrong happened while looking for the file name.",ResourceWarning)
        return None