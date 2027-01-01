"""Generate the public portfolio feed from the owner's Instagram Login API."""
import json, os, re, urllib.parse, urllib.request
from pathlib import Path

def api(path, **params):
    url = 'https://graph.instagram.com/v25.0/' + path + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'Authorization':'Bearer '+os.environ['IG_TOKEN']})
    with urllib.request.urlopen(req,timeout=25) as response:
        return json.load(response)

def feed():
    account = api('me',fields='username')
    if account.get('username','').lower() != 'saari_ink':
        raise ValueError('Check Instagram account')
    cursor = {}
    photos = {}
    for _ in range(10):
        page = api('me/media',fields='id,username,media_type,media_url,permalink,caption',limit=50,**cursor)
        for post in page['data']:
            if post.get('username','').lower() != 'saari_ink': continue
            if not re.search(r'(?<!\w)#saariinkportfolio(?!\w)',post.get('caption',''),re.I): continue
            if post['media_type']=='CAROUSEL_ALBUM' and post['id'].isdigit():
                images = api(post['id']+'/children',fields='media_type,media_url',limit=25)['data']
            else:
                images = [post]
            for image in images:
                if image['media_type']=='IMAGE' and image.get('media_url','').startswith('https://'):
                    photos[post['id']] = dict(src=image['media_url'],link=post['permalink'])
                    break
            if len(photos)>=12: return list(photos.values())
        paging = page.get('paging',{})
        if not paging.get('next'): break
        cursor = {'after':paging['cursors']['after']}
    return list(photos.values())

if __name__=='__main__':
    if not os.getenv("IG_TOKEN"):
        print("Instagram sync disabled until IG_TOKEN is configured")
        raise SystemExit(0)
    data=feed()
    Path('instagram.json').write_text(json.dumps(data,indent=2)+'\n')
    print(len(data),'portfolio photos')
