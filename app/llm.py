import time
import httpx
from .config import settings

SYSTEM=("Answer only from the numbered sources. Cite them like [1]. "
        "If the sources do not answer the question, say so plainly.")

def grounded_answer(question,sources,transport=None):
    """Returns (answer, model) or None when no AI provider is configured or it fails."""
    if settings.llm_provider!="openai_compatible" or not sources:return None
    context="\n\n".join(f"[{i}] {s.title}\n{s.content[:1500]}" for i,s in enumerate(sources,1))
    headers={"Authorization":f"Bearer {settings.llm_api_key}"} if settings.llm_api_key else {}
    body={"model":settings.llm_model,"messages":[{"role":"system","content":SYSTEM},{"role":"user","content":f"Sources:\n{context}\n\nQuestion: {question}"}],"max_tokens":600}
    with httpx.Client(timeout=60,transport=transport) as client:
        for attempt in range(3):
            try:
                r=client.post(settings.llm_base_url.rstrip("/")+"/chat/completions",json=body,headers=headers)
            except httpx.HTTPError:
                r=None
            if r is not None and r.status_code==200:
                try:return r.json()["choices"][0]["message"]["content"].strip(),settings.llm_model
                except (KeyError,IndexError,TypeError,ValueError):return None
            if r is not None and r.status_code not in (429,500,502,503,504):return None
            if attempt<2:time.sleep(2*(attempt+1))
    return None
