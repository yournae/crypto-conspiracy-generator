import os
import json
from typing import Dict, List

_client = None
MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() == "true"
AI_PROVIDER = os.getenv("AI_PROVIDER", "openai")


def get_client():
    """Lazy initialization of AI client"""
    global _client
    if _client is None:
        if MOCK_MODE:
            return None
        
        if AI_PROVIDER == "openai":
            import openai
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not set")
            _client = openai.OpenAI(api_key=api_key)
        elif AI_PROVIDER == "anthropic":
            import anthropic
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY not set")
            _client = anthropic.Anthropic(api_key=api_key)
    
    return _client


CONSPIRACY_CATEGORIES = [
    "satoshi",
    "illuminati",
    "aliens",
    "time-travel",
    "simulation",
    "government",
    "ai-takeover",
    "quantum",
]


def generate_conspiracy(prompt: str = None, category: str = None) -> Dict:
    """Generate a conspiracy theory using AI"""
    
    if MOCK_MODE:
        return _mock_generate_conspiracy(prompt, category)
    
    if not category:
        category = "satoshi"
    
    system_prompt = """You are a creative conspiracy theory generator for cryptocurrency. 
Your job is to generate plausible but entertaining conspiracy theories about crypto, blockchain, and finance.
Generate theories that are:
- Creative and entertaining
- Based on real patterns or coincidences
- Potentially predictive (might actually come true)
- Satirical but thought-provoking

Return response as JSON with this structure:
{
    "title": "catchy title",
    "theory": "detailed theory (2-3 paragraphs)",
    "category": "category name",
    "confidence": 0.0-1.0,
    "keywords": ["keyword1", "keyword2"],
    "predictions": [
        {"prediction": "specific prediction", "target_date": "2025-Q2"}
    ],
    "evidence": [
        {"source": "on-chain|social-media|pattern|coincidence", "description": "evidence description", "strength": 0.0-1.0}
    ]
}"""
    
    user_prompt = f"""Generate a conspiracy theory about cryptocurrency.
Category: {category}
{f'Prompt: {prompt}' if prompt else ''}

Make it creative, entertaining, and potentially predictive."""
    
    client = get_client()
    
    if AI_PROVIDER == "openai":
        message = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.9,
            max_tokens=2000
        )
        response_text = message.choices[0].message.content
    elif AI_PROVIDER == "anthropic":
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            messages=[
                {"role": "user", "content": f"{system_prompt}\n\n{user_prompt}"}
            ]
        )
        response_text = message.content[0].text
    
    try:
        result = json.loads(response_text)
        return result
    except json.JSONDecodeError:
        return _mock_generate_conspiracy(prompt, category)


def _mock_generate_conspiracy(prompt: str = None, category: str = None) -> Dict:
    """Mock conspiracy generation for testing"""
    
    if not category:
        category = "satoshi"
    
    mock_theories = {
        "satoshi": {
            "title": "Satoshi is an AI from the Future",
            "theory": "Satoshi Nakamoto's perfect English, mathematical precision, and disappearance at exactly the right time suggest he was an AI sent back from 2140 to create Bitcoin. The whitepaper contains hidden messages in the spacing and punctuation that only become visible when analyzed with quantum computing. Bitcoin's 21 million cap is suspiciously close to the number of atoms in a specific quantum state.",
            "category": "satoshi",
            "confidence": 0.42,
            "keywords": ["satoshi", "ai", "time-travel", "whitepaper"],
            "predictions": [
                {"prediction": "Satoshi will reveal himself in 2027", "target_date": "2027"},
                {"prediction": "Bitcoin will reach $1M due to AI adoption", "target_date": "2025-Q4"}
            ],
            "evidence": [
                {"source": "pattern", "description": "Satoshi's posts follow a 24-hour cycle suggesting non-human sleep patterns", "strength": 0.3},
                {"source": "coincidence", "description": "Bitcoin launched exactly 9 years before AI boom", "strength": 0.2}
            ]
        },
        "illuminati": {
            "title": "Crypto is Illuminati's New World Order",
            "theory": "The Illuminati created cryptocurrency to track all financial transactions globally. Every major crypto exchange is secretly owned by the same shadow organization. The logos of major coins contain hidden symbols that activate sleeper agents in the crypto community.",
            "category": "illuminati",
            "confidence": 0.35,
            "keywords": ["illuminati", "nwo", "control", "tracking"],
            "predictions": [
                {"prediction": "All crypto will be banned by 2026", "target_date": "2026"},
                {"prediction": "Central bank digital currencies will replace crypto", "target_date": "2025-Q3"}
            ],
            "evidence": [
                {"source": "pattern", "description": "All major exchanges have 3-letter tickers", "strength": 0.15},
                {"source": "coincidence", "description": "Bitcoin whitepaper released on 10/31 (Illuminati day)", "strength": 0.1}
            ]
        },
        "aliens": {
            "title": "Aliens Invented Blockchain",
            "theory": "Blockchain technology is too perfect to be human-made. Aliens seeded the technology through Satoshi Nakamoto. The distributed ledger concept mirrors how alien civilizations communicate across galaxies. Proof: the hash rate of Bitcoin matches the frequency of signals from Proxima Centauri.",
            "category": "aliens",
            "confidence": 0.28,
            "keywords": ["aliens", "extraterrestrial", "blockchain", "signals"],
            "predictions": [
                {"prediction": "First alien contact will happen via blockchain", "target_date": "2028"},
                {"prediction": "Crypto will become universal currency for interstellar trade", "target_date": "2030"}
            ],
            "evidence": [
                {"source": "coincidence", "description": "Bitcoin's genesis block contains hidden message", "strength": 0.2},
                {"source": "pattern", "description": "Crypto adoption follows Fibonacci sequence", "strength": 0.25}
            ]
        }
    }
    
    if category in mock_theories:
        return mock_theories[category]
    
    return mock_theories["satoshi"]


def analyze_prediction_accuracy(prediction: str, outcome: str) -> float:
    """Analyze how accurate a prediction was (0-1 scale)"""
    
    if MOCK_MODE:
        return 0.5
    
    prompt = f"""Rate the accuracy of this crypto prediction on a scale of 0-1.
Prediction: {prediction}
Outcome: {outcome}

Return ONLY a number between 0 and 1."""
    
    client = get_client()
    
    if AI_PROVIDER == "openai":
        message = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=10
        )
        response_text = message.choices[0].message.content
    elif AI_PROVIDER == "anthropic":
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=10,
            messages=[{"role": "user", "content": prompt}]
        )
        response_text = message.content[0].text
    
    try:
        score = float(response_text.strip())
        return max(0.0, min(1.0, score))
    except:
        return 0.5
