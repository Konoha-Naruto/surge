#!/usr/bin/env python3
"""把 ZenmoFeiShi/Qx 的 wetalk.js 转成 Surge 可运行的脚本。

上游是 Quantumult X 脚本，使用了以下 QX 专属 API：
  $prefs.valueForKey / setValueForKey
  $task.fetch({ url, method, headers, body, opts: { policy, redirection } })
  $notify(title, subtitle, body)
Surge 没有这些全局方法，所以这里套一层兼容层，将其映射到 Surge 原生 API：
  $persistentStore.read / write
  $httpClient.get/post（Promise 封装）
  $notification.post

另外两处 QX → Surge 的差异：
  * QX 的 `script-request-header` / `script-response-body` / `task_local`
    分别对应 Surge 的 http-request / http-response / cron 脚本（见 .sgmodule）。
  * QX 请求策略名 `'𝑷𝒓𝒐𝒙𝒚'`（作者 QX 配置里的策略组）在 Surge 中改为省略 policy，
    按 Surge 规则 / 出站模式路由；`'direct'` 映射为 Surge 内置策略 `DIRECT`。

上游的抓取、签到、视频奖励、邀请码回填等业务代码保持原样，只需跟随上游更新重新构建。

输出：../wetalk.js（模块 script-path 指向它）
"""
import hashlib
import pathlib
import re
import urllib.request

UPSTREAM = "https://raw.githubusercontent.com/ZenmoFeiShi/Qx/refs/heads/main/wetalk.js"
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "wetalk.js"

HEADER = """// ─────────────────────────────────────────────────────────────
// WeTalk 每日签到与视频奖励 · Surge 移植版
//
// 原作: TG@ZenMoFeiShi  https://github.com/ZenmoFeiShi/Qx
// 上游: {upstream}
// SHA256(上游): {sha}
//
// 本文件由 src/build.py 生成，请勿手改。
// 兼容层：QX 的 $prefs / $task.fetch / $notify → Surge 的
//         $persistentStore / $httpClient / $notification
// ─────────────────────────────────────────────────────────────
(function () {{
  // ============ Surge 兼容层（Quantumult X API 模拟） ============
  var $prefs = {{
    valueForKey: function (key) {{
      try {{ return $persistentStore.read(key); }} catch (e) {{ return null; }}
    }},
    setValueForKey: function (value, key) {{
      try {{
        return $persistentStore.write(typeof value === "string" ? value : JSON.stringify(value), key);
      }} catch (e) {{ return false; }}
    }},
    removeValueForKey: function (key) {{
      try {{ return $persistentStore.write(null, key); }} catch (e) {{ return false; }}
    }}
  }};

  var $notify = function (title, subtitle, body) {{
    try {{ $notification.post(String(title || ""), String(subtitle || ""), String(body || "")); }}
    catch (e) {{ console.log("[WeTalk] notify error: " + e); }}
  }};

  // QX 策略名 → Surge 策略名：
  //   'direct'  → 内置 DIRECT（绕过规则直连）
  //   '𝑷𝒓𝒐𝒙𝒚' / 'proxy' → null（不传 policy，按 Surge 规则 / 出站模式路由）
  //   其他名字 → 原样透传（可填 Surge 里已有的策略 / 策略组名）
  function qxPolicy(name) {{
    if (!name) return null;
    var s = String(name).trim();
    if (!s) return null;
    if (s.toLowerCase() === "direct") return "DIRECT";
    if (s === "𝑷𝒓𝒐𝒙𝒚" || s.toLowerCase() === "proxy") return null;
    return s;
  }}

  var $task = {{
    fetch: function (options) {{
      return new Promise(function (resolve, reject) {{
        var method = String((options && options.method) || "GET").toLowerCase();
        var fn = $httpClient[method];
        if (typeof fn !== "function") {{
          reject({{ error: "Unsupported HTTP method: " + method }});
          return;
        }}
        var qxOpts = (options && options.opts) || {{}};
        var payload = {{
          url: options.url,
          headers: options.headers || {{}},
          timeout: 30,
          "auto-cookie": false
        }};
        var policy = qxPolicy(qxOpts.policy);
        if (policy) payload.policy = policy;
        if (qxOpts.redirection) payload["auto-redirect"] = true;
        if (options.body !== undefined && options.body !== null) payload.body = options.body;
        fn.call($httpClient, payload, function (error, response, data) {{
          if (error) {{ reject({{ error: String(error) }}); return; }}
          var code = (response && (response.status || response.statusCode)) || 0;
          resolve({{
            statusCode: code,
            status: code,
            headers: (response && response.headers) || {{}},
            body: typeof data === "string" ? data : (data === undefined || data === null ? "" : String(data))
          }});
        }});
      }});
    }}
  }};

  // ============ 上游脚本开始（以下保持原样） ============
"""

FOOTER = """
  // ============ 上游脚本结束 ============
})();
"""

# 上游脚本中允许出现的 $ 全局变量（其余若出现，说明上游新增了 QX API，需要更新兼容层）
ALLOWED_DOLLARS = {
    "prefs", "task", "notify",   # 由兼容层提供
    "request", "response", "done",  # Surge 输入 / 完成回调
    "persistentStore", "httpClient", "notification",  # Surge 原生（兼容层内部使用）
}


def main() -> None:
    req = urllib.request.Request(UPSTREAM, headers={"User-Agent": "minis-surge-build"})
    src_bytes = urllib.request.urlopen(req, timeout=30).read()
    sha = hashlib.sha256(src_bytes).hexdigest()
    src = src_bytes.decode("utf-8")

    validate_dollars(src)
    src = apply_capture_notification_throttle(src)
    validate_dollars(src)

    OUT.write_text(HEADER.format(upstream=UPSTREAM, sha=sha[:16]) + src + FOOTER, encoding="utf-8")
    print(f"wrote {OUT}  {OUT.stat().st_size} bytes  upstream_sha={sha[:16]}")


def validate_dollars(src: str) -> None:
    found = set(re.findall(r"\$([A-Za-z_][A-Za-z0-9_]*)", src))
    unknown = sorted(found - ALLOWED_DOLLARS)
    if unknown:
        raise SystemExit(
            "上游脚本出现未适配的 $ 全局变量: " + ", ".join("$" + x for x in unknown)
            + "\n请检查并更新兼容层后再构建。"
        )


# 上游每次抓到请求头都会发一条「新版 CK 已获取/已更新」通知；一次打开「我的」页会命中
# queryBalanceAndBonus / getProfile / getInviteCode 等多个请求，导致通知连弹。
# 这里改成：新账号照常通知，同一账号 1 小时内最多通知一次（抓取本身每次都照常保存）。
PATCH_CAPTURE_NOTIFY = (
    """    wtSave(store);
    wtNotify(isNew ? '新版 CK 已获取' : '新版 CK 已更新', `${store[id].label}\\n账号数：${Object.keys(store).length}\\n原始请求头：已保存`);
""",
    """    wtSave(store);
    const noticeKey = 'wetalk_qx_notice_' + id;
    const lastNoticeAt = Number($prefs.valueForKey(noticeKey) || 0);
    if (isNew || Date.now() - lastNoticeAt > 3600000) {
      $prefs.setValueForKey(String(Date.now()), noticeKey);
      wtNotify(isNew ? '新版 CK 已获取' : '新版 CK 已更新', `${store[id].label}\\n账号数：${Object.keys(store).length}\\n原始请求头：已保存`);
    }
""",
)


def apply_capture_notification_throttle(src: str) -> str:
    old, new = PATCH_CAPTURE_NOTIFY
    if old not in src:
        raise SystemExit("上游代码段发生变化，无法注入抓取通知节流补丁。请检查上游 diff 后更新 src/build.py。")
    return src.replace(old, new, 1)


if __name__ == "__main__":
    main()
