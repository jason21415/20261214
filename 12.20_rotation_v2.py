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
HEALING_CD_SEC = 10.0
PLAYER_REACTION_DELAY_SEC = 0.3  # 模擬玩家看到技能就緒後的操作延遲。
DAMAGE_INTERVAL_SEC = 10.0
DAMAGE_FRACTION = 0.10
HEAL_TRIGGER_HP_FRACTION = 0.70
HEAL_CRITICAL_HP_FRACTION = 0.60
BUFF_TARGET_COVERAGE = 60.0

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
            'cd':WEATHER_CD_SEC if name in WEATHER_SET else cd, 'tag':p[5],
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

def get_support_prio(name: str, tag: str) -> int:
    if name in (ATK_BUFFS_PHYS + ATK_BUFFS_SPEC): return 1
    if name in DEF_DEBUFFS or 'debuff_def' in tag: return 2
    if name in SPEED_MOVES or 'speed' in tag: return 3
    if name in OTHER_BUFFS or tag in ('buff', 'buff_1', 'buff_2', 'weather', 'active_double'): return 4
    if 'debuff' in tag: return 5
    return 6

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

def get_heal_fraction(name: str, info: dict, battle_mode: str, is_wb: bool) -> float:
    # 僅套用已確認的治療倍率；未知技能須由 move_db metadata 提供 heal_pct/heal_percent。
    if name == '羽棲':
        return 0.175 if (battle_mode in ('PvP', '世界王') or is_wb) else 0.35
    if name == '生蛋':
        return 0.50
    if name == '自我再生':
        return 0.50
    raw = info.get('meta', {}).get('heal_pct', info.get('meta', {}).get('heal_percent', '0'))
    try:
        value = float(raw)
        return max(0.0, value / (100.0 if value > 1.0 else 1.0))
    except (TypeError, ValueError):
        return 0.0

def get_buff_stages(name: str, tag: str) -> int:
    # 健美與劍舞共用攻擊增益池；每次只增加 1 層。
    if name in ('健美', '劍舞'):
        return 1
    if tag == 'buff_2' or name in ('詭計', '螢火', '破殼', '龍之舞', '蝶舞'):
        return 2
    if tag in ('buff_1', 'buff', 'buff_other'):
        return 1
    if name in ATK_BUFFS_PHYS + ATK_BUFFS_SPEC:
        return 1
    return 0

def is_support_move(name: str, info: dict) -> bool:
    tag = info.get('tag', '')
    # 有威力的物理／特殊招式仍屬攻擊技能；附加 debuff 標籤不應把它變成純輔助。
    if info.get('power', 0) > 0 and info.get('cat') in ('物理', '特殊'):
        return name in ATK_BUFFS_PHYS + ATK_BUFFS_SPEC
    return (
        info.get('cat') == '變化'
        or tag in ('buff', 'buff_1', 'buff_2', 'buff_spd', 'buff_other',
                   'debuff', 'debuff_def', 'weather', 'active_double')
        or name in DEF_DEBUFFS + SPEED_MOVES + OTHER_BUFFS
        or name in ATK_BUFFS_PHYS + ATK_BUFFS_SPEC
    )


def calc_attack_interval(effective_speed: float) -> float:
    # 簡化模型：不模擬性格、速度特性、道具及戰鬥中的臨時速度變化。
    # 遊戲公式：普攻間隔(ms) = 1700 * 135 / (有效速度 + 135)。
    speed = max(0.0, float(effective_speed))
    interval_ms = 1700.0 * 135.0 / (speed + 135.0)
    return max(0.001, interval_ms / 1000.0)

def simulate_300s(moves: list, move_db: dict, poke_types: list, opp_weak: set, opp_imm: set,
                  atk_stat: int, spa_stat: int, atk_speed: float = 1.0, ref_atk_cd: float = 0.9,
                  has_claw: bool = False, boost_pills: int = 0, hit_per_sec: float = 0.0,
                  battle_mode: str = "PvE", target_spd_mult: float = 1.0, boss_max_hp: int = 0,
                  boosted_type: str = "", user_item: str = "", opponent_types: list = None, effective_speed: float = 135.0, max_hp: float = 0.0) -> dict:
    sp_cap = 100.0 + max(0, min(5, boost_pills)) * 10.0
    move_info = {m: get_move(move_db, m) for m in moves}
    heal_names = {m for m, info in move_info.items() if info and is_healing_move(m, info)}
    reserve_sp = 0.0  # 不固定鎖定治療 SP；治療需求出現時才動態保留。
    cur_sp = sp_cap
    crit_rate = min(
        1.0,
        0.0625
        + (0.1875 if user_item in ('焦點鏡 Lv2', '焦點鏡Lv2', '焦點鏡2')
           else (0.0625 if user_item == '焦點鏡' else 0.0))
        + (0.20 if '鎖定' in moves else 0.0)
    )
    skill_crit_mult, atk_crit_mult = 1.0 + crit_rate, 1.0 + crit_rate * 0.5
    item_all_mult = 1.3 if user_item in ('生命寶珠', '講究頭帶', '講究眼鏡') else 1.0
    claw_mult = 1.2 if has_claw or user_item == '先制之爪' else 1.0
    is_wb = battle_mode == '世界王' or boss_max_hp > 0

    active_list = []
    for m in moves:
        if m == '鎖定':
            continue
        info = move_info.get(m)
        if not info:
            continue
        tag = info['tag']
        weather = m in WEATHER_SET or tag == 'weather'
        healing = is_healing_move(m, info)
        support = is_support_move(m, info) and not healing
        if weather:
            cd = max(info['cd'], WEATHER_CD_SEC)
        else:
            # 增益持續時間與技能冷卻分開處理；無期限自身增益效果最多維持 30 秒，
            # 不代表技能本身必須有 30 秒冷卻。
            cd = max(info['cd'], STIFFNESS_SEC)
        if healing:
            prio = 0
        elif support:
            prio = 1
        elif m == (moves[0] if moves else ''):
            prio = 2
        else:
            prio = 3
        attack_eff = get_type_multiplier(info['type'], opponent_types or [], opp_imm) if prio == 3 else 1.0
        attack_rank = -(attack_eff * 1000.0 + get_effective_power(info) * info['hits'] / max(cd, 0.1)) if prio == 3 else 0
        active_list.append({
            'name': m, 'info': info, 'cd': max(cd, HEALING_CD_SEC) if m == '羽棲' else cd, 'next_t': 0.0,
            'prio': prio, 'sub': get_support_prio(m, tag) if support else attack_rank,
            'weather': weather, 'healing': healing
        })

    casts = {m: 0 for m in moves}
    buffs, debuffs = [], []
    # 健美與劍舞共用物攻增益池。
    attack_buff_stacks = 0
    attack_buff_expiry = 0.0
    total_dmg = 0.0
    offensive_buff_active_steps = 0
    simulated_steps = 0
    stiff_until = 0.0
    next_atk_t = 0.0
    base_stat = max(atk_stat, spa_stat)
    hp_max = max(0.0, float(max_hp or 0.0))
    hp_current = hp_max
    next_damage_t = DAMAGE_INTERVAL_SEC
    damage_events = 0
    total_damage_taken = 0.0
    total_healing_done = 0.0
    heal_sp_wait_steps = 0
    emergency_wait_steps = 0
    emergency_wait_sp_min = None
    emergency_wait_sp_max = None
    emergency_wait_natural_sp = 0.0
    emergency_wait_normal_attacks = 0
    emergency_wait_normal_sp = 0.0
    emergency_wait_other_casts = 0
    # V16 排程診斷：拆分 SP 來源、技能消耗及治療對核心排程的影響。
    sp_gain_natural = 0.0
    sp_gain_normal = 0.0
    sp_gain_hit = 0.0
    sp_spent_by_move = {m: 0.0 for m in moves}
    healing_trigger_steps = 0
    healing_ready_steps = 0
    healing_wait_sp_events = 0
    healing_core_block_steps = 0
    healing_core_block_sp_sum = 0.0
    core_ready_blocked_by_healing_steps = 0
    core_affordable_blocked_by_healing_steps = 0
    healing_critical_steps = 0
    healing_core_allowed_steps = 0
    healing_core_sp_insufficient_steps = 0
    healing_core_cast_before_heal = 0
    fourth_forecast_checks = 0
    fourth_forecast_passes = 0
    fourth_forecast_casts = 0
    fourth_forecast_sp_sum = 0.0
    survival_time = 300.0
    died = False
    core = next((x for x in active_list if x['prio'] == 2), None)
    core_sp = core['info']['sp'] if core else 0.0
    diagnostics = {
        'core_sp_shortage_steps': 0, 'core_ready_delay_events': 0,
        'core_ready_delay_total': 0.0, 'core_ready_delay_max': 0.0,
        'fourth_skip_unaffordable': 0, 'fourth_skip_core_reserve': 0,
        'fourth_cast_sp_min': None, 'fourth_cast_sp_max': None,
        'fourth_skip_cur_sp_sum': 0.0, 'fourth_skip_cost_sum': 0.0,
        'fourth_skip_time_to_core_sum': 0.0,
        'fourth_skip_natural_sp_sum': 0.0, 'fourth_skip_normal_sp_sum': 0.0,
        'fourth_skip_projected_sp_sum': 0.0, 'fourth_skip_shortfall_sum': 0.0,
        'fourth_skip_cur_sp_min': None, 'fourth_skip_cur_sp_max': None,
        'fourth_skip_projected_sp_min': None, 'fourth_skip_projected_sp_max': None,
        'fourth_skip_shortfall_min': None, 'fourth_skip_shortfall_max': None,
        'fourth_skip_samples': []
    }
    core_ready_since = None
    core_ready_start_sp = None
    fourth_name = moves[3] if len(moves) >= 4 else None

    for step in range(3000):
        t = round(step * 0.1, 1)
        buffs = [b for b in buffs if b[0] > t]
        debuffs = [d for d in debuffs if d[0] > t]
        if attack_buff_stacks and t >= attack_buff_expiry:
            attack_buff_stacks = 0
            attack_buff_expiry = 0.0
        phys_buff_stacks = min(6, attack_buff_stacks + sum(
            b[1] for b in buffs if b[2] in ('atk_phys', 'atk_both')
        ))
        spec_buff_stacks = min(6, sum(
            b[1] for b in buffs if b[2] in ('atk_spec', 'atk_both')
        ))
        debuff_stacks = min(6, sum(d[1] for d in debuffs))

        phys_dmg_mult = (1.0 + phys_buff_stacks * 0.25) * (1.0 + debuff_stacks * 0.20)
        spec_dmg_mult = (1.0 + spec_buff_stacks * 0.25) * (1.0 + debuff_stacks * 0.20)
        # V8 簡化：速度增益不納入 DPS 模擬，避免使用未確認的倍率。

        # 固定受傷基準：每 10 秒受到最大 HP 10% 傷害。
        if hp_max > 0 and t + 1e-9 >= next_damage_t:
            incoming = hp_max * DAMAGE_FRACTION
            hp_current = max(0.0, hp_current - incoming)
            total_damage_taken += incoming
            damage_events += 1
            next_damage_t += DAMAGE_INTERVAL_SEC
            # HP 歸零代表戰鬥結束；不得再計算後續回能、普攻或技能。
            if hp_current <= 0:
                survival_time = t
                died = True
                break

        simulated_steps += 1
        active_offensive_stacks = phys_buff_stacks if core and core['info']['cat'] == '物理' else spec_buff_stacks
        if active_offensive_stacks > 0:
            offensive_buff_active_steps += 1

        # 原有受擊 SP 回復參數獨立保留，不與固定 HP 受傷事件混用。
        if hit_per_sec > 0:
            hurt_mult = max(0.0, atk_speed) if is_wb else 1.0
            hit_gain = hit_per_sec * 0.1 * 3.0 * hurt_mult * claw_mult
            actual_hit_gain = min(max(0.0, sp_cap - cur_sp), hit_gain)
            cur_sp += actual_hit_gain
            sp_gain_hit += actual_hit_gain

        # 自然回 SP 持續累積，不因技能前後搖而停止；SP 上限溢出仍會自然損失。
        natural_gain = min(max(0.0, sp_cap - cur_sp), 0.1 * 5.0 * claw_mult)
        cur_sp += natural_gain
        sp_gain_natural += natural_gain
        if t < stiff_until:
            continue
        casted = False
        if core and t >= core['next_t'] and cur_sp < core_sp:
            diagnostics['core_sp_shortage_steps'] += 1
            if core_ready_since is None:
                core_ready_since = t
                core_ready_start_sp = cur_sp

        # 每個 0.1 秒時間步只統計一次治療狀態，避免依技能欄位數重複累加。
        healing_triggered = (hp_max > 0 and hp_current <= hp_max * HEAL_TRIGGER_HP_FRACTION)
        healing_critical = (hp_max > 0 and hp_current <= hp_max * HEAL_CRITICAL_HP_FRACTION)
        ready_heals = [h for h in active_list if h['healing'] and t >= h['next_t'] and get_heal_fraction(h['name'], h['info'], battle_mode, is_wb) > 0]
        healing_due = bool(healing_triggered and ready_heals)
        healing_pending = bool(healing_triggered and any(
            h['healing'] and get_heal_fraction(h['name'], h['info'], battle_mode, is_wb) > 0
            for h in active_list
        ))
        # 只有目前 SP 足以施放至少一招可用治療技能時，才判定可立即治療。
        healing_can_cast = bool(healing_due and any(cur_sp >= h['info']['sp'] for h in ready_heals))
        emergency_wait_active = bool(healing_critical and healing_due and not healing_can_cast)
        if emergency_wait_active:
            emergency_wait_steps += 1
            emergency_wait_sp_min = cur_sp if emergency_wait_sp_min is None else min(emergency_wait_sp_min, cur_sp)
            emergency_wait_sp_max = cur_sp if emergency_wait_sp_max is None else max(emergency_wait_sp_max, cur_sp)
            emergency_wait_natural_sp += natural_gain
        # HP 降至 80% 以下時，若治療技能能在下一次固定受傷前轉好，先保留一招治療 SP。
        reserve_heals = [h for h in active_list if h['healing']
                         and h['next_t'] <= next_damage_t + 0.1
                         and get_heal_fraction(h['name'], h['info'], battle_mode, is_wb) > 0]
        heal_cost = min((h['info']['sp'] for h in reserve_heals), default=0.0)
        hp_ratio = hp_current / hp_max if hp_max > 0 else 1.0
        healing_reserve_sp = (
            min(heal_cost, 15.0) if hp_ratio > 0.60 else
            min(heal_cost + 10.0, 40.0) if hp_ratio < 0.50 else
            heal_cost
        ) if hp_max > 0 and hp_ratio <= 0.80 and reserve_heals else 0.0
        # HP 70% 以下觸發治療；只有主力施放後仍保留治療 SP，才允許主力先攻。
        core_can_precede_heal = bool(healing_due and not healing_critical and core and t >= core['next_t'] and cur_sp >= core_sp + healing_reserve_sp)
        protecting_heal = bool(healing_reserve_sp > 0 and hp_max > 0 and hp_current <= hp_max * 0.80)
        core_ready_and_affordable = bool(core and t >= core['next_t'] and cur_sp >= core_sp)
        def scheduler_key(sk):
            if core_can_precede_heal and sk['name'] == core['name']:
                return (0, 0, sk['next_t'])
            if sk['healing']:
                return (1 if core_can_precede_heal else 0, 0, sk['next_t'])
            if core_ready_and_affordable and sk['name'] == core['name']:
                return (1, 0, sk['next_t'])
            return (2 + sk['prio'], sk['sub'], sk['next_t'])
        if healing_triggered:
            healing_trigger_steps += 1
        if healing_critical:
            healing_critical_steps += 1
        if core_can_precede_heal:
            healing_core_allowed_steps += 1
        elif (healing_due and not healing_critical and core and t >= core['next_t']
              and cur_sp < core_sp + healing_reserve_sp):
            healing_core_sp_insufficient_steps += 1
        if healing_due:
            healing_ready_steps += 1
            if core and t >= core['next_t']:
                core_ready_blocked_by_healing_steps += 1
                if cur_sp >= core_sp and not core_can_precede_heal:
                    core_affordable_blocked_by_healing_steps += 1

        for sk in sorted(active_list, key=scheduler_key):
            info, name, tag = sk['info'], sk['name'], sk['info']['tag']
            if t < sk['next_t']:
                continue
            # HP 達治療門檻後，暫停其他技能累積治療 SP；只有主力施放後仍保有治療 SP 才可先攻。
            if (healing_pending and not sk['healing']
                    and not (sk['name'] == core['name'] and core_can_precede_heal)):
                continue
            # 接近治療門檻時，不讓主力技能花掉已預留的治療 SP。
            if (protecting_heal and not healing_due and sk['name'] == (core['name'] if core else None)
                    and cur_sp < core_sp + healing_reserve_sp):
                continue

            heal_fraction = get_heal_fraction(name, info, battle_mode, is_wb) if sk['healing'] else 0.0
            if sk['healing']:
                if heal_fraction <= 0 or hp_max <= 0 or hp_current > hp_max * HEAL_TRIGGER_HP_FRACTION or cur_sp < info['sp']:
                    if healing_due and cur_sp < info['sp']:
                        heal_sp_wait_steps += 1
                        healing_wait_sp_events += 1
                        if core and t >= core['next_t']:
                            healing_core_block_steps += 1
                            healing_core_block_sp_sum += max(0.0, core_sp - cur_sp)
                    continue
            elif sk['prio'] == 1:
                is_debuff = ('debuff' in tag) or name in DEF_DEBUFFS
                is_shared_atk_buff = name in ('健美', '劍舞')
                if is_debuff:
                    current_stacks = min(6, sum(d[1] for d in debuffs))
                elif is_shared_atk_buff:
                    current_stacks = attack_buff_stacks
                else:
                    if name in SPEED_MOVES or tag == 'buff_spd' or 'speed' in tag:
                        buff_kind = 'spd'
                    elif name in ATK_BUFFS_PHYS and name in ATK_BUFFS_SPEC:
                        buff_kind = 'atk_both'
                    elif name in ATK_BUFFS_PHYS:
                        buff_kind = 'atk_phys'
                    elif name in ATK_BUFFS_SPEC:
                        buff_kind = 'atk_spec'
                    else:
                        buff_kind = 'other'
                    current_stacks = min(6, sum(b[1] for b in buffs if b[2] == buff_kind))
                stack_limit = 2 if is_shared_atk_buff else 6
                if sk['weather'] and any(b[2] == 'weather' for b in buffs):
                    continue
                if not sk['weather'] and current_stacks >= stack_limit:
                    # 健美／劍舞共用增益已滿層時，不重複疊層；
                    # 但在共同期限剩餘 3 秒內，允許其中一招刷新整組持續時間。
                    refresh_shared_buff = (
                        name in ('健美', '劍舞')
                        and attack_buff_stacks >= 2
                        and 0 < attack_buff_expiry - t <= 3.0
                    )
                    if not refresh_shared_buff:
                        continue
                if cur_sp < info['sp']:
                    continue
                # 一般情況保留核心與治療 SP；輪替穿插時，只在核心即將轉好（0.5 秒內）才檢查核心 SP。
                if core and name != core['name']:
                    recoverable_time = max(0.0, core['next_t'] - t - STIFFNESS_SEC)
                    projected_natural_sp = recoverable_time * 5.0 * claw_mult
                    actual_iv = calc_attack_interval(effective_speed)
                    first_attack_t = max(next_atk_t, t + STIFFNESS_SEC)
                    attack_window = core['next_t'] - first_attack_t - 0.1
                    projected_attack_count = int(attack_window / actual_iv) + 1 if attack_window >= 0 else 0
                    projected_normal_sp = projected_attack_count * 4.0 * (actual_iv / max(0.1, ref_atk_cd)) * claw_mult
                    projected_sp = cur_sp - info['sp'] + projected_natural_sp + projected_normal_sp
                    required_sp = core_sp + healing_reserve_sp
                    # 為提高劍舞／健美覆蓋率，允許這兩招使用部分核心 SP 預算；
                    # 仍保留一半核心 SP 與完整治療預留，接受核心技能因此延後。
                    if is_shared_atk_buff:
                        required_sp = core_sp * 0.5 + healing_reserve_sp
                    # 第三招輔助可多使用最多 5 SP；讓增益更容易在核心技能施放前補上。
                    support_tolerance = 5.0 if name == (moves[2] if len(moves) > 2 else None) else 0.0
                    if projected_sp + 1e-9 < required_sp - support_tolerance:
                        continue
            elif sk['prio'] == 2:
                if cur_sp < info['sp']:
                    continue
            else:
                # 第四招只在核心技能冷卻期間作為填充技能。
                # 以施放第四招後、核心技能冷卻結束時的可預期 SP 判斷，
                # 自然回復須扣除本次技能前後搖鎖定時間。
                if not core or core['next_t'] <= t:
                    continue
                if cur_sp < info['sp']:
                    diagnostics['fourth_skip_unaffordable'] += 1
                    continue
                max_core_delay = 0.5
                forecast_end_t = core['next_t'] + max_core_delay
                recoverable_time = max(0.0, forecast_end_t - max(t, t + STIFFNESS_SEC))
                projected_natural_sp = recoverable_time * 5.0 * claw_mult
                actual_iv = calc_attack_interval(effective_speed)
                # 普攻回 SP 依下一次普攻時間相位估算，保守扣除 0.1 秒。
                first_attack_t = max(next_atk_t, t + STIFFNESS_SEC)
                attack_window = forecast_end_t - first_attack_t - 0.1
                projected_attack_count = int(attack_window / actual_iv) + 1 if attack_window >= 0 else 0
                projected_normal_sp = projected_attack_count * 4.0 * (actual_iv / max(0.1, ref_atk_cd)) * claw_mult
                projected_sp = cur_sp - info['sp'] + projected_natural_sp + projected_normal_sp
                fourth_forecast_checks += 1
                fourth_forecast_sp_sum += projected_sp
                required_sp = core_sp + healing_reserve_sp
                if projected_sp + 1e-9 < required_sp:
                    diagnostics['fourth_skip_core_reserve'] += 1
                    shortfall = required_sp - projected_sp
                    time_to_core = max(0.0, core['next_t'] - t)
                    diagnostics['fourth_skip_cur_sp_sum'] += cur_sp
                    diagnostics['fourth_skip_cost_sum'] += info['sp']
                    diagnostics['fourth_skip_time_to_core_sum'] += time_to_core
                    diagnostics['fourth_skip_natural_sp_sum'] += projected_natural_sp
                    diagnostics['fourth_skip_normal_sp_sum'] += projected_normal_sp
                    diagnostics['fourth_skip_projected_sp_sum'] += projected_sp
                    diagnostics['fourth_skip_shortfall_sum'] += shortfall
                    for key, value in (
                        ('fourth_skip_cur_sp', cur_sp),
                        ('fourth_skip_projected_sp', projected_sp),
                        ('fourth_skip_shortfall', shortfall)
                    ):
                        min_key, max_key = key + '_min', key + '_max'
                        diagnostics[min_key] = value if diagnostics[min_key] is None else min(diagnostics[min_key], value)
                        diagnostics[max_key] = value if diagnostics[max_key] is None else max(diagnostics[max_key], value)
                    if len(diagnostics['fourth_skip_samples']) < 5:
                        diagnostics['fourth_skip_samples'].append({
                            't': round(t, 1),
                            'cur_sp': round(cur_sp, 1),
                            'fourth_cost': round(info['sp'], 1),
                            'core_cd_left': round(time_to_core, 1),
                            'natural_sp_forecast': round(projected_natural_sp, 1),
                            'normal_sp_forecast': round(projected_normal_sp, 1),
                            'projected_sp': round(projected_sp, 1),
                            'required_sp': round(required_sp, 1),
                            'shortfall': round(shortfall, 1)
                        })
                    continue
                fourth_forecast_passes += 1

            if sk['prio'] == 3:
                diagnostics['fourth_cast_sp_min'] = cur_sp if diagnostics['fourth_cast_sp_min'] is None else min(diagnostics['fourth_cast_sp_min'], cur_sp)
                diagnostics['fourth_cast_sp_max'] = cur_sp if diagnostics['fourth_cast_sp_max'] is None else max(diagnostics['fourth_cast_sp_max'], cur_sp)
            if core and name == core['name'] and core_ready_since is not None:
                ready_delay = max(0.0, t - core_ready_since)
                diagnostics['core_ready_delay_events'] += 1
                diagnostics['core_ready_delay_total'] += ready_delay
                diagnostics['core_ready_delay_max'] = max(diagnostics['core_ready_delay_max'], ready_delay)
                core_ready_since = None
                core_ready_start_sp = None
            if emergency_wait_active and not sk['healing']:
                emergency_wait_other_casts += 1
            cur_sp -= info['sp']
            if name == (core['name'] if core else None) and core_can_precede_heal:
                healing_core_cast_before_heal += 1
            sp_spent_by_move[name] = sp_spent_by_move.get(name, 0.0) + info['sp']
            if sk['prio'] == 3 and core and core['next_t'] > t:
                fourth_forecast_casts += 1
            # 技能冷卻結束後保留少量操作反應時間，不要求玩家立即施放。
            sk['next_t'] = t + sk['cd'] + PLAYER_REACTION_DELAY_SEC
            stiff_until = t + STIFFNESS_SEC
            casts[name] += 1
            casted = True

            if sk['healing']:
                healed = min(hp_max - hp_current, hp_max * heal_fraction)
                hp_current += healed
                total_healing_done += healed
            elif ('debuff' in tag) or name in DEF_DEBUFFS:
                stages = 2 if name in ('刺耳聲', '金屬音', '假哭', '酸液炸彈') else 1
                debuffs.append((t + BUFF_DURATION_SEC, stages))
            elif sk['prio'] == 1 and not sk['weather']:
                if name in ('健美', '劍舞'):
                    # 兩招共用 2 層上限；任一招施放都刷新整組增益的共同期限。
                    attack_buff_stacks = min(2, attack_buff_stacks + 1)
                    attack_buff_expiry = t + BUFF_DURATION_SEC
                else:
                    if name in SPEED_MOVES or tag == 'buff_spd' or 'speed' in tag:
                        kind = 'spd'
                    elif name in ATK_BUFFS_PHYS and name in ATK_BUFFS_SPEC:
                        kind = 'atk_both'
                    elif name in ATK_BUFFS_PHYS:
                        kind = 'atk_phys'
                    elif name in ATK_BUFFS_SPEC:
                       kind = 'atk_spec'
                    elif name in OTHER_BUFFS:
                       kind = 'other'
                    else:
                       kind = 'other'

                    stages = get_buff_stages(name, tag)

                    phys_current = attack_buff_stacks + sum(
                        b[1] for b in buffs if b[2] in ('atk_phys', 'atk_both')
                    )
                    spec_current = sum(
                        b[1] for b in buffs if b[2] in ('atk_spec', 'atk_both')
                    )

                    if kind == 'atk_phys':
                        available = max(0, 6 - phys_current)
                    elif kind == 'atk_spec':
                        available = max(0, 6 - spec_current)
                    elif kind == 'atk_both':
                        available = max(0, min(6 - phys_current, 6 - spec_current))
                    else:
                        available = max(0, 6 - sum(b[1] for b in buffs if b[2] == kind))

                    if stages and available:
                        buffs.append((t + BUFF_DURATION_SEC, min(stages, available), kind))
            elif sk['weather']:
                buffs.append((t + WEATHER_DURATION_SEC, 0, 'weather'))

            if info['power'] > 0 and info['cat'] in ('物理', '特殊'):
                stat = atk_stat if info['cat'] == '物理' else spa_stat
                stab = 1.5 if info['type'] in poke_types else 1.0
                eff = get_type_multiplier(info['type'], opponent_types or [], opp_imm)
                item_mult = 1.2 if boosted_type and info['type'] == boosted_type else 1.0
                power = get_effective_power(info)
                move_buff_mult = phys_dmg_mult if info['cat'] == '物理' else spec_dmg_mult

                damage = stat * (power / 100.0) * 1.8 * stab * eff * item_mult * item_all_mult * skill_crit_mult * move_buff_mult * info['hits']
                if is_wb and boss_max_hp > 0:
                    damage = min(damage, boss_max_hp * (0.92 if ('signature' in tag or power >= 150) else 0.70))
                total_dmg += damage
            break

        if not casted and t >= next_atk_t:
            actual_iv = calc_attack_interval(effective_speed)
            normal_gain = 4.0 * (actual_iv / max(0.1, ref_atk_cd))
            actual_normal_gain = min(max(0.0, sp_cap - cur_sp), normal_gain * claw_mult)
            cur_sp += actual_normal_gain
            sp_gain_normal += actual_normal_gain
            if emergency_wait_active:
                emergency_wait_normal_attacks += 1
                emergency_wait_normal_sp += actual_normal_gain
            total_dmg += base_stat * 0.85 * atk_crit_mult * phys_dmg_mult
            next_atk_t = t + actual_iv

    # V15：300 秒模擬包含 t=300.0 的期末受傷事件；期末事件後不再進行回能、普攻或技能。
    if hp_max > 0 and not died and next_damage_t <= 300.0 + 1e-9:
        incoming = hp_max * DAMAGE_FRACTION
        hp_current = max(0.0, hp_current - incoming)
        total_damage_taken += incoming
        damage_events += 1
        next_damage_t += DAMAGE_INTERVAL_SEC
        if hp_current <= 0:
            survival_time = 300.0
            died = True

    return {
        'sp_cap': int(sp_cap), 'reserve_sp': int(reserve_sp),
        'core_sp': int(core_sp), 'usable_pool': int(sp_cap - reserve_sp), 'casts': casts,
        'total_dmg': int(total_dmg), 'avg_dps': round(total_dmg / max(0.1, survival_time), 1),
        'attack_buff_uptime_sec': round(offensive_buff_active_steps * 0.1, 1),
        'attack_buff_coverage_pct': round(offensive_buff_active_steps / max(1, simulated_steps) * 100.0, 1),
        'survival_time': round(survival_time, 1), 'died': died,
        'crit_pct': round(crit_rate * 100, 2),
        'hp_max': round(hp_max, 1), 'hp_current': round(hp_current, 1),
        'damage_events': damage_events, 'damage_taken': round(total_damage_taken, 1),
        'healing_done': round(total_healing_done, 1), 'heal_sp_wait_steps': heal_sp_wait_steps,
        'sp_gain_natural': round(sp_gain_natural, 1),
        'sp_gain_normal': round(sp_gain_normal, 1),
        'sp_gain_hit': round(sp_gain_hit, 1),
        'sp_spent_by_move': {k: round(v, 1) for k, v in sp_spent_by_move.items()},
        'healing_trigger_steps': healing_trigger_steps,
        'healing_ready_steps': healing_ready_steps,
        'emergency_wait_steps': emergency_wait_steps,
        'emergency_wait_sp_min': round(emergency_wait_sp_min, 1) if emergency_wait_sp_min is not None else None,
        'emergency_wait_sp_max': round(emergency_wait_sp_max, 1) if emergency_wait_sp_max is not None else None,
        'emergency_wait_sp_min_gap': round(max(0.0, 30.0 - emergency_wait_sp_max), 1) if emergency_wait_sp_max is not None else None,
        'emergency_wait_sp_max_gap': round(max(0.0, 30.0 - emergency_wait_sp_min), 1) if emergency_wait_sp_min is not None else None,
        'emergency_wait_natural_sp': round(emergency_wait_natural_sp, 1),
        'emergency_wait_normal_attacks': emergency_wait_normal_attacks,
        'emergency_wait_normal_sp': round(emergency_wait_normal_sp, 1),
        'emergency_wait_other_casts': emergency_wait_other_casts,
        'healing_wait_sp_events': healing_wait_sp_events,
        'healing_core_block_steps': healing_core_block_steps,
        'healing_core_block_avg_shortfall': round(healing_core_block_sp_sum / healing_core_block_steps, 1) if healing_core_block_steps else 0.0,
        'core_ready_blocked_by_healing_steps': core_ready_blocked_by_healing_steps,
        'core_affordable_blocked_by_healing_steps': core_affordable_blocked_by_healing_steps,
        'healing_critical_steps': healing_critical_steps,
        'healing_core_allowed_steps': healing_core_allowed_steps,
        'healing_core_sp_insufficient_steps': healing_core_sp_insufficient_steps,
        'healing_core_cast_before_heal': healing_core_cast_before_heal,
        'fourth_forecast_checks': fourth_forecast_checks,
        'fourth_forecast_passes': fourth_forecast_passes,
        'fourth_forecast_casts': fourth_forecast_casts,
        'fourth_forecast_avg_projected_sp': round(fourth_forecast_sp_sum / fourth_forecast_checks, 1) if fourth_forecast_checks else None,
        'diagnostics': {
            **diagnostics,
            'core_ready_waiting_at_end': core_ready_since is not None,
            'core_ready_start_sp': round(core_ready_start_sp, 1) if core_ready_start_sp is not None else None,
            'fourth_cast_sp_min': round(diagnostics['fourth_cast_sp_min'], 1) if diagnostics['fourth_cast_sp_min'] is not None else None,
            'fourth_cast_sp_max': round(diagnostics['fourth_cast_sp_max'], 1) if diagnostics['fourth_cast_sp_max'] is not None else None,
            'core_ready_delay_total': round(diagnostics['core_ready_delay_total'], 2),
            'core_ready_delay_max': round(diagnostics['core_ready_delay_max'], 2),
            'fourth_skip_avg_cur_sp': round(diagnostics['fourth_skip_cur_sp_sum'] / diagnostics['fourth_skip_core_reserve'], 1) if diagnostics['fourth_skip_core_reserve'] else None,
            'fourth_skip_avg_cost': round(diagnostics['fourth_skip_cost_sum'] / diagnostics['fourth_skip_core_reserve'], 1) if diagnostics['fourth_skip_core_reserve'] else None,
            'fourth_skip_avg_time_to_core': round(diagnostics['fourth_skip_time_to_core_sum'] / diagnostics['fourth_skip_core_reserve'], 2) if diagnostics['fourth_skip_core_reserve'] else None,
            'fourth_skip_avg_natural_sp': round(diagnostics['fourth_skip_natural_sp_sum'] / diagnostics['fourth_skip_core_reserve'], 1) if diagnostics['fourth_skip_core_reserve'] else None,
            'fourth_skip_avg_normal_sp': round(diagnostics['fourth_skip_normal_sp_sum'] / diagnostics['fourth_skip_core_reserve'], 1) if diagnostics['fourth_skip_core_reserve'] else None,
            'fourth_skip_avg_projected_sp': round(diagnostics['fourth_skip_projected_sp_sum'] / diagnostics['fourth_skip_core_reserve'], 1) if diagnostics['fourth_skip_core_reserve'] else None,
            'fourth_skip_avg_shortfall': round(diagnostics['fourth_skip_shortfall_sum'] / diagnostics['fourth_skip_core_reserve'], 1) if diagnostics['fourth_skip_core_reserve'] else None,
            'fourth_skip_samples': diagnostics['fourth_skip_samples'],
            'fourth_skip_cur_sp_min': round(diagnostics['fourth_skip_cur_sp_min'], 1) if diagnostics['fourth_skip_cur_sp_min'] is not None else None,
            'fourth_skip_cur_sp_max': round(diagnostics['fourth_skip_cur_sp_max'], 1) if diagnostics['fourth_skip_cur_sp_max'] is not None else None,
            'fourth_skip_projected_sp_min': round(diagnostics['fourth_skip_projected_sp_min'], 1) if diagnostics['fourth_skip_projected_sp_min'] is not None else None,
            'fourth_skip_projected_sp_max': round(diagnostics['fourth_skip_projected_sp_max'], 1) if diagnostics['fourth_skip_projected_sp_max'] is not None else None,
            'fourth_skip_shortfall_min': round(diagnostics['fourth_skip_shortfall_min'], 1) if diagnostics['fourth_skip_shortfall_min'] is not None else None,
            'fourth_skip_shortfall_max': round(diagnostics['fourth_skip_shortfall_max'], 1) if diagnostics['fourth_skip_shortfall_max'] is not None else None
        }
    }

def format_move_line(slot_label: str, move_name: str, move_db: dict, cast_cnt: int) -> str:
    info = get_move(move_db, move_name)
    display_cd = HEALING_CD_SEC if move_name == '羽棲' else (info['cd'] if info else 0)
    if move_name == '鎖定': return f"{slot_label}：`鎖定`【被動｜0 SP｜CD 1s｜常駐（會心率 +20%）】"
    if move_name == '蓄力': return f"{slot_label}：`蓄力`【主動｜12 SP｜CD 2s｜5分鐘施放 `{cast_cnt}` 次】"
    if info['cat']=='變化' and info['tag']!='heal' and info['power']<=0:
        dur=f"{int(WEATHER_DURATION_SEC)}s" if (move_name in WEATHER_SET or info['tag']=='weather') else f"{int(BUFF_DURATION_SEC)}s"
        return f"{slot_label}：`{move_name}`（輔助變化｜耗 `{info['sp']}` SP｜CD `{info['cd']}s`｜持續 {dur}｜施放 `{cast_cnt}` 次）"
    extra=f"｜{info['hits']}段" if info['hits']>1 else ""
    if info['pmin']>0 and info['pmax']>=info['pmin']: extra+=f"｜浮動威力 {info['pmin']}-{info['pmax']}（模擬採平均）"
    if info['condition']: extra+=f"｜條件：{info['condition']}"
    return f"{slot_label}：`{move_name}`（{info['type']}／{info['cat']}｜威力 {info['power']}{extra}｜命中 {info['accuracy']}｜耗 `{info['sp']}` SP｜CD `{display_cd}s`｜施放 **`{cast_cnt}` 次**）"
def get_full_learnset_moves(data, pokemon: str) -> set:
    if isinstance(data, dict):
        raw = data.get(pokemon, "")
        if isinstance(raw, (list, tuple, set)):
            return {str(x).strip() for x in raw if str(x).strip()}
        return {x.strip() for x in re.split(r'[、,，]', str(raw)) if x.strip()}
    text = str(data or "")
    if not text or not pokemon:
        return set()
    pattern = r'###\s*【寶可夢：\s*' + re.escape(pokemon) + r'\s*】(.*?)(?=\n---\s*\n###\s*【寶可夢：|\Z)'
    entry = re.search(pattern, text, re.S)
    if not entry:
        return set()
    moves = re.search(r'可學招式（共\s*\d+\s*招）：([^\n]+)', entry.group(1))
    if not moves:
        moves = re.search(r'可學招式[^：:\n]*[：:]\s*([^\n]+)', entry.group(1))
    return {x.strip() for x in re.split(r'[、,，]', moves.group(1)) if x.strip()} if moves else set()


def main(query: str, pokemon_name: str, opponent_name: str, move_db_data: dict, learnset_db: dict, context: str, full_learnset_data: str) -> dict:
    move_db, query, context = (move_db_data or {}), str(query or ""), str(context or "")
    target, opp_target = (pokemon_name or "").strip(), (opponent_name or "").strip()
    if not target:
        return {"target_name": "未指定具體寶可夢", "clean_context": "💡 **請提供具體寶可夢名稱**。", "calc_result": "待指定", "filtered_moves": "無", "opponent_info": "無", "recommended_item": "先制之爪"}

    atk_speed = float(re.search(r'攻速\s*(\d+(?:\.\d+)?)', query).group(1)) if re.search(r'攻速\s*(\d+(?:\.\d+)?)', query) else 1.0
    ref_atk_cd = float(re.search(r'參考(?:間隔|攻速)\s*(\d+(?:\.\d+)?)', query).group(1)) if re.search(r'參考(?:間隔|攻速)\s*(\d+(?:\.\d+)?)', query) else 0.9
    sp_match = re.search(r'(?:SP\s*(\d+)|(\d+)\s*SP)', query, re.I)
    boost_pills = max(0, min(5, (int(sp_match.group(1) or sp_match.group(2)) - 100) // 10)) if sp_match else (int(re.search(r'極限(?:提升劑)?\s*(\d)', query).group(1)) if re.search(r'極限(?:提升劑)?\s*(\d)', query) else 0)
    hit_per_sec = float(re.search(r'受擊\s*(\d+(?:\.\d+)?)', query).group(1)) if re.search(r'受擊\s*(\d+(?:\.\d+)?)', query) else 0.0
    players = max(1, int(re.search(r'(?:人數|參戰)\s*(\d+)', query).group(1))) if re.search(r'(?:人數|參戰)\s*(\d+)', query) else 1
    target_spd_mult = float(re.search(r'王攻速(?:倍率)?\s*(\d+(?:\.\d+)?)', query).group(1)) if re.search(r'王攻速(?:倍率)?\s*(\d+(?:\.\d+)?)', query) else 1.0

    wb_name = next((b for b in WORLD_BOSS_DB if b != target and (b in opp_target or (b == '原始固拉多' and '固拉多' in opp_target and '世界王' in query) or (b in query and ('打' in query or '世界王' in query)))), "")
    battle_mode = "世界王" if ('世界王' in query or wb_name) else ("PvP" if any(k in query.upper() for k in ("PVP", "LMS", "WOP")) else "PvE")
    user_item, boosted_type = ("先制之爪", "") if '先制之爪' in query else next(((k, v) for k, v in TYPE_BOOST_ITEMS.items() if k in query), (next((i for i in OTHER_SPECIFIED_ITEMS if i in query), ""), ""))
    if not user_item:
        user_item = "先制之爪"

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
    full_target_moves = get_full_learnset_moves(full_learnset_data, target)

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

    if player_moves_requested:
        if not full_target_moves:
            specified_errors.append("玩家指定技能無法確認：未取得該寶可夢的完整可學技能資料。")
        else:
            invalid = [m for m in player_moves_requested if m not in full_target_moves or m not in move_db]
            if invalid:
                specified_errors.append("玩家指定技能無效或不在完整可學技能／技能資料庫：" + "、".join(invalid))
            elif len(player_moves_requested) > 4:
                specified_errors.append("玩家指定技能最多只能指定四招。")
            else:
                first_info = get_move(move_db, player_moves_requested[0])
                if not first_info or first_info['power'] <= 0 or first_info['cat'] not in ('物理', '特殊'):
                    specified_errors.append("玩家指定技能的第一招必須是有效攻擊技能。")
                elif (role == "物攻流" and first_info['cat'] != '物理') or (role == "特攻流" and first_info['cat'] != '特殊'):
                    specified_errors.append("玩家指定技能的第一招與指定物攻／特攻流派不符。")
                else:
                    player_moves_valid = True

    if player_ability_requested:
        ability_text = re.search(r'特性：([^\n]+)', poke_context)
        available = [x.strip() for x in re.split(r'[/／、,，\s]+', ability_text.group(1)) if x.strip()] if ability_text else []
        if len(player_ability_requested) != 1 or player_ability_requested[0] not in available:
            specified_errors.append("玩家指定特性無效或不在該寶可夢的特性清單。")
        else:
            opponent_validation_notes.append("玩家指定特性：" + player_ability_requested[0] + "（已驗證；效果尚未納入模擬）。")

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
                           or get_full_learnset_moves(full_learnset_data, boss_lookup))
        if known_opp_moves:
            invalid = [m for m in opponent_moves_requested if m not in move_db or m not in known_opp_moves]
            if invalid:
                specified_errors.append("對手指定技能無效或不在完整可學技能／技能資料庫：" + "、".join(invalid))
        else:
            opponent_validation_notes.append("對手指定技能未取得完整可學技能資料，無法確認是否合法。")
        opponent_validation_notes.append("對手指定技能已解析；尚未納入敵方攻擊排程。")

    if opponent_ability_requested:
        ability_text = re.search(r'特性：([^\n]+)', opp_context)
        available = [x.strip() for x in re.split(r'[/／、,，\s]+', ability_text.group(1)) if x.strip()] if ability_text else []
        if wb_name == '原始固拉多':
            available.append('終結之地')
        if len(opponent_ability_requested) != 1 or opponent_ability_requested[0] not in available:
            specified_errors.append("對手指定特性無效或不在可確認的特性清單。")
        else:
            opponent_validation_notes.append("對手指定特性：" + opponent_ability_requested[0] + "（效果尚未納入敵方模擬）。")

    if specified_errors:
        opponent_validation_notes.extend(specified_errors)

    valid_attacks = []
    for m in all_moves:
        info = get_move(move_db, m)
        if not info or info['power'] <= 0 or info['type'] in opp_immune_types:
            continue
        if role == "物攻流" and info['cat'] != '物理':
            continue
        if role == "特攻流" and info['cat'] != '特殊':
            continue
        eff_cd = max(info['cd'], STIFFNESS_SEC)
        stab = info['type'] in poke_types
        eff = get_type_multiplier(info['type'], opponent_types, opp_immune_types)
        weak = eff > 1.0
        power = get_effective_power(info)
        dps = power * info['hits'] * (1.5 if stab else 1.0) * eff
        dps *= (1.2 if boosted_type == info['type'] else 1.0)
        dps *= (1.35 if 'signature' in info['tag'] else 1.0)
        dps *= (0.9 if info['accuracy'] not in ('必中', '100%', '100') else 1.0)
        dps /= eff_cd
        valid_attacks.append({"name":m,"dps":dps,"sp_sec":info['sp']/eff_cd,
                              "core":stab or weak or 'signature' in info['tag'],
                              "weak":weak,"power":power,"eff":eff})

    selected = []
    big_nukes = [a for a in valid_attacks if a["core"] and a["power"] >= 100 and get_move(move_db,a["name"])['sp'] >= 22]
    core_pool = sorted(big_nukes or [a for a in valid_attacks if a["core"]] or valid_attacks,
                       key=lambda x:(x["dps"],x["power"]),reverse=True)
    if core_pool:
        selected.append(core_pool[0]["name"])

    def first_available(candidates):
        return next((m for m in candidates if m in all_moves_set and m not in selected),None)

    heals = [m for m in all_moves if (i := get_move(move_db,m)) and is_healing_move(m,i)]
    # 只選擇能提升目前輸出流派的攻擊增益，避免特攻流誤選劍舞／健美等物攻技能。
    atk_buffs = [m for m in all_moves if get_move(move_db,m) and
                 m in (ATK_BUFFS_PHYS if role == '物攻流' else ATK_BUFFS_SPEC)]
    def_debuffs = [m for m in all_moves if (i := get_move(move_db,m)) and
                   (m in DEF_DEBUFFS or (i['power'] <= 0 and 'debuff_def' in i['tag']))]
    speed_moves = [m for m in all_moves if (i := get_move(move_db,m)) and
                   (m in SPEED_MOVES or i['tag'] == 'buff_spd')]
    other_buffs = [m for m in all_moves if (i := get_move(move_db,m)) and
                   (m in OTHER_BUFFS or i['tag'] in ('buff','buff_other','weather','active_double'))]
    other_debuffs = [m for m in all_moves if (i := get_move(move_db,m)) and
                     ((i['power'] <= 0 and 'debuff' in i['tag']) or m in DEF_DEBUFFS)]

    slot2 = (first_available(heals) or first_available(atk_buffs) or
             first_available(def_debuffs) or first_available(speed_moves) or
             first_available(other_buffs) or first_available(other_debuffs))
    if slot2:
        selected.append(slot2)

    passive = [m for m in ('鎖定',) if m in all_moves_set]
    slot3 = (first_available(passive) or first_available(atk_buffs) or
             first_available(def_debuffs) or first_available(speed_moves) or
             first_available(other_buffs) or first_available(other_debuffs))
    if slot3:
        selected.append(slot3)

    remaining = [a for a in valid_attacks if a["name"] not in selected]
    counters = sorted([a for a in remaining if a["weak"]],
                      key=lambda x:(x["eff"],x["dps"]),reverse=True)
    low_cost = sorted(remaining,
                      key=lambda x:(get_move(move_db,x["name"])['sp'] <= 22,
                                    x["dps"]/max(1.0,get_move(move_db,x["name"])['sp'])),
                      reverse=True)
    # 第四招只在有指定對手且存在有效剋屬技能時加入；否則維持三招循環。
    has_specific_opponent = bool(wb_name or (opp_target and opp_context))
    if has_specific_opponent and counters and len(selected) < 4:
        selected.append(counters[0]["name"])

    if not core_pool:
        selected = []
    # 保存自動配招結果；玩家指定技能優先保留，再用自動配招補足空位。
    auto_selected = list(selected)
    if player_moves_valid:
        selected = list(player_moves_requested)
        # 自動配招的第一招是另一個候選核心，不可錯放到第二招；
        # 只沿用自動配出的治療、輔助及第四招剋屬候選。
        for candidate in auto_selected[1:]:
            if candidate not in selected and len(selected) < 4:
                selected.append(candidate)
    sim=(simulate_300s(selected[:4],move_db,poke_types,opp_weak_types,opp_immune_types,effective_atk,effective_spa,atk_speed,ref_atk_cd,user_item=='先制之爪',boost_pills,hit_per_sec,battle_mode,target_spd_mult,boss_max_hp,boosted_type,user_item,opponent_types,effective_speed,max_hp)
         if effective_speed is not None else {'sp_cap':100,'reserve_sp':0,'core_sp':0,'usable_pool':100,'casts':{m:0 for m in selected[:4]},'total_dmg':0,'avg_dps':0.0,'crit_pct':0.0})
    slots = ["第一招（核心主力）", "第二招（治療／輔助）", "第三招（被動／輔助／補位）", "第四招（指定對手剋屬）"]
    move_lines = [format_move_line(slots[i], m, move_db, sim["casts"][m]) for i, m in enumerate(selected[:4])]
    if not core_pool and all_moves:
        move_lines = ["資料不足：目前可學技能中沒有符合物攻／特攻流派的有效攻擊技能，為確保第一招固定為攻擊技能，已停止配招計算。"]
    total_casts = sum(sim["casts"][m] for m in selected[:4] if m != '鎖定')
    reserve_txt = f"治療預留 `{sim['reserve_sp']} SP`（有治療技能時）" if sim['reserve_sp'] > 0 else "無固定治療預留"
    core_txt = f"核心技能需求 `{sim['core_sp']} SP`（依冷卻與回能動態保留）" if sim['core_sp'] > 0 else "未設定核心攻擊技能"
    if effective_speed is not None:
        report_attack_interval = calc_attack_interval(effective_speed)
        report_aspd = 200.0 - 50.0 * report_attack_interval
        sim_report = f"\n📊 **【5 分鐘（300 秒）實戰循環與傷害模擬】**\n* **速度模型**：Lv.100｜IV 31｜EV 0｜中性性格｜速度種族值 `{base_speed}`｜計算速度 `{effective_speed}`｜普攻間隔 `{report_attack_interval * 1000:.1f} ms`｜面板 ASPD `{report_aspd:.2f}`\n* **SP 控制**：上限 `{sim['sp_cap']}`｜{reserve_txt}｜{core_txt}\n* **會心與施放統計**：總會心率 **`{sim['crit_pct']}%`**｜主動技能共施放 **`{total_casts}` 次**\n* **實戰模擬傷害**：總傷害 **`{sim['total_dmg']:,}`**｜存活時間 **`{sim.get('survival_time', 300.0)} / 300 秒`**｜狀態 **`{'戰鬥中倒下' if sim.get('died') else '存活至模擬結束'}`**｜平均 DPS **`{sim['avg_dps']} / 秒`**"
        dg = sim.get('diagnostics', {})
        hp_report = (f"* **固定受傷／治療模型**：最大 HP `{sim.get('hp_max', 0)}`｜每 10 秒受傷 `{sim.get('hp_max', 0) * DAMAGE_FRACTION:.1f}`（10%）｜治療觸發 HP ≤ 70%（60% 以下緊急）｜累計受傷 `{sim.get('damage_taken', 0)}`（{sim.get('damage_events', 0)} 次）｜累計治療 `{sim.get('healing_done', 0)}`｜治療 SP 不足等待步數 `{sim.get('heal_sp_wait_steps', 0)}`（每步 0.1 秒）｜結束 HP `{sim.get('hp_current', 0)}/{sim.get('hp_max', 0)}`" if sim.get('hp_max', 0) > 0 else "* **固定受傷／治療模型**：未取得 HP 種族值，已停用受傷與治療模擬")
        sim_report += "\n" + hp_report
        sim_report += f"\n* **攻擊增益覆蓋率**：{sim.get('attack_buff_coverage_pct', 0)}%（目標 ≥ {BUFF_TARGET_COVERAGE}%；有效時間 {sim.get('attack_buff_uptime_sec', 0)} 秒）"
        sim_report += (
            f"\n* **SP 排程診斷**：副攻技能最多預測核心延遲 0.5s｜核心 SP 不足步數 `{dg.get('core_sp_shortage_steps', 0)}`｜"
            f"核心可施放延遲累計 `{dg.get('core_ready_delay_total', 0)}s`（最大 `{dg.get('core_ready_delay_max', 0)}s`）｜"
            f"副攻因 SP 不足跳過 `{dg.get('fourth_skip_unaffordable', 0)}` 次｜"
            f"因主力／治療預留跳過 `{dg.get('fourth_skip_core_reserve', 0)}` 次｜"
            f"副攻施放時 SP `{dg.get('fourth_cast_sp_min', '無')}`～`{dg.get('fourth_cast_sp_max', '無')}`"
            f"\n* **副攻 SP 預留診斷**：平均當前 SP `{dg.get('fourth_skip_avg_cur_sp', '無')}`｜技能成本 `{dg.get('fourth_skip_avg_cost', '無')}`｜距核心 CD 結束 `{dg.get('fourth_skip_avg_time_to_core', '無')}s`｜自然回 SP `{dg.get('fourth_skip_avg_natural_sp', '無')}`｜普攻回 SP `{dg.get('fourth_skip_avg_normal_sp', '無')}`｜預測剩餘 SP `{dg.get('fourth_skip_avg_projected_sp', '無')}`｜平均不足 `{dg.get('fourth_skip_avg_shortfall', '無')}`"
            f"\n* **副攻 SP 預留範圍**：當前 SP `{dg.get('fourth_skip_cur_sp_min', '無')}`～`{dg.get('fourth_skip_cur_sp_max', '無')}`｜預測剩餘 SP `{dg.get('fourth_skip_projected_sp_min', '無')}`～`{dg.get('fourth_skip_projected_sp_max', '無')}`｜不足量 `{dg.get('fourth_skip_shortfall_min', '無')}`～`{dg.get('fourth_skip_shortfall_max', '無')}`"
            f"\n* **SP 來源統計**：自然回 SP `{sim.get('sp_gain_natural', 0)}`｜普攻回 SP `{sim.get('sp_gain_normal', 0)}`｜受擊回 SP `{sim.get('sp_gain_hit', 0)}`｜各技能 SP 消耗 `{sim.get('sp_spent_by_move', {})}`"
            f"\n* **緊急治療 SP 診斷**：HP ≤60% 且治療已就緒等待步數 `{sim.get('emergency_wait_steps', 0)}`｜等待期間 SP 範圍 `{sim.get('emergency_wait_sp_min', '無')}`～`{sim.get('emergency_wait_sp_max', '無')}`｜距 30 SP 的差距 `{sim.get('emergency_wait_sp_min_gap', '無')}`～`{sim.get('emergency_wait_sp_max_gap', '無')}`｜自然回 SP `{sim.get('emergency_wait_natural_sp', 0)}`｜普攻次數 `{sim.get('emergency_wait_normal_attacks', 0)}`｜普攻回 SP `{sim.get('emergency_wait_normal_sp', 0)}`｜等待期間其他技能施放 `{sim.get('emergency_wait_other_casts', 0)}` 次"
            f"\n* **V20 治療排程診斷**：HP ≤70% 觸發步數 `{sim.get('healing_trigger_steps', 0)}`｜HP ≤60% 緊急治療步數 `{sim.get('healing_critical_steps', 0)}`｜治療可用步數 `{sim.get('healing_ready_steps', 0)}`｜治療 SP 等待事件 `{sim.get('healing_wait_sp_events', 0)}`｜40%～60% 核心 SP 不足以兼顧治療的步數 `{sim.get('healing_core_sp_insufficient_steps', 0)}`｜SP 足夠而允許核心的步數 `{sim.get('healing_core_allowed_steps', 0)}`｜核心實際先於治療施放次數 `{sim.get('healing_core_cast_before_heal', 0)}`｜核心因治療保留而阻擋步數 `{sim.get('core_affordable_blocked_by_healing_steps', 0)}`"
            f"\n* **副攻預測診斷**：預測檢查 `{sim.get('fourth_forecast_checks', 0)}` 次｜預測通過 `{sim.get('fourth_forecast_passes', 0)}` 次｜實際第四招施放 `{sim.get('fourth_forecast_casts', 0)}` 次｜平均預測剩餘 SP `{sim.get('fourth_forecast_avg_projected_sp', '無')}`"
        )
    else:
        sim_report = "\n📊 **【DPS 模擬略過】**：知識庫未提供可辨識的速度種族值；四招推薦仍可正常產生。"
    keep_lines = [l for l in poke_context.splitlines() if any(k in l for k in ('屬性：', '特性：', '種族值：', '進化路線'))]
    if not all_moves:
        move_lines=["資料不足：learnset_db 未提供此寶可夢的可學技能清單，為避免推薦未確認可學的招式，已停止配招計算。"]
    if not poke_context:
        keep_lines=["未取得目標寶可夢的專屬圖鑑資料；能力值與屬性未能確認。"]
    opponent_line = f"**對手：** {opponent_info}"
    if opponent_validation_notes:
        move_lines.append("**指定資料檢查：** " + "；".join(opponent_validation_notes))
    return {"target_name":target,"clean_context":'\n'.join(keep_lines),"calc_result":calc_result,
            "filtered_moves":(opponent_line+"\n"+'\n'.join(move_lines)+"\n"+sim_report) if all_moves else (opponent_line+"\n"+move_lines[0]),
            "opponent_info":opponent_info,"recommended_item":user_item or "先制之爪"}

# V23：治療預留依 HP 動態調整（>60% 保留 15 SP、50%～60% 保留治療成本、<50% 額外保留 10 SP）；其餘排程維持 V22。
# V21：劍舞／健美允許使用部分核心 SP 預算，提高物攻增益覆蓋率；保留一半核心 SP 與完整治療預留。
# V20：主力攻擊優先、副攻依剋屬排序；HP 70% 觸發治療、60% 緊急保護，並預留治療 SP；統計攻擊增益覆蓋率。
# V19：只增加 HP 40%～60% 時核心技能 SP 是否足以兼顧治療的診斷；不改變戰鬥規則。
# V18：HP ≤40% 時治療絕對優先；HP 40%～60% 時，核心技能僅可在施放後仍保留足夠治療 SP 的條件下先行施放.
# V17：修正第四招預測通過／實際施放統計，區分核心 CD 重疊與核心 SP 足夠時遭治療優先權阻擋；不改變戰鬥排程規則。
# V16：新增 SP 來源、各技能消耗、治療與核心排程衝突、第四招預測統計；不改變原有施放優先規則。
# V15：在 V14 基礎上納入 t=300.0 的期末受傷事件；期末結算後不再執行戰鬥行動。
# V12：保留第四招核心預留攔截細部診斷。
# V9：核心技能冷卻完成且 SP 足夠時優先施放（治療除外）；
# 冷卻期間允許輔助／第四招使用預測盈餘 SP，但不得侵蝕核心技能成本；
# 輔助 SP 預測納入下一次普攻時間相位並保守扣除 0.1 秒；
# 速度採圖鑑種族值簡化計算（Lv.100、IV31、EV0、中性性格）；蓄力忽略、技能後鎖定固定 450ms。
