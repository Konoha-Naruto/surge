// X / Twitter 去广告脚本（Surge 版，http-request + http-response 共用）
// 移植自 Reukix/mitmhub presets/x-adblock/{block-logs.js,strip-ads.js}
(function () {
  if (typeof $response === 'undefined') {
    // http-request 阶段：拦截 /1.1/promoted_content/* 广告上报，返回空 JSON
    console.log('X 去广告：拦截广告上报 ' + ($request && $request.url));
    $done({
      response: {
        status: 200,
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
        body: '{}'
      }
    });
    return;
  }

  // http-response 阶段：清理 GraphQL 时间线响应里的推广条目
  if ($response.status !== 200 || !$response.body) {
    $done({});
    return;
  }

  var root;
  try {
    root = JSON.parse($response.body);
  } catch (e) {
    $done({});
    return;
  }

  var ENTRY_ID_KEYS = ['entry_id', 'entryId'];
  var PROMO_KEYS = ['promoted_metadata', 'promotedMetadata', 'promoted_trend', 'promotedTrend'];
  var CHILD_KEYS = ['content', 'item', 'itemContent', 'item_content', 'entry'];

  function isPromotedItem(v) {
    if (!v || typeof v !== 'object' || Array.isArray(v)) {
      return false;
    }
    for (var i = 0; i < ENTRY_ID_KEYS.length; i++) {
      var idVal = v[ENTRY_ID_KEYS[i]];
      if (typeof idVal === 'string' && idVal.toLowerCase().indexOf('promoted') === 0) {
        return true;
      }
    }
    for (var j = 0; j < PROMO_KEYS.length; j++) {
      var pVal = v[PROMO_KEYS[j]];
      if (pVal !== undefined && pVal !== null) {
        return true;
      }
    }
    for (var k = 0; k < CHILD_KEYS.length; k++) {
      var child = v[CHILD_KEYS[k]];
      if (child && isPromotedItem(child)) {
        return true;
      }
    }
    return false;
  }

  var removed = 0;
  function stripPromoted(v) {
    if (!v || typeof v !== 'object') return v;
    if (Array.isArray(v)) {
      var out = [];
      for (var i = 0; i < v.length; i++) {
        if (isPromotedItem(v[i])) {
          removed++;
          continue;
        }
        out.push(stripPromoted(v[i]));
      }
      return out;
    }
    var keys = Object.keys(v);
    for (var j = 0; j < keys.length; j++) {
      var key = keys[j];
      v[key] = stripPromoted(v[key]);
    }
    return v;
  }

  var cleaned = stripPromoted(root);
  if (removed === 0) {
    $done({});
    return;
  }

  console.log('X 去广告：移除 ' + removed + ' 条推广 (' + ($request && $request.url) + ')');
  $done({ body: JSON.stringify(cleaned) });
})();
