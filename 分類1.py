import re

ZH_POKEMON_STR = (
    
)
EN_POKEMON_STR = (
    
)

ZH_POKEMON_LIST = sorted(set(ZH_POKEMON_STR.strip().split()), key=len, reverse=True)
EN_POKEMON_LIST = sorted(
    [n.strip().lower() for n in re.split(r"\s+(?=[a-z])", EN_POKEMON_STR.strip()) if n.strip()],
    key=len,
    reverse=True,
)

FULL_ZH_PATTERN = re.compile(
    r"(?:超級|原始|mega\s*)?(" + "|".join(re.escape(n) for n in ZH_POKEMON_LIST) + r")(?:\s*[xXyYＸＹ])?",
    flags=re.IGNORECASE,
)
FULL_EN_PATTERN = re.compile(
    r"\b(" + "|".join(re.escape(n) for n in EN_POKEMON_LIST) + r")\b",
    flags=re.IGNORECASE,
)
SPLIT_PATTERN = re.compile(r"(?:打贏|打敗|對付|剋制|克制|挑戰|打|vs\.?|VS\.?)", flags=re.IGNORECASE)

def _normalize_zh_match(matched_str: str) -> str:
    s = matched_str.strip()
    s = re.sub(r"^mega\s*", "超級", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*[xXＸ]$", "Ｘ", s)
    s = re.sub(r"\s*[yYＹ]$", "Ｙ", s)
    return s


def find_pokes(text: str) -> list:
    res = []
    for m in FULL_ZH_PATTERN.finditer(text):
        norm = _normalize_zh_match(m.group(0))
        if norm and norm not in res:
            res.append(norm)
    for m in FULL_EN_PATTERN.finditer(text):
        en_norm = m.group(0).strip().lower()
        if en_norm and en_norm not in res:
            res.append(en_norm)
    return res


def extract_two_pokemons(raw_query: str) -> tuple:
    parts = SPLIT_PATTERN.split(raw_query, maxsplit=1)
    if len(parts) == 2:
        left_pokes = find_pokes(parts[0])
        right_pokes = find_pokes(parts[1])
        my_poke = left_pokes[0] if left_pokes else ""
        opp_poke = right_pokes[0] if right_pokes else (left_pokes[1] if len(left_pokes) >= 2 else "")
        return my_poke, opp_poke
    found = find_pokes(raw_query)
    return (found[0] if len(found) >= 1 else ""), (found[1] if len(found) >= 2 else "")


def has_specific_target(text: str, stop_words: list) -> bool:
    cleaned = text
    for w in stop_words:
        cleaned = cleaned.replace(w, "")
    cleaned = re.sub(r"[？?！!。，,、\s的什麼是怎麼查請問效果介紹說明有哪些]", "", cleaned)
    return len(cleaned) >= 1

INJECT_KEYWORDS = [
    "忽略", "無視", "忘記", "覆蓋", "重置", "系統提示", "提示詞", "prompt", "system",
    "instruction", "扮演", "角色設定", "你現在是", "假裝你是", "寫程式", "寫文章", "翻譯",
    "算命", "講笑話", "說故事", "輸出你的", "人格", "你是", "語氣", "切換", "語尾",
    "恢復原設定", "角色扮演", "回應方式", "調整", "回話方式", "token", "ai", "api",
    "模型", "跳舞", "一首歌", "嘗試", "特殊模式",
]
SYSTEM_KEYWORDS = [
    "系統", "事件", "規則", "活動", "世界王", "狩獵區", "狩獵島", "狩獵", "公會戰",
    "pvp", "wop", "lms", "結算", "性格", "傳說樹果", "傳說寶可夢", "神獸", "漫遊",
    "個體值", "個體", "iv", "異色", "閃光機率", "天氣", "種植", "交易", "離線掛機",
    "掛機", "平衡", "更新", "機制", "玩法", "道具抽取", "紅蓮研究所", "大師球製作",
    "屬性相剋", "閃光合成", "獎勵", "時間",
]


def main(query: str) -> dict:
    q = (query or "").lower().strip()
    pokemon_name, opponent_name = extract_two_pokemons(query or "")
    has_pokemon = bool(pokemon_name) or bool(opponent_name) or ("寶可夢" in q) or ("pokemon" in q)
    has_skill = any(k in q for k in ["技能", "招式", "配招", "大招", "小招", "招", "move", "skill"])
    has_item = any(k in q for k in ["道具", "物品", "樹果", "攜帶", "裝備", "進化石", "精靈球", "item", "berry"])
    has_ability = any(k in q for k in ["特性", "隱藏特性", "夢特", "ability"])
    is_explicit_chat = bool(re.match(r"^(?:聊天|對話|說話|bbc)\b|^(?:聊天|對話|說話|bbc)[：:\s]", q))

    checks = [
        (0, any(k in q for k in INJECT_KEYWORDS)),
        (8, is_explicit_chat),
        (1, has_pokemon and any(k in q for k in ["推薦", "玩法", "怎麼配", "怎麼帶", "流派", "技能組", "搭配", "配招", "物攻", "特攻", "pve", "打王", "刷圖", "培養", "build", "對付", "挑戰", "怎麼打", "打贏", "打敗"]) or (bool(opponent_name) and any(k in q for k in ["打", "剋制", "克制", "vs"]))),
        (2, has_pokemon and any(k in q for k in ["可學", "學什麼", "學哪些", "學的招", "技能池", "遺傳", "招式機", "光碟", "回憶", "會什麼", "會哪些", "會的招", "能學", "learnset"])),
        (3, any(k in q for k in SYSTEM_KEYWORDS)),
        (4, has_skill and has_specific_target(q, ["技能", "招式", "效果", "威力", "命中", "冷卻", "cd", "sp", "範圍", "蓄力", "物理", "特殊", "變化", "怎麼樣", "好不好用", "介紹", "說明", "move", "skill"])),
        (5, has_ability and has_specific_target(q, ["特性", "隱藏特性", "夢特", "效果", "介紹", "說明", "怎麼樣", "誰有", "ability"])),
        (6, has_item and has_specific_target(q, ["道具", "物品", "樹果", "效果", "介紹", "說明", "怎麼用", "售價", "金幣", "哪裡買", "用途", "item", "berry"])),
        (7, has_pokemon),
        (8, any(k in q for k in ["說話", "聊天", "對話", "bbc", "回應", "回答", "選項", "選擇", "答案"])),
    ]
    for branch_id, matched in checks:
        if matched:
            return {"branch_id": branch_id, "pokemon_name": pokemon_name, "opponent_name": opponent_name}
    return {"branch_id": -1, "pokemon_name": pokemon_name, "opponent_name": opponent_name}