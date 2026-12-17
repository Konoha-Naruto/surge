#!/usr/bin/env python3
"""把 ZenmoFeiShi/Qx 的 qqmusic.js 转成 Surge 可运行的脚本。

上游是 Quantumult X 脚本，使用了三个 QX 专属 API：
  $prefs.valueForKey / setValueForKey / removeValueForKey
  $task.fetch
  $notify
Surge 没有这些全局方法，所以这里套一层兼容层，将其映射到 Surge 原生 API：
  $persistentStore.read / write
  $httpClient.post (Promise 封装)
  $notification.post

上游的签到、金币任务、视频广告任务等业务代码保持原样，只需跟随上游更新重新构建。

输出：../qqmusic.js（模块 script-path 指向它）
"""
import hashlib
import pathlib
import re
import urllib.request

UPSTREAM = "https://raw.githubusercontent.com/ZenmoFeiShi/Qx/refs/heads/main/qqmusic.js"
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "qqmusic.js"

HEADER = """// ─────────────────────────────────────────────────────────────
// QQ音乐 签到与全部金币任务 · Surge 移植版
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
    catch (e) {{ console.log("[QQMusic] notify error: " + e); }}
  }};

  var $task = {{
    fetch: function (options) {{
      return new Promise(function (resolve, reject) {{
        var method = String((options && options.method) || "GET").toLowerCase();
        var fn = $httpClient[method];
        if (typeof fn !== "function") {{
          reject({{ error: "Unsupported HTTP method: " + method }});
          return;
        }}
        var payload = {{
          url: options.url,
          headers: options.headers || {{}},
          timeout: 30,
          "auto-cookie": false
        }};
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
    "request", "done",           # Surge 输入 / 完成回调
    "persistentStore", "httpClient", "notification",  # Surge 原生（兼容层内部使用）
}


def main() -> None:
    src_bytes = urllib.request.urlopen(UPSTREAM, timeout=30).read()
    sha = hashlib.sha256(src_bytes).hexdigest()
    src = src_bytes.decode("utf-8")

    validate_dollars(src)
    src = apply_capture_notifications(src)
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


# 上游抓取时只写日志、不发通知，这里补上两条抓取成功通知，方便确认是否抓到。
# 通知都做了 1 小时节流，避免同一次打开页面触发多次请求时反复弹通知。
PATCH_LOGIN = (
    """        write(QK, data);
        qlog("凭证", changed ? "登录材料已更新" : "登录材料已校验");
        qlog("凭证", data.refresh_key ? "自动续期材料完整" : "缺少 refresh_key");
""",
    """        write(QK, data);
        qlog("凭证", changed ? "登录材料已更新" : "登录材料已校验");
        qlog("凭证", data.refresh_key ? "自动续期材料完整" : "缺少 refresh_key");
        const captureNoticeKey = "qqmusic_qx_notice_login";
        const lastCaptureNotice = Number($prefs.valueForKey(captureNoticeKey) || 0);
        if (changed || !old.authst || Date.now() - lastCaptureNotice > 3600000) {
            $prefs.setValueForKey(String(Date.now()), captureNoticeKey);
            $notify("QQ音乐", "✅ 登录态抓取成功", "已保存登录材料" + (data.refresh_key ? "（含自动续期 refresh_key）" : "（缺少 refresh_key）") + "，之后可由定时任务自动执行");
        }
""",
)

PATCH_AD = (
    """                write(QA, { body: template, headers, saved_at: Date.now() });
                qlog("广告", "请求模板已保存");
""",
    """                write(QA, { body: template, headers, saved_at: Date.now() });
                qlog("广告", "请求模板已保存");
                const adNoticeKey = "qqmusic_qx_notice_ad";
                const lastAdNotice = Number($prefs.valueForKey(adNoticeKey) || 0);
                if (Date.now() - lastAdNotice > 3600000) {
                    $prefs.setValueForKey(String(Date.now()), adNoticeKey);
                    $notify("QQ音乐", "✅ 广告模板抓取成功", "视频广告任务已就绪");
                }
""",
)


def apply_capture_notifications(src: str) -> str:
    for old, new in (PATCH_LOGIN, PATCH_AD):
        if old not in src:
            raise SystemExit("上游代码段发生变化，无法注入抓取通知补丁。请检查上游 diff 后更新 src/build.py。")
        src = src.replace(old, new, 1)
    return src


if __name__ == "__main__":
    main()
