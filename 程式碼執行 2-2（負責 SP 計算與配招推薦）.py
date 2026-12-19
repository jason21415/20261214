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
    '一般': {'幽靈'}, '火': {'火', '草', '冰', '蟲', '鋼', '妖精'}, '水': {'火', '水', '冰', '鋼'},
    '草': {'水', '草', '電', '地面'}, '電': {'電', '飛行', '鋼'}, '冰': {'冰'},
    '格鬥': {'蟲', '岩石', '惡'}, '毒': {'草', '格鬥', '毒', '蟲', '妖精'}, '地面': {'毒', '岩石', '電'},
    '飛行': {'草', '格鬥', '蟲', '地面'}, '超能力': {'格鬥', '超能力'}, '蟲': {'草', '格鬥', '地面'},
    '岩石': {'一般', '火', '毒', '飛行'}, '幽靈': {'毒', '蟲', '一般', '格鬥'}, '龍': {'火', '水', '草', '電'},
    '惡': {'幽靈', '惡', '超能力'}, '鋼': {'一般', '草', '冰', '飛行', '超能力', '蟲', '岩石', '龍', '鋼', '妖精', '毒'},
    '妖精': {'格鬥', '蟲', '惡', '龍'}
}
ABILITY_IMMUNITY_CHART = {
    '終結之地': {'水'}, '始源之海': {'火'}, '飄浮': {'地面'}, '儲水': {'水'}, '引水': {'水'},
    '乾燥皮膚': {'水'}, '引火': {'火'}, '焦炭': {'火'}, '避雷針': {'電'}, '電氣引擎': {'電'},
    '蓄電': {'電'}, '食草': {'草'}, '食土': {'地面'},
    '神奇守護': {'一般', '格鬥', '毒', '地面', '蟲', '鋼', '水', '草', '電', '超能力', '冰', '龍', '妖精'}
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
ATK_BUFFS_PHYS = ['破殼', '龍之舞', '換檔', '劍舞', '健美', '腹鼓', '磨爪', '聚氣']
ATK_BUFFS_SPEC = ['破殼', '蝶舞', '螢火', '詭計', '冥想', '充電光束', '聚氣']
DEF_DEBUFFS = ['刺耳聲', '金屬音', '假哭', '酸液炸彈', '溶化', '鬼面', '搖尾巴', '瞪眼', '挑釁', '電磁波', '劇毒']
SPEED_MOVES = ['高速移動', '岩切', '身體輕量化', '順風']
OTHER_BUFFS = ['鐵壁', '溶化', '瞬間失憶', '宇宙力量', '屏障', '縮入殼中', '變硬', '蓄力', '大晴天', '求雨', '沙暴', '冰雹', '電氣場地', '青草場地', '薄霧場地', '精神場地']
WEATHER_SET = {'大晴天', '求雨', '沙暴', '冰雹'}
STIFFNESS_SEC, BUFF_DURATION_SEC, WEATHER_DURATION_SEC, WEATHER_CD_SEC = 0.45, 30.0, 30.0, 45.0

def get_move(move_db: dict, name: str) -> dict:
    raw = str(move_db.get(name, '一般|物理|60|18|1.8|'))
    p = raw.split('|')
    cd_val = WEATHER_CD_SEC if name in WEATHER_SET else float(p[4])
    return {'type': p[0], 'cat': p[1], 'power': int(p[2]), 'sp': int(p[3]), 'cd': cd_val, 'tag': p[5] if len(p) > 5 else ''}

def get_support_prio(name: str, tag: str) -> int:
    if name in (ATK_BUFFS_PHYS + ATK_BUFFS_SPEC): return 1
    if name in DEF_DEBUFFS or 'debuff_def' in tag: return 2
    if name in SPEED_MOVES or 'speed' in tag: return 3
    if name in OTHER_BUFFS or tag in ('buff', 'buff_1', 'buff_2', 'weather', 'active_double'): return 4
    if 'debuff' in tag: return 5
    return 6

def calc_opponent_weaknesses(opp_types: list) -> set:
    if not opp_types: return set()
    weak, resist = set(), set()
    for t in opp_types:
        weak.update(WEAKNESS_CHART.get(t, set()))
        resist.update(RESIST_CHART.get(t, set()))
    return weak - resist
def simulate_300s(moves: list, move_db: dict, poke_types: list, opp_weak: set, opp_imm: set,
                  atk_stat: int, spa_stat: int, atk_speed: float = 1.0, ref_atk_cd: float = 0.9,
                  has_claw: bool = False, boost_pills: int = 0,
                  hit_per_sec: float = 0.0, battle_mode: str = "PvE", target_spd_mult: float = 1.0,
                  boss_max_hp: int = 0, boosted_type: str = "", user_item: str = "") -> dict:
    sp_cap = 100.0 + (max(0, min(5, boost_pills)) * 10.0)
    reserve_sp = 35.0 if any(get_move(move_db, m)['tag'] == 'heal' for m in moves) else 0.0
    cur_sp = sp_cap
    crit_rate = min(1.0, 0.0625 + (0.1875 if user_item in ('焦點鏡 Lv2', '焦點鏡Lv2', '焦點鏡2') else (0.0625 if user_item == '焦點鏡' else 0.0)) + (0.20 if '鎖定' in moves else 0.0))
    skill_crit_mult, atk_crit_mult = 1.0 + crit_rate, 1.0 + crit_rate * 0.5
    item_all_mult = 1.3 if user_item in ('生命寶珠', '講究頭帶', '講究眼鏡') else 1.0
    is_wb = (battle_mode == "世界王") or (boss_max_hp > 0)

    active_list = []
    for m in moves:
        if m == '鎖定':
            continue
        info = get_move(move_db, m)
        m_tag = info['tag']
        is_w = (m in WEATHER_SET or m_tag == 'weather')
        is_supp = (info['cat'] == '變化' and m_tag != 'heal') or m == '蓄力'
        cycle_cd = max(info['cd'], STIFFNESS_SEC, 12.0 if m == '蓄力' else (WEATHER_CD_SEC if is_w else (BUFF_DURATION_SEC if is_supp else (25.0 if m_tag == 'heal' else 0.0))))
        prio = 0 if m_tag == 'heal' else (1 if is_supp else (2 if m == moves[0] else 3))
        active_list.append({'name': m, 'info': info, 'cd': cycle_cd, 'next_t': 0.0, 'prio': prio, 'sub': get_support_prio(m, m_tag) if prio == 1 else 0})

    casts = {m: 0 for m in moves}
    active_buffs, active_debuffs = [], []
    total_dmg, stiff_until, stockpile_until, next_atk_t = 0.0, 0.0, 0.0, 0.0
    base_stat = max(atk_stat, spa_stat)

    for step in range(3000):
        t = round(step * 0.1, 1)
        active_buffs = [b for b in active_buffs if b[0] > t]
        active_debuffs = [d for d in active_debuffs if d[0] > t]
        dmg_mult = (1.0 + min(6, sum(b[1] for b in active_buffs)) * 0.25) * (1.0 + min(6, sum(d[1] for d in active_debuffs)) * 0.20)
        cur_spd_mult = 1.25 if any(b[2] == 'spd' for b in active_buffs) else 1.0
        hurt_mult = target_spd_mult if is_wb else 1.0
        if hit_per_sec > 0:
            cur_sp = min(sp_cap, cur_sp + (hit_per_sec * 0.1 * 3.0 * hurt_mult))
        if t < stiff_until:
            continue
        cur_sp = min(sp_cap, cur_sp + (0.1 * 5.0 * (1.2 if has_claw else 1.0)))

        main_sk = next((s for s in active_list if s['prio'] == 2), None)
        main_ready = (main_sk is not None and t >= main_sk['next_t'])
        casted = False
        for sk in sorted(active_list, key=lambda x: (x['prio'], x['sub'], x['next_t'])):
            sk_tag = sk['info']['tag']
            sk_is_w = (sk['name'] in WEATHER_SET or sk_tag == 'weather')
            if sk['prio'] == 1 and not sk_is_w and (min(6, sum(b[1] for b in active_buffs)) >= 6 or casts[sk['name']] >= 8):
                continue
            if main_ready and sk['prio'] == 3:
                continue
            if t >= sk['next_t']:
                cost = sk['info']['sp']
                if (sk_tag == 'heal' and cur_sp >= cost) or (sk_tag != 'heal' and cur_sp - cost >= reserve_sp):
                    cur_sp -= cost
                    sk['next_t'] = t + sk['cd']
                    stiff_until = t + STIFFNESS_SEC
                    casts[sk['name']] += 1
                    casted = True
                    if sk['name'] == '蓄力':
                        stockpile_until = t + 8.0
                    elif sk['name'] in DEF_DEBUFFS or 'debuff_def' in sk_tag:
                        active_debuffs.append((t + BUFF_DURATION_SEC, 2 if sk['name'] in ('刺耳聲', '金屬音', '假哭', '酸液炸彈') else 1))
                    elif sk['prio'] == 1 and not sk_is_w:
                        b_type = 'spd' if (sk['name'] in SPEED_MOVES or 'speed' in sk_tag) else 'atk'
                        add_s = 2 if (sk_tag == 'buff_2' or sk['name'] in ('破殼', '劍舞', '詭計', '螢火', '換檔')) else (1 if sk['name'] in (ATK_BUFFS_PHYS + ATK_BUFFS_SPEC) else 0)
                        active_buffs.append((t + BUFF_DURATION_SEC, add_s, b_type))
                    elif sk['info']['power'] > 0:
                        inf = sk['info']
                        st = atk_stat if inf['cat'] == '物理' else spa_stat
                        stab = 1.5 if inf['type'] in poke_types else 1.0
                        eff = 0.25 if (is_wb and inf['type'] in opp_imm) else (2.0 if inf['type'] in opp_weak else 1.0)
                        t_mult = 1.2 if (boosted_type and inf['type'] == boosted_type) else 1.0
                        dmg = (st * (inf['power'] / 100.0) * 1.8) * stab * eff * t_mult * item_all_mult * skill_crit_mult * dmg_mult
                        total_dmg += min(dmg, boss_max_hp * (0.92 if ('signature' in inf['tag'] or inf['power'] >= 150) else 0.70)) if (is_wb and boss_max_hp > 0) else dmg
                    break
        if not casted and t >= next_atk_t:
            actual_iv = 1.0 / max(0.2, atk_speed * cur_spd_mult)
            hits = 1.15 if t < stockpile_until else 1.0
            cur_sp = min(sp_cap, cur_sp + (4.0 * (actual_iv / max(0.1, ref_atk_cd)) * hits))
            atk_dmg = base_stat * 0.85 * hits * atk_crit_mult * dmg_mult
            total_dmg += min(atk_dmg, boss_max_hp * 0.70) if (is_wb and boss_max_hp > 0) else atk_dmg
            next_atk_t = t + actual_iv

    return {"sp_cap": int(sp_cap), "reserve_sp": int(reserve_sp), "usable_pool": int(sp_cap - reserve_sp), "casts": casts, "total_dmg": int(total_dmg), "avg_dps": round(total_dmg / 300.0, 1), "crit_pct": round(crit_rate * 100, 2)}

def format_move_line(slot_label: str, move_name: str, move_db: dict, cast_cnt: int) -> str:
    info = get_move(move_db, move_name)
    if move_name == '鎖定': return f"{slot_label}：`鎖定`【被動｜0 SP｜CD 1s｜常駐（會心率 +20%）】"
    if move_name == '蓄力': return f"{slot_label}：`蓄力`【主動｜12 SP｜CD 2s｜5分鐘施放 `{cast_cnt}` 次】"
    if info['cat'] == '變化' and info['tag'] != 'heal':
        dur = f"{int(WEATHER_DURATION_SEC)}s" if (move_name in WEATHER_SET or info['tag'] == 'weather') else f"{int(BUFF_DURATION_SEC)}s"
        return f"{slot_label}：`{move_name}`（輔助變化｜耗 `{info['sp']}` SP｜CD `{info['cd']}s`｜**[持續 {dur}]**｜5分鐘施放 `{cast_cnt}` 次）"
    return f"{slot_label}：`{move_name}`（{info['type']}／{info['cat']}｜威力 {info['power']}｜耗 `{info['sp']}` SP｜CD `{info['cd']}s`｜5分鐘施放 **`{cast_cnt}` 次**）"
def main(query: str, pokemon_name: str, opponent_name: str, move_db_data: dict, learnset_db: dict, context: str) -> dict:
    move_db, query, context = (move_db_data or {}), str(query or ""), str(context or "")
    target, opp_target = (pokemon_name or "").strip(), (opponent_name or "").strip()
    if not target:
        return {"target_name": "未指定具體寶可夢", "clean_context": "💡 **請提供具體寶可夢名稱**。", "calc_result": "待指定", "filtered_moves": "無", "opponent_info": "無", "recommended_item": "先制之爪"}

    atk_speed = float(re.search(r'攻速\s*(\d+(?:\.\d+)?)', query).group(1)) if re.search(r'攻速\s*(\d+(?:\.\d+)?)', query) else 1.0
    ref_atk_cd = float(re.search(r'參考(?:間隔|攻速)\s*(\d+(?:\.\d+)?)', query).group(1)) if re.search(r'參考(?:間隔|攻速)\s*(\d+(?:\.\d+)?)', query) else 0.9
    boost_pills = int(re.search(r'極限(?:提升劑)?\s*(\d)', query).group(1)) if re.search(r'極限(?:提升劑)?\s*(\d)', query) else (5 if 'SP150' in query.upper() else 0)
    hit_per_sec = float(re.search(r'受擊\s*(\d+(?:\.\d+)?)', query).group(1)) if re.search(r'受擊\s*(\d+(?:\.\d+)?)', query) else 0.0
    players = max(1, int(re.search(r'(?:人數|參戰)\s*(\d+)', query).group(1))) if re.search(r'(?:人數|參戰)\s*(\d+)', query) else 1
    target_spd_mult = float(re.search(r'王攻速(?:倍率)?\s*(\d+(?:\.\d+)?)', query).group(1)) if re.search(r'王攻速(?:倍率)?\s*(\d+(?:\.\d+)?)', query) else 1.0

    wb_name = next((b for b in WORLD_BOSS_DB if b != target and (b in opp_target or (b in query and ('打' in query or '世界王' in query)))), "")
    battle_mode = "世界王" if ('世界王' in query or wb_name) else ("PvP" if any(k in query.upper() for k in ("PVP", "LMS", "WOP")) else "PvE")
    user_item, boosted_type = ("先制之爪", "") if '先制之爪' in query else next(((k, v) for k, v in TYPE_BOOST_ITEMS.items() if k in query), (next((i for i in OTHER_SPECIFIED_ITEMS if i in query), ""), ""))

    poke_context = '\n'.join([s.strip() for s in re.split(r'(?=- 【資料來源：)', context) if re.search(rf'【寶可夢：\s*{re.escape(target)}\s*】', s)]) or context
    opp_context = '\n'.join([s.strip() for s in re.split(r'(?=- 【資料來源：)', context) if opp_target and re.search(rf'【寶可夢：\s*{re.escape(opp_target)}\s*】', s)])
    type_m = re.search(r'屬性：([^\n]+)', poke_context)
    poke_types = [t.strip() for t in re.split(r'[/／、,，\s]+', type_m.group(1)) if t.strip()] if type_m else []

    opp_weak_types, opp_immune_types, boss_max_hp, opponent_info = set(), set(), 0, "無特定對手（通用 PvE 配置）"
    if wb_name:
        b_types, b_imm, hp_mult, base_hp, extra_hp = WORLD_BOSS_DB[wb_name]
        opp_immune_types, opp_weak_types = set(b_imm), calc_opponent_weaknesses(b_types) - set(b_imm)
        boss_max_hp = (base_hp + (players - 1) * extra_hp) * hp_mult
        opponent_info = f"世界王 **{wb_name}**（有效弱點：**{'、'.join(opp_weak_types)}**｜{players}人總HP：`{boss_max_hp:,}`）"
    elif opp_target and opp_context:
        o_abil_m, o_type_m = re.search(r'特性：([^\n]+)', opp_context), re.search(r'屬性：([^\n]+)', opp_context)
        if o_abil_m:
            for abil, imm in ABILITY_IMMUNITY_CHART.items():
                if abil in o_abil_m.group(1): opp_immune_types.update(imm)
        if o_type_m:
            opp_weak_types = calc_opponent_weaknesses([t.strip() for t in re.split(r'[/／、,，\s]+', o_type_m.group(1)) if t.strip()]) - opp_immune_types
            opponent_info = f"針對對手 **{opp_target}**（有效弱點：**{'、'.join(opp_weak_types) or '無'}**）"

    atk_val = int(re.search(r'(?:物攻|攻擊)\s*(\d+)', poke_context).group(1)) if re.search(r'(?:物攻|攻擊)\s*(\d+)', poke_context) else 100
    spa_val = int(re.search(r'特攻\s*(\d+)', poke_context).group(1)) if re.search(r'特攻\s*(\d+)', poke_context) else 100
    role, role_tag = ("物攻流", "（玩家指定）") if '物攻' in query else (("特攻流", "（玩家指定）") if '特攻' in query else (("物攻流" if atk_val > spa_val else "特攻流"), "（自動判定）"))
    calc_result = f"物攻 **{atk_val}** vs 特攻 **{spa_val}** ➔ **{role}**{role_tag}"

    dict_moves_str = (learnset_db or {}).get(target) or ((learnset_db or {}).get(re.sub(r'^超級|[ＸＹXY]$', '', target).strip(), "") if target.startswith('超級') else "")
    all_moves = [m.strip() for m in re.split(r'[、,，]', dict_moves_str) if m.strip()] if dict_moves_str else ([m.strip() for m in re.split(r'[、,，]', re.search(r'(?:可學招式|可學技能)[^：:\n]*[：:]\s*([^\n]+)', poke_context).group(1)) if m.strip()] if re.search(r'(?:可學招式|可學技能)[^：:\n]*[：:]\s*([^\n]+)', poke_context) else [])
    if not all_moves:
        all_moves = [k for k, v in move_db.items() if 'signature' not in v.split('|')[5] and v.split('|')[0] in poke_types]
    all_moves_set = set(all_moves)

    valid_attacks = []
    for m in all_moves:
        if m not in move_db: continue
        info = get_move(move_db, m)
        if info['power'] <= 0 or info['type'] in opp_immune_types or (role == "物攻流" and info['cat'] != '物理') or (role == "特攻流" and info['cat'] != '特殊'): continue
        eff_cd = max(info['cd'], STIFFNESS_SEC)
        is_stab, is_weak = (info['type'] in poke_types), (info['type'] in opp_weak_types)
        dps = (info['power'] * (1.5 if is_stab else 1.0) * (2.0 if is_weak else 1.0) * (1.2 if boosted_type == info['type'] else 1.0) * (1.35 if 'signature' in info['tag'] else 1.0)) / eff_cd
        valid_attacks.append({"name": m, "dps": dps, "sp_sec": info['sp'] / eff_cd, "core": (is_stab or is_weak or 'signature' in info['tag'])})

    selected = []
    big_nukes = [a for a in valid_attacks if a["core"] and get_move(move_db, a["name"])['power'] >= 100 and get_move(move_db, a["name"])['sp'] >= 22]
    core_pool = sorted(big_nukes, key=lambda x: (get_move(move_db, x["name"])['power'], x["dps"]), reverse=True) or sorted([a for a in valid_attacks if a["core"]], key=lambda x: (get_move(move_db, x["name"])['power'], x["dps"]), reverse=True) or sorted(valid_attacks, key=lambda x: (get_move(move_db, x["name"])['power'], x["dps"]), reverse=True)
    if core_pool: selected.append(core_pool[0]["name"])

    main_type = get_move(move_db, selected[0])['type'] if selected else ""
    pool2 = [a for a in valid_attacks if a["name"] not in selected and 55 <= get_move(move_db, a["name"])['power'] <= 95] or [a for a in valid_attacks if a["name"] not in selected]
    slot2 = sorted(pool2, key=lambda x: (get_move(move_db, x["name"])['type'] != main_type, x["core"], 'recoil' not in get_move(move_db, x["name"])['tag'], get_move(move_db, x["name"])['sp'] <= 22, x["dps"]), reverse=True)
    if slot2: selected.append(slot2[0]["name"])

    heals = [h for h in ['自我再生', '羽棲', '生蛋', '喝牛奶', '偷懶', '回復指令', '晨光', '光合作用', '月光', '祈願', '治癒波動', '水流環', '扎根', '睡覺'] if h in all_moves_set][:1]
    atk_buffs = [b for b in (ATK_BUFFS_PHYS if role == '物攻流' else ATK_BUFFS_SPEC) if b in all_moves_set][:1]
    debuffs = [d for d in DEF_DEBUFFS if d in all_moves_set]
    spds = [s for s in SPEED_MOVES if s in all_moves_set and get_move(move_db, s)['cat'] in ('變化', '物理' if role == '物攻流' else '特殊')]
    used_types = set(poke_types) | {get_move(move_db, m)['type'] for m in selected}
    weathers = [w for w in WEATHER_SET if w in all_moves_set and get_move(move_db, w)['type'] in used_types][:1]
    terrains = sorted([tr for tr in ['電氣場地', '青草場地', '薄霧場地', '精神場地'] if tr in all_moves_set], key=lambda tr: get_move(move_db, tr)['type'] in poke_types, reverse=True)[:1]
    pure_def_buffs = [o for o in ['鐵壁', '溶化', '瞬間失憶', '宇宙力量', '屏障', '縮入殼中', '變硬', '蓄力'] if o in all_moves_set]
    for cand in (heals + atk_buffs + debuffs + spds + terrains + weathers + pure_def_buffs + ['鎖定'] + [a["name"] for a in sorted(valid_attacks, key=lambda x: x["sp_sec"])]):
        if len(selected) >= 4: break
        if cand in all_moves_set and cand not in selected: selected.append(cand)

    sim = simulate_300s(selected[:4], move_db, poke_types, opp_weak_types, opp_immune_types, atk_val, spa_val, atk_speed, ref_atk_cd, user_item == '先制之爪', boost_pills, hit_per_sec, battle_mode, target_spd_mult, boss_max_hp, boosted_type, user_item)
    slots = ["第一招（核心主力）", "第二招（低耗循環／覆蓋）", "第三招（治療／輔助優先）", "第四招（輔助／被動／補位）"]
    move_lines = [format_move_line(slots[i], m, move_db, sim["casts"][m]) for i, m in enumerate(selected[:4])]
    total_casts = sum(sim["casts"][m] for m in selected[:4] if m != '鎖定')
    reserve_txt = f"保留 `{sim['reserve_sp']} SP` 給治療技" if sim['reserve_sp'] > 0 else "無治療技（全池 `100%` 釋放）"
    sim_report = f"\n📊 **【5 分鐘（300 秒）實戰循環與傷害模擬】**\n* **SP 循環安全線**：上限 `{sim['sp_cap']}`｜{reserve_txt}｜可用循環池 `{sim['usable_pool']} SP`\n* **會心與施放統計**：總會心率 **`{sim['crit_pct']}%`**｜主動技能共施放 **`{total_casts}` 次**\n* **5 分鐘預估總傷**：約 **`{sim['total_dmg']:,}`** 點傷害（平均 DPS：**`{sim['avg_dps']}` / 秒**）"
    keep_lines = [l for l in poke_context.splitlines() if any(k in l for k in ('屬性：', '特性：', '種族值：', '進化路線'))]
    return {"target_name": target, "clean_context": '\n'.join(keep_lines) or f"- 屬性：{'／'.join(poke_types) or '通用'}", "calc_result": calc_result, "filtered_moves": '\n'.join(move_lines) + "\n" + sim_report, "opponent_info": opponent_info, "recommended_item": user_item or "先制之爪"}