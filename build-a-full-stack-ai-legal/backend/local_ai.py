import re
from collections.abc import AsyncIterator
def sentences(text): return [' '.join(s.split()) for s in re.split(r'(?<=[.!?;])\s+|\n+',text) if len(s.split())>=4]
def find(lines,words,n=4): return [s for s in lines if any(w in s.lower() for w in words)][:n]
def bullets(items,fallback): return '\n'.join('- '+x for x in items) if items else '- '+fallback
def analysis(text):
    lines=sentences(text); payment=find(lines,('payment','fee','invoice','compensation','pay ')); end=find(lines,('terminat','expire','cancell','breach')); dates=find(lines,('effective','date','term','renew','month','year')); clauses=find(lines,('confidential','liability','indemn','governing','intellectual','warrant','dispute')); risks=find(lines,('unlimited','sole discretion','irrevocable','perpetual','non-refundable','penalty','indemnif','liability'))
    expected={'Confidentiality':('confidential',),'Limitation of liability':('liability',),'Governing law':('governing law','jurisdiction'),'Termination':('terminat','expire'),'Payment terms':('payment','fee','invoice','compensation')}; missing=[n for n,w in expected.items() if not find(lines,w,1)]; level='High' if len(risks)>=3 else 'Medium' if risks or missing else 'Low'
    return f'''## Plain-language summary
{' '.join(lines[:3]) or 'No clear summary could be identified.'}

## Parties involved
{bullets(find(lines,('party','parties','llc','inc','company'),2),'Could not identify parties confidently.')}

## Important dates
{bullets(dates,'No clear date or term language found.')}

## Payment obligations
{bullets(payment,'No clear payment obligation found.')}

## Important clauses
{bullets(clauses,'No common key-clause language identified.')}

## Termination conditions
{bullets(end,'No clear termination condition found.')}

## Potentially risky clauses
{bullets(risks,'No high-risk wording flagged by the local review.')}

## Missing or unusual clauses
{bullets(missing,'No common clause was obviously absent.')}

## Overall risk level
{level} — Local review found {len(risks)} risk signal(s) and {len(missing)} potentially missing common clause(s).

> Privacy mode: analysis ran locally; no API key or external AI service was used.'''
def chat(text,question):
    ignored={'what','when','does','this','that','with','from','about','would','could','should','have','will','there','which','whose'}
    topic_words={
        'party':('party','parties','between','llc','inc','company','client','vendor'),
        'payment':('payment','pay','fee','fees','invoice','compensation','price','cost','amount'),
        'money':('payment','pay','fee','fees','invoice','compensation','price','cost','amount'),
        'termination':('terminate','termination','terminate','notice','expire','expiration','breach','cancel'),
        'end':('terminate','termination','notice','expire','expiration','breach','cancel'),
        'date':('effective','date','term','renew','month','year','day','deadline'),
        'deadline':('effective','date','term','renew','month','year','day','deadline'),
        'liability':('liability','liable','damages','loss','limit'),
        'risk':('liability','indemn','penalty','unlimited','sole discretion','warranty'),
        'confidential':('confidential','non-disclosure','proprietary','secret'),
        'law':('governing','jurisdiction','law','court','dispute'),
        'dispute':('governing','jurisdiction','law','court','dispute','arbitration'),
    }
    raw_words=[w.lower() for w in re.findall(r'[A-Za-z]{3,}',question) if w.lower() not in ignored]
    expanded=[]
    for word in raw_words:
        expanded.extend(topic_words.get(word,(word,)))
    matches=find(sentences(text),tuple(dict.fromkeys(expanded)),5)
    if not matches:
        return 'I could not locate a clear provision for that question in this contract. Try asking about parties, payment, dates, termination, liability, confidentiality, or governing law.'
    return 'Based on the contract text:\n\n'+bullets(matches,'No matching provision found.')+'\n\nThis answer is based on the uploaded contract and is not legal advice.'
async def stream(text)->AsyncIterator[str]:
    for i in range(0,len(text),60): yield text[i:i+60]
