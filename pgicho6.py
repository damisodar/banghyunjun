import colorsys, html, math, random, time
import streamlit as st

st.set_page_config(page_title="무한 턴제 RPG", page_icon="⚔️", layout="centered")

MONSTERS = [
    ("슬라임", 40, 9, 1, 12, 8), ("박쥐", 35, 11, 1, 13, 9), ("고블린", 55, 12, 2, 16, 12),
    ("거대 쥐", 50, 13, 2, 17, 12), ("스켈레톤", 65, 14, 3, 20, 15), ("늑대", 75, 16, 3, 23, 18),
    ("독거미", 70, 18, 3, 25, 20), ("좀비", 100, 17, 4, 27, 22), ("코볼트", 90, 19, 5, 30, 25),
    ("오크", 115, 21, 5, 34, 30), ("하피", 100, 24, 5, 36, 32), ("늑대인간", 130, 25, 6, 40, 36),
    ("리저드맨", 140, 26, 8, 44, 40), ("미라", 150, 27, 8, 47, 44), ("가고일", 160, 28, 12, 52, 50),
    ("오우거", 190, 30, 8, 56, 55), ("다크엘프", 150, 34, 7, 60, 60), ("트롤", 220, 31, 9, 64, 65),
    ("망령", 140, 36, 6, 68, 70), ("미노타우로스", 240, 35, 10, 74, 80), ("라미아", 200, 38, 9, 80, 90),
    ("키메라", 260, 38, 11, 86, 100), ("사이클롭스", 300, 40, 12, 92, 110), ("데스나이트", 280, 44, 15, 100, 125),
    ("와이번", 300, 46, 12, 108, 140), ("리치", 260, 52, 10, 116, 155), ("헬하운드", 320, 50, 14, 124, 170),
    ("악마", 350, 54, 16, 134, 190), ("타이탄", 450, 56, 20, 146, 220), ("드래곤", 500, 62, 20, 170, 300),
    ("버섯괴물", 45, 10, 1, 12, 8), ("도깨비불", 40, 12, 1, 14, 10), ("임프", 50, 13, 2, 15, 11),
    ("독사", 60, 14, 2, 18, 14), ("들개", 60, 15, 2, 19, 15), ("해골궁수", 60, 17, 3, 22, 17),
    ("산적", 80, 17, 3, 24, 19), ("전갈", 75, 18, 4, 26, 21), ("구울", 105, 18, 4, 28, 23),
    ("늪지괴물", 110, 20, 5, 32, 27), ("멧돼지", 100, 22, 5, 35, 31), ("웨어타이거", 125, 23, 6, 38, 34),
    ("바실리스크", 120, 25, 7, 42, 38), ("석상", 150, 26, 10, 46, 42), ("사령술사", 130, 28, 6, 49, 46),
    ("악어전사", 160, 28, 9, 54, 52), ("레이스", 130, 32, 6, 58, 57), ("켄타우로스", 180, 33, 8, 62, 62),
    ("골렘", 260, 30, 13, 66, 67), ("서큐버스", 170, 37, 7, 71, 75), ("맨티코어", 230, 36, 10, 77, 85),
    ("그리폰", 250, 37, 11, 83, 95), ("아이스 엘리멘탈", 270, 39, 12, 89, 105), ("플레임 엘리멘탈", 280, 42, 11, 96, 118),
    ("블러드 나이트", 290, 45, 14, 104, 132), ("뱀파이어 로드", 300, 49, 12, 112, 148), ("그림자 암살자", 280, 53, 11, 120, 162),
    ("지옥 기사", 340, 52, 15, 129, 180), ("타락천사", 380, 55, 17, 140, 205), ("고대 용", 480, 60, 19, 158, 260),
    ("부패한 좀비", 130, 19, 5, 31, 26), ("좀비 군주", 310, 47, 13, 110, 140),
]
MONSTERS.sort(key=lambda m: (m[4], m[1]))
BOSS_EVERY, EXP_SCALE, GUARD_MUL, DODGE_CHANCE = 10, 0.6, 0.6, 0.7
WEAPONS = {"전사": "칼", "마법사": "지팡이", "도적": "쌍검", "궁수": "활"}
ARMORS = {"전사": ("철 갑옷", "강철 갑옷", "미스릴 갑옷", "아다만티움 갑옷", "용린 갑옷", "신성한 갑옷"),
          "마법사": ("수습 로브", "견습 로브", "마법사의 로브", "대마법사의 로브", "현자의 로브", "별빛 로브"),
          "도적": ("가죽 갑옷", "강화 가죽 갑옷", "그림자 갑옷", "암살자의 갑옷", "어둠의 갑옷", "칠흑의 갑옷"),
          "궁수": ("사냥꾼 조끼", "숲지기 조끼", "바람 조끼", "명사수의 조끼", "엘프의 조끼", "천공의 조끼")}
ADV_WEAPONS = {"기사": "장검", "버서커": "대검", "대마법사": "마법서", "흑마법사": "저주의 낫",
               "암살자": "단검", "닌자": "쿠나이", "저격수": "저격총", "레인저": "장궁"}
GEAR = {"무기": ("atk", 8, 2), "방어구": ("defense", 2, 1)}
ENHANCE_START, ENHANCE_DROP, ENHANCE_MIN, CRIT_PER_5LV = 0.90, 0.05, 0.01, 0.02
PASSIVES = {
    "기사": ("반격", "피격 시 25% 확률로 공격력 60% 반격"), "버서커": ("피의 갈증", "체력 50% 이하면 공격력 +30%"),
    "대마법사": ("마나 순환", "매 턴 최대 마나의 5% 회복"), "흑마법사": ("저주 증폭", "저주에 걸린 적에게 주는 피해 +20%"),
    "암살자": ("치명의 일격", "치명타 피해 배율 +0.5"), "닌자": ("그림자 걸음", "적 공격을 15% 확률로 회피"),
    "저격수": ("정밀 사격", "치명타 확률 +10%"), "레인저": ("야생의 힘", "적 처치 시 체력·마나 10% 추가 회복"),
}
EXP_SLOPE, EXP_SLOPE_FROM, ADVANCE_LEVEL, EXP_PER_LEVEL = (0.08, 0.03), 10, 15, 10
JOBS = {
    "전사": (120, 30, 18, 10, dict(name="강타", cost=10, mult=2.0, desc="공격력 2배 일격")),
    "마법사": (80, 80, 12, 6, dict(name="파이어볼", cost=15, mult=2.0, bonus=8, pierce=True, desc="방어 무시 마법 피해")),
    "도적": (95, 40, 16, 7, dict(name="연속베기", cost=12, mult=0.8, hits=3, desc="3회 연속 공격")),
    "궁수": (90, 45, 15, 7, dict(name="정조준", cost=12, mult=1.6, pierce=True, crit=0.3, crit_mult=1.5, desc="방어 무시, 30% 치명타")),
}
ADVANCES = {
    "전사": [("기사", 40, 10, 4, 7, dict(name="방패강타", cost=36, mult=2.4, heal_pct=0.15, desc="공격력 2.4배, 준 피해의 15% 회복")),
           ("버서커", 10, 0, 12, -1, dict(name="광폭화", cost=32, mult=3.5, self_hp_pct=0.04, desc="공격력 3.5배, 체력 4% 소모"))],
    "마법사": [("대마법사", 10, 50, 8, 1, dict(name="메테오", cost=50, mult=3.4, bonus=10, pierce=True, desc="방어 무시 대마법")),
            ("흑마법사", 15, 40, 6, 2, dict(name="저주의 불꽃", cost=24, mult=1.0, bonus=6, pierce=True, dot_mult=0.25, dot_turns=4,
                                        desc="방어 무시 피해 + 4턴간 매턴 지속 피해(약함)"))],
    "도적": [("암살자", 10, 10, 9, 1, dict(name="급소 찌르기", cost=40, mult=0.8, hits=4, crit=0.25, crit_mult=1.6, desc="4연타, 타격마다 25% 치명타")),
           ("닌자", 25, 15, 5, 3, dict(name="분신 난무", cost=24, mult=0.6, hits=5, pierce=True, desc="방어 무시 5연타"))],
    "궁수": [("저격수", 10, 15, 8, 1, dict(name="헤드샷", cost=26, mult=3.0, pierce=True, crit=0.5, crit_mult=1.6, desc="방어 무시, 50% 치명타")),
           ("레인저", 30, 15, 5, 3, dict(name="화살비", cost=21, mult=0.7, hits=4, pierce=True, desc="방어 무시 4연타"))],
}


class Character:
    def __init__(self, name, hp, mp, atk, defense):
        self.name, self.max_hp, self.hp, self.max_mp, self.mp = name, hp, hp, mp, mp
        self.atk, self.defense, self.dodging, self.guard, self.dot = atk, defense, False, False, None

    def is_alive(self):
        return self.hp > 0

    def calc_damage(self, power):
        return max(1, power + random.randint(-3, 3))

    def take_damage(self, dmg, ignore_def=False, reduce=False):
        dmg = dmg if ignore_def else dmg - self.defense
        self.hp = max(0, self.hp - (dmg := max(1, int(dmg * GUARD_MUL) if reduce else dmg)))
        return dmg


class Player(Character):
    def __init__(self, job, name):
        hp, mp, atk, df, skill = JOBS[job]
        super().__init__(name, hp, mp, atk, df)
        self.base_job = self.job = job
        self.advanced, self.skill = False, dict(skill)
        self.level, self.exp, self.gold, self.kills, self.potion_lv = 1, 0, 0, 0, 0
        self.gear, self.lv = {"무기": WEAPONS[job], "방어구": ARMORS[job][0]}, dict.fromkeys(GEAR, 0)
        self.items = {"체력 포션": 3, "마나 포션": 1}

    def exp_needed(self):
        return int(self.level * EXP_PER_LEVEL * (1.2 ** ((self.level - 15) // 5) if self.level >= 20 else 1))

    def can_advance(self):
        return not self.advanced and self.level >= ADVANCE_LEVEL

    def advance(self, adv):
        self.job, hp, mp, atk, df, self.skill = adv[0], *adv[1:5], dict(adv[5])
        self.advanced, self.gear["무기"] = True, ADV_WEAPONS[adv[0]]
        self.max_hp += hp; self.max_mp += mp; self.atk += atk; self.defense += df
        self.hp, self.mp = self.max_hp, self.max_mp

    def attack(self, t):
        power, crit = int(self.atk * self.atk_mul(t)), random.random() < self.crit_bonus()
        if crit:
            power = int(power * self.crit_mult())
        return f"{self.name}의 공격! {t.name}에게 {t.take_damage(self.calc_damage(power))} 피해!" + (" 치명타!" if crit else "")

    def use_skill(self, t):
        s = self.skill
        if self.mp < s["cost"]:
            return False, "MP가 부족합니다!"
        self.mp -= s["cost"]
        hits, total, crits = s.get("hits", 1), 0, 0
        for _ in range(hits):
            power = int(self.atk * self.atk_mul(t) * s["mult"]) + s.get("bonus", 0)
            if random.random() < s.get("crit", 0) + self.crit_bonus():
                power, crits = int(power * self.crit_mult(s.get("crit_mult", 1.5))), crits + 1
            total += t.take_damage(self.calc_damage(power), s.get("pierce", False))
        msg = f"{s['name']}! " + (f"{hits}연타로 {t.name}에게 총 {total} 피해!" if hits > 1 else f"{t.name}에게 {total} 피해!")
        if crits:
            msg += f" 치명타{' %d회' % crits if hits > 1 else ''}!"
        if s.get("dot_mult"):
            d = int(self.atk * s["dot_mult"])
            t.dot = [d, s["dot_turns"]]
            msg += f" {s['dot_turns']}턴간 매턴 {d} 지속 피해!"
        if s.get("self_hp_pct"):
            loss = max(1, int(self.max_hp * s["self_hp_pct"]))
            self.hp = max(1, self.hp - loss)
            msg += f" (체력 -{loss})"
        if (heal := min(int(total * s.get("heal_pct", 0)), self.max_hp - self.hp)) > 0:
            self.hp += heal
            msg += f" 체력 {heal} 회복!"
        return True, msg

    def dodge(self):
        self.dodging = True
        return f"{self.name}이(가) 회피 자세를 취했다! (이번 턴 {int(DODGE_CHANCE * 100)}% 회피, 다음 턴 피해 {int((1 - GUARD_MUL) * 100)}% 감소)"

    def potion_amt(self, item):
        return 50 + 5 * self.potion_lv if item == "체력 포션" else 30 + 6 * self.potion_lv

    def enhance_rate(self, slot):
        return max(ENHANCE_MIN, ENHANCE_START - ENHANCE_DROP * (self.lv[slot] // 5))

    def enhance_cost(self, slot):
        return 40 * (self.lv[slot] + 1)

    def enhance_gear(self, slot):
        lv, name, (stat, base, bonus) = self.lv[slot], self.gear[slot], GEAR[slot]
        if lv >= self.level // 2:
            return False, f"강화 한도입니다! (+{lv + 1} 강화는 Lv.{(lv + 1) * 2} 필요)"
        if self.gold < self.enhance_cost(slot):
            return False, "골드가 부족합니다."
        self.gold -= self.enhance_cost(slot)
        if random.random() >= self.enhance_rate(slot):
            return False, f"{name} +{lv + 1} 강화 실패... 골드만 사라졌다. (단계 유지)"
        gain = base + lv // 5 * bonus
        setattr(self, stat, getattr(self, stat) + gain)
        self.lv[slot] += 1
        msg = f"{name} +{lv + 1} 강화 성공! {'공격력' if stat == 'atk' else '방어력'} +{gain}"
        tiers = ARMORS[self.base_job]
        if slot == "방어구" and (new := tiers[min((lv + 1) // 5, len(tiers) - 1)]) != name:
            self.gear[slot] = new
            msg += f" 방어구가 {new}(으)로 바뀌었다!"
        return True, msg

    def crit_bonus(self):
        return self.lv["무기"] // 5 * CRIT_PER_5LV + (0.1 if self.job == "저격수" else 0)

    def crit_mult(self, base=1.5):
        return base + (0.5 if self.job == "암살자" else 0)

    def atk_mul(self, t):
        return (1.3 if self.job == "버서커" and self.hp * 2 <= self.max_hp else 1) * (1.2 if self.job == "흑마법사" and t.dot else 1)

    def passive_after(self, m, took):
        if self.job == "대마법사":
            self.mp = min(self.max_mp, self.mp + max(1, self.max_mp // 20))
        elif self.job == "기사" and took > 0 and random.random() < 0.25:
            return f"{self.name}의 반격! {m.name}에게 {m.take_damage(self.calc_damage(int(self.atk * 0.6)))} 피해!"

    def use_item(self, item):
        if self.items.get(item, 0) <= 0:
            return False, "남은 아이템이 없습니다!"
        hp = item == "체력 포션"
        cur, mx = (self.hp, self.max_hp) if hp else (self.mp, self.max_mp)
        if cur >= mx:
            return False, f"{'HP' if hp else 'MP'}가 이미 가득 찼습니다!"
        amt = min(self.potion_amt(item), mx - cur)
        setattr(self, "hp" if hp else "mp", cur + amt)
        self.items[item] -= 1
        return True, f"{item} 사용! {'HP' if hp else 'MP'} {amt} 회복!"

    def gain_exp(self, exp):
        msgs, self.exp = [], self.exp + exp
        while self.exp >= self.exp_needed():
            self.exp -= self.exp_needed()
            self.level += 1
            self.max_hp += 15; self.max_mp += 8; self.atk += 3; self.defense += 1
            self.hp, self.mp = self.max_hp, self.max_mp
            msgs.append(f"레벨 업! Lv.{self.level} (HP/MP 완전 회복, 능력치 상승)")
        return msgs


class Monster(Character):
    def __init__(self, name, hp, atk, defense, exp, gold, boss=False, idx=0):
        super().__init__(name, hp, 0, atk, defense)
        self.exp, self.gold, self.boss, self.idx = exp, gold, boss, idx

    def tick(self):
        if not self.dot:
            return None, 0
        d, self.dot[1] = self.dot[0], self.dot[1] - 1
        if self.dot[1] <= 0:
            self.dot = None
        dmg = self.take_damage(d, True)
        return f"{self.name}이(가) 저주에 시달린다! {dmg} 지속 피해!", dmg

    def act(self, p):
        was_dodging, reduce = p.dodging, p.guard
        p.dodging, p.guard = False, was_dodging
        if p.job == "닌자" and not was_dodging and random.random() < 0.15:
            return f"{p.name}이(가) 그림자처럼 {self.name}의 공격을 피했다!"
        if was_dodging and random.random() < DODGE_CHANCE:
            return f"{p.name}이(가) {self.name}의 공격을 회피했다! (다음 턴 받는 피해 감소)"
        power = int(self.atk * 1.5) if self.boss and random.random() < 0.2 else self.atk
        dmg = p.take_damage(self.calc_damage(power), False, reduce)
        return f"{self.name}{'의 강력한 일격!' if power > self.atk else '의 공격!'} {p.name}에게 {dmg} 피해!" + (" (회피 효과로 감소)" if reduce else "")


def make_monster(stage):
    ease = min(1.0, 0.6 + 0.1 * (stage - 1))
    hp_mul, atk_mul = ease * (1 + 0.06 * (stage - 1)), ease * (1 + 0.04 * (stage - 1))
    exp_mul = 1 + EXP_SLOPE[0] * min(stage - 1, EXP_SLOPE_FROM) + EXP_SLOPE[1] * max(0, stage - 1 - EXP_SLOPE_FROM)
    center = min(len(MONSTERS) - 1, (stage - 1) * 2)
    idx = random.randint(max(0, center - 7), center)
    name, hp, atk, df, exp, gold = MONSTERS[idx]
    boss = stage % BOSS_EVERY == 0
    hb, ab, rb = (1.5, 0.9, 3) if boss else (1, 1, 1)
    return Monster(f"[보스] {name}" if boss else name, max(1, int(hp * hp_mul * hb)), max(1, int(atk * atk_mul * ab)),
                   df + stage // 4, max(1, int(exp * exp_mul * rb * EXP_SCALE)), int(gold * (1 + 0.08 * (stage - 1)) * rb), boss, idx)


# ───────────── 화면: 색 / SVG ─────────────
BG, PANEL, PANEL2, BORDER, LOGBG = "#15121f", "#1f1b2e", "#2a2542", "#3a3459", "#110e1b"
TEXT, MUTED, GOLD, CRIMSON, AZURE = "#ece8f7", "#8d86a8", "#e6b84a", "#e0526b", "#4ea8e6"
JADE, VIOLET, STEEL, SHADOW, SKIN = "#46c49a", "#9c7be8", "#6d7fa6", "#0e0b17", "#f0cfa0"
JOB_COLORS = {"전사": CRIMSON, "마법사": VIOLET, "도적": JADE, "궁수": AZURE}
LOG_META = {
    "hero": ("공격", "#7cc4f2", "rgba(78, 168, 230, 0.14)"),
    "foe": ("피격", "#ff8aa0", "rgba(224, 82, 107, 0.14)"),
    "good": ("회복/이득", JADE, "rgba(70, 196, 154, 0.14)"),
    "dim": ("안내", MUTED, "rgba(141, 134, 168, 0.10)"),
    "sys": ("알림", GOLD, "rgba(230, 184, 74, 0.14)"),
    "": ("기록", TEXT, "rgba(236, 232, 247, 0.06)"),
}
SHADOW_EL = f'<ellipse cx="75" cy="137" rx="47" ry="9" fill="{SHADOW}"/>'


def shade(h, f):
    return "#%02x%02x%02x" % tuple(int(int(h[i:i + 2], 16) * f) for i in (1, 3, 5))


def svg(*parts):
    return f'<svg viewBox="0 0 150 150" width="150" height="150" xmlns="http://www.w3.org/2000/svg">{SHADOW_EL}{"".join(parts)}</svg>'


def ln(x1, y1, x2, y2, c, w):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"/>'


def poly(pts, fill, stroke="none", w=2):
    return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def hero_svg(job, adv=None):
    col = JOB_COLORS.get(job, STEEL)
    dk, st_ = shade(col, 0.55), "#d5dcec"
    o = [poly("45,138 55,92 95,92 105,138", col, dk, 3),
         f'<ellipse cx="75" cy="67" rx="17" ry="19" fill="{SKIN}" stroke="{dk}" stroke-width="2"/>',
         f'<circle cx="69.5" cy="67" r="2.7" fill="{SHADOW}"/><circle cx="80.5" cy="67" r="2.7" fill="{SHADOW}"/>']
    if job == "전사":
        o += [poly("56,62 58,40 75,32 92,40 94,62 88,56 62,56", "#9aa7c4", dk), poly("18,92 50,92 50,122 34,138 18,122", "#7a8bb0", dk, 3),
              ln(114, 66, 114, 128, st_, 5), ln(105, 104, 123, 104, GOLD, 4)]
    elif job == "마법사":
        o += [f'<ellipse cx="75" cy="58" rx="31" ry="8" fill="{dk}"/>', poly("52,56 75,6 98,56", col, dk), ln(118, 52, 118, 136, "#8a6a3b", 4),
              f'<circle cx="118" cy="43" r="9" fill="{AZURE}" stroke="{dk}" stroke-width="2"/>']
    elif job == "궁수":
        o += [poly("56,60 60,42 75,34 90,42 94,60 88,54 62,54", shade(col, 0.7), dk),
              '<path d="M117,44 A23,42 0 0 1 117,128" fill="none" stroke="#8a6a3b" stroke-width="4"/>',
              ln(104, 86, 142, 86, st_, 3), poly("148,86 138,81 138,91", st_)]
    else:
        o += [f'<path d="M54,61 A21,23 0 0 1 96,61 Z" fill="{dk}"/>', ln(108, 70, 126, 124, st_, 4), ln(128, 70, 106, 124, st_, 4)]
    if adv:
        o += [f'<ellipse cx="75" cy="17" rx="19" ry="7" fill="none" stroke="{GOLD}" stroke-width="3"/>',
              f'<text x="75" y="147" fill="{GOLD}" font-size="12" font-weight="bold" text-anchor="middle">{html.escape(adv)}</text>']
    return svg(*o)


def monster_svg(m):
    col = "#%02x%02x%02x" % tuple(int(c * 255) for c in colorsys.hsv_to_rgb(m.idx * 0.137 % 1, 0.5, 0.82))
    dk, shape, ey, o = shade(col, 0.5), m.idx % 5, 82, []

    def body(x0, y0, x1, y1):
        o.append(f'<ellipse cx="{(x0 + x1) / 2}" cy="{(y0 + y1) / 2}" rx="{(x1 - x0) / 2}" ry="{(y1 - y0) / 2}" fill="{col}" stroke="{dk}" stroke-width="3"/>')

    if m.boss:
        o.append(f'<circle cx="75" cy="79" r="69" fill="none" stroke="{CRIMSON}" stroke-width="3" stroke-dasharray="6 5"/>')
    if shape == 0:
        body(28, 46, 124, 134)
    elif shape == 1:
        body(40, 24, 112, 134)
        ey = 66
    elif shape == 2:
        body(30, 36, 62, 68); body(88, 36, 120, 68); body(28, 48, 124, 136)
    elif shape == 3:
        o += [poly("46,58 38,20 66,46", "#e8e2d0", dk), poly("104,58 112,20 84,46", "#e8e2d0", dk)]
        body(30, 44, 122, 136)
    else:
        pts = " ".join(f"{76 + r * math.cos(math.pi * i / 8):.1f},{88 + r * math.sin(math.pi * i / 8):.1f}"
                       for i in range(16) for r in [56 if i % 2 == 0 else 40])
        o.append(poly(pts, col, dk, 3))
        ey = 84
    if m.idx % 7 == 3:
        o.append(f'<circle cx="76" cy="{ey}" r="16" fill="#fff" stroke="{dk}" stroke-width="2"/><circle cx="77" cy="{ey}" r="6" fill="{SHADOW}"/>')
    else:
        for ex in (58, 94):
            o.append(f'<circle cx="{ex}" cy="{ey}" r="11" fill="#fff" stroke="{dk}" stroke-width="2"/><circle cx="{ex}" cy="{ey + 1}" r="5" fill="{SHADOW}"/>')
        o += [ln(44, ey - 18, 68, ey - 9, dk, 4), ln(108, ey - 18, 84, ey - 9, dk, 4)]
    my = ey + 30
    o.append(f'<polyline points="58,{my} 67,{my + 8} 76,{my} 85,{my + 8} 94,{my}" fill="none" stroke="{dk}" stroke-width="3"/>')
    if m.idx % 2 == 0:
        o += [poly(f"{x},{my + 2} {x + 6},{my + 2} {x + 3},{my + 12}", "#fff") for x in (64, 82)]
    if m.boss:
        o.append(poly("48,36 54,10 66,24 76,6 86,24 98,10 104,36", GOLD, shade(GOLD, 0.6)))
    return svg(*o)


DEFEATED = svg(f'<ellipse cx="75" cy="62" rx="25" ry="20" fill="{PANEL2}" stroke="{BORDER}" stroke-width="2"/>'
               f'<rect x="50" y="62" width="50" height="74" fill="{PANEL2}" stroke="{BORDER}" stroke-width="2"/>',
               ln(75, 70, 75, 100, MUTED, 3), ln(64, 80, 86, 80, MUTED, 3))

# ───────────── 게임 상태 / 흐름 ─────────────
S = st.session_state
if "phase" not in S:
    S.phase, S.log, S.player, S.monster, S.stage, S.fought, S.fx, S.fx_n, S.turn = "start", [], None, None, 1, 1, [], 0, 1


def log(msg, tag="", turn=None):
    if msg:
        S.log.append((msg, tag, turn if turn is not None else S.get("turn", 1)))
    else:
        S.log.append(("", "sep", S.get("turn", 1)))


def fx(target, text="", color=None, kind=None):
    S.fx.append((target, text, color, kind))


def delta(target, before, after, down=CRIMSON, hit=False):
    if after > before:
        fx(target, f"+{after - before}", JADE)
    elif after < before:
        fx(target, f"-{before - after}", down, "hit" if hit else None)


def start_game(job):
    name = (S.get("name_input") or "").strip() or "방현준"
    S.player, S.stage, S.log, S.turn = Player(job, name), 1, [], 1
    log(f"{job} {name}의 끝없는 모험이 시작된다!", "sys", 0)
    log("키보드 숫자 키(1~9)로도 조작할 수 있습니다.", "dim", 0)
    start_stage()


def start_stage():
    S.player.dodging = S.player.guard = False
    S.turn = 1
    m = S.monster = make_monster(S.stage)
    log("")
    log(f"스테이지 {S.stage} · {m.name} 등장!", "sys", 0)
    S.phase = "battle"


def do_action(kind):
    p, m = S.player, S.monster
    p.dodging, tag, foe0, hero0 = False, "hero", m.hp, p.hp
    if kind == "attack":
        ok, msg = True, p.attack(m)
    elif kind == "skill":
        ok, msg = p.use_skill(m)
    elif kind == "dodge":
        ok, msg = True, p.dodge()
    elif kind in ("hp", "mp"):
        ok, msg = p.use_item("체력 포션" if kind == "hp" else "마나 포션")
        tag = "good"
    elif m.boss:
        ok, msg = False, "보스에게서는 도망칠 수 없다!"
    elif random.random() < 0.5:
        log("무사히 도망쳤다!", "dim")
        S.fought, S.stage = S.stage, S.stage + 1
        return go_next(S.fought)
    else:
        ok, msg, tag = True, "도망 실패!", "dim"
    if not ok:
        return log(msg, "dim")
    log(msg, tag)
    if kind in ("attack", "skill"):
        fx("hero", kind="lunge")
    delta("foe", foe0, m.hp, GOLD, True)
    delta("hero", hero0, p.hp)
    if not m.is_alive():
        return win()
    monster_turn()
    S.turn += 1

def btn(target, label, fn, *args, help=None):
    HK[0] += 1
    n, kw = HK[0], {}
    if n < 10:
        kw["shortcut"], label = str(n), f"[{n}] {label}"
    try:
        target.button(label, on_click=run, args=(fn, *args), help=help, key=f"k{n}", use_container_width=True, **kw)
    except TypeError:
        target.button(label, on_click=run, args=(fn, *args), help=help, key=f"k{n}", use_container_width=True)


def monster_turn():
    p, m, hp0 = S.player, S.monster, S.player.hp
    msg, dmg = m.tick()
    if msg:
        log(msg, "hero")
        fx("foe", f"-{dmg}", VIOLET, "hit")
        if not m.is_alive():
            return win()
    log(m.act(p), "foe")
    fx("foe", kind="lunge")
    delta("hero", hp0, p.hp, "#ff6b81", True)
    if not p.is_alive():
        return game_over(True)
    foe1 = m.hp
    if extra := p.passive_after(m, hp0 - p.hp):
        log(extra, "hero")
        delta("foe", foe1, m.hp, GOLD, True)
        if not m.is_alive():
            return win()


def win():
    p, m = S.player, S.monster
    log(f"{m.name} 처치! 경험치 +{m.exp}, 골드 +{m.gold}", "sys")
    S.dead, S.cool = monster_svg(m), KILL_COOLDOWN
    p.gold += m.gold
    p.kills += 1
    for msg in p.gain_exp(m.exp):
        log(msg, "sys")
        fx("hero", "레벨 업!", GOLD)
    p.hp = min(p.max_hp, p.hp + p.max_hp // 10)
    if p.job == "레인저":
        p.hp = min(p.max_hp, p.hp + p.max_hp // 10)
        p.mp = min(p.max_mp, p.mp + p.max_mp // 10)
        log("야생의 힘! 체력·마나를 추가로 회복했다.", "good")
    if random.random() < 0.4:
        p.items["체력 포션"] += 1
        log("체력 포션을 획득했다!", "good")
    S.fought, S.stage = S.stage, S.stage + 1
    if p.can_advance():
        log("")
        log(f"레벨 {ADVANCE_LEVEL} 달성! 전직할 수 있습니다.", "sys")
        S.phase = "advance"
    else:
        after_battle()


def choose_advance(i):
    p = S.player
    adv = ADVANCES[p.base_job][i]
    p.advance(adv)
    log(f"{adv[0]}(으)로 전직했다! 새 스킬: {adv[5]['name']}", "sys")
    log(f"패시브 습득! {PASSIVES[adv[0]][0]}: {PASSIVES[adv[0]][1]}", "sys")
    log(f"무기가 {p.gear['무기']}(으)로 바뀌었다! (강화 +{p.lv['무기']} 계승)", "good")
    log("체력과 마나가 모두 회복되었다.", "good")
    fx("hero", "전직!", GOLD)
    after_battle()


def after_battle():
    if S.monster.boss:
        log("")
        log("보스 처치! 대장장이가 장비 강화 상점을 열었다.", "sys")
        S.phase = "gear"
    else:
        go_next(S.fought)


def enhance(slot):
    ok, msg = S.player.enhance_gear(slot)
    log(msg, "good" if ok else "dim")


def go_next(fought):
    if fought % 10 in (3, 6, 9):
        p = S.player
        p.potion_lv += 1
        log("")
        log("휴식처에 도착했다. 정비하고 다음 스테이지로!", "sys")
        log(f"포션이 강화되었다! 체력 포션 {p.potion_amt('체력 포션')} / 마나 포션 {p.potion_amt('마나 포션')} 회복", "good")
        S.phase, S.door = "rest", True
        S.cool = max(S.get("cool", 0), (2.0 if S.get("dead") else 0.3) + 1.2)
    else:
        start_stage()


def shop(kind):
    p, cost = S.player, {"rest": 20, "hp": 30, "mp": 25}[kind]
    if kind == "rest" and p.hp >= p.max_hp and p.mp >= p.max_mp:
        return log("체력과 마나가 이미 가득 차서 쉴 필요가 없습니다.", "dim")
    if p.gold < cost:
        return log("골드가 부족합니다.", "dim")
    p.gold -= cost
    if kind == "rest":
        p.hp, p.mp = p.max_hp, p.max_mp
        log("푹 쉬어서 모두 회복했다!", "good")
    else:
        item = "체력 포션" if kind == "hp" else "마나 포션"
        p.items[item] += 1
        log(f"{item}을 구매했다!", "good")


def game_over(dead):
    p = S.player
    log("")
    log("쓰러졌다... 게임 오버" if dead else "모험을 마쳤다.", "foe" if dead else "sys")
    log(f"최종 기록: 스테이지 {S.stage}, Lv.{p.level}, 처치 {p.kills}마리, 골드 {p.gold}", "sys")
    S.phase = "over_dead" if dead else "over"


def restart():
    S.phase, S.log, S.player, S.monster, S.stage, S.turn = "start", [], None, None, 1, 1
    S.dead, S.door, S.cool, S.fx = None, False, 0, []


# ───────────── 스타일 (CSS 애니메이션 포함) ─────────────
_ANIM = (".hit~ {animation:hit~ .5s linear;} .lr~ {animation:lr~ .45s ease-out;} .ll~ {animation:ll~ .45s ease-out;}"
         "@keyframes hit~ {0%,100% {transform:translateX(0);filter:none;} 12% {transform:translateX(16px);filter:brightness(1.9) drop-shadow(0 0 8px #ff3b5c);}"
         " 28% {transform:translateX(-16px);filter:brightness(1.9) drop-shadow(0 0 8px #ff3b5c);} 44% {transform:translateX(11px);filter:brightness(1.5);}"
         " 60% {transform:translateX(-8px);} 80% {transform:translateX(4px);}}"
         "@keyframes lr~ {0%,100% {transform:translateX(0);} 40% {transform:translateX(48px);}}"
         "@keyframes ll~ {0%,100% {transform:translateX(0);} 40% {transform:translateX(-48px);}}"
         ".die~ {animation:die~ .8s ease-in forwards;} .spn~ {animation:spn~ .5s ease-out both;} .fad~ {animation:fad~ .4s ease-out both;}"
         "@keyframes die~ {0% {filter:brightness(3);} 20% {transform:scale(1.08);filter:brightness(1.6);}"
         " 60% {opacity:.8;transform:translateY(8px) scale(.9) rotate(6deg);}"
         " 100% {opacity:0;transform:translateY(30px) scale(.3) rotate(18deg);filter:blur(3px);}}"
         "@keyframes spn~ {0% {opacity:0;transform:scale(.5);} 100% {opacity:1;transform:scale(1);}}"
         "@keyframes fad~ {0% {opacity:0;} 100% {opacity:1;}}"
         ".cfh~ {animation:cfh~ .65s ease-out;}"
         "@keyframes cfh~ {0% {box-shadow:0 0 0 0 rgba(78,168,230,.55);border-color:#7cc4f2;} 100% {box-shadow:0 0 0 12px rgba(78,168,230,0);}}"
         ".cff~ {animation:cff~ .65s ease-out;}"
         "@keyframes cff~ {0% {box-shadow:0 0 0 0 rgba(255,138,160,.65);border-color:#ff8aa0;} 100% {box-shadow:0 0 0 12px rgba(255,138,160,0);}}"
         ".door {position:relative;width:104px;height:132px;margin:8px auto 0;border:6px solid #6b5a3a;border-radius:52px 52px 4px 4px;background:#0e0b17;overflow:hidden;}"
         ".door .glow {position:absolute;inset:0;background:radial-gradient(circle at 50% 62%,#fff6c4,#e6b84a 42%,#3a2f1c 100%);animation:glowp 1.6s ease-in-out infinite alternate;}"
         "@keyframes glowp {0% {opacity:.8;} 100% {opacity:1;}}"
         ".dp {position:absolute;top:0;bottom:0;width:50%;background:linear-gradient(#8a6a3b,#5e4526);}"
         ".dp.l {left:0;transform-origin:left;border-right:2px solid #3a2a14;} .dp.r {right:0;transform-origin:right;border-left:2px solid #3a2a14;}"
         ".dp::after {content:\"\";position:absolute;top:58%;width:7px;height:7px;border-radius:50%;background:#e6b84a;} .dp.l::after {right:6px;} .dp.r::after {left:6px;}"
         ".dr~ {animation:dr~ .9s ease-in-out both;} @keyframes dr~ {0% {transform:scaleX(1);} 100% {transform:scaleX(.12);}}")
ANIM_CSS = "".join(_ANIM.replace("~", str(i)) for i in (0, 1))
st.markdown(f"""<style>
.stApp {{ background:{BG}; color:{TEXT}; }}
header[data-testid="stHeader"] {{ background:transparent; }}
div[data-testid="stElementContainer"]:has(button),
div[data-testid="stButton"],
div[data-testid="stButton"] > div {{
  width: 100% !important;
}}
div[data-testid="stButton"] > button,
div[data-testid="stButton"] > button:hover,
div[data-testid="stButton"] > button:focus,
div[data-testid="stButton"] > button:focus-visible,
div[data-testid="stButton"] > button:active,
.stButton > button,
.stButton > button:hover,
.stButton > button:focus,
.stButton > button:focus-visible,
.stButton > button:active,
button[data-testid^="stBaseButton"],
button[data-testid^="stBaseButton"]:hover,
button[data-testid^="stBaseButton"]:focus,
button[data-testid^="stBaseButton"]:focus-visible,
button[data-testid^="stBaseButton"]:active {{
  width:100% !important;
  height:42px !important;
  padding:0 8px !important;
  background-color:{PANEL2} !important;
  background:{PANEL2} !important;
  color:{TEXT} !important;
  border:1px solid {BORDER} !important;
  border-radius:8px !important;x
  font-size:.78rem !important;
  font-weight:700 !important;
  white-space:nowrap !important;
  overflow:hidden !important;
  text-overflow:ellipsis !important;
  box-shadow:none !important;
  outline:none !important;
}}
div[data-testid="stButton"] > button:hover,
.stButton > button:hover,
button[data-testid^="stBaseButton"]:hover {{
  background-color:#342e52 !important;
  background:#342e52 !important;
  border-color:{GOLD} !important;
  color:{GOLD} !important;
}}
div[data-testid="stButton"] > button *,
.stButton > button *,
button[data-testid^="stBaseButton"] * {{
  color:inherit !important;
  background-color:transparent !important;
  background:transparent !important;
}}
.hd {{ display:flex; align-items:center; gap:14px; flex-wrap:wrap; margin-bottom:10px; font-weight:700; }}
.hd .stg {{ font-size:1.6rem; font-weight:800; color:{GOLD}; }}
.card {{ display:flex; gap:14px; background:{PANEL}; border:1.5px solid {BORDER}; border-radius:12px; padding:14px; height:228px; transition:border-color .2s; }}
.card.boss {{ border-color:{CRIMSON}; }}
.card .info {{ flex:1; min-width:0; display:flex; flex-direction:column; justify-content:space-between; }}
.card .nm {{ font-size:1.12rem; font-weight:800; }}
.card .sub {{ font-size:.78rem; color:{MUTED}; margin:2px 0 4px; line-height:1.42; }}
.chips {{ display:flex; gap:4px; flex-wrap:wrap; margin-bottom:4px; min-height:20px; }}
.chip {{ font-size:.68rem; font-weight:700; padding:1px 7px; border-radius:999px; border:1px solid {BORDER}; background:{PANEL2}; color:{TEXT}; }}
.art {{ position:relative; width:150px; height:150px; flex:none; align-self:center; }}
.pop {{ position:absolute; left:0; right:0; top:46px; text-align:center; font-size:1.5rem; font-weight:900; text-shadow:0 0 6px #000,0 2px 8px #000;
        pointer-events:none; animation:floatup 1.1s ease-out both; }}
@keyframes floatup {{ 0% {{ transform:translateY(0); opacity:0; }} 10% {{ transform:translateY(-4px); opacity:1; }} 70% {{ opacity:1; }} 100% {{ transform:translateY(-42px); opacity:0; }} }}
{ANIM_CSS}
.g {{ display:flex; align-items:center; gap:6px; margin:3px 0; }}
.gl {{ width:2rem; font-size:.75rem; color:{MUTED}; }}
.gb {{ position:relative; flex:1; height:18px; background:{SHADOW}; border-radius:9px; overflow:hidden; }}
.gf {{ height:100%; border-radius:9px; transition:width .4s; }}
.gt {{ position:absolute; inset:0; text-align:center; font-size:.72rem; line-height:18px; font-weight:600; }}
.logbox {{ background:{LOGBG}; border:1px solid {BORDER}; border-radius:10px; padding:10px 12px; height:182px; overflow-y:auto; font-size:.86rem; line-height:1.45; margin:10px 0 6px; }}
.log-row {{ display:flex; align-items:baseline; gap:7px; padding:4px 8px; border-radius:6px; margin-bottom:5px; border-left:3px solid transparent; }}
.log-badge {{ font-size:.66rem; font-weight:800; padding:1px 6px; border-radius:4px; flex:none; letter-spacing:.02em; }}
.log-turn {{ font-size:.68rem; color:{MUTED}; flex:none; }}
.log-sep {{ height:1px; background:{BORDER}; opacity:.45; margin:4px 2px; }}
.pick {{ background:{PANEL}; border:2px solid {BORDER}; border-radius:10px; padding:10px; text-align:center; }}
.pick .t {{ font-weight:800; font-size:1.05rem; }}
.pick .s {{ color:{MUTED}; font-size:.8rem; line-height:1.5; white-space:pre-line; }}
.pick .k {{ font-size:.78rem; line-height:1.5; margin-top:6px; white-space:pre-line; }}
.pick svg {{ max-width:100%; height:auto; }}
</style>""", unsafe_allow_html=True)

# ───────────── 렌더링 ─────────────
KILL_COOLDOWN = 1.7
HK = [0]
ACTION_COOLDOWN = 0.8


def run(fn, *args):
    now = time.monotonic()
    if now - S.get("last_act", 0) < S.get("cool", ACTION_COOLDOWN):
        return
    S.last_act = now
    S.fx_n += 1
    S.dead, S.door, S.cool = None, False, ACTION_COOLDOWN
    S.fx = []
    fn(*args)


def btn(target, label, fn, *args, help=None):
    HK[0] += 1
    n, kw = HK[0], {}
    if n < 10:
        kw["shortcut"], label = str(n), f"[{n}] {label}"
    try:
        target.button(label, on_click=run, args=(fn, *args), help=help, key=f"k{n}", **kw)
    except TypeError:
        target.button(label, on_click=run, args=(fn, *args), help=help, key=f"k{n}")


def render_rows(rows):
    for specs in rows:
        cols = st.columns(3, gap="small")
        for idx in range(3):
            if idx < len(specs):
                label, fn, args, *h = specs[idx]
                btn(cols[idx], label, fn, *args, help=h[0] if h else None)
            else:
                cols[idx].empty()


def gauge(label, value, mx, color):
    pct = max(0.0, min(100.0, value / max(1, mx) * 100))
    return (f'<div class="g"><span class="gl">{label}</span><div class="gb"><div class="gf" style="width:{pct:.1f}%;background:{color}"></div>'
            f'<span class="gt">{value}/{mx}</span></div></div>')


def chip(label, color):
    return f'<span class="chip" style="color:{color};border-color:{color}55">{html.escape(label)}</span>'


def art_html(svg_html, target):
    foe = target == "foe"
    n, (hit_d, lunge_d) = S.fx_n % 2, (0.2, 0.7) if foe else (0.9, 0.0)
    kinds = {k for tg, _, _, k in S.fx if tg == target}
    pops = "".join(f'<div class="pop" style="color:{c};animation-delay:{hit_d if t.startswith("-") else 0}s">{html.escape(t)}</div>'
                   for tg, t, c, _ in S.fx if tg == target and t)
    outer = f' class="art l{"l" if foe else "r"}{n}" style="animation-delay:{lunge_d}s"' if "lunge" in kinds else ' class="art"'
    inner = f' class="hit{n}" style="animation-delay:{hit_d}s"' if "hit" in kinds else ""
    return f'<div{outer}><div{inner}>{svg_html}</div>{pops}</div>'


def door_html(n, anim, delay):
    st_, cls = (f"animation-delay:{delay}s", f" dr{n}") if anim else ("transform:scaleX(.12)", "")
    return f'<div class="door"><div class="glow"></div><div class="dp l{cls}" style="{st_}"></div><div class="dp r{cls}" style="{st_}"></div></div>'


def card(target, art, name, sub, chips_html, body, boss=False, name_color=TEXT, flash_cls="", info_cls="", info_style=""):
    return (f'<div class="card{" boss" if boss else ""} {flash_cls}">{art_html(art, target)}'
            f'<div class="info {info_cls}" style="{info_style}"><div><div class="nm" style="color:{name_color}">{html.escape(name)}</div>'
            f'<div class="sub">{sub}</div><div class="chips">{chips_html}</div></div><div>{body}</div></div></div>')


def pick_card(col, job, title, stats, skill_txt, extra, accent, adv=None):
    col.markdown(f'<div class="pick" style="border-color:{accent}">{hero_svg(job, adv)}<div class="t">{title}</div>'
                 f'<div class="s">{stats}</div><div class="k" style="color:{accent}">{skill_txt}</div>'
                 + (f'<div class="s" style="margin-top:6px">{extra}</div>' if extra else "") + '</div>', unsafe_allow_html=True)


def log_rows_html():
    out = []
    for msg, tag, turn in reversed(S.log[-60:]):
        if tag == "sep" or not msg:
            out.append('<div class="log-sep"></div>')
            continue
        badge_txt, col, bg = LOG_META.get(tag, LOG_META[""])
        weight = "font-weight:700;" if tag in ("sys", "good") else ""
        turn_lbl = f'<span class="log-turn">T{turn}</span>' if turn > 0 else ""
        out.append(
            f'<div class="log-row" style="color:{col};background:{bg};border-left-color:{col};{weight}">'
            f'<span class="log-badge" style="color:{col};border:1px solid {col}55">{badge_txt}</span>'
            f'<span style="flex:1">{html.escape(msg)}</span>{turn_lbl}</div>'
        )
    return "".join(out)


def render_game():
    p, m = S.player, S.monster
    n = S.fx_n % 2
    hero_fx = {k for tg, _, _, k in S.fx if tg == "hero"}
    foe_fx = {k for tg, _, _, k in S.fx if tg == "foe"}
    hero_flash = f"cfh{n}" if ("lunge" in hero_fx or "hit" in hero_fx or any(tg == "hero" and t for tg, t, _, _ in S.fx)) else ""
    foe_flash = f"cff{n}" if ("lunge" in foe_fx or "hit" in foe_fx or any(tg == "foe" and t for tg, t, _, _ in S.fx)) else ""

    badge = {"gear": "장비 강화 상점", "rest": "휴식처", "over_dead": "게임 오버"}.get(S.phase, "보스 전투" if S.phase == "battle" and m.boss else f"턴 {S.turn}")
    badge_col = CRIMSON if S.phase in ("over_dead",) or (S.phase == "battle" and m.boss) else GOLD
    st.markdown(f'<div class="hd"><span class="stg">스테이지 {S.stage}</span><span style="color:{badge_col}">{badge}</span><span style="flex:1"></span>'
                f'<span style="color:{CRIMSON}">체력 포션 {p.items["체력 포션"]}</span><span style="color:{AZURE}">마나 포션 {p.items["마나 포션"]}</span>'
                f'<span style="color:{GOLD};font-size:1.1rem">골드 {p.gold}</span></div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    weapon, armor = (f"{p.gear[s]} +{p.lv[s]}" for s in GEAR)
    crit = f" · 치명 {p.crit_bonus() * 100:.0f}%" if p.crit_bonus() else ""
    h_chips = []
    if p.dodging:
        h_chips.append(chip("회피 태세 70%", JADE))
    if p.guard:
        h_chips.append(chip("피해 감소 40%", AZURE))
    if p.job == "버서커" and p.hp * 2 <= p.max_hp:
        h_chips.append(chip("광폭 상태 +30%", CRIMSON))
    if p.advanced:
        h_chips.append(chip(f"패시브: {PASSIVES[p.job][0]}", GOLD))

    c1.markdown(card("hero", hero_svg(p.base_job, p.job if p.advanced else None), p.name,
                     f"{p.job} Lv.{p.level} · 공격 {p.atk} · 방어 {p.defense}<br>{weapon}{crit}<br>{armor}",
                     "".join(h_chips),
                     gauge("체력", p.hp, p.max_hp, CRIMSON) + gauge("마나", p.mp, p.max_mp, AZURE) + gauge("경험", p.exp, p.exp_needed(), JADE),
                     flash_cls=hero_flash),
                unsafe_allow_html=True)

    alive = m.is_alive()
    rest = S.phase == "rest"
    art = door_html(n, S.get("door"), 2.0 if S.get("dead") else 0.3) if rest else monster_svg(m) if alive else DEFEATED
    if S.get("dead"):
        art = (f'<div style="position:relative;width:150px;height:150px"><div class="spn{n}" style="animation-delay:1.5s">{art}</div>'
               f'<div class="die{n}" style="position:absolute;left:0;top:0;animation-delay:.7s">{S.dead}</div></div>')

    m_chips = []
    if not rest and alive:
        if m.boss:
            m_chips.append(chip("보스 · 강타 확률", CRIMSON))
        if m.dot:
            m_chips.append(chip(f"저주 {m.dot[0]} ({m.dot[1]}턴)", VIOLET))
    elif not rest and not alive:
        m_chips.append(chip("처치됨", MUTED))

    c2.markdown(card("foe", art, "휴식처" if rest else m.name,
                     "문 너머에서 잠시 숨을 돌릴 수 있다." if rest else f"공격 {m.atk} · 방어 {m.defense}" if alive else "처치 완료",
                     "".join(m_chips),
                     "" if rest else gauge("체력", m.hp, m.max_hp, CRIMSON)
                     + (f'<div class="sub" style="margin-top:8px">처치 보상 · 경험치 {m.exp} · 골드 {m.gold}</div>' if alive else ""),
                     m.boss, GOLD if m.boss else TEXT, foe_flash,
                     *((f"fad{n}", "animation-delay:1.5s") if S.get("dead") else ("", ""))),
                unsafe_allow_html=True)

    st.markdown(f'<div class="logbox">{log_rows_html()}</div>', unsafe_allow_html=True)
    st.caption("최신 로그가 위에 표시되며, 뱃지 색상은 행동·피해·회복·시스템 알림을 구분합니다.")
    PHASES[S.phase](p)


def potion(p, item):
    return f"{'🧪' if item == '체력 포션' else '💧'} {item} ×{p.items[item]} (+{p.potion_amt(item)})"


def ui_battle(p):
    s = p.skill
    render_rows([
        [("⚔️ 공격", do_action, ("attack",), "기본 공격"), (f"✨ {s['name']} (MP {s['cost']})", do_action, ("skill",), s["desc"]),
         ("💨 회피", do_action, ("dodge",), "이번 턴 70% 회피, 다음 턴 피해 -40%")],
        [(potion(p, "체력 포션"), do_action, ("hp",)), (potion(p, "마나 포션"), do_action, ("mp",)),
         ("🏃 도망 (성공 50%)", do_action, ("flee",), "보스전에서는 도망칠 수 없습니다")],
    ])


def ui_advance(p):
    st.markdown(f'<h3 style="color:{GOLD};margin-bottom:0">전직</h3><p style="color:{MUTED}">레벨 {ADVANCE_LEVEL}에 도달했습니다. '
                f'{p.base_job}의 다음 길을 고르세요.</p>', unsafe_allow_html=True)
    for i, (col, (name, hp, mp, atk, df, sk)) in enumerate(zip(st.columns(2), ADVANCES[p.base_job])):
        pick_card(col, p.base_job, name, f"체력 +{hp} · 마나 +{mp}\n공격 +{atk} · 방어 {df:+d}",
                  f"{sk['name']} (MP {sk['cost']})\n{sk['desc']}\n패시브 {PASSIVES[name][0]}: {PASSIVES[name][1]}", "", JOB_COLORS[p.base_job], name)
        btn(col, f"{name}(으)로 전직", choose_advance, i)


def ui_gear(p):
    render_rows([
        [(f"{s} +{p.lv[s]}→+{p.lv[s] + 1} ({p.enhance_cost(s)}G·{p.enhance_rate(s) * 100:.0f}%)", enhance, (s,),
          f"{p.gear[s]} 강화 · 한도 +{p.level // 2}") for s in GEAR],
        [("➡️ 다음 스테이지", go_next, (S.fought,))],
    ])


def ui_rest(p):
    render_rows([
        [("🛏️ 휴식 (20골드)", shop, ("rest",), "체력/마나 전부 회복"), ("🧪 체력 포션 (30골드)", shop, ("hp",)), ("💧 마나 포션 (25골드)", shop, ("mp",))],
        [("➡️ 다음 스테이지", start_stage, ()), ("🏁 모험 종료", game_over, (False,))],
    ])


def ui_over(p):
    dead = S.phase == "over_dead"
    st.markdown(f'<h2 style="text-align:center;color:{CRIMSON if dead else GOLD}">{"게임 오버" if dead else "모험 종료"}</h2>'
                f'<p style="text-align:center;color:{MUTED}">스테이지 {S.stage} · Lv.{p.level} · 처치 {p.kills}마리 · 골드 {p.gold}</p>', unsafe_allow_html=True)
    render_rows([[("🔄 다시 시작", restart, ())] ])


PHASES = {"battle": ui_battle, "advance": ui_advance, "gear": ui_gear, "rest": ui_rest, "over": ui_over, "over_dead": ui_over}

if S.phase == "start":
    st.markdown(f'<h1 style="text-align:center;color:{GOLD};margin-bottom:0">무한 턴제 RPG</h1>'
                f'<p style="text-align:center;color:{MUTED}">끝없는 던전에서 몬스터 {len(MONSTERS)}종과 싸우세요.<br>{BOSS_EVERY}스테이지마다 보스가 기다립니다.</p>',
                unsafe_allow_html=True)
    st.text_input("영웅의 이름", value="방현준", key="name_input")
    st.markdown("**직업을 고르면 모험이 시작됩니다.** (숫자 키 1~4)")
    for col, (job, (hp, mp, atk, df, sk)) in zip(st.columns(4), JOBS.items()):
        pick_card(col, job, job, f"체력 {hp} · 마나 {mp}\n공격 {atk} · 방어 {df}", f"{sk['name']}\n{sk['desc']}",
                  f"Lv.{ADVANCE_LEVEL} 전직\n" + " / ".join(a[0] for a in ADVANCES[job]), JOB_COLORS[job])
        btn(col, f"{job} 선택", start_game, job)
else:
    render_game()