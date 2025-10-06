import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
import seaborn as sns
import pandas as pd
import requests
import xml.etree.ElementTree as ET


########### request ########################################################################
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
            #print(f"Party: {strana.get('NAZ_STR')}, PROC_HLASU: {proc_hlasu}")
            if strana.get('KSTRANA') == '25':
                stacilo = float(proc_hlasu)
else:
    print("No <CR> element found.")


########################################################################################

st.title("Sporkatip")

numbers = [6, 7, 5.5, 7.3, 7.7]

avg = np.mean(numbers)
st_dev = np.std(numbers)
st_dev = st_dev

# Data
sporkatip_data = [
    {"Jmeno": "Tom", "Tip": 4.80, "Upper": 5.64},
    {"Jmeno": "Zuzka", "Tip": 7.67, "Upper": 8.085},
    {"Jmeno": "HKA", "Tip": 5.48, "Upper": 6.09},
    {"Jmeno": "JKE", "Tip": 6.70, "Upper": 6.395},
    {"Jmeno": "Hanny", "Tip": 6.01, "Upper": 6.395},
    {"Jmeno": "Jarda", "Tip": 6.79, "Upper": 6.485},
    {"Jmeno": "Verca", "Tip": 6.17, "Upper": 6.54},
    {"Jmeno": "JJ", "Tip": 6.91, "Upper": 7.705},
    {"Jmeno": "Kuba", "Tip": 8.50, "Upper": 7.15},
    {"Jmeno": "Terka", "Tip": 5.80, "Upper": 5.56},
    {"Jmeno": "Klarka", "Tip": 5.32, "Upper": 5.825},
    {"Jmeno": "Pavel", "Tip": 6.33, "Upper": 6.495},
    {"Jmeno": "Martin P", "Tip": 6.66, "Upper": 6.275},
    {"Jmeno": "MKE", "Tip": 5.89, "Upper": 7.265},
    {"Jmeno": "Ondra M.", "Tip": 8.64, "Upper": 9.32}
]

# Create DataFrame
df = pd.DataFrame(sporkatip_data)

df.sort_values(by="Tip", inplace=True)

########## upper bounds ############################
tips = df["Tip"].values
next_tips = []
for i, tip in enumerate(tips):
    if i < len(tips) - 1:
        next_tip = tips[i+1]
        #print(tip, next_tip)
        next_tips.append(next_tip)
    else:
        next_tips.append(10.0)

df["Next_tip"] = next_tips

df["Upper"] = df["Tip"] + (df["Next_tip"] - df["Tip"])/2

########### lower bounds ############################
upper_values = df["Upper"].values
lower_bounds = []
for i, val in enumerate( upper_values ):
    if i == 0:
        lower_bounds.append(0) 
    else:
        lower_bounds.append(upper_values[i-1])

df["Lower"] = lower_bounds

df["Prob_hit"] = norm.cdf(df["Upper"], loc=avg, scale=st_dev) - norm.cdf(df["Lower"], loc=avg, scale=st_dev)
df["Prob_hit"] = df["Prob_hit"].round(4)


toggle_kde_plot = st.toggle("toggle smoothed out tips (KDE)")
toggle_PDF = st.toggle("toggle estimated PDF")
toggle_probabilities = st.toggle("toggle probablities")


########## plotting ###################################
# Generate a color palette
palette = sns.color_palette("husl", len(df))

# Plot
fig = plt.figure(figsize=(12, 8))

# Kernel Density Plot
if toggle_kde_plot:
    sns.kdeplot(df["Tip"], bw_adjust=0.2, fill=True, color='gray', alpha=0.1, vertical=True)

if toggle_PDF:
    x = np.linspace(0, 10, 200)  # range wide enough for the normal curve
    y = norm.pdf(x, avg, st_dev)
    plt.plot(y, x, linestyle='--', color='black', linewidth=3)
    plt.ylim(0, 10)   # PDF values are between 0 and ~0.4 for typical std dev
    plt.xlim(0, 1)


# Shaded Areas
for index, row in df.iterrows():
    plt.axhspan(row["Lower"], row["Upper"], color=palette[index], alpha=0.3)

# Horizontal Lines and Text
for index, row in df.iterrows():
    plt.axhline(y=row["Tip"], color=palette[index], linestyle='--')
    plt.text(x=1.05, y=row["Tip"], s=row["Jmeno"], verticalalignment='bottom', horizontalalignment='left', color=palette[index])
    if toggle_probabilities:
        plt.text(x=-0.1, y=row["Tip"]-0.05, s=f"P = {row["Prob_hit"]}", verticalalignment='bottom', horizontalalignment='right', color=palette[index])


# plot the real result
plt.axhline(y=stacilo,linestyle='--', color='red', linewidth = 3)

plt.title("Sporkatip")
plt.xlabel("Density")
plt.ylabel("Name / Tip / Prob. of hit")
plt.xlim(0, 1)
plt.ylim(4, 9)
plt.tight_layout()
plt.show()

st.pyplot(fig)


with st.expander("See underlying data"):
    df


result = df[(stacilo >= df["Lower"]) & (stacilo < df["Upper"])]

st.write(f"Sazku **vyhrava** zatim **{result["Jmeno"].to_list()[0]}** s tipem {result["Tip"].to_list()[0]}, protoze vysledek je {stacilo}.")
