import re

WEAKNESS_CHART = {
    '一般': {'格鬥'}, '火': {'水', '地面', '岩石'}, '水': {'草', '電'},
    '草': {'火', '冰', '毒', '飛行', '蟲'}, '電': {'地面'}, '冰': {'火', '格鬥', '岩石', '鋼'},
    '格鬥': {'飛行', '超能力', '妖精'}, '毒': {'地面', '超能力'}, '地面': {'水', '草', '冰'},
    '飛行': {'電', '冰', '岩石'}, '超能力': {'蟲', '幽靈', '惡'}, '蟲': {'火', '飛行', '岩石'},
    '岩石': {'水', '草', '格鬥', '地面', '鋼'}, '幽靈': {'幽靈', '惡'}, '龍': {'冰', '龍', '妖精'},
    '惡': {'格鬥', '蟲', '妖精'}, '鋼': {'火', '格鬥', '地面'}, '妖精': {'毒', '鋼'}
}
RESIST_CHART = {
    '一般': set(), '火': {'火', '草', '冰', '蟲', '鋼', '妖精'}, '水': {'火', '水', '冰', '鋼'},
    '草': {'水', '草', '電', '地面'}, '電': {'電', '飛行', '鋼'}, '冰': {'冰'},
    '格鬥': {'蟲', '岩石', '惡'}, '毒': {'草', '格鬥', '毒', '蟲', '妖精'}, '地面': {'毒', '岩石'},
    '飛行': {'草', '格鬥', '蟲'}, '超能力': {'格鬥', '超能力'}, '蟲': {'草', '格鬥', '地面'},
    '岩石': {'一般', '火', '毒', '飛行'}, '幽靈': {'毒', '蟲'}, '龍': {'火', '水', '草', '電'},
    '惡': {'幽靈', '惡'}, '鋼': {'一般', '草', '冰', '飛行', '超能力', '蟲', '岩石', '龍', '鋼', '妖精'},
    '妖精': {'格鬥', '蟲', '惡'}
}
TYPE_IMMUNITY_CHART = {
    '幽靈': {'一般', '格鬥'}, '飛行': {'地面'}, '地面': {'電'},
    '惡': {'超能力'}, '妖精': {'龍'}, '鋼': {'毒'}
}
ABILITY_IMMUNITY_CHART = {
    '終結之地': {'水'}, '始源之海': {'火'}, '飄浮': {'地面'}, '儲水': {'水'}, '引水': {'水'},
    '乾燥皮膚': {'水'}, '引火': {'火'}, '焦炭': {'火'}, '避雷針': {'電'}, '電氣引擎': {'電'},
    '蓄電': {'電'}, '食草': {'草'}, '食土': {'地面'}
}
TYPE_BOOST_ITEMS = {
    '絲綢圍巾': '一般', '黑帶': '格鬥', '拳頭石板': '格鬥', '銳利鳥嘴': '飛行', '藍天石板': '飛行',
    '毒針': '毒', '劇毒寶珠': '毒', '猛毒石板': '毒', '柔軟沙子': '地面', '大地石板': '地面',
    '硬石頭': '岩石', '岩石石板': '岩石', '銀粉': '蟲', '玉蟲石板': '蟲', '詛咒之符': '幽靈',
    '妖怪石板': '幽靈', '金屬膜': '鋼', '鋼鐵石板': '鋼', '木炭': '火', '火球石板': '火',
    '神秘水滴': '水', '水滴石板': '水', '潮濕岩石': '水', '奇蹟種子': '草', '碧綠石板': '草',
    '磁鐵': '電', '雷電石板': '電', '彎曲的湯匙': '超能力', '神奇石板': '超能力',
    '不融冰': '冰', '冰柱石板': '冰', '龍之牙': '龍', '龍之石板': '龍', '黑色眼鏡': '惡',
    '惡顏石板': '惡', '妖精之羽': '妖精', '精靈石板': '妖精'
}
OTHER_SPECIFIED_ITEMS = ['焦點鏡 Lv2', '焦點鏡Lv2', '焦點鏡2', '焦點鏡', '生命寶珠', '吃剩的東西', '講究頭帶', '講究眼鏡', '講究圍巾', '達人帶', '貝殼之鈴']
WORLD_BOSS_DB = {
    '裝甲超夢': (['超能力'], set(), 2, 8200, 16400), '閃電鳥': (['電', '飛行'], set(), 2, 10800, 27000),
    '急凍鳥': (['冰', '飛行'], set(), 3, 15000, 37500), '原始蓋歐卡': (['水'], {'火'}, 2, 16000, 34000),
    '火焰鳥': (['火', '飛行'], set(), 3, 26400, 66000), '原始固拉多': (['火', '地面'], {'水', '電'}, 3, 27000, 57000),
    '超級烈空坐': (['龍', '飛行'], set(), 3, 30000, 60000),
}

def safe_meta_float(meta: dict, key: str, default: float = 0.0) -> float:
    try:
        return float(meta.get(key, default) or default)
    except (TypeError, ValueError):
        return default


def get_move(move_db: dict, name: str) -> dict:
    raw = move_db.get(name)
    if raw is None: return None
    p = str(raw).split('|')
    while len(p) < 6: p.append('')
    # 2-1 將 metadata 放在第 8 欄，欄位之間以分號分隔。
    # 同時兼容未來改成以 | 分欄的格式。
    meta = {}
    for raw_field in p[6:]:
        for field in raw_field.split(';'):
            if '=' in field:
                k, v = field.split('=', 1)
                meta[k.strip()] = v.strip()
    try: power, sp, cd = float(p[2]), float(p[3]), float(p[4])
    except (ValueError, IndexError): return None
    return {'type':p[0], 'cat':p[1], 'power':power, 'sp':sp,
            'cd':cd, 'tag':p[5],
            'meta':meta, 'accuracy':meta.get('accuracy','必中'),
            'hits':max(1,int(safe_meta_float(meta, 'hits', 1))),
            'duration':safe_meta_float(meta, 'duration'),
            'interval':safe_meta_float(meta, 'interval'),
            'pmin':safe_meta_float(meta, 'pmin'),
            'pmax':safe_meta_float(meta, 'pmax'),
            'condition':meta.get('condition','')}

def get_effective_power(info: dict, condition_probability=None) -> float:
    # 條件型威力不可當成隨機區間平均；機率未知時只採基本威力。
    if info['condition'] and info['pmax'] > info['power']:
        if condition_probability is not None:
            return info['power'] + (info['pmax'] - info['power']) * max(0.0, min(1.0, condition_probability))
        return info['power']
    # 純隨機浮動威力採上下限算術平均。
    if info['pmin'] > 0 and info['pmax'] >= info['pmin']:
        return (info['pmin'] + info['pmax']) / 2.0
    return info['power']

def get_type_multiplier(move_type: str, defender_types: list, immunity: set = None) -> float:
    if immunity and move_type in immunity: return 0.0
    if any(move_type in TYPE_IMMUNITY_CHART.get(t, set()) for t in defender_types or []):
        return 0.0
    mult = 1.0
    for defender_type in defender_types or []:
        if move_type in WEAKNESS_CHART.get(defender_type,set()): mult *= 2.0
        elif move_type in RESIST_CHART.get(defender_type,set()): mult *= 0.5
    return mult

def calc_opponent_weaknesses(opp_types: list) -> set:
    if not opp_types: return set()
    attack_types = set(WEAKNESS_CHART) | set(RESIST_CHART)
    return {t for t in attack_types if get_type_multiplier(t, opp_types) > 1.0}


def is_healing_move(name: str, info: dict) -> bool:
    return info.get('tag') == 'heal' or name in (
        '自我再生', '羽棲', '生蛋', '喝牛奶', '偷懶', '回復指令',
        '晨光', '光合作用', '月光', '祈願', '治癒波動', '水流環',
        '扎根', '睡覺'
    )


PHYS_BUFFS = {'龍之舞', '換檔', '劍舞', '健美', '腹鼓', '磨爪'}
SPEC_BUFFS = {'蝶舞', '螢火', '詭計', '冥想', '充電光束'}
BOTH_BUFFS = {'破殼'}
PHYS_DEF_DEBUFFS = {'刺耳聲', '搖尾巴', '瞪眼'}
SPEC_DEF_DEBUFFS = {'金屬音', '假哭', '酸液炸彈'}
WEATHER_MOVES = {'大晴天', '求雨', '沙暴', '冰雹'}
TERRAIN_MOVES = {'電氣場地', '青草場地', '薄霧場地', '精神場地'}
DISRUPTIVE_MOVES = {'挑釁', '電磁波', '劇毒'}
DEFENSE_BUFFS = {'鐵壁', '溶化', '瞬間失憶', '宇宙力量', '屏障', '縮入殼中', '變硬', '蓄力'}
GENERIC_SUPPORT = {'鎖定', '聚氣', '鬼面'}
SLOT_NAMES = ['第一招（核心主力）', '第二招（治療）',
              '第三招（增益／輔助／補位）', '第四招（指定對手剋屬）']


def is_move_compatible(name: str, info: dict, role: str) -> bool:
    if not info: return False
    if name in PHYS_BUFFS and role != '物攻流': return False
    if name in SPEC_BUFFS and role != '特攻流': return False
    tag = info.get('tag', '')
    if 'buff_atk_phys' in tag and role != '物攻流': return False
    if 'buff_atk_spec' in tag and role != '特攻流': return False
    if 'debuff_def_phys' in tag and role != '物攻流': return False
    if 'debuff_def_spec' in tag and role != '特攻流': return False
    if info.get('power', 0) > 0 and info.get('cat') in ('物理', '特殊'):
        return info['cat'] == ('物理' if role == '物攻流' else '特殊')
    return True


def attack_score(name: str, info: dict, poke_types: list, opponent_types: list,
                 opponent_immunities: set, boosted_type: str) -> tuple:
    multiplier = get_type_multiplier(info['type'], opponent_types, opponent_immunities)
    stab = info['type'] in poke_types
    power = get_effective_power(info) * info.get('hits', 1)
    score = power * multiplier * (1.5 if stab else 1.0)
    score *= 1.2 if boosted_type == info['type'] else 1.0
    score *= 1.35 if 'signature' in info.get('tag', '') else 1.0
    return score, multiplier, stab


def format_move_line(slot_label: str, move_name: str, move_db: dict) -> str:
    info = get_move(move_db, move_name)
    if not info: return f"{slot_label}：`{move_name}`（技能資料不足）"
    if move_name == '鎖定': return f"{slot_label}：`鎖定`（被動｜會心率 +20%）"
    if info['cat'] == '變化' and info['power'] <= 0:
        return f"{slot_label}：`{move_name}`（輔助變化｜耗 `{info['sp']}` SP｜CD `{info['cd']}s`）"
    extra = f"｜{info['hits']}段" if info.get('hits', 1) > 1 else ""
    if info.get('pmin', 0) > 0 and info.get('pmax', 0) >= info['pmin']:
        extra += f"｜浮動威力 {info['pmin']}-{info['pmax']}"
    if info.get('condition'): extra += f"｜條件：{info['condition']}"
    return (f"{slot_label}：`{move_name}`（{info['type']}／{info['cat']}｜威力 "
            f"{get_effective_power(info)}{extra}｜命中 {info['accuracy']}｜"
            f"耗 `{info['sp']}` SP｜CD `{info['cd']}s`）")


def get_full_learnset_moves(data, pokemon: str) -> set:
    if not pokemon or data is None:
        return set()
    if isinstance(data, dict):
        raw = next((v for k, v in data.items() if str(k).strip() == pokemon.strip()), "")
        if isinstance(raw, (list, tuple, set)):
            return {str(x).strip() for x in raw if str(x).strip()}
        return {x.strip() for x in re.split(r'[、,，]', str(raw)) if x.strip()}

    text = str(data or "")
    if not text:
        return set()
    pattern = r'【寶可夢：\s*' + re.escape(pokemon.strip()) + r'\s*】(.*?)(?=\n\s*(?:-\s*【資料來源：|#{1,6}\s*【寶可夢：|【寶可夢：)|\Z)'
    for entry in re.finditer(pattern, text, re.S):
        moves = re.search(r'(?:可學招式|可學技能)（共\s*\d+\s*招）：([^\n]+)', entry.group(1))
        if not moves:
            moves = re.search(r'(?:可學招式|可學技能)[^：:\n]*[：:]\s*([^\n]+)', entry.group(1))
        if moves:
            return {x.strip() for x in re.split(r'[、,，]', moves.group(1)) if x.strip()}
    return set()


def main(
    query: str,
    pokemon_name: str,
    opponent_name: str,
    move_db_data: dict,
    learnset_db: dict,
    context: str,
    player_moves: list,
    opponent_moves: list,
    player_abilities: list,
    opponent_abilities: list
) -> dict:
    move_db, query, context = (move_db_data or {}), str(query or ""), str(context or "")
    target, opp_target = (pokemon_name or "").strip(), (opponent_name or "").strip()
    if not target:
        return {"target_name": "未指定具體寶可夢", "clean_context": "💡 **請提供具體寶可夢名稱**。", "calc_result": "待指定", "filtered_moves": "無", "opponent_info": "無", "recommended_item": "先制之爪"}

    wb_name = next((b for b in WORLD_BOSS_DB if b != target and
                    (b in opp_target or
                     (b == '原始固拉多' and '固拉多' in opp_target and '世界王' in query) or
                     (b in query and ('打' in query or '世界王' in query)))), "")
    user_item, boosted_type = ("先制之爪", "") if '先制之爪' in query else next(
        ((k, v) for k, v in TYPE_BOOST_ITEMS.items() if k in query),
        (next((i for i in OTHER_SPECIFIED_ITEMS if i in query), ""), "")
    )
    if not user_item: user_item = "先制之爪"

    poke_context = '\n'.join([s.strip() for s in re.split(r'(?=- 【資料來源：)', context) if re.search(rf'【寶可夢：\s*{re.escape(target)}\s*】', s)])
    # 固定採 Lv.100、IV 31、EV 0、中性性格：最終速度 = 2 × 速度種族值 + 36。
    base_speed_match = re.search(r'種族值：[^\n]*?速度\s*(\d+)', poke_context)
    base_speed = int(base_speed_match.group(1)) if base_speed_match else None
    effective_speed = (2 * base_speed + 36) if base_speed is not None else None
    base_hp_match = re.search(r'種族值：.*?HP\s*(\d+)', poke_context)
    base_hp = int(base_hp_match.group(1)) if base_hp_match else None
    max_hp = (2 * base_hp + 141) if base_hp is not None else 0.0
    opp_context = '\n'.join([s.strip() for s in re.split(r'(?=- 【資料來源：)', context) if opp_target and re.search(rf'【寶可夢：\s*{re.escape(opp_target)}\s*】', s)])
    type_m = re.search(r'屬性：([^\n]+)', poke_context)
    poke_types = [t.strip() for t in re.split(r'[/／、,，\s]+', type_m.group(1)) if t.strip()] if type_m else []

    opp_weak_types, opp_immune_types = set(), set()
    opponent_has_wonder_guard = False
    opponent_info = "無特定對手（通用 PvE 配置）"
    if wb_name:
        b_types, b_imm = WORLD_BOSS_DB[wb_name][0], WORLD_BOSS_DB[wb_name][1]
        opp_immune_types = set(b_imm)
        opp_weak_types = calc_opponent_weaknesses(b_types) - opp_immune_types
        opponent_info = f"世界王 **{wb_name}**（有效弱點：**{'、'.join(sorted(opp_weak_types)) or '無'}**）"
    elif opp_target and opp_context:
        o_abil_m = re.search(r'特性：(.+)', opp_context)
        o_type_m = re.search(r'屬性：(.+)', opp_context)
        if o_abil_m:
            opponent_has_wonder_guard = '神奇守護' in o_abil_m.group(1)
            for abil, imm in ABILITY_IMMUNITY_CHART.items():
                if abil in o_abil_m.group(1): opp_immune_types.update(imm)
        if o_type_m:
            opp_weak_types = calc_opponent_weaknesses(
                [t.strip() for t in re.split(r'[/／、,，\s]+', o_type_m.group(1)) if t.strip()]
            ) - opp_immune_types
            opponent_info = f"針對對手 **{opp_target}**（有效弱點：**{'、'.join(sorted(opp_weak_types)) or '無'}**）"

    atk_match=re.search(r'(?:物攻|攻擊)\s*[:：]?\s*(\d+)',poke_context)
    spa_match=re.search(r'特攻\s*[:：]?\s*(\d+)',poke_context)
    atk_val=int(atk_match.group(1)) if atk_match else 100
    spa_val=int(spa_match.group(1)) if spa_match else 100
    effective_atk = 2 * atk_val + 36
    effective_spa = 2 * spa_val + 36
    role, role_tag = ("物攻流", "（玩家指定）") if '物攻' in query else (("特攻流", "（玩家指定）") if '特攻' in query else (("物攻流" if atk_val > spa_val else "特攻流"), "（自動判定）"))
    calc_result = f"物攻 **{atk_val}** vs 特攻 **{spa_val}** ➔ **{role}**{role_tag}"

    dict_moves_str = (learnset_db or {}).get(target) or ((learnset_db or {}).get(re.sub(r'^超級|[ＸＹXY]$', '', target).strip(), "") if target.startswith('超級') else "")
    all_moves = [m.strip() for m in re.split(r'[、,，]', dict_moves_str) if m.strip()] if dict_moves_str else ([m.strip() for m in re.split(r'[、,，]', re.search(r'(?:可學招式|可學技能)[^：:\n]*[：:]\s*([^\n]+)', poke_context).group(1)) if m.strip()] if re.search(r'(?:可學招式|可學技能)[^：:\n]*[：:]\s*([^\n]+)', poke_context) else [])
    # learnset_db 是精簡白名單，缺少時不可依屬性推測可學招式。
    all_moves=[m for m in all_moves if m in move_db]
    all_moves_set=set(all_moves)
    # 完整庫只用於指定技能驗證；自動配招仍使用精簡版 learnset_db。
    full_target_moves = (get_full_learnset_moves(full_learnset_data, target)
                         or get_full_learnset_moves(context, target))

    # 集中解析 PvE 指定欄位；未指定時維持原本自動配招。
    def parse_named_list(labels):
        all_labels = [r'玩家指定技能', r'指定技能', r'玩家指定特性', r'指定特性',
                      r'對手指定技能', r'世界王指定技能', r'對手指定特性', r'世界王指定特性']
        for label in labels:
            pattern = re.escape(label) + r'\s*[：:]\s*(.*?)(?=\s+(?:' + '|'.join(all_labels) + r')\s*[：:]|$)'
            match = re.search(pattern, query, re.I | re.S)
            if match:
                return [x.strip() for x in re.split(r'[、,，；;]+', match.group(1).strip()) if x.strip()]
        return []

    player_moves_requested = parse_named_list([r'玩家指定技能', r'指定技能'])
    player_ability_requested = parse_named_list([r'玩家指定特性', r'指定特性'])
    opponent_moves_requested = parse_named_list([r'世界王指定技能', r'對手指定技能'])
    opponent_ability_requested = parse_named_list([r'世界王指定特性', r'對手指定特性'])
    specified_errors = []
    opponent_validation_notes = []
    player_moves_valid = False

    if player_ability_requested:
        ability_text = re.search(r'特性：([^\n]+)', poke_context)
        available = [re.sub(r'[（(].*?[）)]', '', x).strip()
                     for x in re.split(r'[/／、,，\s]+', ability_text.group(1)) if x.strip()] if ability_text else []
        if len(player_ability_requested) != 1 or player_ability_requested[0] not in available:
            specified_errors.append("玩家指定特性無效或不在該寶可夢的特性清單。")
        else:
            opponent_validation_notes.append("玩家指定特性：" + player_ability_requested[0] + "（已驗證）。")

    opponent_types=[]
    if wb_name:
        opponent_types=WORLD_BOSS_DB[wb_name][0]
    elif opp_context:
        om=re.search(r'屬性：([^\n]+)',opp_context)
        if om:
            opponent_types=[x.strip() for x in re.split(r'[/／、,，\s]+',om.group(1)) if x.strip()]

    # 對手指定資料先驗證；目前不建立完整敵方 AI。
    if opponent_moves_requested:
        boss_lookup = re.sub(r'^原始', '', opp_target) if opp_target else ""
        known_opp_moves = (get_full_learnset_moves(full_learnset_data, opp_target)
                           or get_full_learnset_moves(full_learnset_data, boss_lookup)
                           or get_full_learnset_moves(context, opp_target)
                           or get_full_learnset_moves(context, boss_lookup))
        if known_opp_moves:
            invalid = [m for m in opponent_moves_requested if m not in move_db or m not in known_opp_moves]
            if invalid:
                specified_errors.append("對手指定技能無效或不在完整可學技能／技能資料庫：" + "、".join(invalid))
        else:
            opponent_validation_notes.append("對手指定技能未取得完整可學技能資料，無法確認是否合法。")
        opponent_validation_notes.append("對手指定技能已解析；僅作資料驗證，不參與本次配招。")

    if opponent_ability_requested:
        ability_text = re.search(r'特性：([^\n]+)', opp_context)
        available = [re.sub(r'[（(].*?[）)]', '', x).strip()
                     for x in re.split(r'[/／、,，\s]+', ability_text.group(1)) if x.strip()] if ability_text else []
        if wb_name == '原始固拉多':
            available.append('終結之地')
        if len(opponent_ability_requested) != 1 or opponent_ability_requested[0] not in available:
            specified_errors.append("對手指定特性無效或不在可確認的特性清單。")
        else:
            opponent_validation_notes.append("對手指定特性：" + opponent_ability_requested[0] + "（已驗證；不納入本次配招）。")

    valid_attacks = []
    for name in all_moves:
        info = get_move(move_db, name)
        if (not info or info['power'] <= 0 or info['type'] in opp_immune_types
                or not is_move_compatible(name, info, role)):
            continue
        score, multiplier, stab = attack_score(name, info, poke_types, opponent_types,
                                                opp_immune_types, boosted_type)
        if opponent_has_wonder_guard and multiplier <= 1.0:
            continue
        valid_attacks.append({'name': name, 'score': score, 'multiplier': multiplier,
                              'weak': multiplier > 1.0, 'stab': stab})

    preferred_core = [a for a in valid_attacks if a['weak'] or a['stab'] or
                      'signature' in get_move(move_db, a['name'])['tag']]
    core_pool = sorted(preferred_core or valid_attacks,
                       key=lambda x: (x['score'], x['multiplier']), reverse=True)
    core_candidates = [a['name'] for a in core_pool]

    def unique_moves(items):
        result = []
        for item in items:
            if item not in result: result.append(item)
        return result

    compatible_moves = [name for name in all_moves
                        if is_move_compatible(name, get_move(move_db, name), role)]
    heals = [name for name in compatible_moves if is_healing_move(name, get_move(move_db, name))]
    atk_buffs = [name for name in compatible_moves
                 if name in PHYS_BUFFS | SPEC_BUFFS | BOTH_BUFFS
                 or 'buff_atk_phys' in get_move(move_db, name)['tag']
                 or 'buff_atk_spec' in get_move(move_db, name)['tag']]
    def_debuffs = [
        name for name in compatible_moves
        if name in (PHYS_DEF_DEBUFFS if role == '物攻流' else SPEC_DEF_DEBUFFS)
        or (get_move(move_db, name)['power'] <= 0 and
            (('debuff_def_phys' in get_move(move_db, name)['tag'] and role == '物攻流')
             or ('debuff_def_spec' in get_move(move_db, name)['tag'] and role == '特攻流')))
    ]
    speed_moves = [name for name in compatible_moves
                   if name in {'高速移動', '岩切', '身體輕量化', '順風'}
                   or 'buff_spd' in get_move(move_db, name)['tag']]
    defense_buffs = [name for name in compatible_moves
                     if name in DEFENSE_BUFFS or 'buff_def' in get_move(move_db, name)['tag']]
    weather_candidates = [name for name in compatible_moves if name in WEATHER_MOVES]
    terrain_candidates = [name for name in compatible_moves if name in TERRAIN_MOVES]
    disruptive_candidates = [name for name in compatible_moves if name in DISRUPTIVE_MOVES]
    other_buffs = [name for name in compatible_moves
                   if name in GENERIC_SUPPORT
                   or get_move(move_db, name)['tag'] in ('buff', 'buff_other', 'active_double')]
    other_debuffs = [name for name in compatible_moves
                     if get_move(move_db, name)['power'] <= 0
                     and 'debuff' in get_move(move_db, name)['tag']
                     and 'debuff_def' not in get_move(move_db, name)['tag']
                     and name not in def_debuffs]
    support_candidates = unique_moves(heals)
    slot3_candidates = unique_moves((['鎖定'] if '鎖定' in all_moves_set else []) +
                                    atk_buffs + def_debuffs + defense_buffs + speed_moves +
                                    other_buffs + other_debuffs + weather_candidates +
                                    terrain_candidates + disruptive_candidates)
    has_specific_opponent = bool(wb_name or (opp_target and opp_context))
    counter_candidates = [a['name'] for a in sorted(
        [a for a in valid_attacks if a['weak']],
        key=lambda x: (x['multiplier'], x['score']), reverse=True
    )] if has_specific_opponent else []

    valid_specified_moves = []
    if player_moves_requested:
        if len(player_moves_requested) != len(set(player_moves_requested)):
            specified_errors.append("玩家指定技能不可重複。")
        else:
            known_moves = full_target_moves or all_moves_set
            if not known_moves:
                specified_errors.append("未取得可學技能清單，僅能依技能資料庫確認指定技能；可學資格尚未驗證。")
            invalid = [name for name in player_moves_requested
                       if (name not in known_moves if known_moves else name not in move_db)]
            if invalid:
                specified_errors.append("玩家指定技能無效或不在可確認的可學技能／技能資料庫：" + "、".join(invalid))
            # 完整可學清單確認可學即可保留；缺少技能規格者不參與欄位分類，改列額外保留區。
            valid_specified_moves = [name for name in player_moves_requested
                                     if (name in known_moves if known_moves else name in move_db)]
            if len(player_moves_requested) > 4:
                specified_errors.append("玩家指定技能超過四招；有效技能仍保留，超出位置者列入額外保留區。")
            first = get_move(move_db, player_moves_requested[0]) if player_moves_requested[0] in valid_specified_moves else None
            if not first or first['power'] <= 0 or first['cat'] not in ('物理', '特殊'):
                specified_errors.append("玩家指定的第一招不是有效攻擊技能；仍保留有效指定技能，第一招改用自動推薦攻擊。")
            elif not is_move_compatible(player_moves_requested[0], first, role):
                specified_errors.append("玩家指定的第一招與目前流派不符；依玩家選擇保留，僅作提醒。")
            incompatible = [name for name in valid_specified_moves
                            if get_move(move_db, name)
                            and not is_move_compatible(name, get_move(move_db, name), role)]
            if incompatible:
                specified_errors.append("以下指定技能與目前流派不完全相容，但仍予保留：" + "、".join(incompatible))

    slot_pools = [core_candidates, support_candidates, slot3_candidates, counter_candidates]
    selected = [None] * 4
    reserved_names = set(valid_specified_moves)

    # 第一招固定是攻擊；玩家第一招有效且為攻擊時優先保留。
    if player_moves_requested and player_moves_requested[0] in valid_specified_moves:
        first_info = get_move(move_db, player_moves_requested[0])
        if first_info and first_info['power'] > 0 and first_info['cat'] in ('物理', '特殊'):
            selected[0] = player_moves_requested[0]
    if not selected[0]:
        selected[0] = next((name for name in core_candidates if name not in reserved_names), None)

    # 玩家指定技能先佔用可用欄位；沒有指定治療時，不讓自動治療搶走指定輔助的位置。
    specified_support = [
        name for name in valid_specified_moves
        if name != selected[0]
        and get_move(move_db, name)
        and get_move(move_db, name)['power'] <= 0
    ]
    specified_heal = next((name for name in specified_support
                           if is_healing_move(name, get_move(move_db, name))), None)
    selected[1] = specified_heal or next(
        (name for name in specified_support
         if not is_healing_move(name, get_move(move_db, name))), None
    )
    if not selected[1]:
        selected[1] = next((name for name in support_candidates if name not in reserved_names), None)

    remaining_specified_support = [name for name in specified_support if name != selected[1]]
    slot3_requested = [name for name in remaining_specified_support
                       if name in slot3_candidates]
    selected[2] = (slot3_requested[0] if slot3_requested
                   else next((name for name in remaining_specified_support
                              if name not in selected), None))
    if not selected[2]:
        selected[2] = next((name for name in slot3_candidates
                            if name not in reserved_names and name not in selected), None)

    if has_specific_opponent:
        selected[3] = next((name for name in valid_specified_moves
                            if name in counter_candidates and name not in selected), None)
        if not selected[3]:
            selected[3] = next((name for name in counter_candidates
                                if name not in reserved_names and name not in selected), None)

    # 備選技能只從相同功能群組挑選；天氣、場地、干擾及防禦增益不互相替代。
    def backup_group(index, name):
        if not name: return ''
        if index in (0, 3): return 'attack'
        if is_healing_move(name, get_move(move_db, name)): return 'heal'
        if name in atk_buffs: return 'atk_buff'
        if name in def_debuffs: return 'def_debuff'
        if name in speed_moves: return 'speed'
        if name in WEATHER_MOVES: return 'weather:' + name
        if name in TERRAIN_MOVES: return 'terrain:' + name
        if name in DISRUPTIVE_MOVES: return 'disrupt:' + name
        if name in defense_buffs: return 'defense:' + name
        if name in other_buffs: return 'other_buff:' + name
        if name in other_debuffs: return 'other_debuff:' + name
        return 'other:' + name

    reserved_names.update(name for name in selected if name)
    backups = []
    for index, pool in enumerate(slot_pools):
        primary = selected[index]
        group = backup_group(index, primary)
        backup = next((name for name in pool
                       if name != primary and name not in reserved_names
                       and backup_group(index, name) == group), None) if group else None
        backups.append(backup)
        if backup: reserved_names.add(backup)

    move_lines = []
    for index, name in enumerate(selected):
        if not name: continue
        slot_label = SLOT_NAMES[index]
        if index == 1 and not is_healing_move(name, get_move(move_db, name)):
            slot_label = '第二招（玩家指定輔助）'
        line = format_move_line(slot_label, name, move_db)
        if backups[index]:
            line += "\n　" + format_move_line("備選技能", backups[index], move_db)
        move_lines.append(line)

    # 未能自然安排到四個位置的有效玩家指定技能，全部額外列出。
    extra_specified = [name for name in valid_specified_moves if name not in selected]
    if extra_specified:
        move_lines.append("**玩家指定技能（額外保留）：** " +
                          "、".join(f"`{name}`" for name in extra_specified))

    if not selected[0] and not core_pool and all_moves:
        move_lines.insert(0, "資料不足：目前可學技能中沒有符合物攻／特攻流派的有效攻擊技能。")
    if not all_moves and not valid_specified_moves:
        move_lines = ["資料不足：learnset_db 未提供此寶可夢的可學技能清單，且沒有可確認的玩家指定技能。"]

    # 天氣衝突只提供提醒，不移除或替換玩家指定技能。
    weather_needs = {'太陽之力': '大晴天', '葉綠素': '大晴天',
                     '悠游自如': '求雨', '雨盤': '求雨',
                     '沙之力': '沙暴', '撥沙': '沙暴',
                     '雪隱': '冰雹', '冰凍身軀': '冰雹'}
    ability_line = re.search(r'特性：([^\n]+)', poke_context)
    available_abilities = ([re.sub(r'[（(].*?[）)]', '', x).strip()
                            for x in re.split(r'[/／、,，\s]+', ability_line.group(1))]
                            if ability_line else [])
    weather_notes = []
    for name in selected + extra_specified:
        if name not in WEATHER_MOVES:
            continue
        for ability, required_weather in weather_needs.items():
            if ability in available_abilities and name != required_weather:
                prefix = "玩家指定技能" if name in player_moves_requested else "目前推薦技能"
                weather_notes.append(
                    f"{prefix}{name}可能與特性{ability}的天氣需求衝突（若實際選用該特性）；"
                    f"{ability}需要{required_weather}。技能保留不替換，僅提醒可能的效果衝突。"
                )
    if weather_notes:
        move_lines.append("**天氣相容性提醒：** " + "；".join(unique_moves(weather_notes)))

    if specified_errors:
        opponent_validation_notes.extend(specified_errors)

    keep_lines = [l for l in poke_context.splitlines() if any(k in l for k in ('屬性：', '特性：', '種族值：', '進化路線'))]
    if not poke_context:
        keep_lines = ["未取得目標寶可夢的專屬圖鑑資料；能力值與屬性未能確認。"]
    opponent_line = f"**對手：** {opponent_info}"
    if opponent_validation_notes:
        move_lines.append("**指定資料檢查：** " + "；".join(opponent_validation_notes))
    return {
        "target_name": target,
        "clean_context": '\n'.join(keep_lines),
        "calc_result": calc_result,
        "filtered_moves": opponent_line + "\n" + '\n'.join(move_lines),
        "opponent_info": opponent_info,
        "recommended_item": user_item or "先制之爪"
    }

# 精簡版：PvE 技能推薦器；不進行 SP、速度、治療、傷害或 300 秒戰鬥模擬。
