def record(spans,fonts):
    for s in spans:
        key = (s['font'],round(s['size'],2),s['color'])
        fonts[key] += len(s['text'])
