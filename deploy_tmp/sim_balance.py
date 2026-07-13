# Lv86 满配实际数值叠加 (公式来自 Formulas.js)
# 装备 5 槽 × 6 词条 = 30 个来源; 假设 50% pct = 15 个 pct 词条
# 天赋 5 节点满 200%; 被动 5-6 个 × 50% = 250-300%

def sim(apply_passive_cap=False, max_pct=3.0):
    base = 1000  # 基础 atk/def

    # === 装备 pct (走 cap) ===
    eq_pct_total = 0
    n_eq_pct = 15
    avg_pct_per_eq = 18 * 2.7  # Lv86 levelMult 1+(85)*0.02 = 2.7
    for _ in range(n_eq_pct):
        add = min(avg_pct_per_eq, max_pct * 100 - eq_pct_total)
        if add <= 0: break
        eq_pct_total += add
    eq_pct_mult = 1 + eq_pct_total / 100

    # === 宝石 pct (走 cap, 跟装备共用累加) ===
    gem_pct_total = 0
    n_gem = 8  # 8 个宝石槽
    avg_gem_pct = 30  # 高等级宝石 30%
    for _ in range(n_gem):
        add = min(avg_gem_pct, max_pct * 100 - eq_pct_total - gem_pct_total)
        if add <= 0: break
        gem_pct_total += add
    gem_pct_mult = 1 + gem_pct_total / 100

    # === 天赋 pct (不走 cap,设计意图) ===
    talent_pct = 200
    talent_mult = 1 + talent_pct / 100

    # === 被动技能 pct (v3.0.1 不走 cap) ===
    passive_pct = 300  # 5-6 个被动技能各 +50%
    if apply_passive_cap:
        # 强制 cap 到 max_pct
        passive_pct = min(passive_pct, (max_pct - 1) * 100 - eq_pct_total - gem_pct_total)
    passive_mult = 1 + passive_pct / 100

    final = base * eq_pct_mult * gem_pct_mult * talent_mult * passive_mult

    return {
        'eq_pct%': round(eq_pct_total, 1),
        'gem_pct%': round(gem_pct_total, 1),
        'talent_pct%': talent_pct,
        'passive_pct%': passive_pct,
        'eq_mult': round(eq_pct_mult, 2),
        'gem_mult': round(gem_pct_mult, 2),
        'talent_mult': talent_mult,
        'passive_mult': round(passive_mult, 2),
        'final': round(final, 0),
        'total_mult': round(eq_pct_mult * gem_pct_mult * talent_mult * passive_mult, 1)
    }

print("=" * 70)
print("Lv86 满配 实际数值叠加 (base=1000)")
print("=" * 70)
print("\n[A] 当前状态 (applyPassiveBonus 临时回退, 不走 cap):")
for k, v in sim(apply_passive_cap=False).items():
    print(f"  {k}: {v}")

print("\n[B] applyPassiveBonus 加 cap 后 (会引发战斗卡死, v3.0.1 已临时回退):")
for k, v in sim(apply_passive_cap=True).items():
    print(f"  {k}: {v}")
