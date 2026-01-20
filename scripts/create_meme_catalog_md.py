import json

# Load templates
with open('data/imgflip_memes/templates_merged.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Build markdown
md = []

# Title
md.append('# YobaMachina - Meme Templates Catalog')
md.append('')
md.append(f'**Version:** {data.get("version", "3.1")}')
md.append(f'**Total Templates:** {data.get("total_templates", 60)}')
md.append(f'**Taxonomy:** {data.get("taxonomy_version", "complete")}')
md.append('')
md.append('---')
md.append('')

# Table of Contents
md.append('## Table of Contents')
md.append('')
for i, template in enumerate(data['templates'], 1):
    slug = template['slug']
    name = template['name']
    md.append(f'{i}. [{name}](#{slug})')
md.append('')
md.append('---')
md.append('')

# Each template
for i, template in enumerate(data['templates'], 1):
    slug = template['slug']
    name = template['name']

    md.append(f'## {i}. {name}')
    md.append(f'<a name="{slug}"></a>')
    md.append('')

    # Basic info
    sentiments = template.get('sentiment', [])
    if isinstance(sentiments, list):
        sentiment_str = ', '.join(sentiments)
    else:
        sentiment_str = str(sentiments)

    humor_type = template.get('humor_type', '-')

    md.append(f'**Slug:** `{slug}`')
    md.append('')
    md.append(f'**Sentiment:** {sentiment_str}')
    md.append('')
    md.append(f'**Humor Type:** {humor_type}')
    md.append('')

    # AI Context
    if template.get('ai_context'):
        md.append('### AI Context')
        md.append('')
        md.append(template['ai_context'])
        md.append('')

    # Text Zones
    if template.get('text_zones'):
        md.append('### Text Zones')
        md.append('')
        for zone in template['text_zones']:
            zone_name = zone.get('zone_name', 'unknown')
            zone_desc = zone.get('description', '')
            if zone_desc:
                md.append(f'- **{zone_name}** — {zone_desc}')
            else:
                md.append(f'- **{zone_name}**')
        md.append('')

    # Crypto Tags
    if template.get('crypto_tags'):
        tags = template['crypto_tags']
        md.append('### Crypto Tags')
        md.append('')
        md.append(', '.join(f'`{tag}`' for tag in tags))
        md.append('')

    # Best For
    if template.get('best_for'):
        md.append('### Best For')
        md.append('')
        for item in template['best_for']:
            md.append(f'- {item}')
        md.append('')

    # Crypto Examples
    if template.get('crypto_examples') and len(template['crypto_examples']) > 0:
        md.append('### Crypto Examples')
        md.append('')
        for j, example in enumerate(template['crypto_examples'], 1):
            md.append(f'**Example {j}:**')
            if isinstance(example, dict):
                for key, value in example.items():
                    md.append(f'- {key}: {value}')
            else:
                md.append(f'- {example}')
            md.append('')

    # Emotions
    if template.get('emotions'):
        emotions = template['emotions']
        md.append('### Emotions')
        md.append('')
        md.append(', '.join(emotions))
        md.append('')

    md.append('---')
    md.append('')

# Save
output_path = 'brainstorm/meme-templates-catalog.md'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

print(f'Created: {output_path}')
print(f'Total templates: {len(data["templates"])}')
