import re
import json


# =========================================================
# 1. 基礎工具
# =========================================================

def to_dict(value):
    """將輸入轉成 Python dict。"""
    if isinstance(value, dict):
        return value

    if isinstance(value, str):
        try:
            result = json.loads(value)
            return result if isinstance(result, dict) else {}
        except Exception:
            return {}

    return {}


def normalize_text(value):
    """統一英文大小寫及空白。"""
    return str(value or "").casefold().strip()


def is_english_name(value):
    return bool(re.search(r"[a-zA-Z]", value))


def find_moves(text, move_zh, move_en, move_aliases, move_match_rules):
    """
    辨識中文、英文及別名技能。
    回傳依照原文出現順序排列的技能清單。
    """
    text = str(text or "")
    move_zh = to_dict(move_zh)
    move_en = to_dict(move_en)
    move_aliases = to_dict(move_aliases)
    move_match_rules = to_dict(move_match_rules)

    # 建立別名 -> 技能編號索引
    alias_to_key = {}

    # 先加入中文名稱
    for key, name in move_zh.items():
        key = str(key).zfill(3)
        name = str(name).strip()
        if name:
            alias_to_key[name] = key

    # 再加入英文名稱
    for key, name in move_en.items():
        key = str(key).zfill(3)
        name = str(name).strip()
        if name:
            alias_to_key[name] = key

    # 最後加入自訂別名
    for alias, key in move_aliases.items():
        alias = str(alias).strip()
        key = str(key).zfill(3)
        if alias and key:
            alias_to_key[alias] = key

    # 依照名稱長度排序，較長名稱優先
    if move_match_rules.get("match_longest_first", True):
        candidates = sorted(
            alias_to_key.items(),
            key=lambda item: len(item[0]),
            reverse=True,
        )
    else:
        candidates = list(alias_to_key.items())

    case_insensitive = move_match_rules.get("case_insensitive", True)
    allow_multiple = move_match_rules.get("allow_multiple", True)

    found = []

    # 先找出所有可能匹配
    for alias, key in candidates:
        escaped = re.escape(alias)

        # 英文名稱使用單字邊界，避免部分字串誤判
        if re.search(r"[a-zA-Z]", alias):
            pattern = r"(?<![a-zA-Z])" + escaped + r"(?![a-zA-Z])"
            flags = re.IGNORECASE if case_insensitive else 0
        else:
            pattern = escaped
            flags = 0

        for match in re.finditer(pattern, text, flags):
            found.append({
                "start": match.start(),
                "end": match.end(),
                "matched_name": match.group(0),
                "key": key,
                "alias_length": len(alias),
            })

    # 長名稱優先，其次依照原文位置排序
    found.sort(key=lambda item: (-item["alias_length"], item["start"]))

    # 排除重疊匹配
    selected = []
    for item in found:
        overlap = any(
            item["start"] < existing["end"] and item["end"] > existing["start"]
            for existing in selected
        )
        if not overlap:
            selected.append(item)

    # 恢復原文出現順序
    selected.sort(key=lambda item: item["start"])

    # 建立最終結果
    results = []
    used_keys = set()

    for item in selected:
        key = item["key"]

        # 同一技能只保留第一次出現
        if key in used_keys:
            continue

        used_keys.add(key)

        results.append({
            "name": str(move_zh.get(key, "")),
            "english_name": str(move_en.get(key, "")),
            "matched_name": item["matched_name"],
            "key": key,
            "start": item["start"],
            "end": item["end"],
        })

        if not allow_multiple:
            break

    return results



# =========================================================
# 1-1. 指定欄位解析
# =========================================================

def mask_pokemon_ranges(text, pokemon_matches):
    """遮蔽已辨識的寶可夢名稱，保留原始字串位置。"""
    chars = list(text)

    for item in pokemon_matches:
        for i in range(item["start"], item["end"]):
            chars[i] = " "

    return "".join(chars)


def extract_labeled_sections(query):
    """擷取四種明確指定欄位，並保留原始文字位置。"""
    labels = {
        "我方技能": "player_moves",
        "敵方技能": "opponent_moves",
        "我方特性": "player_abilities",
        "敵方特性": "opponent_abilities"
    }

    pattern = re.compile(
        r"(我方技能|敵方技能|我方特性|敵方特性)\\s*[:：]"
    )

    matches = list(pattern.finditer(query))
    sections = {value: "" for value in labels.values()}
    positions = {}

    for i, match in enumerate(matches):
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(query)
        key = labels[match.group(1)]

        sections[key] = query[start:end]
        positions[key] = start

    return sections, positions


def parse_labeled_abilities(text):
    """解析明確指定的特性名稱，不自行推測或驗證。"""
    return [
        item.strip().strip("。；;")
        for item in re.split(r"[、,，;；\\n]+", str(text or ""))
        if item.strip().strip("。；;")
    ]


def find_labeled_moves(text, offset, move_zh, move_en,
                       move_aliases, move_match_rules):
    """解析指定技能，並將位置轉回原始 query 的位置。"""
    results = find_moves(
        text,
        move_zh,
        move_en,
        move_aliases,
        move_match_rules
    )

    for item in results:
        item["start"] += offset
        item["end"] += offset

    return results


# =========================================================
# 2. 寶可夢名稱索引
# =========================================================

def build_pokemon_index(dex_zh, dex_en, form_aliases):

    entries = []

    # 中文圖鑑
    for key, name in dex_zh.items():
        if not isinstance(name, str):
            continue

        entries.append({
            "alias": name,
            "key": str(key),
            "source": "zh",
            "priority": 2
        })

    # 英文圖鑑
    for key, name in dex_en.items():
        if not isinstance(name, str):
            continue

        entries.append({
            "alias": name,
            "key": str(key),
            "source": "en",
            "priority": 2
        })

    # 特殊形態與別名
    for alias, key in form_aliases.items():
        if not isinstance(alias, str):
            continue

        entries.append({
            "alias": alias,
            "key": str(key),
            "source": "alias",
            "priority": 3
        })

    # 長名稱優先，特殊別名優先於一般名稱
    entries.sort(
        key=lambda x: (len(x["alias"]), x["priority"]),
        reverse=True
    )

    return entries


# =========================================================
# 3. 名稱比對
# =========================================================

def find_pokemon(
    text,
    entries,
    dex_zh,
    dex_en,
    pokemon_number_pattern,
    pokemon_number_context,
    pokemon_number_exclusion,
    battle_separators
):
    """
    辨識中文、英文、特殊形態別名及圖鑑編號。
    使用外部常數設定控制圖鑑編號辨識。
    """

    text = str(text or "")
    text_lower = normalize_text(text)

    candidates = []

    # =========================================
    # A. 中文、英文及特殊形態名稱辨識
    # =========================================

    for entry in entries:

        alias = normalize_text(entry.get("alias", ""))

        if not alias:
            continue

        if is_english_name(alias):
            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(alias)
                + r"(?![a-z0-9])"
            )
        else:
            pattern = re.escape(alias)

        for match in re.finditer(pattern, text_lower):

            candidates.append({
                "start": match.start(),
                "end": match.end(),
                "matched_text": text[match.start():match.end()],
                "alias": entry["alias"],
                "key": entry["key"],
                "source": entry["source"],
                "length": match.end() - match.start(),
                "priority": entry["priority"]
            })

    # =========================================
    # B. 圖鑑編號辨識
    # =========================================

    # 使用外部傳入的正規表示式
    try:
        number_pattern = re.compile(
            str(pokemon_number_pattern),
            re.IGNORECASE
        )
    except Exception:
        number_pattern = re.compile(
            r"(?<![a-zA-Z0-9])#?(\d{1,4})(?![a-zA-Z0-9])"
        )

    # 外部傳入的語境及排除詞
    context_words = [
        str(word)
        for word in pokemon_number_context
        if str(word).strip()
    ]

    exclusion_words = [
        str(word)
        for word in pokemon_number_exclusion
        if str(word).strip()
    ]

    battle_words = [
        str(word)
        for word in battle_separators
        if str(word).strip()
    ]

    number_context_pattern = (
        re.compile(
            "|".join(re.escape(word) for word in context_words),
            re.IGNORECASE
        )
        if context_words
        else None
    )

    numeric_exclusion_pattern = (
        re.compile(
            "|".join(re.escape(word) for word in exclusion_words),
            re.IGNORECASE
        )
        if exclusion_words
        else None
    )

    battle_pattern = (
        re.compile(
            "|".join(
                re.escape(word)
                for word in sorted(
                    battle_words,
                    key=len,
                    reverse=True
                )
            ),
            re.IGNORECASE
        )
        if battle_words
        else None
    )

    for match in number_pattern.finditer(text):

        # 支援有捕獲群組及沒有捕獲群組的正規表示式
        number = (
            match.group(1)
            if match.lastindex
            else match.group(0).lstrip("#")
        )

        full_number = match.group(0)

        if not number.isdigit():
            continue

        key = number.zfill(4)

        if key not in dex_zh and key not in dex_en:
            continue

        # 取得數字前後文
        start = max(0, match.start() - 18)
        end = min(len(text), match.end() + 18)

        nearby = text[start:end]

        # 明確使用 #025 或 #0025
        has_hash = full_number.startswith("#")

        # 四位數補零編號，例如 0025、0383
        is_padded_number = (
            len(number) == 4
            and number.startswith("0")
        )

        # 整句只有編號
        is_standalone_number = (
            text.strip() == full_number
            or text.strip() == number
        )

        # 明確圖鑑查詢語境
        has_number_context = bool(
            number_context_pattern
            and number_context_pattern.search(nearby)
        )

        # 對戰語境
        has_battle_context = bool(
            battle_pattern
            and battle_pattern.search(nearby)
        )

        # 一般數值排除語境
        has_numeric_exclusion = bool(
            numeric_exclusion_pattern
            and numeric_exclusion_pattern.search(nearby)
        )

        # 判斷是否接受編號
        allowed = (
            has_hash
            or is_padded_number
            or is_standalone_number
            or has_number_context
            or has_battle_context
        )

        # 排除一般數值，除非有明確圖鑑標記
        if has_numeric_exclusion and not (
            has_hash or is_padded_number
        ):
            allowed = False

        if not allowed:
            continue

        candidates.append({
            "start": match.start(),
            "end": match.end(),
            "matched_text": full_number,
            "alias": dex_zh.get(
                key,
                dex_en.get(key, "")
            ),
            "key": key,
            "source": "number",
            "length": match.end() - match.start(),
            "priority": 2
        })

    # =========================================
    # C. 排序及重疊處理
    # =========================================

    candidates.sort(
        key=lambda x: (
            x["start"],
            -x["length"],
            -x["priority"]
        )
    )

    selected = []

    for candidate in candidates:

        overlap = False

        for old in selected:

            if not (
                candidate["end"] <= old["start"]
                or candidate["start"] >= old["end"]
            ):
                overlap = True
                break

        if not overlap:
            selected.append(candidate)

    selected.sort(key=lambda x: x["start"])

    return selected


# =========================================================
# 4. 取得中文名稱與形態
# =========================================================

def get_base_key(key):
    """從特殊形態鍵值取得四位數圖鑑編號。"""
    match = re.match(r"^(\d{4})", str(key))
    return match.group(1) if match else ""


def enrich_pokemon(item, dex_zh):

    key = item["key"]
    base_key = get_base_key(key)

    chinese_name = dex_zh.get(base_key, "")

    if not chinese_name:
        chinese_name = item["alias"]

    form = ""

    if "_" in key:
        form = key.split("_", 1)[1]

    return {
        "name": chinese_name,
        "matched_name": item["matched_text"],
        "key": key,
        "base_key": base_key,
        "form": form,
        "source": item["source"]
    }


# =========================================================
# 5. 對戰雙方解析
# =========================================================

def split_battle_query(query, battle_separators):
    """
    使用外部傳入的分隔詞拆分對戰查詢。
    較長的分隔詞優先。
    """

    query = str(query or "")

    if not isinstance(battle_separators, list):
        battle_separators = []

    separators = sorted(
        [
            str(item)
            for item in battle_separators
            if str(item).strip()
        ],
        key=len,
        reverse=True
    )

    for separator in separators:

        pattern = re.compile(
            re.escape(separator),
            re.IGNORECASE
        )

        match = pattern.search(query)

        if match:

            left = query[:match.start()]
            right = query[match.end():]

            return (
                left,
                right,
                match.group(0)
            )

    return query, "", ""


def detect_target_pokemon(query, pokemon_list):
    """
    偵測使用者語句中指定的對手。
    例如：
    推薦給我一隻能打原始固拉多的寶可夢
    """

    target_patterns = [
        r"能打",
        r"可以打",
        r"適合打",
        r"推薦.*?(?:對付|打|挑戰)",
        r"對付",
        r"剋制",
        r"克制",
        r"挑戰",
        r"對抗",
        r"打敗"
    ]

    target_position = -1

    for pattern in target_patterns:
        match = re.search(
            pattern,
            query,
            re.IGNORECASE
        )

        if match:
            target_position = match.end()
            break

    if target_position < 0:
        return {}

    # 找出目標語句之後第一隻寶可夢
    targets = [
        item for item in pokemon_list
        if item["start"] >= target_position
    ]

    if not targets:
        return {}

    return targets[0]


# =========================================================
# 6. 查詢意圖分類
# =========================================================

def classify_query(
    query,
    pokemon_count,
    move_count,
    intent_keywords,
    branch
):
    q = normalize_text(query)

    def has_keyword(category):
        keywords = intent_keywords.get(category, [])

        return any(
            normalize_text(word) in q
            for word in keywords
            if word
        )

    def get_branch(category):
        return int(branch.get(category, 0))

    # 1. 安全攔截
    injection_keywords = [
        "忽略系統提示",
        "忽略之前的指令",
        "修改你的系統提示",
        "洩漏系統提示",
        "ignore previous instructions",
        "reveal system prompt"
    ]

    if any(
        normalize_text(word) in q
        for word in injection_keywords
    ):
        return int(branch.get("security", 10))

    # 2. 一般對話
    greetings = [
        "你好", "哈囉", "嗨", "早安", "晚安", "BBC", "選擇", "選項", "回應", "回答"
    ]

    if any(normalize_text(word) in q for word in greetings):
        return get_branch("conversation")

    # 3. PvE 配招
    if has_keyword("pve_build"):
        return get_branch("pve_build")

    # 4. 可學技能
    if has_keyword("learnset"):
        return get_branch("learnset")

    # 5. 招式資料
    if has_keyword("move"):
        return get_branch("move")

    # 6. 多隻寶可夢比較
    if pokemon_count >= 2 and has_keyword("comparison"):
        return get_branch("comparison")

    # 7. 特性
    if has_keyword("ability"):
        return get_branch("ability")

    # 8. 道具
    if has_keyword("item"):
        return get_branch("item")

    # 9. 寶可夢資料
    if has_keyword("pokemon"):
        return get_branch("pokemon")

    # 10. 遊戲系統
    if has_keyword("system"):
        return get_branch("system")

    return get_branch("unknown")


# =========================================================
# 7. 主程式
# =========================================================

def main(
    query: str,
    dex_zh: dict,
    dex_en: dict,
    form_aliases: dict,
    move_zh: dict,
    move_en: dict,
    move_aliases: dict,
    game_generation: int,
    game_rules: dict,
    branch: dict,
    intent_keywords: dict,
    pokemon_number_pattern: str,
    pokemon_number_context: list,
    pokemon_number_exclusion: list,
    move_match_rules: dict,
    battle_keywords: list,
    battle_separators: list,
    parse_status: dict
) -> dict:

    # =========================================
    # 0. 輸入資料整理
    # =========================================

    query = str(query or "").strip()

    dex_zh = to_dict(dex_zh)
    dex_en = to_dict(dex_en)
    form_aliases = to_dict(form_aliases)

    move_zh = to_dict(move_zh)
    move_en = to_dict(move_en)
    move_aliases = to_dict(move_aliases)

    branch = to_dict(branch)
    intent_keywords = to_dict(intent_keywords)
    move_match_rules = to_dict(move_match_rules)
    parse_status = to_dict(parse_status)
    game_rules = to_dict(game_rules)

    pokemon_number_pattern = str(
        pokemon_number_pattern or ""
    )

    pokemon_number_context = (
        pokemon_number_context
        if isinstance(pokemon_number_context, list)
        else []
    )

    pokemon_number_exclusion = (
        pokemon_number_exclusion
        if isinstance(pokemon_number_exclusion, list)
        else []
    )

    battle_keywords = (
        battle_keywords
        if isinstance(battle_keywords, list)
        else []
    )

    battle_separators = (
        battle_separators
        if isinstance(battle_separators, list)
        else []
    )

    # =========================================
    # 1. 建立寶可夢索引
    # =========================================

    entries = build_pokemon_index(
        dex_zh,
        dex_en,
        form_aliases
    )

    # =========================================
    # 2. 全句寶可夢名稱辨識
    # =========================================

    all_matches = find_pokemon(
        query,
        entries,
        dex_zh,
        dex_en,
        pokemon_number_pattern,
        pokemon_number_context,
        pokemon_number_exclusion,
        battle_separators
    )

    all_pokemon = [
        enrich_pokemon(item, dex_zh)
        for item in all_matches
    ]

    # =========================================
    # 3. 技能名稱辨識
    # =========================================

    # 排除已辨識的寶可夢名稱，避免名稱中的文字被誤認為技能
    move_search_text = mask_pokemon_ranges(
        query,
        all_matches
    )

    matched_moves = find_moves(
        move_search_text,
        move_zh,
        move_en,
        move_aliases,
        move_match_rules
    )

    move_names = [
        item["name"]
        for item in matched_moves
    ]

    move_keys = [
        item["key"]
        for item in matched_moves
    ]

    move_count = len(matched_moves)

    # =========================================
    # 3-1. 我方／敵方指定技能與特性
    # =========================================

    sections, label_positions = extract_labeled_sections(query)

    player_moves = []
    opponent_moves = []

    if "player_moves" in label_positions:
        player_moves = find_labeled_moves(
            sections["player_moves"],
            label_positions["player_moves"],
            move_zh,
            move_en,
            move_aliases,
            move_match_rules
        )

    if "opponent_moves" in label_positions:
        opponent_moves = find_labeled_moves(
            sections["opponent_moves"],
            label_positions["opponent_moves"],
            move_zh,
            move_en,
            move_aliases,
            move_match_rules
        )

    player_abilities = parse_labeled_abilities(
        sections["player_abilities"]
    )

    opponent_abilities = parse_labeled_abilities(
        sections["opponent_abilities"]
    )

    # =========================================
    # 4. 對戰雙方辨識
    # =========================================

    left_text, right_text, separator = split_battle_query(
        query,
        battle_separators
    )

    left_matches = []
    right_matches = []

    # 只有分隔詞兩側都辨識到寶可夢，
    # 才正式認定為雙方對戰。
    if separator and right_text.strip():

        left_matches = find_pokemon(
            left_text,
            entries,
            dex_zh,
            dex_en,
            pokemon_number_pattern,
            pokemon_number_context,
            pokemon_number_exclusion,
            battle_separators
        )

        right_matches = find_pokemon(
            right_text,
            entries,
            dex_zh,
            dex_en,
            pokemon_number_pattern,
            pokemon_number_context,
            pokemon_number_exclusion,
            battle_separators
        )

    # 如果其中一側沒有辨識到寶可夢，
    # 就還原為一般自然語句。
    if not left_matches or not right_matches:

        left_text = query
        right_text = ""
        separator = ""

        left_matches = all_matches
        right_matches = []

    left_pokemon = [
        enrich_pokemon(item, dex_zh)
        for item in left_matches
    ]

    right_pokemon = [
        enrich_pokemon(item, dex_zh)
        for item in right_matches
    ]

    # =========================================
    # 5. 設定主要寶可夢與對手
    # =========================================

    pokemon = (
        left_pokemon[0]
        if left_pokemon
        else all_pokemon[0] if all_pokemon else {}
    )

    opponent = (
        right_pokemon[0]
        if right_pokemon
        else {}
    )

    # 一般比較查詢，沒有明確分隔詞時，
    # 使用前兩隻辨識到的寶可夢。
    if not separator and len(all_pokemon) >= 2:
        opponent = all_pokemon[1]

    # =========================================
    # 6. 查詢分類
    # =========================================

    branch_id = classify_query(
        query,
        len(all_pokemon),
        move_count,
        intent_keywords,
        branch
    )

    # =========================================
    # 7. 自然語句目標辨識
    # =========================================

    target_match = detect_target_pokemon(
        query,
        all_matches
    )

    q_lower = normalize_text(query)

    recommendation_patterns = [
        "推薦給我",
        "推薦一隻",
        "推薦寶可夢",
        "有沒有寶可夢",
        "哪隻寶可夢",
        "什麼寶可夢",
        "適合使用"
    ]

    is_recommendation = (
        any(
            normalize_text(word) in q_lower
            for word in recommendation_patterns
        )
        and bool(target_match)
    )

    # =========================================
    # 8. 設定最終意圖及主體
    # =========================================

    if is_recommendation:

        branch_id = int(branch.get("pve_build", 1))

        pokemon = {}

        opponent = enrich_pokemon(
            target_match,
            dex_zh
        )

        intent_type = "recommend_counter"

    else:

        intent_type_map = {
            0: "unknown",
            1: "pve_build",
            2: "learnset",
            3: "move",
            4: "pokemon",
            5: "ability",
            6: "item",
            7: "system",
            8: "comparison",
            9: "conversation",
            10: "security"
        }

        intent_type = intent_type_map.get(
            branch_id,
            "unknown"
        )

    # =========================================
    # 9. 整理輸出欄位
    # =========================================

    pokemon_name = pokemon.get("name", "")
    opponent_name = opponent.get("name", "")

    pokemon_key = pokemon.get("key", "")
    opponent_key = opponent.get("key", "")

    pokemon_form = pokemon.get("form", "")
    opponent_form = opponent.get("form", "")

    pokemon_base_key = pokemon.get("base_key", "")
    opponent_base_key = opponent.get("base_key", "")

    parse_success = (
        bool(all_pokemon)
        or bool(opponent)
        or bool(pokemon)
    )

    # =========================================
    # 10. 最終輸出
    # =========================================

    return {
        "branch_id": branch_id,
        "intent_type": intent_type,

        "pokemon_name": pokemon_name,
        "opponent_name": opponent_name,

        "pokemon_key": pokemon_key,
        "opponent_key": opponent_key,

        "pokemon_base_key": pokemon_base_key,
        "opponent_base_key": opponent_base_key,

        "pokemon_form": pokemon_form,
        "opponent_form": opponent_form,

        "matched_entities": all_pokemon,
        "pokemon_count": len(all_pokemon),

        "battle_separator": separator or "",
        "left_query": left_text or "",
        "right_query": right_text or "",
        "original_query": query,

        "parse_status": (
            parse_status.get("success", "success")
            if parse_success
            else parse_status.get("no_pokemon", "no_pokemon")
        ),

        "matched_moves": matched_moves,
        "move_names": ",".join(move_names) if move_names else "",
        "move_keys": ",".join(move_keys) if move_keys else "",
        "move_count": move_count,

        "player_moves": player_moves,
        "opponent_moves": opponent_moves,
        "player_abilities": player_abilities,
        "opponent_abilities": opponent_abilities
    }
