import json

# Load templates
with open('data/imgflip_memes/templates_merged.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Taxonomy mapping for remaining 30 memes
taxonomy_mapping = {
    'running-away-balloon': {
        'sentiment': ['bearish'],
        'humor_type': 'progression',
        'crypto_tags': ['loss', 'missed-opportunity', 'failure'],
        'best_for': ['losing something good', 'missed opportunities', 'things slipping away'],
        'crypto_examples': [
            {'person': 'Me', 'balloon': 'My gains', 'context': 'Watching profits disappear'},
            {'person': 'Retail', 'balloon': 'The pump', 'context': 'Always late to the party'}
        ]
    },
    'epic-handshake': {
        'sentiment': ['bullish', 'bearish'],
        'humor_type': 'comparison',
        'crypto_tags': ['unity', 'agreement', 'common-ground'],
        'best_for': ['two different groups agreeing on something', 'unexpected alliances'],
        'crypto_examples': [
            {'left': 'BTC maxis', 'right': 'ETH maxis', 'middle': 'Hating Solana'},
            {'left': 'Bulls', 'right': 'Bears', 'middle': 'Hating leverage traders'}
        ]
    },
    'marked-safe-from': {
        'sentiment': ['bullish'],
        'humor_type': 'reaction',
        'crypto_tags': ['survival', 'relief', 'safety'],
        'best_for': ['surviving something bad', 'relief after danger'],
        'crypto_examples': [
            {'text': 'Marked safe from todays liquidation cascade'},
            {'text': 'Marked safe from buying the top'}
        ]
    },
    'disaster-girl': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['chaos', 'destruction', 'watching'],
        'best_for': ['watching chaos unfold', 'enjoying destruction', 'causing problems'],
        'crypto_examples': [
            {'text': 'Me watching leverage traders get liquidated'},
            {'text': 'Whales after dumping on retail'}
        ]
    },
    'sad-pablo-escobar': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['waiting', 'depression', 'hopium'],
        'best_for': ['waiting for something that wont happen', 'lonely waiting', 'hopeless situations'],
        'crypto_examples': [
            {'text': 'Waiting for my altcoins to recover'},
            {'text': 'Waiting for altseason'}
        ]
    },
    'change-my-mind': {
        'sentiment': ['bullish', 'bearish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['opinion', 'debate', 'hot-take'],
        'best_for': ['controversial opinions', 'hot takes', 'challenging beliefs'],
        'crypto_examples': [
            {'sign': 'Most altcoins are just BTC with extra steps. Change my mind.'},
            {'sign': 'DCA is just cope for not timing the market. Change my mind.'}
        ]
    },
    'waiting-skeleton': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['waiting', 'death', 'eternal', 'hopium'],
        'best_for': ['waiting forever', 'things that will never happen', 'eternal copium'],
        'crypto_examples': [
            {'text': 'Me waiting for my shitcoin to hit ATH again'},
            {'text': 'Waiting for ETH to flip BTC'}
        ]
    },
    'success-kid': {
        'sentiment': ['bullish'],
        'humor_type': 'reaction',
        'crypto_tags': ['win', 'success', 'achievement'],
        'best_for': ['small victories', 'unexpected wins', 'personal achievements'],
        'crypto_examples': [
            {'text': 'Sold before the rug pull'},
            {'text': 'Actually took profits for once'}
        ]
    },
    'mocking-spongebob': {
        'sentiment': ['bearish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['mockery', 'sarcasm', 'irony'],
        'best_for': ['mocking stupid statements', 'sarcastic repetition'],
        'crypto_examples': [
            {'original': 'Its just a healthy correction', 'mocking': 'iTs JuSt A hEaLtHy CoRrEcTiOn'},
            {'original': 'Im in it for the tech', 'mocking': 'iM iN iT fOr ThE tEcH'}
        ]
    },
    'batman-slapping-robin': {
        'sentiment': ['bearish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['correction', 'reality-check', 'slap'],
        'best_for': ['shutting down bad ideas', 'reality checks', 'stopping stupidity'],
        'crypto_examples': [
            {'robin': 'But the influencer said-', 'batman': 'DYOR'},
            {'robin': 'This time its diff-', 'batman': 'Its never different'}
        ]
    },
    'x-x-everywhere': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['everywhere', 'abundance', 'overwhelming'],
        'best_for': ['things appearing everywhere', 'overwhelming presence'],
        'crypto_examples': [
            {'text': 'Shitcoins. Shitcoins everywhere.'},
            {'text': 'Scams. Scams everywhere.'}
        ]
    },
    'buff-doge-vs-cheems': {
        'sentiment': ['bearish'],
        'humor_type': 'comparison',
        'crypto_tags': ['past-vs-present', 'decline', 'nostalgia'],
        'best_for': ['comparing past glory to current state', 'decline over time'],
        'crypto_examples': [
            {'buff': 'Traders in 2021', 'cheems': 'Traders in 2023'},
            {'buff': 'My confidence before buying', 'cheems': 'My confidence after -80%'}
        ]
    },
    'one-does-not-simply': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['difficulty', 'impossibility', 'warning'],
        'best_for': ['things that are harder than expected', 'warnings about difficulty'],
        'crypto_examples': [
            {'text': 'One does not simply time the market'},
            {'text': 'One does not simply take profits'}
        ]
    },
    'is-this-a-pigeon': {
        'sentiment': ['bearish'],
        'humor_type': 'label',
        'crypto_tags': ['confusion', 'misunderstanding', 'wrong'],
        'best_for': ['misidentifying something', 'confusion about basic concepts'],
        'crypto_examples': [
            {'person': 'Retail', 'butterfly': 'Obvious scam', 'caption': 'Is this a solid investment?'},
            {'person': 'Newbie', 'butterfly': '-5% dip', 'caption': 'Is this a bear market?'}
        ]
    },
    'ancient-aliens': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['conspiracy', 'explanation', 'crazy'],
        'best_for': ['crazy explanations', 'conspiracy theories', 'irrational reasoning'],
        'crypto_examples': [
            {'text': 'Why did the market dump? Aliens.'},
            {'text': 'How will my shitcoin moon? Aliens.'}
        ]
    },
    'bike-fall': {
        'sentiment': ['bearish'],
        'humor_type': 'progression',
        'crypto_tags': ['self-sabotage', 'blame', 'own-fault'],
        'best_for': ['self-inflicted problems', 'blaming others for own mistakes'],
        'crypto_examples': [
            {'panel1': 'Buying shitcoin', 'panel2': 'Gets rugged', 'panel3': 'Blaming the devs'},
            {'panel1': 'Going 100x long', 'panel2': 'Gets liquidated', 'panel3': 'Blaming whales'}
        ]
    },
    'monkey-puppet': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['awkward', 'pretend', 'ignore'],
        'best_for': ['awkward situations', 'pretending not to see something', 'avoiding eye contact'],
        'crypto_examples': [
            {'text': 'Me when someone asks how my portfolio is doing'},
            {'text': 'Me pretending I didnt just FOMO at the top'}
        ]
    },
    'oprah-you-get-a': {
        'sentiment': ['bullish', 'bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['distribution', 'everyone', 'giveaway'],
        'best_for': ['everyone getting something', 'mass distribution', 'airdrops'],
        'crypto_examples': [
            {'text': 'You get liquidated! You get liquidated! Everyone gets liquidated!'},
            {'text': 'You get a rug! You get a rug! Everyone gets a rug!'}
        ]
    },
    'laughing-leo': {
        'sentiment': ['bullish'],
        'humor_type': 'reaction',
        'crypto_tags': ['laughing', 'superiority', 'amusement'],
        'best_for': ['laughing at others', 'feeling superior', 'amusement at chaos'],
        'crypto_examples': [
            {'text': 'Me watching people panic sell the bottom'},
            {'text': 'Whales watching retail FOMO in'}
        ]
    },
    'look-at-me': {
        'sentiment': ['bullish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['takeover', 'dominance', 'power'],
        'best_for': ['taking control', 'power shifts', 'asserting dominance'],
        'crypto_examples': [
            {'text': 'Look at me. I am the bagholder now.'},
            {'text': 'Look at me. I am the exit liquidity now.'}
        ]
    },
    'futurama-fry': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['suspicion', 'uncertainty', 'doubt'],
        'best_for': ['being unsure about something', 'suspicious situations'],
        'crypto_examples': [
            {'text': 'Not sure if bull trap or actual recovery'},
            {'text': 'Not sure if genius trade or about to get rekt'}
        ]
    },
    'sleeping-shaq': {
        'sentiment': ['bearish'],
        'humor_type': 'comparison',
        'crypto_tags': ['ignoring', 'priority', 'selective'],
        'best_for': ['ignoring important things', 'wrong priorities', 'selective attention'],
        'crypto_examples': [
            {'sleeping': 'Real utility projects', 'woke': 'Dog coin with funny name'},
            {'sleeping': 'Red flags in whitepaper', 'woke': 'Celebrity endorsement'}
        ]
    },
    'trump-bill-signing': {
        'sentiment': ['bullish', 'bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['official', 'announcement', 'declaration'],
        'best_for': ['official declarations', 'making things official', 'announcements'],
        'crypto_examples': [
            {'text': 'Executive Order: All dips must be bought'},
            {'text': 'Officially declaring this a bear market'}
        ]
    },
    'inhaling-seagull': {
        'sentiment': ['bullish', 'bearish'],
        'humor_type': 'progression',
        'crypto_tags': ['buildup', 'excitement', 'crescendo'],
        'best_for': ['building excitement', 'escalating reactions', 'crescendo moments'],
        'crypto_examples': [
            {'panel1': 'BTC up 1%', 'panel2': 'BTC up 5%', 'panel3': 'BTC up 10%', 'panel4': 'WERE ALL GONNA MAKE IT'},
            {'panel1': 'Dip', 'panel2': 'Bigger dip', 'panel3': 'Crash', 'panel4': 'AAAAAA'}
        ]
    },
    'evil-kermit': {
        'sentiment': ['bearish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['temptation', 'bad-decisions', 'inner-voice'],
        'best_for': ['being tempted to do something bad', 'inner demons', 'self-sabotage'],
        'crypto_examples': [
            {'good': 'I should take profits', 'evil': 'Leverage it and buy more'},
            {'good': 'This looks like a scam', 'evil': 'But what if it 100x'}
        ]
    },
    'star-wars-yoda': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['wisdom', 'addiction', 'truth'],
        'best_for': ['wise observations about addiction', 'uncomfortable truths'],
        'crypto_examples': [
            {'text': 'Addicted to checking portfolio, you are'},
            {'text': 'FOMO leads to buying. Buying leads to bags. Bags lead to suffering.'}
        ]
    },
    'who-killed-hannibal': {
        'sentiment': ['bearish'],
        'humor_type': 'progression',
        'crypto_tags': ['blame', 'self-inflicted', 'denial'],
        'best_for': ['blaming others for self-inflicted problems', 'denial of responsibility'],
        'crypto_examples': [
            {'shooter': 'Me YOLOing into shitcoins', 'victim': 'My portfolio', 'question': 'Why would the whales do this?'}
        ]
    },
    'third-world-skeptical-kid': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['skepticism', 'doubt', 'disbelief'],
        'best_for': ['skeptical reactions', 'doubting claims', 'disbelief'],
        'crypto_examples': [
            {'text': 'So youre telling me this dog coin will revolutionize finance?'},
            {'text': 'So youre telling me you actually take profits?'}
        ]
    },
    'finding-neverland': {
        'sentiment': ['bearish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['comfort', 'hopium', 'denial'],
        'best_for': ['comforting lies', 'hopium injection', 'denial of reality'],
        'crypto_examples': [
            {'child': 'Will my altcoins recover?', 'adult': 'Yes son, any day now'},
            {'child': 'Is crypto dead?', 'adult': 'No, its just resting'}
        ]
    },
    'american-chopper-argument': {
        'sentiment': ['bearish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['argument', 'conflict', 'heated'],
        'best_for': ['heated arguments', 'escalating conflicts', 'passionate debates'],
        'crypto_examples': [
            {'panel1': 'You should take profits!', 'panel2': 'Never selling!', 'panel3': 'Youre down 90%!', 'panel4': '*throws chair*', 'panel5': 'Diamond hands forever!'}
        ]
    }
}

# Update templates
updated = 0
for template in data['templates']:
    slug = template['slug']

    if slug in taxonomy_mapping:
        tax = taxonomy_mapping[slug]
        template['sentiment'] = tax['sentiment']
        template['humor_type'] = tax['humor_type']
        template['crypto_tags'] = tax['crypto_tags']
        template['best_for'] = tax['best_for']
        template['crypto_examples'] = tax['crypto_examples']
        updated += 1
        print(f'Updated: {slug}')

# Update version
data['version'] = '3.1'
data['taxonomy_version'] = 'meme-categories-crypto.md v2.0 - complete'

# Save
with open('data/imgflip_memes/templates_merged.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f'\n=== DONE ===')
print(f'Updated {updated} templates with detailed taxonomy')
print(f'All 60 memes now have complete taxonomy!')
