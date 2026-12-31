# 我的 Shadowrocket 规则（自建版）

一套属于你自己的小火箭规则仓库：**每天自动跟着上游重建**，而「哪个域名走代理 / 直连 / 拒绝」由你说了算——用**快捷指令**在手机上随手加一个泛域名，一分钟后就生效，全程不用碰配置文件。

规则基线来自 [Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever)（黑名单 + 去广告），在此基础上叠加你自己的规则，优先级高于基线。

```
快捷指令 / 网页控制台 / Issue
            │  写入 source/manual_*.list
            ▼
   GitHub Actions（每天 08:05 或改动后自动跑）
            │  scripts/build.py：基线 + 你的规则
            ▼
   release 分支 / GitHub Pages（sr.conf、custom.conf）
            │  小火箭「配置」里下载一次，之后只需更新
            ▼
        iPhone 上的 Shadowrocket
```

## 特性

| 能力 | 说明 |
| --- | --- |
| 每日自动构建 | 北京时间每天 08:05 跟随上游基线重建，失败时用缓存兜底，不会发出残缺规则 |
| 三种改规则方式 | 快捷指令（手机随时）、网页控制台（批量整理）、直接编辑 `source/*.list` |
| 泛域名 / 精确域名 / 关键字 / 网段 / 正则 / UA | 一行一条，语法简单，见[列表语法](#列表语法) |
| 自定义优先 | 你的规则排在基线前面，同域名改策略立即生效；重复行自动去重 |
| 固定地址 | Pages 域名稳定，小火箭里加一次即可长期使用 |
| 单次提交发布 | 生成的规则只保留最新一份，仓库不会每天膨胀 |

## 30 秒上手

> 全部操作都可以在手机浏览器里完成。仓库必须是 **Public**（Pages 与 raw 地址才对所有人可用）。

1. **新建仓库**：GitHub → New repository → 名字随意（例如 `shadowrocket-rules`）→ Public → Create。
2. **上传文件**：把本项目的全部文件（含 `.github/`、`scripts/`、`source/`、`docs/`、`config/`）上传到仓库根目录。电脑上打开「Add file → Upload files」，把解压后的整个文件夹拖进去即可（会保留 `.github` 这类隐藏目录）。手机浏览器不支持选择整个文件夹，首次上传建议在电脑上完成。
3. **打开写权限**：`Settings → Actions → General → Workflow permissions` → 选 **Read and write permissions** → Save。
   （不打开这一项，构建无法把结果推到 `release` 分支。）
4. **跑一次构建**：`Actions` → 左侧「构建规则」→ `Run workflow` → 等 1 分钟左右，仓库会自动出现一个 `release` 分支。
5. **开启网页**：`Settings → Pages` → Source 选 **Deploy from a branch** → Branch 选 **release**，目录 **/ (root)** → Save。
   约 1 分钟后你的规则地址就绪：

```text
https://你的用户名.github.io/仓库名/sr.conf
```

6. **小火箭里使用**：Shadowrocket → 底部「配置」→ 右上角 `+` → 把上面的地址粘到 URL → 下载 → 选中这个配置。
   建议断开重连一次，确保规则生效。

## 规则地址

| 文件 | 地址 | 用途 |
| --- | --- | --- |
| `sr.conf` | `https://用户名.github.io/仓库名/sr.conf` | **完整配置**：上游基线 + 你的规则，直接在小火箭里用这个 |
| `custom.conf` | `https://用户名.github.io/仓库名/custom.conf` | 只有你的自定义规则，用来贴进别的配置 |
| `index.html` | `https://用户名.github.io/仓库名/` | 网页控制台 + 规则地址一览 |
| `meta.json` | `https://用户名.github.io/仓库名/meta.json` | 构建时间、各列表条数、冲突提示 |

`release` 分支里还有一份原始文件，raw 地址同样可用（适合不想开 Pages 的人）：

```text
https://raw.githubusercontent.com/用户名/仓库名/release/sr.conf
```

## 列表语法

三个文件分别对应三种策略，写法完全一样，只是「命中后干什么」不同：

| 文件 | 策略 | 命中后 |
| --- | --- | --- |
| `source/manual_proxy.list` | `Proxy` | 走代理 |
| `source/manual_direct.list` | `direct` | 直连 |
| `source/manual_reject.list` | `Reject` | 中断（去广告 / 拦截） |

每行一条，支持的写法：

| 你写的 | 生成的规则 | 含义 |
| --- | --- | --- |
| `google.com` | `DOMAIN-SUFFIX,google.com,策略` | **泛域名**：google.com 及其所有子域 |
| `*.google.com` | `DOMAIN-SUFFIX,google.com,策略` | 同上，两种写法等价 |
| `=mail.google.com` | `DOMAIN,mail.google.com,策略` | **精确**：只匹配这一个域名，不含子域 |
| `kw:doubleclick` | `DOMAIN-KEYWORD,doubleclick,策略` | 域名里含这个关键字就命中 |
| `ip:1.2.3.0/24` | `IP-CIDR,1.2.3.0/24,策略,no-resolve` | 网段（IPv6 自动用 `IP-CIDR6`） |
| `re:^https?://ad\.` | `URL-REGEX,...,策略` | 正则匹配完整 URL，慎用 |
| `ua:AdsBot` | `USER-AGENT,AdsBot*,策略` | 按 UA 匹配 |
| `# 注释` | — | 整行忽略，行尾 ` # 注释` 也可以 |

几条约定：

- 域名大小写不敏感，粘贴整条网址（`https://a.com/x?y=1`）会自动截成 `a.com`；
- 同一个域名同时出现在多个列表里时，按 **拒绝 > 直连 > 代理** 保留，构建日志会提示；
- 和基线完全相同的规则行会被去重（不会重复出现，效果一样）；
- 策略名在 `config/config.json` 里可以改（例如把 `Reject` 换成 `REJECT-DROP`）。

## 方式一：用快捷指令改规则（推荐）

手机上一句话搞定，不用打开网页。原理是：快捷指令往你自己的仓库**提交一个 Issue**，标题就是指令，GitHub Actions 负责改列表、重建配置、回帖并关闭 Issue。

### 第 1 步：申请一个只读该仓库的 Token

1. 打开 GitHub 网页版 → 头像 → `Settings`；
2. 最下面 `Developer settings` → `Personal access tokens` → `Fine-grained tokens` → `Generate new token`；
3. `Token name` 随便写（如 `sr-rules-shortcut`），`Expiration` 选 90 天或自定义；
4. `Repository access` 选 **Only select repositories** → 只勾你的规则仓库；
5. `Permissions → Repository permissions` 里：
   - **Issues: Read and write** —— 快捷指令必需；
   - `Contents: Read and write` —— 只有用网页控制台直接改文件才需要；
   - `Actions: Read and write` —— 只有用网页/手动触发「立即重建」才需要；
6. `Generate token`，把 `github_pat_...` 复制下来（**只显示这一次**，先粘到备忘录）。

> 这个 Token 只能动你这一个仓库的 Issue，泄露了影响也有限；一旦怀疑泄露，回到同一页面 `Revoke` 即可。

### 第 2 步：搭「规则指令」快捷指令（5 个动作）

打开「快捷指令」App → 右上角 `+` → 命名为「规则指令」→ 依次添加：

| # | 动作 | 怎么设置 |
| --- | --- | --- |
| 1 | **从菜单中选取** | 添加 7 个菜单项，文字分别是：`add proxy`、`add direct`、`add reject`、`del proxy`、`del direct`、`del reject`、`list` |
| 2 | **设定变量** | 变量名 `指令`，值选「菜单结果」 |
| 3 | **要求输入** | 类型：文本；提示写「域名，可一行多个」；打开「允许换行」 |
| 4 | **获取 URL 内容** | 见下方详细设置 |
| 5 | **显示通知** | 内容：「已提交，约 1 分钟后在小火箭里更新配置」 |

第 4 个动作展开后：

| 字段 | 值 |
| --- | --- |
| URL | `https://api.github.com/repos/你的用户名/你的仓库名/issues` |
| 方法 | `POST` |
| 头部 | 新增一条：`Authorization` = `Bearer github_pat_你的token` |
| 头部 | 新增一条：`Accept` = `application/vnd.github+json` |
| 请求体 | 选 **JSON**，加两个文本字段：`title` = 变量 `指令`，`body` = 「提供输入」 |

完成后可以直接在快捷指令里点 ▶ 试一条：菜单选 `add proxy`，输入 `example.com`，几秒后 GitHub 上会出现一个 Issue，被自动改列表、回帖、关闭，然后规则重建。

指令语法（标题就写这些）：

```text
add proxy a.com b.com     加入代理列表（a.com 含所有子域）
add direct *.qq.com       加入直连列表
add reject =ads.a.com     加入拒绝列表（= 只要这一个域名）
del proxy a.com           从代理列表删除
del reject *.ad.com       同上，按列表区分
list                      只查看当前三个列表，不修改
```

- 标题里可以一次写多个域名，用空格或逗号分隔；
- 想一次加很多，标题只写 `add proxy`，把域名一行一个写在**正文**里（第 3 步的输入会放进正文）；
- 也支持 `kw:关键字`、`ip:1.2.3.0/24`、`re:正则`、`ua:UA`。

### 第 3 步（可选）：从 Safari 分享直接加

1. 快捷指令详情页 → 打开「在共享表单中显示」→ 接收类型勾 `URL`、`文本`；
2. 把第 3 个动作「要求输入」删掉，`body` 改为「快捷指令输入」；
3. 以后在 Safari 里看到要处理的域名，点分享 → 运行「规则指令」→ 选 `add proxy` 即可。

### 第 4 步（可选）：每天自动跑

规则本身由 GitHub Actions 每天 08:05 自动构建，手机这边只需让它「到点刷新一下」：

1. 「快捷指令」App → 底部 `自动化` → `+` → `创建个人自动化` → `特定时间`；
2. 时间设为 **08:05**（构建需要一两分钟），重复选「每天」；
3. 操作选「打开 App」→ 选 Shadowrocket；
4. 关闭「运行前询问」→ 完成。

小火箭这边，配置页点进正在使用的规则 → `更新`（部分版本支持配置定时更新，能开就开）。这样每天的规则更新基本就是全自动的。

### 提交后没反应？对照排查

| 现象 | 原因 / 处理 |
| --- | --- |
| 快捷指令报 401 | Token 过期或复制不全；重新生成并替换 |
| 快捷指令报 404 | 用户名或仓库名写错，或 Token 没勾这个仓库 |
| 快捷指令报 403 | Token 没勾 `Issues: Read and write` |
| Issue 建好了但没人处理 | `Actions → 快捷指令指令` 看运行记录；工作流只响应**仓库所有者本人**提交的 Issue（安全限制） |
| 处理完了规则没变 | 构建需要 1 分钟左右；小火箭里要重新下载/更新配置 |

## 方式二：网页控制台

打开 `https://用户名.github.io/仓库名/`：

- 顶部是规则地址，点「复制」直接粘进小火箭；
- 「连接仓库」里填一次仓库名和 Token（需要 `Contents: Read and write`，想点「立即重建」还要 `Actions: Read and write`），Token 只存在本机浏览器；
- 三个标签页分别是代理 / 直连 / 拒绝，可以勾选批量删除、也可以一次粘贴多行新增，保存后自动触发重建；
- 不填 Token 也能看列表（公开仓库走 raw 地址），只是不能改。

建议在 Safari 里「分享 → 添加到主屏幕」，用起来和 App 差不多。

## 方式三：直接改文件（电脑上最省事）

1. 打开 `source/manual_proxy.list`（或 direct / reject），点铅笔图标编辑；
2. 一行一个域名，`Commit changes`；
3. 提交后自动触发构建，1 分钟左右生效。

也可以用 GitHub 手机网页开 Issue：新建 Issue 时选「规则指令」模板，标题已经预填好 `add proxy `，把它改成 `add reject *.ad.com` 之类提交即可，效果和快捷指令完全一样。

## 自动化细节

| 项目 | 说明 |
| --- | --- |
| 定时构建 | `.github/workflows/build.yml`，`cron: "5 0 * * *"`（UTC）= 北京时间 08:05 |
| 改动触发 | 修改 `source/`、`config/`、`scripts/`、`docs/` 后自动构建 |
| 手动触发 | Actions → 构建规则 → Run workflow |
| 指令触发 | `.github/workflows/commands.yml` 处理 Issue，改完列表后自动调用一次构建 |
| 发布方式 | 生成的 `dist/` 被强制推送到 `release` 分支（每次一个提交，不累积历史） |
| 上游兜底 | 拉取基线失败时用 Actions 缓存里的上一份，避免发出空规则 |

### 换一种基线

`config/config.json` 里的 `base_url` 决定「你的规则叠加在什么之上」。把地址换成下面任意一个即可（都在上游 `release` 分支里）：

| 基线 | 地址结尾 |
| --- | --- |
| 黑名单 + 去广告（默认，被墙的走代理，其余直连） | `sr_top500_banlist_ad.conf` |
| 白名单 + 去广告（只有部分境外站直连，其余走代理） | `sr_top500_whitelist_ad.conf` |
| 国内外划分 + 去广告 | `sr_cnip_ad.conf` |
| 全局直连 + 去广告（只当去广告工具用） | `sr_direct_banad.conf` |
| 全局代理 + 去广告 | `sr_proxy_banad.conf` |
| 回国规则 + 去广告（人在海外，国内站走代理） | `sr_backcn_ad.conf` |
| 仅去广告（不含任何代理/直连判断） | `sr_ad_only.conf` |

例如要用白名单：

```json
"base_url": "https://raw.githubusercontent.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/release/sr_top500_whitelist_ad.conf"
```

同时在表格里更新 `base_name`，构建横幅里显示的就是新名字。

### 本地构建（可选）

需要 Python 3.10+：

```bash
python3 scripts/build.py                     # 生成 dist/sr.conf、dist/custom.conf、dist/meta.json
python3 scripts/command.py --title "add proxy a.com" --dry-run   # 预演一条指令，不写文件
python3 scripts/command.py --title "list"    # 查看三个列表
```

`dist/` 与 `cache/` 都在 `.gitignore` 里，不会被提交。

## 目录结构

```text
.
├── .github/
│   ├── workflows/
│   │   ├── build.yml            # 定时 / 推送 / 手动 构建，发布到 release 分支
│   │   └── commands.yml         # 处理 Issue 里的规则指令
│   └── ISSUE_TEMPLATE/
│       └── rule-command.yml     # 手机上开 Issue 的模板，标题自带 add proxy
├── config/
│   └── config.json              # 仓库名、基线地址、策略名
├── source/
│   ├── manual_proxy.list        # 你的代理规则
│   ├── manual_direct.list       # 你的直连规则
│   └── manual_reject.list       # 你的拒绝规则
├── scripts/
│   ├── ruleslib.py              # 列表解析 / 规则生成（build 与 command 共用）
│   ├── build.py                 # 合成 sr.conf + custom.conf + meta.json + index.html
│   └── command.py               # 把「一句话指令」翻译成列表改动
├── docs/
│   └── index.html               # 网页控制台，构建时复制到 release 根目录
├── LICENSE                      # CC BY-SA 4.0（与上游一致）
└── README.md
```

## 常见问题

**规则文件上千行，会影响速度吗？**
不会。小火箭加载配置时会把规则编译成搜索树并做缓存，不是逐行匹配；几万行和几十行的开销在同一量级。

**改完规则，手机上没变化？**
先看 `Actions` 里「构建规则」是否成功，再在小火箭里进入配置 → 点当前规则 → `更新`；必要时断开重连一次。iOS 对小火箭配置有缓存，必要时删掉配置重新下载。

**Pages 打开是 404？**
确认三件事：仓库是 Public；Pages 的 Source 选的是 `release` 分支的 `/ (root)`；第一次构建已经跑完（`release` 分支存在）。

**Actions 报 `remote: Permission to ... denied`？**
`Settings → Actions → General → Workflow permissions` 没设成 **Read and write**。

**视频广告没去掉？**
去广告靠域名/URL 匹配，视频广告常和正片同域名下发，属于这类方案的固有局限，不能保证 100%。

**google.cn 跳转异常 / 某些站点打不开？**
在小火箭里点配置旁 `ⓘ` → 关闭再开启 HTTPS 解密；或把相关域名加进 `source/manual_direct.list` 试一次。

**我想加几十条规则，一条条发指令太慢？**
电脑上直接编辑 `source/manual_reject.list` 最省事；手机上用网页控制台的多行输入也行。

## 致谢

- [Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever)：本项目的基线，每日构建思路也来自这里；
- [h2y/Shadowrocket-ADBlock-Rules](https://github.com/h2y/Shadowrocket-ADBlock-Rules)：这一系列规则最早的源头；
- 上游引用的数据源：[gfwlist](https://github.com/gfwlist/gfwlist)、[Loyalsoldier/cn-blocked-domain](https://github.com/Loyalsoldier/cn-blocked-domain)、[EasyList](https://adblockplus.org/)、[乘风规则](https://github.com/xinggsf/Adblock-Plus-Rule)、[blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)。

## 许可与免责声明

规则内容以 **CC BY-SA 4.0** 发布（与上游一致），详见 [LICENSE](LICENSE)。

本仓库只提供纯文本规则，不含任何代理服务或节点；规则仅供学习、研究与日常上网使用，使用前请自行确认符合你所在地区适用的法律法规。
# 我的 Shadowrocket 规则（自建版）

一套属于你自己的小火箭规则仓库：**每天自动跟着上游重建**，而「哪个域名走代理 / 直连 / 拒绝」由你说了算——用**快捷指令**在手机上随手加一个泛域名，一分钟后就生效，全程不用碰配置文件。

规则基线来自 [Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever)（黑名单 + 去广告），在此基础上叠加你自己的规则，优先级高于基线。

```
快捷指令 / 网页控制台 / Issue
            │  写入 source/manual_*.list
            ▼
   GitHub Actions（每天 08:05 或改动后自动跑）
            │  scripts/build.py：基线 + 你的规则
            ▼
   release 分支 / GitHub Pages（sr.conf、custom.conf）
            │  小火箭「配置」里下载一次，之后只需更新
            ▼
        iPhone 上的 Shadowrocket
```

## 特性

| 能力 | 说明 |
| --- | --- |
| 每日自动构建 | 北京时间每天 08:05 跟随上游基线重建，失败时用缓存兜底，不会发出残缺规则 |
| 三种改规则方式 | 快捷指令（手机随时）、网页控制台（批量整理）、直接编辑 `source/*.list` |
| 泛域名 / 精确域名 / 关键字 / 网段 / 正则 / UA | 一行一条，语法简单，见[列表语法](#列表语法) |
| 自定义优先 | 你的规则排在基线前面，同域名改策略立即生效；重复行自动去重 |
| 固定地址 | Pages 域名稳定，小火箭里加一次即可长期使用 |
| 单次提交发布 | 生成的规则只保留最新一份，仓库不会每天膨胀 |

## 30 秒上手

> 全部操作都可以在手机浏览器里完成。仓库必须是 **Public**（Pages 与 raw 地址才对所有人可用）。

1. **新建仓库**：GitHub → New repository → 名字随意（例如 `shadowrocket-rules`）→ Public → Create。
2. **上传文件**：把本项目的全部文件（含 `.github/`、`scripts/`、`source/`、`docs/`、`config/`）上传到仓库根目录。电脑上打开「Add file → Upload files」，把解压后的整个文件夹拖进去即可（会保留 `.github` 这类隐藏目录）。手机浏览器不支持选择整个文件夹，首次上传建议在电脑上完成。
3. **打开写权限**：`Settings → Actions → General → Workflow permissions` → 选 **Read and write permissions** → Save。
   （不打开这一项，构建无法把结果推到 `release` 分支。）
4. **跑一次构建**：`Actions` → 左侧「构建规则」→ `Run workflow` → 等 1 分钟左右，仓库会自动出现一个 `release` 分支。
5. **开启网页**：`Settings → Pages` → Source 选 **Deploy from a branch** → Branch 选 **release**，目录 **/ (root)** → Save。
   约 1 分钟后你的规则地址就绪：

```text
https://你的用户名.github.io/仓库名/sr.conf
```

6. **小火箭里使用**：Shadowrocket → 底部「配置」→ 右上角 `+` → 把上面的地址粘到 URL → 下载 → 选中这个配置。
   建议断开重连一次，确保规则生效。

## 规则地址

| 文件 | 地址 | 用途 |
| --- | --- | --- |
| `sr.conf` | `https://用户名.github.io/仓库名/sr.conf` | **完整配置**：上游基线 + 你的规则，直接在小火箭里用这个 |
| `custom.conf` | `https://用户名.github.io/仓库名/custom.conf` | 只有你的自定义规则，用来贴进别的配置 |
| `index.html` | `https://用户名.github.io/仓库名/` | 网页控制台 + 规则地址一览 |
| `meta.json` | `https://用户名.github.io/仓库名/meta.json` | 构建时间、各列表条数、冲突提示 |

`release` 分支里还有一份原始文件，raw 地址同样可用（适合不想开 Pages 的人）：

```text
https://raw.githubusercontent.com/用户名/仓库名/release/sr.conf
```

## 列表语法

三个文件分别对应三种策略，写法完全一样，只是「命中后干什么」不同：

| 文件 | 策略 | 命中后 |
| --- | --- | --- |
| `source/manual_proxy.list` | `Proxy` | 走代理 |
| `source/manual_direct.list` | `direct` | 直连 |
| `source/manual_reject.list` | `Reject` | 中断（去广告 / 拦截） |

每行一条，支持的写法：

| 你写的 | 生成的规则 | 含义 |
| --- | --- | --- |
| `google.com` | `DOMAIN-SUFFIX,google.com,策略` | **泛域名**：google.com 及其所有子域 |
| `*.google.com` | `DOMAIN-SUFFIX,google.com,策略` | 同上，两种写法等价 |
| `=mail.google.com` | `DOMAIN,mail.google.com,策略` | **精确**：只匹配这一个域名，不含子域 |
| `kw:doubleclick` | `DOMAIN-KEYWORD,doubleclick,策略` | 域名里含这个关键字就命中 |
| `ip:1.2.3.0/24` | `IP-CIDR,1.2.3.0/24,策略,no-resolve` | 网段（IPv6 自动用 `IP-CIDR6`） |
| `re:^https?://ad\.` | `URL-REGEX,...,策略` | 正则匹配完整 URL，慎用 |
| `ua:AdsBot` | `USER-AGENT,AdsBot*,策略` | 按 UA 匹配 |
| `# 注释` | — | 整行忽略，行尾 ` # 注释` 也可以 |

几条约定：

- 域名大小写不敏感，粘贴整条网址（`https://a.com/x?y=1`）会自动截成 `a.com`；
- 同一个域名同时出现在多个列表里时，按 **拒绝 > 直连 > 代理** 保留，构建日志会提示；
- 和基线完全相同的规则行会被去重（不会重复出现，效果一样）；
- 策略名在 `config/config.json` 里可以改（例如把 `Reject` 换成 `REJECT-DROP`）。

## 方式一：用快捷指令改规则（推荐）

手机上一句话搞定，不用打开网页。原理是：快捷指令往你自己的仓库**提交一个 Issue**，标题就是指令，GitHub Actions 负责改列表、重建配置、回帖并关闭 Issue。

### 第 1 步：申请一个只读该仓库的 Token

1. 打开 GitHub 网页版 → 头像 → `Settings`；
2. 最下面 `Developer settings` → `Personal access tokens` → `Fine-grained tokens` → `Generate new token`；
3. `Token name` 随便写（如 `sr-rules-shortcut`），`Expiration` 选 90 天或自定义；
4. `Repository access` 选 **Only select repositories** → 只勾你的规则仓库；
5. `Permissions → Repository permissions` 里：
   - **Issues: Read and write** —— 快捷指令必需；
   - `Contents: Read and write` —— 只有用网页控制台直接改文件才需要；
   - `Actions: Read and write` —— 只有用网页/手动触发「立即重建」才需要；
6. `Generate token`，把 `github_pat_...` 复制下来（**只显示这一次**，先粘到备忘录）。

> 这个 Token 只能动你这一个仓库的 Issue，泄露了影响也有限；一旦怀疑泄露，回到同一页面 `Revoke` 即可。

### 第 2 步：搭「规则指令」快捷指令（5 个动作）

打开「快捷指令」App → 右上角 `+` → 命名为「规则指令」→ 依次添加：

| # | 动作 | 怎么设置 |
| --- | --- | --- |
| 1 | **从菜单中选取** | 添加 7 个菜单项，文字分别是：`add proxy`、`add direct`、`add reject`、`del proxy`、`del direct`、`del reject`、`list` |
| 2 | **设定变量** | 变量名 `指令`，值选「菜单结果」 |
| 3 | **要求输入** | 类型：文本；提示写「域名，可一行多个」；打开「允许换行」 |
| 4 | **获取 URL 内容** | 见下方详细设置 |
| 5 | **显示通知** | 内容：「已提交，约 1 分钟后在小火箭里更新配置」 |

第 4 个动作展开后：

| 字段 | 值 |
| --- | --- |
| URL | `https://api.github.com/repos/你的用户名/你的仓库名/issues` |
| 方法 | `POST` |
| 头部 | 新增一条：`Authorization` = `Bearer github_pat_你的token` |
| 头部 | 新增一条：`Accept` = `application/vnd.github+json` |
| 请求体 | 选 **JSON**，加两个文本字段：`title` = 变量 `指令`，`body` = 「提供输入」 |

完成后可以直接在快捷指令里点 ▶ 试一条：菜单选 `add proxy`，输入 `example.com`，几秒后 GitHub 上会出现一个 Issue，被自动改列表、回帖、关闭，然后规则重建。

指令语法（标题就写这些）：

```text
add proxy a.com b.com     加入代理列表（a.com 含所有子域）
add direct *.qq.com       加入直连列表
add reject =ads.a.com     加入拒绝列表（= 只要这一个域名）
del proxy a.com           从代理列表删除
del reject *.ad.com       同上，按列表区分
list                      只查看当前三个列表，不修改
```

- 标题里可以一次写多个域名，用空格或逗号分隔；
- 想一次加很多，标题只写 `add proxy`，把域名一行一个写在**正文**里（第 3 步的输入会放进正文）；
- 也支持 `kw:关键字`、`ip:1.2.3.0/24`、`re:正则`、`ua:UA`。

### 第 3 步（可选）：从 Safari 分享直接加

1. 快捷指令详情页 → 打开「在共享表单中显示」→ 接收类型勾 `URL`、`文本`；
2. 把第 3 个动作「要求输入」删掉，`body` 改为「快捷指令输入」；
3. 以后在 Safari 里看到要处理的域名，点分享 → 运行「规则指令」→ 选 `add proxy` 即可。

### 第 4 步（可选）：每天自动跑

规则本身由 GitHub Actions 每天 08:05 自动构建，手机这边只需让它「到点刷新一下」：

1. 「快捷指令」App → 底部 `自动化` → `+` → `创建个人自动化` → `特定时间`；
2. 时间设为 **08:05**（构建需要一两分钟），重复选「每天」；
3. 操作选「打开 App」→ 选 Shadowrocket；
4. 关闭「运行前询问」→ 完成。

小火箭这边，配置页点进正在使用的规则 → `更新`（部分版本支持配置定时更新，能开就开）。这样每天的规则更新基本就是全自动的。

### 提交后没反应？对照排查

| 现象 | 原因 / 处理 |
| --- | --- |
| 快捷指令报 401 | Token 过期或复制不全；重新生成并替换 |
| 快捷指令报 404 | 用户名或仓库名写错，或 Token 没勾这个仓库 |
| 快捷指令报 403 | Token 没勾 `Issues: Read and write` |
| Issue 建好了但没人处理 | `Actions → 快捷指令指令` 看运行记录；工作流只响应**仓库所有者本人**提交的 Issue（安全限制） |
| 处理完了规则没变 | 构建需要 1 分钟左右；小火箭里要重新下载/更新配置 |

## 方式二：网页控制台

打开 `https://用户名.github.io/仓库名/`：

- 顶部是规则地址，点「复制」直接粘进小火箭；
- 「连接仓库」里填一次仓库名和 Token（需要 `Contents: Read and write`，想点「立即重建」还要 `Actions: Read and write`），Token 只存在本机浏览器；
- 三个标签页分别是代理 / 直连 / 拒绝，可以勾选批量删除、也可以一次粘贴多行新增，保存后自动触发重建；
- 不填 Token 也能看列表（公开仓库走 raw 地址），只是不能改。

建议在 Safari 里「分享 → 添加到主屏幕」，用起来和 App 差不多。

## 方式三：直接改文件（电脑上最省事）

1. 打开 `source/manual_proxy.list`（或 direct / reject），点铅笔图标编辑；
2. 一行一个域名，`Commit changes`；
3. 提交后自动触发构建，1 分钟左右生效。

也可以用 GitHub 手机网页开 Issue：新建 Issue 时选「规则指令」模板，标题已经预填好 `add proxy `，把它改成 `add reject *.ad.com` 之类提交即可，效果和快捷指令完全一样。

## 自动化细节

| 项目 | 说明 |
| --- | --- |
| 定时构建 | `.github/workflows/build.yml`，`cron: "5 0 * * *"`（UTC）= 北京时间 08:05 |
| 改动触发 | 修改 `source/`、`config/`、`scripts/`、`docs/` 后自动构建 |
| 手动触发 | Actions → 构建规则 → Run workflow |
| 指令触发 | `.github/workflows/commands.yml` 处理 Issue，改完列表后自动调用一次构建 |
| 发布方式 | 生成的 `dist/` 被强制推送到 `release` 分支（每次一个提交，不累积历史） |
| 上游兜底 | 拉取基线失败时用 Actions 缓存里的上一份，避免发出空规则 |

### 换一种基线

`config/config.json` 里的 `base_url` 决定「你的规则叠加在什么之上」。把地址换成下面任意一个即可（都在上游 `release` 分支里）：

| 基线 | 地址结尾 |
| --- | --- |
| 黑名单 + 去广告（默认，被墙的走代理，其余直连） | `sr_top500_banlist_ad.conf` |
| 白名单 + 去广告（只有部分境外站直连，其余走代理） | `sr_top500_whitelist_ad.conf` |
| 国内外划分 + 去广告 | `sr_cnip_ad.conf` |
| 全局直连 + 去广告（只当去广告工具用） | `sr_direct_banad.conf` |
| 全局代理 + 去广告 | `sr_proxy_banad.conf` |
| 回国规则 + 去广告（人在海外，国内站走代理） | `sr_backcn_ad.conf` |
| 仅去广告（不含任何代理/直连判断） | `sr_ad_only.conf` |

例如要用白名单：

```json
"base_url": "https://raw.githubusercontent.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/release/sr_top500_whitelist_ad.conf"
```

同时在表格里更新 `base_name`，构建横幅里显示的就是新名字。

### 本地构建（可选）

需要 Python 3.10+：

```bash
python3 scripts/build.py                     # 生成 dist/sr.conf、dist/custom.conf、dist/meta.json
python3 scripts/command.py --title "add proxy a.com" --dry-run   # 预演一条指令，不写文件
python3 scripts/command.py --title "list"    # 查看三个列表
```

`dist/` 与 `cache/` 都在 `.gitignore` 里，不会被提交。

## 目录结构

```text
.
├── .github/
│   ├── workflows/
│   │   ├── build.yml            # 定时 / 推送 / 手动 构建，发布到 release 分支
│   │   └── commands.yml         # 处理 Issue 里的规则指令
│   └── ISSUE_TEMPLATE/
│       └── rule-command.yml     # 手机上开 Issue 的模板，标题自带 add proxy
├── config/
│   └── config.json              # 仓库名、基线地址、策略名
├── source/
│   ├── manual_proxy.list        # 你的代理规则
│   ├── manual_direct.list       # 你的直连规则
│   └── manual_reject.list       # 你的拒绝规则
├── scripts/
│   ├── ruleslib.py              # 列表解析 / 规则生成（build 与 command 共用）
│   ├── build.py                 # 合成 sr.conf + custom.conf + meta.json + index.html
│   └── command.py               # 把「一句话指令」翻译成列表改动
├── docs/
│   └── index.html               # 网页控制台，构建时复制到 release 根目录
├── LICENSE                      # CC BY-SA 4.0（与上游一致）
└── README.md
```

## 常见问题

**规则文件上千行，会影响速度吗？**
不会。小火箭加载配置时会把规则编译成搜索树并做缓存，不是逐行匹配；几万行和几十行的开销在同一量级。

**改完规则，手机上没变化？**
先看 `Actions` 里「构建规则」是否成功，再在小火箭里进入配置 → 点当前规则 → `更新`；必要时断开重连一次。iOS 对小火箭配置有缓存，必要时删掉配置重新下载。

**Pages 打开是 404？**
确认三件事：仓库是 Public；Pages 的 Source 选的是 `release` 分支的 `/ (root)`；第一次构建已经跑完（`release` 分支存在）。

**Actions 报 `remote: Permission to ... denied`？**
`Settings → Actions → General → Workflow permissions` 没设成 **Read and write**。

**视频广告没去掉？**
去广告靠域名/URL 匹配，视频广告常和正片同域名下发，属于这类方案的固有局限，不能保证 100%。

**google.cn 跳转异常 / 某些站点打不开？**
在小火箭里点配置旁 `ⓘ` → 关闭再开启 HTTPS 解密；或把相关域名加进 `source/manual_direct.list` 试一次。

**我想加几十条规则，一条条发指令太慢？**
电脑上直接编辑 `source/manual_reject.list` 最省事；手机上用网页控制台的多行输入也行。

## 致谢

- [Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever)：本项目的基线，每日构建思路也来自这里；
- [h2y/Shadowrocket-ADBlock-Rules](https://github.com/h2y/Shadowrocket-ADBlock-Rules)：这一系列规则最早的源头；
- 上游引用的数据源：[gfwlist](https://github.com/gfwlist/gfwlist)、[Loyalsoldier/cn-blocked-domain](https://github.com/Loyalsoldier/cn-blocked-domain)、[EasyList](https://adblockplus.org/)、[乘风规则](https://github.com/xinggsf/Adblock-Plus-Rule)、[blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)。

## 许可与免责声明

规则内容以 **CC BY-SA 4.0** 发布（与上游一致），详见 [LICENSE](LICENSE)。

本仓库只提供纯文本规则，不含任何代理服务或节点；规则仅供学习、研究与日常上网使用，使用前请自行确认符合你所在地区适用的法律法规。
# 我的 Shadowrocket 规则（自建版）

一套属于你自己的小火箭规则仓库：**每天自动跟着上游重建**，而「哪个域名走代理 / 直连 / 拒绝」由你说了算——用**快捷指令**在手机上随手加一个泛域名，一分钟后就生效，全程不用碰配置文件。

规则基线来自 [Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever)（黑名单 + 去广告），在此基础上叠加你自己的规则，优先级高于基线。

```
快捷指令 / 网页控制台 / Issue
            │  写入 source/manual_*.list
            ▼
   GitHub Actions（每天 08:00 或改动后自动跑）
            │  scripts/build.py：基线 + 你的规则
            ▼
   release 分支 / GitHub Pages（sr.conf、custom.conf）
            │  小火箭「配置」里下载一次，之后只需更新
            ▼
        iPhone 上的 Shadowrocket
```

## 特性

| 能力 | 说明 |
| --- | --- |
| 每日自动构建 | 北京时间每天 08:00 跟随上游基线重建，失败时用缓存兜底，不会发出残缺规则 |
| 三种改规则方式 | 快捷指令（手机随时）、网页控制台（批量整理）、直接编辑 `source/*.list` |
| 泛域名 / 精确域名 / 关键字 / 网段 / 正则 / UA | 一行一条，语法简单，见[列表语法](#列表语法) |
| 自定义优先 | 你的规则排在基线前面，同域名改策略立即生效；重复行自动去重 |
| 固定地址 | Pages 域名稳定，小火箭里加一次即可长期使用 |
| 单次提交发布 | 生成的规则只保留最新一份，仓库不会每天膨胀 |

## 30 秒上手

> 全部操作都可以在手机浏览器里完成。仓库必须是 **Public**（Pages 与 raw 地址才对所有人可用）。

1. **新建仓库**：GitHub → New repository → 名字随意（例如 `shadowrocket-rules`）→ Public → Create。
2. **上传文件**：把本项目的全部文件（含 `.github/`、`scripts/`、`source/`、`docs/`、`config/`）上传到仓库根目录。电脑上打开「Add file → Upload files」，把解压后的整个文件夹拖进去即可（会保留 `.github` 这类隐藏目录）。手机浏览器不支持选择整个文件夹，首次上传建议在电脑上完成。
3. **打开写权限**：`Settings → Actions → General → Workflow permissions` → 选 **Read and write permissions** → Save。
   （不打开这一项，构建无法把结果推到 `release` 分支。）
4. **跑一次构建**：`Actions` → 左侧「构建规则」→ `Run workflow` → 等 1 分钟左右，仓库会自动出现一个 `release` 分支。
5. **开启网页**：`Settings → Pages` → Source 选 **Deploy from a branch** → Branch 选 **release**，目录 **/ (root)** → Save。
   约 1 分钟后你的规则地址就绪：

```text
https://你的用户名.github.io/仓库名/sr.conf
```

6. **小火箭里使用**：Shadowrocket → 底部「配置」→ 右上角 `+` → 把上面的地址粘到 URL → 下载 → 选中这个配置。
   建议断开重连一次，确保规则生效。

## 规则地址

| 文件 | 地址 | 用途 |
| --- | --- | --- |
| `sr.conf` | `https://用户名.github.io/仓库名/sr.conf` | **完整配置**：上游基线 + 你的规则，直接在小火箭里用这个 |
| `custom.conf` | `https://用户名.github.io/仓库名/custom.conf` | 只有你的自定义规则，用来贴进别的配置 |
| `index.html` | `https://用户名.github.io/仓库名/` | 网页控制台 + 规则地址一览 |
| `meta.json` | `https://用户名.github.io/仓库名/meta.json` | 构建时间、各列表条数、冲突提示 |

`release` 分支里还有一份原始文件，raw 地址同样可用（适合不想开 Pages 的人）：

```text
https://raw.githubusercontent.com/用户名/仓库名/release/sr.conf
```

## 列表语法

三个文件分别对应三种策略，写法完全一样，只是「命中后干什么」不同：

| 文件 | 策略 | 命中后 |
| --- | --- | --- |
| `source/manual_proxy.list` | `Proxy` | 走代理 |
| `source/manual_direct.list` | `direct` | 直连 |
| `source/manual_reject.list` | `Reject` | 中断（去广告 / 拦截） |

每行一条，支持的写法：

| 你写的 | 生成的规则 | 含义 |
| --- | --- | --- |
| `google.com` | `DOMAIN-SUFFIX,google.com,策略` | **泛域名**：google.com 及其所有子域 |
| `*.google.com` | `DOMAIN-SUFFIX,google.com,策略` | 同上，两种写法等价 |
| `=mail.google.com` | `DOMAIN,mail.google.com,策略` | **精确**：只匹配这一个域名，不含子域 |
| `kw:doubleclick` | `DOMAIN-KEYWORD,doubleclick,策略` | 域名里含这个关键字就命中 |
| `ip:1.2.3.0/24` | `IP-CIDR,1.2.3.0/24,策略,no-resolve` | 网段（IPv6 自动用 `IP-CIDR6`） |
| `re:^https?://ad\.` | `URL-REGEX,...,策略` | 正则匹配完整 URL，慎用 |
| `ua:AdsBot` | `USER-AGENT,AdsBot*,策略` | 按 UA 匹配 |
| `# 注释` | — | 整行忽略，行尾 ` # 注释` 也可以 |

几条约定：

- 域名大小写不敏感，粘贴整条网址（`https://a.com/x?y=1`）会自动截成 `a.com`；
- 同一个域名同时出现在多个列表里时，按 **拒绝 > 直连 > 代理** 保留，构建日志会提示；
- 和基线完全相同的规则行会被去重（不会重复出现，效果一样）；
- 策略名在 `config/config.json` 里可以改（例如把 `Reject` 换成 `REJECT-DROP`）。

## 方式一：用快捷指令改规则（推荐）

手机上一句话搞定，不用打开网页。原理是：快捷指令往你自己的仓库**提交一个 Issue**，标题就是指令，GitHub Actions 负责改列表、重建配置、回帖并关闭 Issue。

### 第 1 步：申请一个只读该仓库的 Token

1. 打开 GitHub 网页版 → 头像 → `Settings`；
2. 最下面 `Developer settings` → `Personal access tokens` → `Fine-grained tokens` → `Generate new token`；
3. `Token name` 随便写（如 `sr-rules-shortcut`），`Expiration` 选 90 天或自定义；
4. `Repository access` 选 **Only select repositories** → 只勾你的规则仓库；
5. `Permissions → Repository permissions` 里：
   - **Issues: Read and write** —— 快捷指令必需；
   - `Contents: Read and write` —— 只有用网页控制台直接改文件才需要；
   - `Actions: Read and write` —— 只有用网页/手动触发「立即重建」才需要；
6. `Generate token`，把 `github_pat_...` 复制下来（**只显示这一次**，先粘到备忘录）。

> 这个 Token 只能动你这一个仓库的 Issue，泄露了影响也有限；一旦怀疑泄露，回到同一页面 `Revoke` 即可。

### 第 2 步：搭「规则指令」快捷指令（5 个动作）

打开「快捷指令」App → 右上角 `+` → 命名为「规则指令」→ 依次添加：

| # | 动作 | 怎么设置 |
| --- | --- | --- |
| 1 | **从菜单中选取** | 添加 7 个菜单项，文字分别是：`add proxy`、`add direct`、`add reject`、`del proxy`、`del direct`、`del reject`、`list` |
| 2 | **设定变量** | 变量名 `指令`，值选「菜单结果」 |
| 3 | **要求输入** | 类型：文本；提示写「域名，可一行多个」；打开「允许换行」 |
| 4 | **获取 URL 内容** | 见下方详细设置 |
| 5 | **显示通知** | 内容：「已提交，约 1 分钟后在小火箭里更新配置」 |

第 4 个动作展开后：

| 字段 | 值 |
| --- | --- |
| URL | `https://api.github.com/repos/你的用户名/你的仓库名/issues` |
| 方法 | `POST` |
| 头部 | 新增一条：`Authorization` = `Bearer github_pat_你的token` |
| 头部 | 新增一条：`Accept` = `application/vnd.github+json` |
| 请求体 | 选 **JSON**，加两个文本字段：`title` = 变量 `指令`，`body` = 「提供输入」 |

完成后可以直接在快捷指令里点 ▶ 试一条：菜单选 `add proxy`，输入 `example.com`，几秒后 GitHub 上会出现一个 Issue，被自动改列表、回帖、关闭，然后规则重建。

指令语法（标题就写这些）：

```text
add proxy a.com b.com     加入代理列表（a.com 含所有子域）
add direct *.qq.com       加入直连列表
add reject =ads.a.com     加入拒绝列表（= 只要这一个域名）
del proxy a.com           从代理列表删除
del reject *.ad.com       同上，按列表区分
list                      只查看当前三个列表，不修改
```

- 标题里可以一次写多个域名，用空格或逗号分隔；
- 想一次加很多，标题只写 `add proxy`，把域名一行一个写在**正文**里（第 3 步的输入会放进正文）；
- 也支持 `kw:关键字`、`ip:1.2.3.0/24`、`re:正则`、`ua:UA`。

### 第 3 步（可选）：从 Safari 分享直接加

1. 快捷指令详情页 → 打开「在共享表单中显示」→ 接收类型勾 `URL`、`文本`；
2. 把第 3 个动作「要求输入」删掉，`body` 改为「快捷指令输入」；
3. 以后在 Safari 里看到要处理的域名，点分享 → 运行「规则指令」→ 选 `add proxy` 即可。

### 第 4 步（可选）：每天自动跑

规则本身由 GitHub Actions 每天 08:00 自动构建，手机这边只需让它「到点刷新一下」：

1. 「快捷指令」App → 底部 `自动化` → `+` → `创建个人自动化` → `特定时间`；
2. 时间设为 **08:05**（构建需要一两分钟），重复选「每天」；
3. 操作选「打开 App」→ 选 Shadowrocket；
4. 关闭「运行前询问」→ 完成。

小火箭这边，配置页点进正在使用的规则 → `更新`（部分版本支持配置定时更新，能开就开）。这样每天的规则更新基本就是全自动的。

### 提交后没反应？对照排查

| 现象 | 原因 / 处理 |
| --- | --- |
| 快捷指令报 401 | Token 过期或复制不全；重新生成并替换 |
| 快捷指令报 404 | 用户名或仓库名写错，或 Token 没勾这个仓库 |
| 快捷指令报 403 | Token 没勾 `Issues: Read and write` |
| Issue 建好了但没人处理 | `Actions → 快捷指令指令` 看运行记录；工作流只响应**仓库所有者本人**提交的 Issue（安全限制） |
| 处理完了规则没变 | 构建需要 1 分钟左右；小火箭里要重新下载/更新配置 |

## 方式二：网页控制台

打开 `https://用户名.github.io/仓库名/`：

- 顶部是规则地址，点「复制」直接粘进小火箭；
- 「连接仓库」里填一次仓库名和 Token（需要 `Contents: Read and write`，想点「立即重建」还要 `Actions: Read and write`），Token 只存在本机浏览器；
- 三个标签页分别是代理 / 直连 / 拒绝，可以勾选批量删除、也可以一次粘贴多行新增，保存后自动触发重建；
- 不填 Token 也能看列表（公开仓库走 raw 地址），只是不能改。

建议在 Safari 里「分享 → 添加到主屏幕」，用起来和 App 差不多。

## 方式三：直接改文件（电脑上最省事）

1. 打开 `source/manual_proxy.list`（或 direct / reject），点铅笔图标编辑；
2. 一行一个域名，`Commit changes`；
3. 提交后自动触发构建，1 分钟左右生效。

也可以用 GitHub 手机网页开 Issue：新建 Issue 时选「规则指令」模板，标题已经预填好 `add proxy `，把它改成 `add reject *.ad.com` 之类提交即可，效果和快捷指令完全一样。

## 自动化细节

| 项目 | 说明 |
| --- | --- |
| 定时构建 | `.github/workflows/build.yml`，`cron: "0 0 * * *"`（UTC）= 北京时间 08:00 |
| 改动触发 | 修改 `source/`、`config/`、`scripts/`、`docs/` 后自动构建 |
| 手动触发 | Actions → 构建规则 → Run workflow |
| 指令触发 | `.github/workflows/commands.yml` 处理 Issue，改完列表后自动调用一次构建 |
| 发布方式 | 生成的 `dist/` 被强制推送到 `release` 分支（每次一个提交，不累积历史） |
| 上游兜底 | 拉取基线失败时用 Actions 缓存里的上一份，避免发出空规则 |

### 换一种基线

`config/config.json` 里的 `base_url` 决定「你的规则叠加在什么之上」。把地址换成下面任意一个即可（都在上游 `release` 分支里）：

| 基线 | 地址结尾 |
| --- | --- |
| 黑名单 + 去广告（默认，被墙的走代理，其余直连） | `sr_top500_banlist_ad.conf` |
| 白名单 + 去广告（只有部分境外站直连，其余走代理） | `sr_top500_whitelist_ad.conf` |
| 国内外划分 + 去广告 | `sr_cnip_ad.conf` |
| 全局直连 + 去广告（只当去广告工具用） | `sr_direct_banad.conf` |
| 全局代理 + 去广告 | `sr_proxy_banad.conf` |
| 回国规则 + 去广告（人在海外，国内站走代理） | `sr_backcn_ad.conf` |
| 仅去广告（不含任何代理/直连判断） | `sr_ad_only.conf` |

例如要用白名单：

```json
"base_url": "https://raw.githubusercontent.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/release/sr_top500_whitelist_ad.conf"
```

同时在表格里更新 `base_name`，构建横幅里显示的就是新名字。

### 本地构建（可选）

需要 Python 3.10+：

```bash
python3 scripts/build.py                     # 生成 dist/sr.conf、dist/custom.conf、dist/meta.json
python3 scripts/command.py --title "add proxy a.com" --dry-run   # 预演一条指令，不写文件
python3 scripts/command.py --title "list"    # 查看三个列表
```

`dist/` 与 `cache/` 都在 `.gitignore` 里，不会被提交。

## 目录结构

```text
.
├── .github/
│   ├── workflows/
│   │   ├── build.yml            # 定时 / 推送 / 手动 构建，发布到 release 分支
│   │   └── commands.yml         # 处理 Issue 里的规则指令
│   └── ISSUE_TEMPLATE/
│       └── rule-command.yml     # 手机上开 Issue 的模板，标题自带 add proxy
├── config/
│   └── config.json              # 仓库名、基线地址、策略名
├── source/
│   ├── manual_proxy.list        # 你的代理规则
│   ├── manual_direct.list       # 你的直连规则
│   └── manual_reject.list       # 你的拒绝规则
├── scripts/
│   ├── ruleslib.py              # 列表解析 / 规则生成（build 与 command 共用）
│   ├── build.py                 # 合成 sr.conf + custom.conf + meta.json + index.html
│   └── command.py               # 把「一句话指令」翻译成列表改动
├── docs/
│   └── index.html               # 网页控制台，构建时复制到 release 根目录
├── LICENSE                      # CC BY-SA 4.0（与上游一致）
└── README.md
```

## 常见问题

**规则文件上千行，会影响速度吗？**
不会。小火箭加载配置时会把规则编译成搜索树并做缓存，不是逐行匹配；几万行和几十行的开销在同一量级。

**改完规则，手机上没变化？**
先看 `Actions` 里「构建规则」是否成功，再在小火箭里进入配置 → 点当前规则 → `更新`；必要时断开重连一次。iOS 对小火箭配置有缓存，必要时删掉配置重新下载。

**Pages 打开是 404？**
确认三件事：仓库是 Public；Pages 的 Source 选的是 `release` 分支的 `/ (root)`；第一次构建已经跑完（`release` 分支存在）。

**Actions 报 `remote: Permission to ... denied`？**
`Settings → Actions → General → Workflow permissions` 没设成 **Read and write**。

**视频广告没去掉？**
去广告靠域名/URL 匹配，视频广告常和正片同域名下发，属于这类方案的固有局限，不能保证 100%。

**google.cn 跳转异常 / 某些站点打不开？**
在小火箭里点配置旁 `ⓘ` → 关闭再开启 HTTPS 解密；或把相关域名加进 `source/manual_direct.list` 试一次。

**我想加几十条规则，一条条发指令太慢？**
电脑上直接编辑 `source/manual_reject.list` 最省事；手机上用网页控制台的多行输入也行。

## 致谢

- [Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever)：本项目的基线，每日构建思路也来自这里；
- [h2y/Shadowrocket-ADBlock-Rules](https://github.com/h2y/Shadowrocket-ADBlock-Rules)：这一系列规则最早的源头；
- 上游引用的数据源：[gfwlist](https://github.com/gfwlist/gfwlist)、[Loyalsoldier/cn-blocked-domain](https://github.com/Loyalsoldier/cn-blocked-domain)、[EasyList](https://adblockplus.org/)、[乘风规则](https://github.com/xinggsf/Adblock-Plus-Rule)、[blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)。

## 许可与免责声明

规则内容以 **CC BY-SA 4.0** 发布（与上游一致），详见 [LICENSE](LICENSE)。

本仓库只提供纯文本规则，不含任何代理服务或节点；规则仅供学习、研究与日常上网使用，使用前请自行确认符合你所在地区适用的法律法规。
