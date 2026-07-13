# 完全模拟 calcAllyStats + applyTalentPctBuffs
# 看 Lv86 满配 实际 final atk/def/hp + POWER

def sim(use_caps=False, max_pct_per_stat=3.0):
    base_atk = 100
    base_def = 80
    base_hp = 1000
    lvl = 86
    lvlFactor = 1 + lvl * 0.02  # 2.72

    # levelBase
    lb_atk = base_atk * lvlFactor
    lb_def = base_def * lvlFactor
    lb_hp  = base_hp  * lvlFactor

    # 装备 base stat (5 槽, basePerLvl=6/5/22, Lv50, 金装 4x)
    eq_atk_base = 5 * 6 * 50 * 4
    eq_def_base = 5 * 5 * 50 * 4
    eq_hp_base  = 5 * 22 * 50 * 4
    fullAnchor_atk = lb_atk + eq_atk_base
    fullAnchor_def = lb_def + eq_def_base
    fullAnchor_hp  = lb_hp  + eq_hp_base

    # 装备词条 (Lv86 eqLevelMult = 1 + 85*0.02 = 2.7)
    eqLvlMult = 2.7
    # 5 装备 × 6 词条 = 30, 假设 50% pct = 15 个 pct 词条 (atk+def+hp 各 5 个)
    # atk_pct max 21%, def_pct max 18%, hp_pct max 18%
    n_atk_pct = 5
    n_def_pct = 5
    n_hp_pct  = 5

    stats = {'atk': lb_atk, 'def': lb_def, 'hp': lb_hp, 'spd': 100, 'crit': 5, 'critDmg': 50}
    pct_applied = {'atk': 0, 'def': 0, 'hp': 0}

    def apply_pct(stat, val, anchor):
        if use_caps:
            cap = max_pct_per_stat * 100
            room = cap - pct_applied[stat]
            if room <= 0: return
            actual = min(val, room)
            pct_applied[stat] += actual
            stats[stat] += anchor * actual / 100
        else:
            # 当前实现: 加法到 stats (line 424 Formulas.js)
            stats[stat] += anchor * val / 100

    # 装备 pct 词条
    for _ in range(n_atk_pct):
        apply_pct('atk', 21 * eqLvlMult, fullAnchor_atk)
    for _ in range(n_def_pct):
        apply_pct('def', 18 * eqLvlMult, fullAnchor_def)
    for _ in range(n_hp_pct):
        apply_pct('hp', 18 * eqLvlMult, fullAnchor_hp)

    # 宝石 pct (8 个, 高等级 30%)
    for _ in range(8):
        apply_pct('atk', 30, fullAnchor_atk)
    for _ in range(8):
        apply_pct('def', 30, fullAnchor_def)

    # 天赋 pct (5 节点满 200%)
    talent_atk_pct = 200  # 5 节点 × 20 级 × 2% = 200
    talent_def_pct = 200
    talent_hp_pct = 200
    talent_atk_add = fullAnchor_atk * talent_atk_pct / 100
    talent_def_add = fullAnchor_def * talent_def_pct / 100
    talent_hp_add  = fullAnchor_hp  * talent_hp_pct  / 100
    # applyTalentPctBuffs: stats[stat] *= (1 + pct/100)  -- 实际是 flat 累加, 然后乘
    # 实际: stats[stat] = stats[stat] + talentPctFlat
    stats['atk'] += talent_atk_add
    stats['def'] += talent_def_add
    stats['hp']  += talent_hp_add

    # 被动技能 pct (3 技能, 0.2 atkBonusPct × 10级 scale = 0.2 * 1.9 = 0.38)
    psk_atk = fullAnchor_atk * 0.38
    psk_def = fullAnchor_def * 0.38
    psk_hp  = fullAnchor_hp  * 0.38
    stats['atk'] += psk_atk
    stats['def'] += psk_def
    stats['hp']  += psk_hp

    # 羁绊 bondsMult 1.21 (3-4 个)
    bondsMult = 1.21
    stats['atk'] *= bondsMult
    stats['def'] *= bondsMult
    stats['hp']  *= bondsMult

    # soft cap
    if use_caps:
        def cap(s, v):
            caps = {'atk': 19999, 'def': 29999, 'hp': 199999, 'spd': 800}
            SOFT_CAP_DECAY = 0.01
            cap_val = caps.get(s, v)
            if v <= cap_val: return v
            return cap_val + (v - cap_val) * SOFT_CAP_DECAY
        stats['atk'] = cap('atk', stats['atk'])
        stats['def'] = cap('def', stats['def'])
        stats['hp']  = cap('hp',  stats['hp'])

    # POWER
    POWER_WEIGHTS = {'atk':1.5, 'def':2.2, 'hp':0.25, 'spd':1.2, 'crit':2.5, 'critDmg':0.8}
    power = (stats['atk'] * POWER_WEIGHTS['atk']
           + stats['def'] * POWER_WEIGHTS['def']
           + stats['hp']  * POWER_WEIGHTS['hp']
           + stats['spd'] * POWER_WEIGHTS['spd']
           + stats['crit'] * POWER_WEIGHTS['crit']
           + stats['critDmg'] * POWER_WEIGHTS['critDmg'])

    return {
        'atk': round(stats['atk']),
        'def': round(stats['def']),
        'hp':  round(stats['hp']),
        'power': round(power)
    }

print("=" * 70)
print("Lv86 满配 (base_atk=100, base_def=80, base_hp=1000)")
print("5 装备金装 Lv50 + 8 宝石 + 5 节点天赋满 + 3 被动 + 3 羁绊")
print("=" * 70)

print("\n[A] 当前状态 (capStat 从未调用, 等于无上限):")
r = sim(use_caps=False)
for k, v in r.items():
    print(f"  {k}: {v:,}")

print("\n[B] 加上 capStat + _pctApplied 限制 (修复方案):")
r = sim(use_caps=True)
for k, v in r.items():
    print(f"  {k}: {v:,}")

print("\n差距: 1.18^30 ≈ 236× 单 def → 用户报告 def 6.3亿 远超 B 方案 3万")
print("这说明除了 [B] 列出的累加, 还有未统计的来源 (可能远古装备/旧存档 数值)")
