import json

# Load templates
with open('data/imgflip_memes/templates_merged.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Taxonomy mapping based on meme-categories-crypto.md
# sentiment: bullish, bearish (removed neutral)
# emotions: sarcasm, copium, fomo, panic, euphoria, depression
# humor_type: comparison, reaction, revelation, progression, label, dialogue

taxonomy_mapping = {
    'drake-hotline-bling': {
        'sentiment': ['bullish', 'bearish'],
        'humor_type': 'comparison',
        'crypto_tags': ['trading', 'choice', 'strategy', 'hodl'],
        'best_for': ['comparing trading strategies', 'TradFi vs DeFi', 'good vs bad choices'],
        'crypto_examples': [
            {'top': 'Selling at 2x', 'bottom': 'HODLing to 100x'},
            {'top': 'DYOR', 'bottom': 'Buying what CT said'},
            {'top': 'Taking profits', 'bottom': 'Diamond hands forever'}
        ]
    },
    'distracted-boyfriend': {
        'sentiment': ['bearish'],
        'humor_type': 'label',
        'crypto_tags': ['fomo', 'shitcoin', 'degen', 'portfolio'],
        'best_for': ['FOMO situations', 'abandoning good investments for hype', 'shitcoin temptation'],
        'crypto_examples': [
            {'girlfriend': 'My portfolio', 'other_girl': 'New memecoin', 'boyfriend': 'Me'},
            {'girlfriend': 'BTC', 'other_girl': 'Random altcoin', 'boyfriend': 'Retail'}
        ]
    },
    'this-is-fine': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['copium', 'crash', 'denial', 'portfolio'],
        'best_for': ['portfolio crashes', 'market dumps', 'denial of bad situation'],
        'crypto_examples': [
            {'text': 'Portfolio down 80%: This is fine'},
            {'text': 'Exchange paused withdrawals: This is fine'}
        ]
    },
    'clown-applying-makeup': {
        'sentiment': ['bearish'],
        'humor_type': 'progression',
        'crypto_tags': ['copium', 'denial', 'self-deception', 'hopium'],
        'best_for': ['progressive self-deception', 'copium stages', 'rationalizing losses'],
        'crypto_examples': [
            {'panel1': 'Its just a correction', 'panel2': 'Accumulation phase', 'panel3': 'In it for the tech', 'panel4': 'This is actually good for Bitcoin'}
        ]
    },
    'expanding-brain': {
        'sentiment': ['bullish', 'bearish'],
        'humor_type': 'progression',
        'crypto_tags': ['irony', 'wisdom', 'hodl', 'strategy'],
        'best_for': ['showing progression of ideas', 'ironic wisdom', 'galaxy brain takes'],
        'crypto_examples': [
            {'level1': 'Sell when it dips', 'level2': 'HODL through volatility', 'level3': 'Buy every dip', 'level4': 'What is selling?'}
        ]
    },
    'uno-draw-25-cards': {
        'sentiment': ['bearish'],
        'humor_type': 'comparison',
        'crypto_tags': ['stubbornness', 'hodl', 'denial'],
        'best_for': ['refusing to do something obvious', 'stubborn decisions'],
        'crypto_examples': [
            {'card': 'Take profits OR Draw 25', 'result': 'Holding 25 cards'},
            {'card': 'Sell the top OR Draw 25', 'result': 'Diamond hands forever'}
        ]
    },
    'tuxedo-winnie-the-pooh': {
        'sentiment': ['bullish', 'bearish'],
        'humor_type': 'comparison',
        'crypto_tags': ['sophistication', 'terminology', 'tradfi'],
        'best_for': ['fancy vs basic terminology', 'sophisticated crypto speak'],
        'crypto_examples': [
            {'top': 'Buying crypto', 'bottom': 'Accumulating digital assets'},
            {'top': 'Losing money', 'bottom': 'Providing exit liquidity'}
        ]
    },
    'two-buttons': {
        'sentiment': ['bearish'],
        'humor_type': 'comparison',
        'crypto_tags': ['fomo', 'decision', 'dilemma'],
        'best_for': ['difficult choices', 'FOMO vs patience', 'trading dilemmas'],
        'crypto_examples': [
            {'button1': 'FOMO in now', 'button2': 'Wait for dip'},
            {'button1': 'Take profits', 'button2': 'Let it ride'}
        ]
    },
    'hide-the-pain-harold': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['copium', 'pain', 'fake-happiness', 'loss'],
        'best_for': ['hiding portfolio pain', 'pretending everything is fine'],
        'crypto_examples': [
            {'text': 'Down 90% but telling family crypto is doing great'}
        ]
    },
    'roll-safe-think-about-it': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['bad-logic', 'irony', 'copium'],
        'best_for': ['flawed logic', 'galaxy brain bad takes'],
        'crypto_examples': [
            {'text': 'Cant lose money if you never sell'},
            {'text': 'Cant get rugged if you are the rug'}
        ]
    },
    'always-has-been': {
        'sentiment': ['bearish'],
        'humor_type': 'revelation',
        'crypto_tags': ['revelation', 'truth', 'realization'],
        'best_for': ['sudden realizations', 'revealing obvious truths'],
        'crypto_examples': [
            {'astronaut1': 'Wait, its all speculation?', 'astronaut2': 'Always has been'}
        ]
    },
    'surprised-pikachu': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['obvious', 'predictable', 'scam'],
        'best_for': ['predictable outcomes', 'obvious scams'],
        'crypto_examples': [
            {'setup': 'Invested in obvious rugpull', 'reaction': 'Got rugged'}
        ]
    },
    'woman-yelling-at-cat': {
        'sentiment': ['bearish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['argument', 'blame', 'dyor'],
        'best_for': ['blame arguments', 'trader vs market'],
        'crypto_examples': [
            {'woman': 'You said it was safe!', 'cat': 'I said DYOR'}
        ]
    },
    'boardroom-meeting-suggestion': {
        'sentiment': ['bearish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['truth', 'unpopular-opinion', 'corporate'],
        'best_for': ['unpopular truths', 'getting punished for honesty'],
        'crypto_examples': [
            {'boss': 'How do we fix the token price?', 'suggestion': 'Stop printing tokens', 'result': 'Thrown out window'}
        ]
    },
    'grus-plan': {
        'sentiment': ['bearish'],
        'humor_type': 'progression',
        'crypto_tags': ['plan', 'backfire', 'trading'],
        'best_for': ['plans that backfire', 'trading gone wrong'],
        'crypto_examples': [
            {'step1': 'Buy the dip', 'step2': 'It dips more', 'step3': 'Buy more dip', 'step4': 'Liquidated'}
        ]
    },
    'panik-kalm-panik': {
        'sentiment': ['bearish'],
        'humor_type': 'progression',
        'crypto_tags': ['panic', 'volatility', 'emotions'],
        'best_for': ['emotional rollercoaster', 'market volatility'],
        'crypto_examples': [
            {'panik1': 'BTC -10%', 'kalm': 'It recovered', 'panik2': 'BTC -20%'}
        ]
    },
    'leonardo-dicaprio-cheers': {
        'sentiment': ['bullish'],
        'humor_type': 'reaction',
        'crypto_tags': ['celebration', 'gains', 'cheers'],
        'best_for': ['celebrating wins', 'toasting to gains'],
        'crypto_examples': [
            {'text': 'Heres to everyone who bought the dip'}
        ]
    },
    'spongebob-ight-imma-head-out': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['exit', 'nope', 'leaving'],
        'best_for': ['leaving bad situations', 'noping out'],
        'crypto_examples': [
            {'text': 'When the project announces another delay'}
        ]
    },
    'the-rock-driving': {
        'sentiment': ['bearish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['shock', 'unexpected', 'conversation'],
        'best_for': ['unexpected revelations', 'shocking statements'],
        'crypto_examples': [
            {'rock1': 'Hows your portfolio?', 'passenger': 'I went 100x long', 'rock2': '...'}
        ]
    },
    'im-the-captain-now': {
        'sentiment': ['bullish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['takeover', 'dominance', 'power'],
        'best_for': ['taking control', 'power shifts'],
        'crypto_examples': [
            {'text': 'Look at me. Im the whale now.'}
        ]
    },
    'blank-nut-button': {
        'sentiment': ['bullish', 'bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['impulse', 'fomo', 'instant'],
        'best_for': ['impulsive decisions', 'instant reactions'],
        'crypto_examples': [
            {'button': 'APE INTO NEW MEMECOIN'}
        ]
    },
    'the-scroll-of-truth': {
        'sentiment': ['bearish'],
        'humor_type': 'revelation',
        'crypto_tags': ['truth', 'denial', 'copium'],
        'best_for': ['uncomfortable truths', 'rejecting reality'],
        'crypto_examples': [
            {'scroll': 'Your altcoin is never coming back'}
        ]
    },
    'types-of-headaches-meme': {
        'sentiment': ['bearish'],
        'humor_type': 'label',
        'crypto_tags': ['pain', 'frustration', 'annoyance'],
        'best_for': ['things that cause headaches', 'crypto frustrations'],
        'crypto_examples': [
            {'fourth': 'Checking portfolio every 5 minutes'}
        ]
    },
    'left-exit-12-off-ramp': {
        'sentiment': ['bearish'],
        'humor_type': 'comparison',
        'crypto_tags': ['bad-decision', 'impulsive', 'choice'],
        'best_for': ['making wrong choices', 'impulsive decisions'],
        'crypto_examples': [
            {'straight': 'Responsible investing', 'exit': 'YOLO into shitcoin'}
        ]
    },
    'yall-got-any-more-of-that': {
        'sentiment': ['bullish'],
        'humor_type': 'reaction',
        'crypto_tags': ['addiction', 'craving', 'degen'],
        'best_for': ['craving more of something', 'degen addiction'],
        'crypto_examples': [
            {'text': 'Yall got any more of that hopium?'}
        ]
    },
    'i-bet-hes-thinking-about-other-women': {
        'sentiment': ['bearish'],
        'humor_type': 'dialogue',
        'crypto_tags': ['obsession', 'thoughts', 'trading'],
        'best_for': ['what traders really think about', 'crypto obsession'],
        'crypto_examples': [
            {'her': 'I bet hes thinking about other women', 'him': 'What if I had bought BTC in 2011'}
        ]
    },
    'theyre-the-same-picture': {
        'sentiment': ['bearish'],
        'humor_type': 'comparison',
        'crypto_tags': ['comparison', 'identical', 'irony'],
        'best_for': ['showing two things are the same', 'ironic comparisons'],
        'crypto_examples': [
            {'pic1': 'Crypto trading', 'pic2': 'Gambling'}
        ]
    },
    'grandma-finds-the-internet': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['confusion', 'discovery', 'boomer'],
        'best_for': ['discovering something online', 'confusion reactions'],
        'crypto_examples': [
            {'text': 'Grandma discovering NFTs'}
        ]
    },
    'this-is-where-id-put-my-trophy-if-i-had-one': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['missing', 'longing', 'gains'],
        'best_for': ['something you want but dont have', 'missed opportunities'],
        'crypto_examples': [
            {'top': 'This is where Id put my gains', 'bottom': 'IF I HAD ANY'}
        ]
    },
    'bernie-i-am-once-again-asking-for-your-support': {
        'sentiment': ['bearish'],
        'humor_type': 'reaction',
        'crypto_tags': ['asking', 'persistence', 'begging'],
        'best_for': ['repeatedly asking for something', 'persistent requests'],
        'crypto_examples': [
            {'text': 'I am once again asking you to buy the dip'}
        ]
    }
}

# Default taxonomy for memes not in mapping
default_taxonomy = {
    'sentiment': ['bearish'],
    'humor_type': 'reaction',
    'crypto_tags': ['crypto', 'trading'],
    'best_for': ['general crypto situations'],
    'crypto_examples': []
}

# Update templates
updated = 0
for template in data['templates']:
    slug = template['slug']

    if slug in taxonomy_mapping:
        tax = taxonomy_mapping[slug]
    else:
        tax = default_taxonomy

    template['sentiment'] = tax['sentiment']
    template['humor_type'] = tax['humor_type']
    template['crypto_tags'] = tax['crypto_tags']
    template['best_for'] = tax['best_for']
    template['crypto_examples'] = tax['crypto_examples']
    updated += 1

# Update version
data['version'] = '3.0'
data['taxonomy_version'] = 'meme-categories-crypto.md v2.0'

# Save
with open('data/imgflip_memes/templates_merged.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f'Updated {updated} templates with taxonomy fields')
print(f'Fields added: sentiment, humor_type, crypto_tags, best_for, crypto_examples')
