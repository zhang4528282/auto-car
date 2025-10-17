import re
from typing import Optional


INTENTS = {
    'forward': [r'前进', r'向前', r'forward', r'go\s+ahead'],
    'back': [r'后退', r'向后', r'back', r'reverse'],
    'left': [r'左转', r'向左', r'left'],
    'right': [r'右转', r'向右', r'right'],
    'stop': [r'停止', r'停', r'刹车', r'stop', r'halt'],
    'faster': [r'加速', r'快点', r'faster', r'speed\s*up'],
    'slower': [r'减速', r'慢点', r'slower', r'slow\s*down'],
}


def _match_intent(text: str) -> Optional[str]:
    t = text.strip().lower()
    for intent, patterns in INTENTS.items():
        for p in patterns:
            if re.search(p, t):
                return intent
    return None


def _parse_speed(text: str) -> Optional[float]:
    # 支持："速度 50", "speed 0.7", "speed 70%", "速度百分之 60"
    t = text.lower()
    # float 0..1 (prefer decimal before percentage to avoid grabbing '0' as 0%)
    m = re.search(r'(?:速度|speed)[^\d]*([01](?:\.\d+)?)', t)
    if m:
        v = float(m.group(1))
        return max(0.0, min(1.0, v))
    # percentage
    m = re.search(r'(?:速度|speed)[^\d%]*(\d{1,3})\s*%?', t)
    if m:
        v = float(m.group(1)) / 100.0
        return max(0.0, min(1.0, v))
    return None


def parse_command(text: str, current_speed: float = 0.5) -> Optional[dict]:
    """Parse free text into control JSON command.

    Returns a dict like {action:'move', dir:'forward', speed:0.6} or {action:'stop'}
    or None if nothing matched.
    """
    if not text or not text.strip():
        return None
    intent = _match_intent(text)
    if intent is None:
        # speed-only
        sp = _parse_speed(text)
        if sp is not None:
            return {"action": "move", "dir": "forward", "speed": sp}
        return None

    if intent == 'stop':
        return {"action": "stop"}

    # adjust speed
    if intent in ('faster', 'slower'):
        delta = 0.1 if intent == 'faster' else -0.1
        sp = max(0.0, min(1.0, current_speed + delta))
        return {"action": "move", "dir": "forward", "speed": sp}

    # directional moves
    sp = _parse_speed(text) or current_speed
    return {"action": "move", "dir": intent, "speed": sp}
