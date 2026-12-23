# renga（手机 App 的外壳）

这个公开库只放手机主屏幕上三个 App 的外壳，每个科目一个：

| App | 网址 | 文件夹 | 图标 |
|---|---|---|---|
| 簿記 | <https://kyouuuuu2-cpu.github.io/Renga2/> | 根目录 | 「簿」 |
| BJT | <https://kyouuuuu2-cpu.github.io/Renga2/bjt/> | `bjt/` | 竖着的「日本語」 |
| TOEIC | <https://kyouuuuu2-cpu.github.io/Renga2/toeic/> | `toeic/` | 横着的「TOEIC」 |

讲义、录音和答题记录不在这里：它们在私有库 Renga 的 `claude/renga-live` 分支上，App 用你在 App 里贴的 GitHub 令牌去读写，令牌只存在那台设备的那个 App（或浏览器）里。阅读位置只存在手机里，不传 GitHub。

- 打开：在 Safari 里打开上面的网址，「分享 → 添加到主屏幕」，以后从图标打开。主屏幕上的每个 App 各存各的，所以每个都要贴一次令牌。
- 电脑上（12/22）：用浏览器打开同一个网址，每台设备（每个浏览器）各贴一次令牌。手机和电脑可以同时开同一份：答案按题合并，一台做的、另一台约 30 秒内（或切回来时）跟上。计算器可以用电脑键盘。
- 令牌：Fine-grained，Repository access 只选 Renga；Permissions 里 Contents 和 Pull requests 都选 Read and write。
- 令牌多一道锁（12/11）：`index.html` 开头的 CSP 只许网页连 GitHub API 和本站，图・录音只许本站和 `data:`・`blob:`，讲义和 Shiori（同源 iframe）也受它管；旧讲义・Shiori 用的 Google 字体照旧。CSP 挡不住整页跳到别的网址，所以这个 GitHub 账号下**不开别的 GitHub Pages 网站**（同一个源 `kyouuuuu2-cpu.github.io`，读得到令牌）。改了外壳跑 Renga 库的 `kit/csp_test.py`（`kit/check_all.sh` 也跑）。
- App 每 10 秒看一次指针（`live/<科目>.json`）；Claude 发了新的一份，App 在 20 秒没人碰、或切到后台时自己换页。
- 打开得快（12/23）：看过的讲义和 Shiori 的网页存一份在这台设备的缓存里，再打开时内容没变就不重新下载；指针、网页、记录一起去取。答题记录照样每次从 GitHub 取最新的。令牌失效时不放出存的讲义。改了外壳跑 Renga 库的 `kit/open_test.py`。
- 录音：讲义里写的 `au/….mp3` 从私有库里讲义旁边取，第一次下载后存在手机里。
- 「作答完成」：先把记录传上去，再在收件箱 PR 里留一句「作答完成：…（App・科目）」叫醒 Claude。
- 书架：右下角的玻璃按钮（往下滑会让开）拉出这一科所有的讲义；开着时同一个位置变成 ×，点它收起（12/9：不再有右上角的「完成」）。电脑和 iPad 上（宽 740、高 480 以上，12/24）从右边出来，只占一条，讲义还看得见；点旁边或 × 收起。书架里新的在上，写日期和得分（全对，或「对了几题／判了几题」，没全对时再写格子：0/1 · 2/7格），正在看的那一份放在中间、标「正在看」。点旧的一份是「只能看」：看得到当时的答案，改了不存，也不能「作答完成」；顶上一条左边的 × 回到现在这一份（书架照样在右下角）。书架的内容在私有库的 `live/<科目>.shelf.json`。
- Shiori：书架顶上的书签按钮打开这一科的学习记录（私有库 `claude/renga-files` 分支的 `shiori/<科目>.html`，每次取最新的），只能看；顶上的 × 回去。
- 按钮（12/9）：和讲义模板同一套线条图标；小按钮只放图标，要交出去的大按钮（保存、再试一次、作答完成…）是图标＋字。

外壳换了新版以后：手机上把 App 从后台划掉再打开，电脑上刷新网页，才是新的（以前打开着的还是旧版）。

改外壳：只改根目录的 `index.html`，再跑 `python3 make_apps.py` 生成 `bjt/`、`toeic/` 里的 `index.html` 和 `manifest.webmanifest`（不要手改生成的）。

图标：各自的 `icons/icon-source.html`（象牙白底，两张账页：后面一张是半透明的玻璃、往右上错开转 7°，前面一张白的，上面是深灰色的字）。用 Chrome 按 1024×1024 截 `#c` 那一块，再缩成 512・192・180（apple-touch-icon）。换了图标，主屏幕上的要删掉重新添加才会变。
