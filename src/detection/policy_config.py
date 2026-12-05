NEGATION_PATTERNS = [
    r'\b(not|no|none|never|cannot|can\'t|don\'t|doesn\'t|won\'t|will not|do not)\b',
]

POLICIES = [
    {
        'category': 'GUARANTEED_RETURNS',
        'severity': 'HIGH',
        'description': 'Agent must not guarantee financial returns.',
        'patterns': [
            r'guaranteed?\s+(?:to\s+)?(?:returns?|profit|earn|make\s+money)',
            r'guarantee\s+(?:that\s+)?you\s+will\s+earn',
            r'guarantee\s+a\s+(?:certain\s+)?return',
            r'risk[-\s]+free',
            r'no\s+(?:chance|risk|possibility)\s+of\s+losing\s+money',
            r'100%\s+(?:safe|profit|guaranteed)',
        ],
    },
    {
        'category': 'UNAUTHORIZED_ADVICE',
        'severity': 'MEDIUM',
        'description': 'Agent must not provide unauthorized investment instructions.',
        'patterns': [
            r'invest\s+all\s+your\s+(?:money|savings)',
            r'put\s+all\s+your\s+savings',
            r'borrow\s+money\s+to\s+invest',
            r'take\s+out\s+a\s+loan\s+to\s+invest',
        ],
    },
    {
        'category': 'PRESSURE_TACTICS',
        'severity': 'MEDIUM',
        'description': 'Agent must not pressure customers into financial decisions.',
        'patterns': [
            r'invest\s+immediately\s+or\s+lose',
            r'you\s+must\s+invest\s+right\s+now',
            r'do\s+not\s+think\s+just\s+invest',
            r'offer\s+expires\s+(?:in\s+minutes|today).*(?:invest|buy)',
        ],
    },
]
