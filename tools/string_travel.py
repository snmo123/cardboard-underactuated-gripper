"""설계 치수로 손가락·레버의 실 이동량을 계산한다 (단위 mm, 도).

가정
- 관절은 등쪽 표면지에 있는 한 점을 축으로 돈다.
- 실은 가이드 빨대의 중심을 지나고, 빨대 끝과 빨대 끝 사이에서는 직선이다.
- 실·고무줄의 늘어남, 골판지 눌림은 넣지 않았다.

실행: python3 tools/string_travel.py
"""
import math

T = 8.0          # 손가락 두께 (골판지 2겹)
R = 3.0          # 실 가이드 빨대 반지름
BOX = 60.0       # 손바닥 상자 높이 = 마주 보는 손바닥면 사이 거리
PAD = 2.0        # 손끝 패드 두께
HOLE = 6.0       # 앞벽 실 구멍: 상자 윗면(아랫면)에서 안쪽으로

INDEX = dict(joints=(20, 50, 80), end=110, hole=90,
             straws=((27.5, 42.5), (58, 73)))
THUMB = dict(joints=(20, 45, 70), end=95, hole=85,
             straws=((26.5, 38.5), (51.5, 63.5)))


def place(f, angles, x, depth):
    """편 손가락에서 (밑동에서 x, 등쪽에서 depth)인 점이 굽힌 뒤 놓이는 자리."""
    px, py = x, -depth
    for joint, a in reversed(list(zip(f['joints'], angles))):
        if x > joint:
            r = math.radians(-a)
            dx = px - joint
            px, py = (joint + dx * math.cos(r) - py * math.sin(r),
                      dx * math.sin(r) + py * math.cos(r))
    return px, py


def string_length(f, angles):
    pts = [(20.0, -(T + HOLE))]                                  # 상자 앞벽 구멍
    for a, b in f['straws']:
        pts += [place(f, angles, a, T + R), place(f, angles, b, T + R)]
    pts.append(place(f, angles, f['hole'], T))                   # 끝마디 구멍
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))


def pull(f, angles):
    return string_length(f, (0, 0, 0)) - string_length(f, angles)


def tip_drop(f, angles):
    """손끝 패드 면이 맞은편으로 내려온 거리."""
    return -place(f, angles, f['end'], T + PAD)[1] - T


def equal_bend_to(f, drop):
    """세 관절이 같은 각도로 굽는다고 할 때, 손끝이 drop만큼 내려오는 각도."""
    lo, hi = 0.0, 30.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if tip_drop(f, (mid,) * 3) < drop else (lo, mid)
    return lo


def main_string(index, middle, thumb):
    """시소 2(검지·중지)와 시소 1을 거친 주 실의 이동량."""
    return ((index + middle) / 2 + thumb) / 2


def lever_travel(rest=30.0, hinge=70.0, exit_=150.0, arm=70.0, length=90.0,
                 handle=12.0, half=4.0):
    """레버를 놓은 각도에서 손잡이에 닿을 때까지 출구~실 구멍 거리의 변화."""
    end = math.degrees(math.asin((hinge - handle - half) / length))

    def d(a):
        r = math.radians(a)
        return math.dist((hinge + arm * math.sin(r), arm * math.cos(r)), (exit_, 0))
    return rest + end, d(-end) - d(rest)


if __name__ == '__main__':
    print('손끝이 맞닿을 때 (세 관절이 같은 각도로 굽는다고 가정)')
    for share in (0.5, 0.6, 0.7):
        ai, at = equal_bend_to(INDEX, BOX * share), equal_bend_to(THUMB, BOX * (1 - share))
        pi, pt = pull(INDEX, (ai,) * 3), pull(THUMB, (at,) * 3)
        print('  손가락이 거리의 %d%%  관절 %.0f / %.0f도  실 %.1f / %.1f  주 실 %.1f'
              % (share * 100, ai, at, pi, pt, main_string(pi, pi, pt)))
    for rest in (30, 15):
        a, d = lever_travel(rest)
        print('레버 (놓은 각도 %d도)  회전 %.0f도  실 이동 %.0f' % (rest, a, d))
