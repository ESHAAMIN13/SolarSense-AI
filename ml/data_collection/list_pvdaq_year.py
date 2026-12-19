import urllib.request, xml.etree.ElementTree as ET
B = "https://oedi-data-lake.s3.amazonaws.com"
prefix = "pvdaq/csv/pvdata/system_id=50/year=2022/"
ns = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}
keys, token = [], None
while True:
    url = f"{B}/?list-type=2&prefix={prefix}&max-keys=1000"
    if token:
        url += "&continuation-token=" + urllib.parse.quote(token)
    root = ET.fromstring(urllib.request.urlopen(url, timeout=60).read())
    keys += [(c.find("s:Key", ns).text, int(c.find("s:Size", ns).text)) for c in root.findall("s:Contents", ns)]
    t = root.find("s:NextContinuationToken", ns)
    if t is None:
        break
    token = t.text
print("Files:", len(keys), "| Total size MB:", round(sum(s for _, s in keys) / 1e6, 1))
for k, s in keys[:6]:
    print(s, k)
