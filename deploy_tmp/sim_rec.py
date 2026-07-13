def sim():
    # 旧
    old_hp = 180 * 10 * 3.28 * 30  # 177120
    old_bp = old_hp*0.25 + 229*1.5 + 261*2.2 + 60*1.2
    old_rec = int(old_bp * 0.40)
    # 新
    new_hp = 180 * 10 * 3.28 * 22  # 129888
    new_bp = new_hp*0.25 + 229*1.5 + 261*2.2 + 60*1.2
    new_rec = int(new_bp * 0.30)
    print(f'  旧推荐 (HP×30 × 0.40): {old_rec}')
    print(f'  新推荐 (HP×22 × 0.30): {new_rec}')
    print(f'  压减: {round((1-new_rec/old_rec)*100, 1)}%')

sim()
