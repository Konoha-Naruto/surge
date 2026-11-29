/**
 * 扫描全能王 · 会员权益完整注入（Surge 版）
 *
 * 移植自 your98k/Rule-Hub 的 Stash 覆写 v2.1.0（2026-11-19），逻辑保持一致：
 * 不重建 JSON，而是在服务器真实响应上做增量补写，会员节点按结构查找、缺失则补建。
 *
 * 与 Stash 版的差异仅在参数解析：
 *   Stash 用 ${args.x|json} 模板生成 JSON 字符串；Surge 模块参数表只能做纯文本替换，
 *   所以这里同时接受两种写法：
 *     {"enable":true,"expiry":2013017600,"quota":9999999,"verbose":false}
 *     enable=true,expiry=2013017600,quota=9999999,verbose=false
 */
(function () {
  var DEFAULT_EXPIRY = 2013017600;   // 2033-10-15，int32 安全区
  var DEFAULT_QUOTA = 9999999;
  var PURCHASE_DATE = 1609897624;    // 与页面 initial_tm 真实值保持一致

  function trim(s) {
    return String(s === undefined || s === null ? '' : s).replace(/^\s+|\s+$/g, '');
  }

  // ── 参数：JSON 或 k=v 逗号串 ──────────────────────────────────────
  function parseArgs(raw) {
    var out = {};
    if (!raw || typeof raw !== 'string') return out;
    raw = trim(raw);
    if (!raw) return out;
    if (raw.charAt(0) === '{') {
      try {
        var o = JSON.parse(raw);
        return o && typeof o === 'object' ? o : {};
      } catch (e) {
        return {};
      }
    }
    var parts = raw.split(',');
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i];
      var eq = p.indexOf('=');
      if (eq < 0) continue;
      var k = trim(p.slice(0, eq));
      var v = trim(p.slice(eq + 1));
      if (k) out[k] = v;
    }
    return out;
  }

  var cfg = { enable: true, expiry: DEFAULT_EXPIRY, quota: DEFAULT_QUOTA, verbose: false };
  try {
    var o = parseArgs(typeof $argument === 'undefined' ? '' : $argument);
    if (o.enable === false || o.enable === 'false') cfg.enable = false;
    if (o.verbose === true || o.verbose === 'true') cfg.verbose = true;
    var e = parseInt(o.expiry, 10);
    if (e > 0 && e < 2147483647) cfg.expiry = e;
    var q = parseInt(o.quota, 10);
    if (q > 0) cfg.quota = q;
  } catch (err) {
    /* 参数坏了走默认值，不影响放行 */
  }

  function log(msg) {
    try {
      if (cfg.verbose) console.log('camscanner: ' + msg);
    } catch (err) {
      /* 日志失败不影响主流程 */
    }
  }

  if (!cfg.enable) {
    log('disabled');
    $done({});
    return;
  }

  var body = ($response && $response.body) || '';
  if (typeof body !== 'string' || body === '') {
    log('skip: empty body');
    $done({});
    return;
  }

  var root;
  try {
    root = JSON.parse(body);
  } catch (err) {
    log('skip: not json');
    $done({});
    return;
  }
  if (!root || typeof root !== 'object') {
    log('skip: not object');
    $done({});
    return;
  }

  function isObj(v) {
    return !!v && typeof v === 'object' && Object.prototype.toString.call(v) !== '[object Array]';
  }

  // 业务错误码不是 0 时不碰，避免把报错响应改成「成功」
  if (root.ret !== undefined && root.ret !== null && String(root.ret) !== '0' && String(root.ret) !== '') {
    log('skip: ret=' + root.ret);
    $done({});
    return;
  }

  // ── 定位容器：正常是 data，个别形态把会员字段直接放根上 ──────────
  var d = isObj(root.data) ? root.data : null;

  // ── 找会员节点：按结构认，不认死键名 ────────────────────────────
  function looksLikeVip(v) {
    if (!isObj(v)) return false;
    if ('vip_type' in v || 'is_super_vip' in v || 'svip' in v) return true;
    if ('expiry' in v && ('grade' in v || 'group1_paid' in v || 'auto_renewal' in v)) return true;
    return false;
  }

  var vip = null;
  var vipKey = '';

  function scan(container, depth) {
    if (!isObj(container) || depth > 2 || vip) return;
    var keys = Object.keys(container);
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i];
      var v = container[k];
      if (!isObj(v)) continue;
      if (/vip_property|^cs_vip$/i.test(k)) { vip = v; vipKey = k; return; }
    }
    for (var j = 0; j < keys.length; j++) {
      var k2 = keys[j];
      if (looksLikeVip(container[k2])) { vip = container[k2]; vipKey = k2; return; }
    }
    for (var m = 0; m < keys.length; m++) {
      var v2 = container[keys[m]];
      if (isObj(v2)) scan(v2, depth + 1);
      if (vip) return;
    }
  }

  if (d) {
    scan(d, 0);
  } else {
    scan(root, 0);
  }

  // 字符串形态：会员属性被二次编码成 JSON 字符串
  var vipAsString = false;
  var vipHolder = null;
  if (!vip) {
    var holder = d || root;
    var cands = Object.keys(holder);
    for (var ci = 0; ci < cands.length; ci++) {
      var cv = holder[cands[ci]];
      if (typeof cv === 'string' && cv.charAt(0) === '{') {
        try {
          var parsed = JSON.parse(cv);
          if (looksLikeVip(parsed)) {
            vip = parsed; vipKey = cands[ci];
            vipAsString = true; vipHolder = holder;
            break;
          }
        } catch (err2) { /* 不是 JSON，跳过 */ }
      }
    }
  }

  // 兜底：重建容器与节点
  if (!d) {
    var hadAtRoot = vipKey && (vipKey in root);
    d = {};
    root.data = d;
    if (hadAtRoot) {
      d[vipKey] = vip;
      delete root[vipKey];
    }
  }
  if (!vip) {
    vipKey = 'psnl_vip_property';
    vip = {};
    d[vipKey] = vip;
    log('create: no vip node, building ' + vipKey);
  } else {
    log('found: vip node at ' + vipKey);
  }

  // ── 1. 会员属性 ────────────────────────────────────────────────
  vip.expiry = cfg.expiry;
  vip.vip_type = 'vip';
  vip.svip = 1;
  vip.is_super_vip = 1;
  vip.pc_vip = 1;
  vip.grade = 1;
  vip.auto_renewal = false;
  vip.in_trial = 0;
  vip.pending = 0;
  vip.inherited_flag = 0;
  vip.nxt_renew_tm = 0;
  vip.ys_first_pay = 0;
  vip.ms_first_pay = 0;
  vip.group1_paid = 1;
  vip.group2_paid = 1;
  if (!vip.initial_tm || vip.initial_tm === '0') vip.initial_tm = String(PURCHASE_DATE);
  if (!vip.renew_method) vip.renew_method = 'appstore';
  if (!vip.last_payment_method) vip.last_payment_method = 'appstore';
  if (!isObj(vip.vip_level_info)) {
    vip.vip_level_info = { create_time: 0, level: 0, score: 0, next_score: 0 };
  }
  vip.vip_level_info.level = 1;
  if (!isObj(vip.level_info)) vip.level_info = {};

  // ── 2. 配额：字符串型/数字型分别保持原类型 ──────────────────────
  function setQuota(key, val) {
    if (key in d) {
      d[key] = (typeof d[key] === 'string') ? String(val) : val;
      return;
    }
    d[key] = val;
  }

  var QUOTA_KEYS = [
    'ocr_balance', 'login_ocr_balance', 'no_login_ocr_balance',
    'pdfword_balance', 'bookmode_balance', 'fax_balance', 'points',
    'trans_count', 'upload_pdf', 'patting_count', 'excel_count',
    'watermarks_count', 'greetcard', 'profile_card_count'
  ];
  for (var qi = 0; qi < QUOTA_KEYS.length; qi++) setQuota(QUOTA_KEYS[qi], cfg.quota);

  // 开关型（0/1），不是余额
  var FLAG_KEYS = [
    'CamScanner_RoadMap', 'CamScanner_RoadMap_Excel', 'removead', 'watchad_vip',
    'CamScanner_ImageRestore', 'CamScanner_DirNum', 'CamScanner_Recolor',
    'CamScanner_Pdfword', 'CamScanner_Erase', 'CamScanner_Demoire', 'CamScanner_CertMode',
    'CamScanner_AIImageFilter', 'CamScanner_Intellect_Erase', 'CamScanner_ADD_Watermarks',
    'CamScanner_SharePdf', 'CamScanner_Bills_Verify', 'CamScanner_Toolbox_Watermark',
    'CamScanner_AI_Doc_Image_Multi_Edit'
  ];
  for (var fi = 0; fi < FLAG_KEYS.length; fi++) d[FLAG_KEYS[fi]] = 1;

  // ── 3. 字符串形态写回 ─────────────────────────────────────────
  if (vipAsString && vipHolder) vipHolder[vipKey] = JSON.stringify(vip);

  // ── 4. 输出：清理旧实体头，长度交给 Surge 重算 ────────────────
  var out = JSON.stringify(root);
  if (out === body) {
    log('no-change');
    $done({});
    return;
  }

  var DROP = {
    'content-length': 1, 'content-encoding': 1, 'transfer-encoding': 1,
    'connection': 1, 'keep-alive': 1, etag: 1, digest: 1, 'content-md5': 1
  };
  var outHeaders = {};
  var src = ($response && $response.headers) || {};
  for (var h in src) {
    if (!Object.prototype.hasOwnProperty.call(src, h)) continue;
    if (DROP[String(h).toLowerCase()]) continue;
    outHeaders[h] = src[h];
  }

  log('ok: node=' + vipKey + ' expiry=' + cfg.expiry + ' quota=' + cfg.quota + ' ' + body.length + '->' + out.length);
  $done({ body: out, headers: outHeaders });
})();
