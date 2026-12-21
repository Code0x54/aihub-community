CREATE INDEX entities_kind ON entities(p,kind,json_extract(doc,'$.created_seq'));
CREATE INDEX revisions_seq ON revisions(p,seq);
