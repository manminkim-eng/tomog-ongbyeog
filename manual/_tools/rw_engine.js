/* RWENG v5.2.0 — 옹벽 안정 검토 순수 엔진 (DOM 무관) · v5.2.0(2026-12-28) 앵커 단별 필요앵커력 · 필요 자유장
   근거 : KDS 11 80 05 콘크리트옹벽 (2025-12-24) · KDS 11 60 00 앵커 설계기준 (2025-12-24) — kcsc.re.kr 원문 대조 2026-10-17
   - 안정검토는 사용하중 · 기준안전율(표 4.4-1 평상시) : 활동 1.5 · 전도 2.0 · 지지력 3.0(허용지지력 qa = qu/3로 입력)
   - 토압 : 중력식 Coulomb(실제 배면 · δ = 2/3φ) · 캔틸레버 뒷굽 연직 가상배면 Rankine (1.7.3(2))
   - 앵커 : 극한인발력 안전율 가설 1.5 · 영구 2.5 (표 4.2-2) · 허용인장력 (표 4.2-3) · 설계앵커력 = 최소 허용앵커력 (4.3(3)) */
(function(root){
  var D2R = Math.PI / 180;
  function kaRankine(phi, beta){
    var b = (beta || 0) * D2R, f = phi * D2R, cb = Math.cos(b), cf = Math.cos(f);
    if(beta >= phi) return NaN;
    var s = Math.sqrt(cb * cb - cf * cf);
    return cb * (cb - s) / (cb + s);
  }
  function kaCoulomb(phi, delta, theta, beta){   // theta : 배면의 연직 경사각(뒤채움 쪽으로 기울면 +)
    var f = phi * D2R, d = delta * D2R, t = theta * D2R, b = (beta || 0) * D2R;
    if(beta >= phi) return NaN;
    var num = Math.pow(Math.cos(f - t), 2);
    var root = Math.sqrt(Math.sin(f + d) * Math.sin(f - b) / (Math.cos(d + t) * Math.cos(t - b)));
    return num / (Math.pow(Math.cos(t), 2) * Math.cos(d + t) * Math.pow(1 + root, 2));
  }
  function bearing(SV, Mr, Mo, B){
    var xR = (Mr - Mo) / SV, e = B / 2 - xR, ae = Math.abs(e), qmax, qmin, tri = false;
    if(xR <= 0 || xR >= B){ qmax = Infinity; qmin = 0; tri = true; }
    else if(ae <= B / 6){ qmax = SV / B * (1 + 6 * ae / B); qmin = SV / B * (1 - 6 * ae / B); }
    else { qmax = 2 * SV / (3 * (B / 2 - ae)); qmin = 0; tri = true; }   // 삼각형 분포(B/6 초과)
    return {xR: xR, e: e, qmax: qmax, qmin: qmin, tri: tri};
  }
  var FS = {slide: 1.5, over: 2.0, bear: 3.0, Df: 1.0};   // KDS 11 80 05 표 4.4-1 평상시 · 4.4.1(4)
  /* v6.1.4 — 입력 검증(교차검증 2026-11-23 P1 · P2): 성립하지 않는 단면 · 간격이면 판정 보류 */
  function chk(list, bad, msg){ if(bad) list.push(msg); }

  function finish(r){
    r.invalid = r.invalid || []; r.hold = r.invalid.length > 0;
    r.Fs_o = r.Mr / r.Mo; r.Fs_s = r.mu * r.SV / r.SH;
    var b = bearing(r.SVb != null ? r.SVb : r.SV, r.Mrb != null ? r.Mrb : r.Mr, r.Mo, r.B);   // v6.1.4 — 지지력은 상재하중 포함 연직력
    r.xR = b.xR; r.e = b.e; r.qmax = b.qmax; r.qmin = b.qmin; r.tri = b.tri;
    r.e_allow = r.B / 6; r.e_ok = Math.abs(r.e) <= r.B / 6;   // 참고 — 전면 압축 여부
    r.pass_o = r.Fs_o >= FS.over; r.pass_s = r.Fs_s >= FS.slide;
    r.pass_b = isFinite(r.qmax) && r.qmax <= r.qa; r.pass_d = r.Df >= FS.Df;
    r.allPass = r.pass_o && r.pass_s && r.pass_b && r.pass_d && !r.hold;
    r.special = r.c > 0;   // 점착력 고려 = 특수설계(4.3.1①)
    return r;
  }

  /* 중력식 — 전면 연직 · 배면 경사(상단폭 a → 저면폭 B) · 발끝 기준 */
  function gravity(p){
    var H = p.H, B = p.B, a = p.a, th = Math.atan((B - a) / H) / D2R, dl = 2 / 3 * p.phi;
    var Ka = kaCoulomb(p.phi, dl, th, p.beta), psi = (dl + th) * D2R;
    var cq = Math.cos(th * D2R) / Math.cos((th - (p.beta || 0)) * D2R);
    var Ps = 0.5 * Ka * p.gs * H * H, Pq = Ka * p.q * H * cq;   // 상재하중 = 등가 흙두께(MANMIN 적용)
    var Phs = Ps * Math.cos(psi), Pvs = Ps * Math.sin(psi), Phq = Pq * Math.cos(psi), Pvq = Pq * Math.sin(psi);
    var xs = B - (B - a) / 3, xq = B - (B - a) / 2;               // 배면 위 작용점(H/3 · H/2)
    var Ar = a * H, At = 0.5 * (B - a) * H, Ww = p.gc * (Ar + At);
    var xw = (Ar * a / 2 + At * (a + (B - a) / 3)) / (Ar + At);   // 삼각형 도심 a + (B−a)/3
    var inv = [];
    chk(inv, !(H > 0), '옹벽 높이 H는 0보다 커야 합니다');
    chk(inv, !(B > 0), '저면폭 B는 0보다 커야 합니다');
    chk(inv, !(a >= 0 && a < B), '상단폭 a는 0 이상, 저면폭 B보다 작아야 합니다 (전면 연직 · 배면 경사 단면)');
    chk(inv, (p.beta || 0) >= p.phi, '지표 경사 β는 내부마찰각 φ보다 작아야 합니다 (토압 성립 조건)');
    var r = {kind: 'gravity', invalid: inv, H: H, B: B, a: a, gc: p.gc, gs: p.gs, phi: p.phi, beta: p.beta || 0, c: p.c || 0, mu: p.mu, qa: p.qa, q: p.q, Df: p.Df,
      theory: 'Coulomb', theta: th, delta: dl, Ka: Ka, Pa: Ps + Pq, Ea: Phs + Phq, Pv: Pvs + Pvq, Ww: Ww, xw: xw};
    r.SV = Ww + Pvs + Pvq; r.SH = Phs + Phq;
    r.Mr = Ww * xw + Pvs * xs + Pvq * xq; r.Mo = Phs * H / 3 + Phq * H / 2;
    r.ya = r.Mo / r.SH;
    return finish(r);
  }

  /* 캔틸레버식(역T형) — 뒷굽 끝 연직 가상배면 Rankine · 상재하중은 뒷굽 위만 */
  function cantilever(p){
    var H = p.H, B = p.B, bt = p.bt, tf = p.tf, tw = p.tw, fw = B - bt - tw, tb = Math.tan((p.beta || 0) * D2R);
    var Hv = H + tf + fw * tb, Ka = kaRankine(p.phi, p.beta), cb = Math.cos((p.beta || 0) * D2R), sb = Math.sin((p.beta || 0) * D2R);
    var Ps = 0.5 * Ka * p.gs * Hv * Hv, Pq = Ka * p.q * Hv;
    var W = [
      ['기초판', p.gc * B * tf, B / 2],
      ['벽체', p.gc * tw * H, bt + tw / 2],
      ['뒷굽 위 흙', p.gs * fw * H, bt + tw + fw / 2],
      ['경사 흙', 0.5 * p.gs * fw * fw * tb, bt + tw + 2 * fw / 3],
      ['토압 연직분력', (Ps + Pq) * sb, B]
    ];
    var SV = 0, Mr = 0; W.forEach(function(w){ SV += w[1]; Mr += w[1] * w[2]; });
    /* v6.1.4 (교차검증 2026-11-23 P3) — 뒷굽 위 상재하중(일시하중)은 활동 · 전도 저항에서 빼고 지지력(지반반력)에만 넣음(안전측) */
    var Qs = p.q * fw, xQ = bt + tw + fw / 2;
    var inv = [];
    chk(inv, !(H > 0), '벽체 높이 H는 0보다 커야 합니다');
    chk(inv, !(B > 0 && tf > 0 && tw > 0), '저면폭 B · 저판 두께 tf · 벽체 두께 tw는 0보다 커야 합니다');
    chk(inv, !(bt >= 0 && fw > 0), '앞굽 bt + 벽체 tw는 저면폭 B보다 작아야 합니다 (뒷굽 길이 > 0)');
    chk(inv, (p.beta || 0) >= p.phi, '지표 경사 β는 내부마찰각 φ보다 작아야 합니다 (토압 성립 조건)');
    var Phs = Ps * cb, Phq = Pq * cb;
    var r = {kind: 'cantilever', invalid: inv, Qs: Qs, SVb: SV + Qs, Mrb: Mr + Qs * xQ, H: H, B: B, bt: bt, tf: tf, tw: tw, fw: fw, Hv: Hv, gc: p.gc, gs: p.gs, phi: p.phi, beta: p.beta || 0, c: p.c || 0, mu: p.mu, qa: p.qa, q: p.q, Df: p.Df,
      theory: 'Rankine', Ka: Ka, Pa: Ps + Pq, Ea: Phs + Phq, Pv: (Ps + Pq) * sb, W: W};
    r.SV = SV; r.SH = Phs + Phq; r.Mr = Mr; r.Mo = Phs * Hv / 3 + Phq * Hv / 2; r.ya = r.Mo / r.SH;
    return finish(r);
  }

  /* 앵커식 — 앵커 1본 기준 · 설계앵커력 T 를 필요앵커력 · 허용인발력 · 허용인장력과 비교 */
  var USE = {temp: {nm: '가설앵커(2년 미만)', fsp: 1.5, fu: 0.65, fy: 0.80}, perm: {nm: '영구앵커(2년 이상)', fsp: 2.5, fu: 0.60, fy: 0.75}};
  function anchored(p){
    var u = USE[p.use] || USE.perm, Ka = kaRankine(p.phi, p.beta), cb = Math.cos((p.beta || 0) * D2R);
    var inv = [];
    chk(inv, !(p.H > 0), '옹벽 높이 H는 0보다 커야 합니다');
    chk(inv, !(p.sv > 0), '연직간격은 0보다 커야 합니다');
    chk(inv, !(p.sh > 0), '수평간격은 0보다 커야 합니다');
    chk(inv, (p.beta || 0) >= p.phi, '지표 경사 β는 내부마찰각 φ보다 작아야 합니다 (토압 성립 조건)');
    var Pa = 0.5 * Ka * p.gs * p.H * p.H + Ka * p.q * p.H, Ea = Pa * cb;
    var n = (p.sv > 0 && p.H > 0) ? Math.min(200, Math.max(1, Math.floor(p.H / p.sv))) : 1, ca = Math.cos(p.ang * D2R), sa = Math.sin(p.ang * D2R);
    /* v6.1.18 — 단별 필요앵커력 · 필요 자유장(MANMIN 적용). 단 깊이 z_i = z1 + (i−1)·sv, 분담폭 = 위아래 단과의 중간 깊이(첫 단 0 · 맨 아래 단 H까지 — 안전측).
       T_i = Ka·cosβ·∫(γz + q)dz × sh / cosα. 판정은 가장 큰 단. 이전(≤ v6.1.17)은 Ea·sh/(n·cosα) 평균값 하나로 비교했음 */
    var z1 = (p.z1 > 0) ? p.z1 : p.sv / 2, zLast = z1 + (n - 1) * p.sv;
    chk(inv, !(zLast < p.H), '첫 단 깊이 z1 + (단수 − 1) × 연직간격이 옹벽 높이 H보다 작아야 합니다 (맨 아래 단이 옹벽 밖)');
    var th = (45 + p.phi / 2) * D2R, Ladd = Math.max(1.5, 0.15 * p.H), rows = [], Treq = 0, LfReq = 4.0;
    function pint(t, b){ return Ka * cb * (p.gs * (b * b - t * t) / 2 + p.q * (b - t)); }
    for(var i = 0; i < n; i++){
      var zi = z1 + i * p.sv, top = Math.min(p.H, i ? zi - p.sv / 2 : 0), bot = Math.min(p.H, (i < n - 1) ? zi + p.sv / 2 : p.H);
      var Ti = pint(top, Math.max(top, bot)) * p.sh / ca;
      var si = Math.max(0, p.H - zi) / (Math.tan(th) * ca + sa), Lfi = Math.max(4.0, si + Ladd);   // 활동면(바닥에서 45°+φ/2)까지 앵커 방향 거리
      rows.push({z: zi, top: top, bot: bot, T: Ti, s: si, Lf: Lfi});
      if(Ti > Treq) Treq = Ti; if(Lfi > LfReq) LfReq = Lfi;
    }
    var Tavg = Ea * p.sh / (n * ca);
    var Le = Math.min(p.La, 10), Pu = Math.PI * p.D / 1000 * Le * p.tau;   // 정착장 10 m 초과분은 인발력 증가 없음
    var Tpull = Pu / u.fsp, Tten = p.nstr * Math.min(u.fu * p.Tu1, u.fy * p.Ty1), Ta = Math.min(Tpull, Tten);
    var r = {kind: 'anchored', invalid: inv, hold: inv.length > 0, H: p.H, ang: p.ang, sh: p.sh, sv: p.sv, T: p.T, La: p.La, Lf: p.Lf, D: p.D, tau: p.tau, gs: p.gs, phi: p.phi, beta: p.beta || 0, q: p.q,
      use: p.use, useNm: u.nm, fsp: u.fsp, fu: u.fu, fy: u.fy, nstr: p.nstr, Tu1: p.Tu1, Ty1: p.Ty1,
      Ka: Ka, Pa: Pa, Ea: Ea, n_rows: n, Treq: Treq, Tavg: Tavg, rows: rows, z1: z1, theta: 45 + p.phi / 2, LfReq: LfReq, Le: Le, Pu: Pu, Tpull: Tpull, Tten: Tten, Ta: Ta,
      Th: p.T * ca, Tv: p.T * Math.sin(p.ang * D2R)};
    r.pass_req = Treq <= p.T; r.pass_pull = p.T <= Tpull; r.pass_ten = p.T <= Tten;
    r.pass_Lf = p.Lf >= LfReq; r.pass_La = p.La >= 4.0; r.pass_ang = p.ang >= 10;
    r.allPass = r.pass_req && r.pass_pull && r.pass_ten && r.pass_Lf && r.pass_La && r.pass_ang && !r.hold;
    r.Lf_need = Ladd;   // 활동면에서 더할 길이 max(1.5 m, 0.15H) — 1.8(5)
    return r;
  }
  root.RWENG = {version: '5.2.0', kaRankine: kaRankine, kaCoulomb: kaCoulomb, bearing: bearing, FS: FS, USE: USE,
    gravity: gravity, cantilever: cantilever, anchored: anchored};
})(typeof window !== 'undefined' ? window : globalThis);
