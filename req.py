import requests
import xml.etree.ElementTree as ET

# Download XML
url = "https://www.volby.cz/appdata/ps2025/odata/vysledky.xml"
response = requests.get(url)
response.raise_for_status()

# Parse XML
root = ET.fromstring(response.content)

# Register the namespace
ns = {'ps': 'http://www.volby.cz/ps/'}

# Find the <CR> element
cr = root.find('ps:CR', ns)

stacilo = 15.0
if cr is not None:
    # Iterate over all <STRANA> elements inside <CR>
    for strana in cr.findall('ps:STRANA', ns):
        hodnota = strana.find('ps:HODNOTY_STRANA', ns)
        if hodnota is not None:
            proc_hlasu = hodnota.get('PROC_HLASU')
            print(f"Party: {strana.get('NAZ_STR')}, PROC_HLASU: {proc_hlasu}")
            if strana.get('KSTRANA') == '26':
                stacilo = proc_hlasu
else:
    print("No <CR> element found.")


print(stacilo)
