import os

T = bytes.maketrans(b'01', b'.#')
FB = [0] * 26
FW = [0] * 26


def prep(cs, n):
    width = max([n, 3] + [sum(c) + len(c) + 2 for c in cs if c])
    sm = ((1 << (width - 2)) - 1) << 1
    bits = [1 << (width * x) for x in range(n)]
    cats = [sm << (width * x) for x in range(n)]
    notcats = [~x for x in cats]
    ws = wh = bs = ac = 0
    for lane, c in enumerate(cs):
        w = 1
        h = b = state = 0
        for x in c[:-1]:
            b |= ((1 << x) - 1) << state
            h |= 1 << (state + x)
            w |= 1 << (state + x + 1)
            state += x + 1
        if c:
            x = c[-1]
            b |= ((1 << x) - 1) << state
            state += x
            w |= 1 << state
        off = width * lane + 1
        ws |= w << off
        wh |= h << off
        bs |= b << off
        ac |= 1 << (state + off)
    rep = sum(bits)
    alls = sm * rep
    sh = (wh | bs) & alls
    st = ws & alls
    lay = width, sm, rep, alls, rep << (width - 1), bits, cats, notcats
    mach = ws, wh, bs, ac, bs << 1, wh << 1
    rev = [sh] * n, [st] * n, list(zip(
        bits, notcats,
        map(ws.__and__, cats), map(wh.__and__, cats), map(bs.__and__, cats),
    ))
    return lay, mach, rev


def packed(n, cb, cw, m, l, rs, ru, a):
    w, sm, ones, alls, sent = l[:5]
    ws, wh, bs, ac, bf, wf = m
    s = a << 1
    B = FB
    W = FW
    for p, (x, y) in enumerate(zip(cb, cw)):
        q = s << 1
        B[p] = q & bf
        W[p] = (s & ws) | (q & wf)
        s = (B[p] & x) | (W[p] & y)
    fb = fw = 0
    after = ac & (a * sm)
    sh = w - n
    for p in range(n - 1, -1, -1):
        x = B[p] & after
        y = W[p] & after
        fb |= ((y - ones) & sent) >> sh
        fw |= ((x - ones) & sent) >> sh
        sh += 1
        after = ((after >> 1) & rs[p]) | (after & ru[p])
    return fb, fw


def propagate(forced, a, own, oth, n, full):
    fb, fw = forced
    ob, ow = own[:2]
    tb, tw, tcb, tcw = oth[:4]
    wid, bits = own[5][0], own[5][5]
    trs, tru, cells = oth[6:9]
    opp = 0
    for line in range(n):
        if not a & bits[line]:
            continue
        off = wid * line
        known = ob[line] | ow[line]
        nb = (fb >> off) & full & ~known
        nw = (fw >> off) & full & ~known
        if not (nb | nw):
            continue
        ob[line] |= nb
        ow[line] |= nw
        linebit = 1 << line
        for cellbits, target, can, colour in ((nb, tb, tcw, 0), (nw, tw, tcb, 1)):
            while cellbits:
                bit = cellbits & -cellbits
                pos = bit.bit_length() - 1
                cellbits ^= bit
                act, nc, st, wp, bp = cells[pos]
                opp |= act
                target[pos] |= linebit
                can[line] &= nc
                if colour:
                    trs[line] ^= bp
                else:
                    trs[line] ^= wp
                    tru[line] ^= st
    return opp


def solve(rows, cols, n):
    if n == 1:
        return [1 if rows[0] else 0]
    sides = []
    for cs in (rows, cols):
        l, m, r = prep(cs, n)
        b = [0] * n
        w = [0] * n
        cb = [l[3]] * n
        cw = [l[3]] * n
        sides.append((b, w, cb, cw, m, l, *r, (cb, cw, m, l, r[0], r[1])))
    rb = sides[0][0]
    act = [sides[0][5][2], sides[1][5][2]]
    full = (1 << n) - 1
    while act[0] or act[1]:
        for z in (0, 1):
            if act[z]:
                a = act[z]
                act[z] = 0
                o = sides[z]
                x = sides[z ^ 1]
                act[z ^ 1] |= propagate(packed(n, *o[9], a), a, o, x, n, full)
    return rb


def main():
    f = os.listdir('/input')[0]
    lines = open('/input/' + f, 'rb').read().splitlines()
    n = int(lines[0])
    cs = [tuple(map(int, x.split())) for x in lines[1:]]
    ans = solve(cs[:n], cs[n:2 * n], n)
    out = b''.join(
        bin(ans[x])[2:].zfill(n)[::-1].encode().translate(T) + b'\n'
        for x in range(n)
    )
    open('/output/' + f[:-3] + '.out', 'wb').write(out)


if __name__ == '__main__':
    main()
