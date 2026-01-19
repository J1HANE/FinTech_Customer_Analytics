# ======================================================
# MAIN DASHBOARD PYTHON — KPI + GRAPHIQUES
# ======================================================

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

sns.set(style="whitegrid")
plt.rcParams['figure.figsize'] = (10,6)

# ----------------------------
# 1️⃣ CHARGER LES DONNÉES
# ----------------------------
df = pd.read_csv("data/transactions_clean.csv")
clients = pd.read_csv("data/clients_segmentes.csv")

# Créer le dossier graphs si non existant
os.makedirs("data/graphs", exist_ok=True)

# ----------------------------
# 2️⃣ CALCUL DES KPI
# ----------------------------
total_revenue = df['transaction_amount'].sum()
total_clients = df['client_id'].nunique()
total_transactions = len(df)
avg_spent_per_client = df.groupby('client_id')['transaction_amount'].sum().mean()

print("📊 KPI:")
print(f"Total revenue: {total_revenue}")
print(f"Total clients: {total_clients}")
print(f"Total transactions: {total_transactions}")
print(f"Average spent per client: {avg_spent_per_client:.2f}")

# Sauvegarder KPI dans un fichier texte
with open("data/graphs/kpi_summary.txt", "w") as f:
    f.write(f"Total revenue: {total_revenue}\n")
    f.write(f"Total clients: {total_clients}\n")
    f.write(f"Total transactions: {total_transactions}\n")
    f.write(f"Average spent per client: {avg_spent_per_client:.2f}\n")

# ----------------------------
# 3️⃣ GRAPHIQUE 1 : Dépenses par catégorie
# ----------------------------
category_spent = df.groupby('category')['transaction_amount'].sum().reset_index()
sns.barplot(data=category_spent, x='category', y='transaction_amount', palette="pastel")
plt.title("Dépenses par catégorie")
plt.xlabel("Catégorie")
plt.ylabel("Montant total dépensé")
plt.savefig("data/graphs/depenses_par_categorie.png", dpi=300, bbox_inches='tight')
plt.close()

# ----------------------------
# 4️⃣ GRAPHIQUE 2 : Évolution mensuelle
# ----------------------------
df['transaction_date'] = pd.to_datetime(df['transaction_date'])
df['month'] = df['transaction_date'].dt.to_period('M')
monthly_trends = df.groupby('month')['transaction_amount'].sum().reset_index()
monthly_trends['month'] = monthly_trends['month'].astype(str)

sns.lineplot(data=monthly_trends, x='month', y='transaction_amount', marker='o')
plt.title("Évolution mensuelle des dépenses")
plt.xlabel("Mois")
plt.ylabel("Montant total dépensé")
plt.xticks(rotation=45)
plt.savefig("data/graphs/evolution_mensuelle_des_transactions.png", dpi=300, bbox_inches='tight')
plt.close()

# ----------------------------
# 5️⃣ GRAPHIQUE 3 : Répartition des canaux
# ----------------------------
channel_usage = df['channel'].value_counts()
plt.pie(channel_usage, labels=channel_usage.index, autopct='%1.1f%%', startangle=140)
plt.title("Répartition des transactions par canal")
plt.savefig("data/graphs/repartition_des_transactions_par_canal.png", dpi=300, bbox_inches='tight')
plt.close()

# ----------------------------
# 6️⃣ GRAPHIQUE 4 : Segmentation clients (barres)
# ----------------------------
segment_counts = clients['segment'].value_counts().reset_index()
segment_counts.columns = ['segment', 'count']
sns.barplot(data=segment_counts, x='segment', y='count', palette="muted")
plt.title("Segmentation clients (barres)")
plt.xlabel("Segment")
plt.ylabel("Nombre de clients")
plt.savefig("data/graphs/segmentation_clients_barres.png", dpi=300, bbox_inches='tight')
plt.close()

# ----------------------------
# 7️⃣ GRAPHIQUE 5 : Segmentation clients (scatter)
# ----------------------------
# Scatter : fréquence vs montant total
client_summary = df.groupby('client_id').agg(
    total_spent=('transaction_amount', 'sum'),
    frequency=('transaction_amount', 'count')
).reset_index()

client_summary = client_summary.merge(clients[['client_id','segment']], on='client_id', how='left')

sns.scatterplot(
    data=client_summary,
    x='frequency',
    y='total_spent',
    hue='segment',
    palette="Set2"
)
plt.title("Segmentation clients (scatter)")
plt.xlabel("Fréquence")
plt.ylabel("Montant total dépensé")
plt.savefig("data/graphs/segmentation_clients_scatter.png", dpi=300, bbox_inches='tight')
plt.close()

# ----------------------------
# 8️⃣ GRAPHIQUE 6 : Top 10 clients par dépense moyenne
# ----------------------------
top_clients = df.groupby('client_id')['transaction_amount'].mean().sort_values(ascending=False).head(10).reset_index()
sns.barplot(data=top_clients, x='client_id', y='transaction_amount', palette="coolwarm")
plt.title("Top 10 clients par dépense moyenne")
plt.xlabel("Client ID")
plt.ylabel("Dépense moyenne")
plt.savefig("data/graphs/Top_10_clients_par_depense_moyenne.png", dpi=300, bbox_inches='tight')
plt.close()

print("\n✅ Dashboard Python complet généré dans 'data/graphs/'")
