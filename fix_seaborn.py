import json

f = '02_analyse_exploratoire.ipynb'
with open(f, 'r', encoding='utf-8') as file:
    d = json.load(file)

for cell in d['cells']:
    if cell['cell_type'] == 'code':
        new_source = []
        for line in cell['source']:
            if "sns.countplot(x='attack_type'" in line:
                new_source.append("    sns.countplot(x='attack_type', hue='attack_type', data=attacks_only, palette='magma', legend=False)\n")
            elif "sns.countplot(x='label_binary'" in line:
                new_source.append("    sns.countplot(x='label_binary', hue='label_binary', data=train_df, palette='viridis', ax=axes[0], legend=False)\n")
            elif "sns.countplot(y='protocol_type'" in line:
                new_source.append("    sns.countplot(y='protocol_type', hue='label_binary', data=train_df, palette='Set2')\n")
            elif "sns.countplot(y='service'" in line:
                new_source.append("    sns.countplot(y='service', hue='label_binary', data=train_df[train_df['service'].isin(top_services)], palette='Set2')\n")
            else:
                new_source.append(line)
        cell['source'] = new_source

with open(f, 'w', encoding='utf-8') as file:
    json.dump(d, file, indent=1)
