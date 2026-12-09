import hashlib

def evidence_record(source,score):
    meta=source.metadata
    return {"source_id":source.id,"title":source.title,"content_sha256":hashlib.sha256(source.content.encode("utf-8")).hexdigest(),"score":round(float(score),4),"page":meta.get("page"),"modality":meta.get("modality",meta.get("type","text")),"excerpt":source.content[:300]}
