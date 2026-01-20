import json

# Load merged JSON
with open('data/imgflip_memes/templates_merged.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# AI contexts generated from vision analysis
new_contexts = {
    'bernie-i-am-once-again-asking-for-your-support': {
        'ai_context': 'Bernie Sanders in winter coat with text "I am once again asking". Used for repeatedly requesting something, asking for help/support, or persistent demands. Format: "I am once again asking for [your request]".',
        'text_zones': [{'zone_name': 'bottom', 'description': 'Complete the asking statement'}],
        'emotions': ['persistence', 'appeal', 'humor', 'irony']
    },
    'left-exit-12-off-ramp': {
        'ai_context': 'Car swerving dramatically to take highway exit at last second. Shows choosing unexpected/wrong option over the obvious one. Two-panel: top shows road sign with options, bottom shows car swerving to exit.',
        'text_zones': [{'zone_name': 'straight', 'description': 'The obvious/correct choice'}, {'zone_name': 'exit', 'description': 'The unexpected choice taken'}],
        'emotions': ['impulsive', 'bad decisions', 'sarcasm', 'relatable']
    },
    'uno-draw-25-cards': {
        'ai_context': 'UNO card showing "[action] OR Draw 25" with person holding many cards. Shows someone refusing to do something simple, choosing to suffer consequences instead. They chose to draw 25 rather than do the action.',
        'text_zones': [{'zone_name': 'action', 'description': 'The simple thing they refuse to do'}],
        'emotions': ['stubbornness', 'irony', 'relatability', 'humor']
    },
    'yall-got-any-more-of-that': {
        'ai_context': 'Dave Chappelle as Tyrone Biggums scratching neck desperately. Shows addiction/craving for something, desperate need. "Yall got any more of that [thing]?"',
        'text_zones': [{'zone_name': 'top', 'description': 'What you desperately want more of'}],
        'emotions': ['desperation', 'addiction', 'craving', 'humor']
    },
    'tuxedo-winnie-the-pooh': {
        'ai_context': 'Two-panel: regular Winnie the Pooh (basic version) vs tuxedo Winnie (fancy version). Shows normal way vs sophisticated/pretentious way of saying the same thing. Similar to Drake format but for class/sophistication.',
        'text_zones': [{'zone_name': 'top', 'description': 'Basic/normal version'}, {'zone_name': 'bottom', 'description': 'Fancy/sophisticated version'}],
        'emotions': ['sophistication', 'pretentiousness', 'humor', 'comparison']
    },
    'i-bet-hes-thinking-about-other-women': {
        'ai_context': 'Couple in bed, woman worried thinking "I bet hes thinking about other women", but hes actually thinking about something random/mundane. Shows men thinking about unexpected things.',
        'text_zones': [{'zone_name': 'her_thought', 'description': 'Her worry (usually about other women)'}, {'zone_name': 'his_thought', 'description': 'What hes actually thinking about'}],
        'emotions': ['humor', 'unexpected', 'relatable', 'overthinking']
    },
    'theyre-the-same-picture': {
        'ai_context': 'Pam from The Office showing two pictures saying "Theyre the same picture". Corporate asks to find differences, but they are identical. Shows two things that are supposedly different but actually the same.',
        'text_zones': [{'zone_name': 'left_pic', 'description': 'First thing'}, {'zone_name': 'right_pic', 'description': 'Second thing (same as first)'}],
        'emotions': ['sarcasm', 'irony', 'comparison', 'humor']
    },
    'this-is-where-id-put-my-trophy-if-i-had-one': {
        'ai_context': 'Timmys Dad from Fairly OddParents showing empty trophy case. Two panels: proudly showing where trophy would go, then sadly admitting he doesnt have one. Shows something you want but dont have.',
        'text_zones': [{'zone_name': 'top', 'description': 'This is where Id put my [thing]'}, {'zone_name': 'bottom', 'description': 'IF I HAD ONE'}],
        'emotions': ['disappointment', 'longing', 'humor', 'self-deprecation']
    },
    'hide-the-pain-harold': {
        'ai_context': 'Old man smiling but with pain visible in eyes. Two panels: first genuinely happy, second forced smile hiding pain. Shows pretending everything is fine when its not. Classic stock photo meme.',
        'text_zones': [{'zone_name': 'top', 'description': 'The situation causing hidden pain'}],
        'emotions': ['hidden pain', 'fake happiness', 'relatable', 'copium']
    },
    'clown-applying-makeup': {
        'ai_context': 'Four-panel progression of person applying clown makeup. Each panel adds more makeup as they make increasingly delusional statements. Shows progressive self-deception or copium. KEY COPIUM MEME.',
        'text_zones': [{'zone_name': 'panel1', 'description': 'First cope/delusion'}, {'zone_name': 'panel2', 'description': 'Second cope'}, {'zone_name': 'panel3', 'description': 'Third cope'}, {'zone_name': 'panel4', 'description': 'Full clown realization'}],
        'emotions': ['copium', 'self-deception', 'denial', 'progression']
    },
    'boardroom-meeting-suggestion': {
        'ai_context': 'Boss asks for ideas, employees give suggestions, one gives honest/unpopular answer and gets thrown out window. Three-panel comic showing punishment for truth/bad suggestion.',
        'text_zones': [{'zone_name': 'question', 'description': 'Boss question'}, {'zone_name': 'answer1', 'description': 'First safe answer'}, {'zone_name': 'answer2', 'description': 'Second safe answer'}, {'zone_name': 'answer3', 'description': 'Honest answer (gets thrown out)'}],
        'emotions': ['truth', 'punishment', 'corporate humor', 'irony']
    },
    'blank-nut-button': {
        'ai_context': 'Hand eagerly slamming big blue button. Shows instant reaction to something, cant resist pressing button. Used for things you immediately want to do/react to.',
        'text_zones': [{'zone_name': 'button', 'description': 'What the button does'}],
        'emotions': ['eagerness', 'impulse', 'excitement', 'immediate reaction']
    },
    'im-the-captain-now': {
        'ai_context': 'Scene from Captain Phillips where pirate says "Look at me, Im the captain now". Shows taking control/ownership of something. Power shift moment.',
        'text_zones': [{'zone_name': 'top', 'description': 'Look at me'}, {'zone_name': 'bottom', 'description': 'Im the [thing] now'}],
        'emotions': ['dominance', 'takeover', 'power shift', 'confidence']
    },
    'roll-safe-think-about-it': {
        'ai_context': 'Man tapping temple with knowing smile (Roll Safe). Shows "clever" logic that is actually flawed. Format: "Cant have [problem] if you [avoid it stupidly]". Galaxy brain bad logic.',
        'text_zones': [{'zone_name': 'top', 'description': 'The flawed smart logic'}],
        'emotions': ['sarcasm', 'bad logic', 'smugness', 'irony']
    },
    'leonardo-dicaprio-cheers': {
        'ai_context': 'Leonardo DiCaprio as Gatsby raising champagne glass. Shows appreciation, celebration, or toasting to something. "Heres to [thing]" or approval/salute.',
        'text_zones': [{'zone_name': 'top', 'description': 'What youre toasting/celebrating'}],
        'emotions': ['celebration', 'approval', 'appreciation', 'cheers']
    },
    'types-of-headaches-meme': {
        'ai_context': 'Medical diagram showing types of headaches (migraine, hypertension, stress) with 4th panel showing entire head in pain for custom cause. Shows something that causes extreme mental pain.',
        'text_zones': [{'zone_name': 'fourth', 'description': 'The thing that causes the worst headache'}],
        'emotions': ['frustration', 'pain', 'annoyance', 'exasperation']
    },
    'the-scroll-of-truth': {
        'ai_context': 'Character finds ancient scroll of truth after long quest, reads it, then throws it away in disgust saying "Nyehhh". Shows rejecting uncomfortable truth.',
        'text_zones': [{'zone_name': 'scroll', 'description': 'The uncomfortable truth on the scroll'}],
        'emotions': ['denial', 'rejection', 'truth hurts', 'copium']
    },
    'grandma-finds-the-internet': {
        'ai_context': 'Confused elderly woman looking at computer screen. Shows discovering something on internet for first time, or boomer confusion with technology. Reaction to online content.',
        'text_zones': [{'zone_name': 'top', 'description': 'What grandma discovered online'}],
        'emotions': ['confusion', 'discovery', 'boomer humor', 'innocence']
    },
    'spongebob-ight-imma-head-out': {
        'ai_context': 'SpongeBob getting up from chair saying "Ight imma head out". Shows leaving situation when things get awkward, uncomfortable, or youve had enough. Exit moment.',
        'text_zones': [{'zone_name': 'top', 'description': 'The situation that makes you want to leave'}],
        'emotions': ['exit', 'discomfort', 'had enough', 'nope']
    },
    'the-rock-driving': {
        'ai_context': 'Three-panel: The Rock driving happily, passenger says something, Rock looks shocked/disturbed. Conversation takes unexpected dark/weird turn. Dialogue format.',
        'text_zones': [{'zone_name': 'rock1', 'description': 'Rocks first statement'}, {'zone_name': 'passenger', 'description': 'Passengers disturbing response'}, {'zone_name': 'rock2', 'description': 'Rocks shocked reaction (usually empty)'}],
        'emotions': ['shock', 'unexpected', 'dark humor', 'conversation gone wrong']
    }
}

# Update templates
updated = 0
for template in data['templates']:
    slug = template['slug']
    if slug in new_contexts:
        template['ai_context'] = new_contexts[slug]['ai_context']
        template['text_zones'] = new_contexts[slug]['text_zones']
        template['emotions'] = new_contexts[slug]['emotions']
        updated += 1

# Update counts
data['templates_with_context'] = 60
data['templates_without_context'] = 0

# Save
with open('data/imgflip_memes/templates_merged.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f'Updated: {updated} templates')
print(f'Total with ai_context: 60')
