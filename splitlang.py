import re
CYR=re.compile(r'[А-Яа-яЁё]');LAT=re.compile(r'[A-Za-zÕÄÖÜõäöüŠšŽž]')
def line_lang(s):
    c=len(CYR.findall(s));l=len(LAT.findall(s))
    if c+l<4:return None
    return 'ru' if c>l else 'et'
def split_lang(text):
    """Return (lines_et, lines_ru). Assumes one ET block and one RU block, in either order."""
    lines=[x.rstrip() for x in text.split('\n')]
    lg=[line_lang(x) for x in lines]
    best=None
    for a,b in (('et','ru'),('ru','et')):
        for k in range(len(lines)+1):
            cost=sum(1 for i in range(k) if lg[i] and lg[i]!=a)+sum(1 for i in range(k,len(lines)) if lg[i] and lg[i]!=b)
            if best is None or cost<best[0]:best=(cost,a,k)
    cost,a,k=best
    first,second=lines[:k],lines[k:]
    return (first,second,cost) if a=='et' else (second,first,cost)
