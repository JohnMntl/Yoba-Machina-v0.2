import json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE

# Load templates
with open('data/imgflip_memes/templates_merged.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Create document
doc = Document()

# Set up styles
style = doc.styles['Normal']
font = style.font
font.name = 'Arial'
font.size = Pt(11)

# Title
title = doc.add_heading('YobaMachina - Meme Templates Catalog', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

# Subtitle
subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run(f"Version {data.get('version', '3.1')} | {data.get('total_templates', 60)} Templates")
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(100, 100, 100)

doc.add_paragraph()

# Stats section
doc.add_heading('Overview', level=1)
stats = doc.add_paragraph()
stats.add_run(f"Total Templates: {data.get('total_templates', 60)}\n")
stats.add_run(f"Templates with AI Context: {data.get('templates_with_context', 60)}\n")
stats.add_run(f"Taxonomy Version: {data.get('taxonomy_version', 'v3.1')}\n")

doc.add_paragraph()
doc.add_page_break()

# Table of Contents
doc.add_heading('Table of Contents', level=1)
for i, template in enumerate(data['templates'], 1):
    toc_entry = doc.add_paragraph()
    toc_entry.add_run(f"{i}. {template['name']}")

doc.add_page_break()

# Each template
for i, template in enumerate(data['templates'], 1):
    # Template name as heading
    doc.add_heading(f"{i}. {template['name']}", level=1)

    # Basic info table
    table = doc.add_table(rows=4, cols=2)
    table.style = 'Table Grid'

    # Row 1: Slug
    table.rows[0].cells[0].text = 'Slug'
    table.rows[0].cells[1].text = template.get('slug', '-')

    # Row 2: Sentiment
    table.rows[1].cells[0].text = 'Sentiment'
    sentiments = template.get('sentiment', [])
    if isinstance(sentiments, list):
        table.rows[1].cells[1].text = ', '.join(sentiments)
    else:
        table.rows[1].cells[1].text = str(sentiments)

    # Row 3: Humor Type
    table.rows[2].cells[0].text = 'Humor Type'
    table.rows[2].cells[1].text = template.get('humor_type', '-')

    # Row 4: Text Zones Count
    table.rows[3].cells[0].text = 'Text Zones'
    zones = template.get('text_zones', [])
    table.rows[3].cells[1].text = str(len(zones)) if zones else '-'

    doc.add_paragraph()

    # AI Context
    if template.get('ai_context'):
        doc.add_heading('AI Context', level=2)
        ai_para = doc.add_paragraph()
        ai_para.add_run(template['ai_context'])

    # Text Zones
    if template.get('text_zones'):
        doc.add_heading('Text Zones', level=2)
        for zone in template['text_zones']:
            zone_para = doc.add_paragraph(style='List Bullet')
            zone_name = zone.get('zone_name', 'unknown')
            zone_desc = zone.get('description', '')
            zone_para.add_run(f"{zone_name}").bold = True
            if zone_desc:
                zone_para.add_run(f" - {zone_desc}")

    # Crypto Tags
    if template.get('crypto_tags'):
        doc.add_heading('Crypto Tags', level=2)
        tags = template['crypto_tags']
        tags_para = doc.add_paragraph()
        tags_para.add_run(', '.join(tags))

    # Best For
    if template.get('best_for'):
        doc.add_heading('Best For', level=2)
        for item in template['best_for']:
            bf_para = doc.add_paragraph(style='List Bullet')
            bf_para.add_run(item)

    # Crypto Examples
    if template.get('crypto_examples') and len(template['crypto_examples']) > 0:
        doc.add_heading('Crypto Examples', level=2)
        for j, example in enumerate(template['crypto_examples'], 1):
            ex_para = doc.add_paragraph()
            ex_para.add_run(f"Example {j}:").bold = True
            ex_para.add_run('\n')

            if isinstance(example, dict):
                for key, value in example.items():
                    ex_para.add_run(f"  {key}: {value}\n")
            else:
                ex_para.add_run(f"  {example}\n")

    # Emotions
    if template.get('emotions'):
        doc.add_heading('Emotions', level=2)
        emotions = template['emotions']
        em_para = doc.add_paragraph()
        em_para.add_run(', '.join(emotions))

    # Page break after each template (except last)
    if i < len(data['templates']):
        doc.add_page_break()

# Save
output_path = 'brainstorm/meme-templates-catalog.docx'
doc.save(output_path)
print(f'Created: {output_path}')
print(f'Total templates: {len(data["templates"])}')
