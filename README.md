# 簿記 renga（手机 App 的外壳）

这个公开库只放手机主屏幕上「簿記」App 的外壳：`index.html`、`manifest.webmanifest`、`icons/`。
讲义和答题记录不在这里：它们在私有库 Renga 的 `claude/renga-live` 分支上，App 用你在 App 里贴的 GitHub 令牌去读写，令牌只存在那台手机的 App 里。

- 打开：<https://kyouuuuu2-cpu.github.io/Renga2/>，在 Safari 里「分享 → 添加到主屏幕」，以后从图标打开。
- 换科目：网址后面加 `?s=boki`（默认）、`?s=bjt`、`?s=toeic`。
- 令牌：Fine-grained，Repository access 只选 Renga；Permissions 里 Contents 和 Pull requests 都选 Read and write。
- App 每 10 秒看一次指针（`live/<科目>.json`）；Claude 发了新的一份，App 在 20 秒没人碰、或切到后台时自己换页。
- 「作答完成」：先把记录传上去，再在收件箱 PR 里留一句「作答完成：…」叫醒 Claude。

图标：`icons/make_icon.py` 生成（白底，「簿记」两个字是两块有颜色的玻璃，重叠的地方照 Liquid Glass）：`python3 make_icon.py icon-1024.png`，再缩成 512・192・180（apple-touch-icon）。换了图标，主屏幕上的要删掉重新添加才会变。
