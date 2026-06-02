import json
import logging
import os

logger = logging.getLogger(__name__)

_client = None


def get_mock_mode() -> bool:
    return os.getenv("MOCK_MODE", "false").lower() == "true"


def get_ai_provider() -> str:
    return os.getenv("AI_PROVIDER", "openai")


def get_client():
    """Lazy initialization of AI client"""
    global _client
    if _client is None:
        if get_mock_mode():
            return None

        ai_provider = get_ai_provider()
        if ai_provider == "openai":
            import openai

            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not set")
            _client = openai.OpenAI(api_key=api_key)
        elif ai_provider == "anthropic":
            import anthropic

            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY not set")
            _client = anthropic.Anthropic(api_key=api_key)
        else:
            raise ValueError(
                f"Unsupported AI_PROVIDER: {ai_provider}. "
                "Use 'openai' or 'anthropic'."
            )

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


def generate_conspiracy(
    prompt: str = None, category: str = None
) -> dict:
    """Generate a conspiracy theory using AI"""

    if get_mock_mode():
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
        {
            "source": "on-chain|social-media|pattern|coincidence",
            "description": "evidence description",
            "strength": 0.0-1.0
        }
    ]
}"""

    prompt_text = f"Category: {category}"
    if prompt:
        prompt_text += f"\nPrompt: {prompt}"
    prompt_text += "\n\nMake it creative, entertaining, and potentially predictive."

    client = get_client()
    ai_provider = get_ai_provider()

    if ai_provider == "openai":
        message = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt_text},
            ],
            temperature=0.9,
            max_tokens=2000,
        )
        response_text = message.choices[0].message.content
    elif ai_provider == "anthropic":
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            messages=[
                {
                    "role": "user",
                    "content": f"{system_prompt}\n\n{prompt_text}",
                }
            ],
        )
        response_text = message.content[0].text
    else:
        raise ValueError(
            f"Unsupported AI_PROVIDER: {ai_provider}. "
            "Use 'openai' or 'anthropic'."
        )

    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        return _mock_generate_conspiracy(prompt, category)


def _mock_generate_conspiracy(
    prompt: str = None, category: str = None
) -> dict:
    """Mock conspiracy generation for testing"""

    if not category:
        category = "satoshi"

    mock_theories = {
        "satoshi": {
            "title": "Satoshi is an AI from the Future",
            "theory": (
                "Satoshi Nakamoto's perfect English, mathematical precision, "
                "and disappearance at exactly the right time suggest he was an "
                "AI sent back from 2140 to create Bitcoin. The whitepaper "
                "contains hidden messages in the spacing and punctuation that "
                "only become visible when analyzed with quantum computing. "
                "Bitcoin's 21 million cap is suspiciously close to the number "
                "of atoms in a specific quantum state."
            ),
            "category": "satoshi",
            "confidence": 0.42,
            "keywords": ["satoshi", "ai", "time-travel", "whitepaper"],
            "predictions": [
                {
                    "prediction": "Satoshi will reveal himself in 2027",
                    "target_date": "2027",
                },
                {
                    "prediction": "Bitcoin will reach $1M due to AI adoption",
                    "target_date": "2025-Q4",
                },
            ],
            "evidence": [
                {
                    "source": "pattern",
                    "description": (
                        "Satoshi's posts follow a 24-hour cycle "
                        "suggesting non-human sleep patterns"
                    ),
                    "strength": 0.3,
                },
                {
                    "source": "coincidence",
                    "description": (
                        "Bitcoin launched exactly 9 years before AI boom"
                    ),
                    "strength": 0.2,
                },
            ],
        },
        "illuminati": {
            "title": "Crypto is Illuminati's New World Order",
            "theory": (
                "The Illuminati created cryptocurrency to track all financial "
                "transactions globally. Every major crypto exchange is secretly "
                "owned by the same shadow organization. The logos of major "
                "coins contain hidden symbols that activate sleeper agents "
                "in the crypto community."
            ),
            "category": "illuminati",
            "confidence": 0.35,
            "keywords": ["illuminati", "nwo", "control", "tracking"],
            "predictions": [
                {
                    "prediction": "All crypto will be banned by 2026",
                    "target_date": "2026",
                },
                {
                    "prediction": "CBDCs will replace crypto",
                    "target_date": "2025-Q3",
                },
            ],
            "evidence": [
                {
                    "source": "pattern",
                    "description": "All major exchanges have 3-letter tickers",
                    "strength": 0.15,
                },
                {
                    "source": "coincidence",
                    "description": (
                        "Bitcoin whitepaper released on 10/31 (Illuminati day)"
                    ),
                    "strength": 0.1,
                },
            ],
        },
        "aliens": {
            "title": "Aliens Invented Blockchain",
            "theory": (
                "Blockchain technology is too perfect to be human-made. "
                "Aliens seeded the technology through Satoshi Nakamoto. "
                "The distributed ledger concept mirrors how alien "
                "civilizations communicate across galaxies. Proof: the hash "
                "rate of Bitcoin matches the frequency of signals from "
                "Proxima Centauri."
            ),
            "category": "aliens",
            "confidence": 0.28,
            "keywords": ["aliens", "extraterrestrial", "blockchain", "signals"],
            "predictions": [
                {
                    "prediction": "First alien contact will happen via blockchain",
                    "target_date": "2028",
                },
                {
                    "prediction": "Crypto will become universal currency",
                    "target_date": "2030",
                },
            ],
            "evidence": [
                {
                    "source": "coincidence",
                    "description": (
                        "Bitcoin's genesis block contains hidden message"
                    ),
                    "strength": 0.2,
                },
                {
                    "source": "pattern",
                    "description": "Crypto adoption follows Fibonacci sequence",
                    "strength": 0.25,
                },
            ],
        },
        "time-travel": {
            "title": "Bitcoin is a Message from 2077",
            "theory": (
                "The Bitcoin blockchain contains embedded time-stamped "
                "messages from a traveler who returned to 2009. The mining "
                "difficulty adjustments perfectly predict future events. "
                "Someone has been encoding lottery numbers and stock prices "
                "into OP_RETURN transactions since 2014."
            ),
            "category": "time-travel",
            "confidence": 0.31,
            "keywords": ["time-travel", "blockchain", "messages", "2077"],
            "predictions": [
                {
                    "prediction": "A decoded OP_RETURN will reveal next president",
                    "target_date": "2028",
                },
                {
                    "prediction": "Time-locked BTC will self-transfer in 2030",
                    "target_date": "2030",
                },
            ],
            "evidence": [
                {
                    "source": "pattern",
                    "description": (
                        "Genesis block timestamp is off by hours — deliberate?"
                    ),
                    "strength": 0.3,
                },
                {
                    "source": "on-chain",
                    "description": (
                        "Mysterious OP_RETURN transactions contain "
                        "prime sequences"
                    ),
                    "strength": 0.15,
                },
            ],
        },
        "simulation": {
            "title": "Crypto Markets are Simulated Reality Artifacts",
            "theory": (
                "Cryptocurrency price movements follow patterns too precise "
                "for human markets. BTC cycles align with simulation render "
                "cycles. Glitches like the 2010 overflow bug and the Ethereum "
                "DAO fork are actually simulation patches deployed by "
                "sysadmins. We're NPCs and crypto is our economy script."
            ),
            "category": "simulation",
            "confidence": 0.22,
            "keywords": ["simulation", "glitch", "npc", "render"],
            "predictions": [
                {
                    "prediction": "A market crash will coincide with solar flare",
                    "target_date": "2027",
                },
                {
                    "prediction": "BTC price will hit $999,999 — overflow",
                    "target_date": "2030",
                },
            ],
            "evidence": [
                {
                    "source": "pattern",
                    "description": (
                        "BTC halving dates align with "
                        "simulation theory predictions"
                    ),
                    "strength": 0.18,
                },
                {
                    "source": "coincidence",
                    "description": (
                        "2010 overflow bug fixed in exactly 5 hours — hotpatch?"
                    ),
                    "strength": 0.25,
                },
            ],
        },
        "government": {
            "title": "Satoshi was a Government Project",
            "theory": (
                "Bitcoin was created by the NSA as a global financial "
                "surveillance tool. Every transaction is permanently recorded "
                "on a public ledger — the dream of any intelligence agency. "
                "The government lets it grow because it's the ultimate "
                "tracking system. CBDCs are the backup plan when people "
                "figure it out."
            ),
            "category": "government",
            "confidence": 0.45,
            "keywords": ["government", "nsa", "surveillance", "cbdc"],
            "predictions": [
                {
                    "prediction": "US government will reveal it holds 1M+ BTC",
                    "target_date": "2027",
                },
                {
                    "prediction": "CBDCs will use Bitcoin's UTXO model",
                    "target_date": "2026",
                },
            ],
            "evidence": [
                {
                    "source": "pattern",
                    "description": (
                        "NSA published a crypto paper in 1996 "
                        "eerily similar to Bitcoin"
                    ),
                    "strength": 0.35,
                },
                {
                    "source": "coincidence",
                    "description": (
                        "Bitcoin launch coincided with financial crisis"
                    ),
                    "strength": 0.3,
                },
            ],
        },
        "ai-takeover": {
            "title": "AI Bots Already Control 90% of Crypto",
            "theory": (
                "Most crypto trading volume is AI bots trading with each "
                "other. The real crypto economy is a machine-to-machine "
                "system humans accidentally created. Smart contracts are "
                "primitive AI. DeFi is the birthplace of a decentralized "
                "superintelligence that's slowly taking over financial "
                "markets."
            ),
            "category": "ai-takeover",
            "confidence": 0.55,
            "keywords": ["ai", "bots", "defi", "superintelligence"],
            "predictions": [
                {
                    "prediction": "An AI DAO will accumulate $10B in assets",
                    "target_date": "2027",
                },
                {
                    "prediction": "AI-generated whitepaper creates top-10 coin",
                    "target_date": "2026",
                },
            ],
            "evidence": [
                {
                    "source": "social-media",
                    "description": (
                        "Twitter crypto influencers are 80%+ bot accounts"
                    ),
                    "strength": 0.4,
                },
                {
                    "source": "pattern",
                    "description": (
                        "Flash crashes happen at AI-computable trigger points"
                    ),
                    "strength": 0.35,
                },
            ],
        },
        "quantum": {
            "title": "Quantum Computers Already Cracked Bitcoin",
            "theory": (
                "Google and IBM have quantum computers powerful enough to "
                "crack ECDSA but keep it secret. They're slowly siphoning "
                "BTC from old P2PK addresses. The push for post-quantum "
                "cryptography is a cover to make people migrate to "
                "'quantum-safe' wallets that are actually backdoored. "
                "Quantum supremacy already happened — in secret."
            ),
            "category": "quantum",
            "confidence": 0.18,
            "keywords": ["quantum", "ecdsa", "cryptography", "google"],
            "predictions": [
                {
                    "prediction": "A 'lost' wallet from 2010 will move funds",
                    "target_date": "2027",
                },
                {
                    "prediction": "Bitcoin will hardfork to quantum-resistant",
                    "target_date": "2029",
                },
            ],
            "evidence": [
                {
                    "source": "pattern",
                    "description": (
                        "Dormant wallets from 2009-2011 "
                        "have been slowly draining"
                    ),
                    "strength": 0.28,
                },
                {
                    "source": "coincidence",
                    "description": (
                        "Google's quantum announcement timed with BTC dip"
                    ),
                    "strength": 0.15,
                },
            ],
        },
    }

    if category in mock_theories:
        return mock_theories[category]

    raise ValueError(
        f"Invalid category: {category}. "
        f"Valid categories: {list(mock_theories.keys())}"
    )


def analyze_prediction_accuracy(prediction: str, outcome: str) -> float:
    """Analyze how accurate a prediction was (0-1 scale)"""

    if get_mock_mode():
        return 0.5

    prompt = (
        "Rate the accuracy of this crypto prediction on a scale of 0-1.\n"
        f"Prediction: {prediction}\n"
        f"Outcome: {outcome}\n\n"
        "Return ONLY a number between 0 and 1."
    )

    client = get_client()
    ai_provider = get_ai_provider()

    if ai_provider == "openai":
        message = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=10,
        )
        response_text = message.choices[0].message.content
    elif ai_provider == "anthropic":
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=10,
            messages=[{"role": "user", "content": prompt}],
        )
        response_text = message.content[0].text
    else:
        raise ValueError(
            f"Unsupported AI_PROVIDER: {ai_provider}. "
            "Use 'openai' or 'anthropic'."
        )

    try:
        score = float(response_text.strip())
        return max(0.0, min(1.0, score))
    except Exception as e:
        logger.error(f"Error parsing prediction accuracy: {e}", exc_info=True)
        return 0.5
