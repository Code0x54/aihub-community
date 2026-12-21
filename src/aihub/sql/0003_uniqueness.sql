CREATE UNIQUE INDEX verification_once ON entities(p,json_extract(doc,'$.record_id')) WHERE kind='verification';
CREATE UNIQUE INDEX decision_once ON entities(p,json_extract(doc,'$.proposal_id')) WHERE kind='decision';
