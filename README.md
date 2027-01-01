# myssrrule — 我自己的 Shadowrocket 规则

一套自建的小火箭规则仓库：**每天北京时间 08:05 自动重建**，基线跟随 [Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever)，而「哪个域名走代理 / 直连 / 拒绝」由我自己说了算——用**快捷指令**在手机上随手加一个泛域名，一分钟后生效，全程不碰配置文件。

- 仓库：<https://github.com/yangsc6/myssrrule>
- 规则（直接复制到小火箭）：`https://yangsc6.github.io/myssrrule/sr_top500_banlist_ad.conf`（旧的 `/sr.conf` 仍然在线，内容相同）
- 网页控制台：<https://yangsc6.github.io/myssrrule/>

```
快捷指令 / 网页控制台 / Issue
            │  写入 source/manual_*.list
            ▼
   GitHub Actions（每天 08:05 或改动后自动跑）
            │  scripts/build.py：基线 + 我的规则
            ▼
   release 分支 / GitHub Pages（sr_top500_banlist_ad.conf 等十套、custom.conf）
            │  小火箭「配置」里下载一次，之后只需更新
            ▼
        iPhone 上的 Shadowrocket
```

## 特性

| 能力 | 说明 |
| --- | --- |
| 每日自动构建 | 北京时间每天 **08:05** 跟随上游基线重建；拉不到基线时用缓存兜底，绝不发布空规则 |
| 三种改规则方式 | 快捷指令（手机随时）、网页控制台（批量整理）、直接编辑 `source/*.list` |
| 泛域名 / 精确域名 / 关键字 / 网段 / 正则 / UA | 一行一条，语法简单，见[列表语法](#列表语法) |
| 自定义优先 | 我的规则插在基线 `[Rule]` 之后，同域名改策略立即生效；重复行自动去重 |
| 固定地址 | Pages 地址不会变，小火箭里加一次即可长期使用 |
| 单次提交发布 | 生成的规则只保留最新一份，仓库不会每天膨胀 |

## 规则地址（可直接复制）

**每个地址都是一个独立代码块**：电脑上鼠标移到块上，点右上角复制图标即可；手机上长按代码块选「拷贝」。点一下只复制这一条，不会带别的地址。

**① 完整配置：黑名单 + 去广告（小火箭里填这个，文件名就是这套基线的英文名）**

```text
https://yangsc6.github.io/myssrrule/sr_top500_banlist_ad.conf
```

**①b 旧的 `sr.conf` 还在**：它和上一条内容完全相同，是留给以前填过的地址用的兼容副本，不用改也不用删。

```text
https://yangsc6.github.io/myssrrule/sr.conf
```

**② 只有我的自定义规则（贴进别的配置里用）**

```text
https://yangsc6.github.io/myssrrule/custom.conf
```

**③ 网页控制台 + 地址一览**

```text
https://yangsc6.github.io/myssrrule/
```

**④ 构建信息（时间、条数、冲突提示）**

```text
https://yangsc6.github.io/myssrrule/meta.json
```

Pages 有 CDN 缓存，偶尔会慢一两分钟；想要「更新即取最新」，用 `release` 分支的 raw 地址。

**⑤ 完整配置（raw，不想等缓存）**

```
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_top500_banlist_ad.conf
```

**⑥ 只有自定义规则（raw）**

```
https://raw.githubusercontent.com/yangsc6/myssrrule/release/custom.conf
```

**⑦ 构建信息（raw）**

```
https://raw.githubusercontent.com/yangsc6/myssrrule/release/meta.json
```

文件名对照：

| 文件 | 内容 | 用途 |
| --- | --- | --- |
| `sr_top500_banlist_ad.conf` | 黑名单 + 去广告 基线 + 我的三类规则 | **小火箭里就用这个**（文件名即基线名） |
| `sr.conf` | 与上一条完全相同的兼容副本 | 以前填过的地址继续有效 |
| `custom.conf` | 只有我加的三类规则 | 已经有别的配置、只想叠加我的规则 |
| `index.html` | 网页控制台 | 手机/电脑上批量整理规则 |
| `meta.json` | 构建时间、条数、冲突 | 想知道「到底有没有生效」 |
| `sr_top500_*.conf` / `sr_cnip*.conf` 等 | 其他基线的成品（共 10 套） | 想换策略时直接换地址，见上一节 |

## 十套基线，各一个地址（不用改 config）

`config/config.json` 里配了 10 个 `variants`，每次构建**一次出 10 份成品**：每份都是「同一套我的自定义规则 + 另一套基线」。想换策略不用改文件、不用等构建，**在小火箭里换一条地址重新下载**就行。

**每套给两个地址，选一个用**：

- **Pages 地址**（`yangsc6.github.io`）：快、稳，但走 CDN 缓存，刚构建完可能还要等一两分钟才更新。
- **raw 地址**（`raw.githubusercontent.com/.../release/`）：不吃缓存，构建完立刻就是最新的，代价是偶尔会慢一点。

每条地址都是独立代码块，点右上角复制图标只复制这一条；手机上长按代码块选「拷贝」。

**① 黑名单 + 去广告（默认，日常用这套）　文件：`sr_top500_banlist_ad.conf`**

默认直连；命中被墙名单才走代理；广告域名直接拒绝。

Pages 地址：

```text
https://yangsc6.github.io/myssrrule/sr_top500_banlist_ad.conf
```

raw 地址（不吃缓存，更新即取最新）：

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_top500_banlist_ad.conf
```

**② 黑名单（不去广告）**

同样默认直连、被墙才代理，但不拦广告，文件小很多（约 3 万行）。

Pages 地址：

```text
https://yangsc6.github.io/myssrrule/sr_top500_banlist.conf
```

raw 地址（不吃缓存，更新即取最新）：

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_top500_banlist.conf
```

**③ 白名单 + 去广告**

默认全部走代理；只把中国站点直连；并拦广告。适合全程挂梯子。

Pages 地址：

```text
https://yangsc6.github.io/myssrrule/sr_top500_whitelist_ad.conf
```

raw 地址（不吃缓存，更新即取最新）：

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_top500_whitelist_ad.conf
```

**④ 白名单（不去广告）**

白名单策略的轻量版，只有几百行，不拦广告。

Pages 地址：

```text
https://yangsc6.github.io/myssrrule/sr_top500_whitelist.conf
```

raw 地址（不吃缓存，更新即取最新）：

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_top500_whitelist.conf
```

**⑤ 国内外划分 + 去广告**

按地区分流：中国站点直连、境外站点代理；再拦广告。

Pages 地址：

```text
https://yangsc6.github.io/myssrrule/sr_cnip_ad.conf
```

raw 地址（不吃缓存，更新即取最新）：

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_cnip_ad.conf
```

**⑥ 国内外划分（不去广告）**

中国直连、境外代理，不拦广告，只有四百多行，体积最轻。

Pages 地址：

```text
https://yangsc6.github.io/myssrrule/sr_cnip.conf
```

raw 地址（不吃缓存，更新即取最新）：

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_cnip.conf
```

**⑦ 回国 + 去广告**

人在海外、挂国内节点时用：中国站点走代理，其余直连，并拦广告。

Pages 地址：

```text
https://yangsc6.github.io/myssrrule/sr_backcn_ad.conf
```

raw 地址（不吃缓存，更新即取最新）：

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_backcn_ad.conf
```

**⑧ 全代理 + 去广告**

除必须直连的少量地址外全部走代理，并拦广告。

Pages 地址：

```text
https://yangsc6.github.io/myssrrule/sr_proxy_banad.conf
```

raw 地址（不吃缓存，更新即取最新）：

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_proxy_banad.conf
```

**⑨ 全直连 + 去广告**

所有流量直连，只做广告拦截，等于给直连环境加一层屏蔽。

Pages 地址：

```text
https://yangsc6.github.io/myssrrule/sr_direct_banad.conf
```

raw 地址（不吃缓存，更新即取最新）：

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_direct_banad.conf
```

**⑩ 只去广告（规则片段）**

只有 `[Rule]` 段，**没有** `[General]`、没有 `FINAL`，不能单独当配置用，贴进自己已有配置里。

Pages 地址：

```text
https://yangsc6.github.io/myssrrule/sr_ad_only.conf
```

raw 地址（不吃缓存，更新即取最新）：

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/sr_ad_only.conf
```

**怎么核对版本新旧**：`meta.json` 里 `variants` 每一条都带 `lines`（行数）、`size`（字节）和 `url_pages` / `url_raw`；raw 地址末尾加 `?t=随便一个数字` 也能强行绕过缓存。

```text
https://yangsc6.github.io/myssrrule/meta.json
```

```text
https://raw.githubusercontent.com/yangsc6/myssrrule/release/meta.json
```

网页控制台顶部那张「换基线（每套一个地址）」卡里，每行都有**复制**和 **raw** 两个按钮，手机上点一下就能拿到对应地址。

> 十份成品合计约 26 MB，仓库 `release` 分支每天 force push 覆盖，历史不累积。觉得占地方，可以把 `config/config.json` 里不用的 `variants` 项删掉，只留常用的几套。


## 规则使用方法

方法一：Shadowrocket → 底部「配置」→ 右上角 `+` → 把 `sr_top500_banlist_ad.conf` 地址粘到 URL → 下载 → 点一下这个配置选中它。

方法二：Safari 打开上面的地址后，选择「用 Shadowrocket 打开」。

装好后**建议断开再重连一次**（或开关一次飞行模式），确保新规则被加载。

## 如何自动更新

规则本身由 GitHub Actions 在每天北京时间 08:05 重建，手机上只需要让它「到点刷新一下」：

1. 「快捷指令」App → 底部 `自动化` → `+` → `创建个人自动化` → `特定时间`；
2. 时间设为 **08:05 或更晚**（构建需要一两分钟），重复选「每天」；
3. 添加操作 → `App` → 选 `Shadowrocket`；
4. 关闭「运行前询问」→ 完成。

小火箭里，配置页点进正在使用的规则 → `更新`。这样每天的更新基本全自动。

## 列表语法

三个文件对应三种策略，写法完全一样，只是「命中后干什么」不同：

| 文件 | 策略 | 命中后 |
| --- | --- | --- |
| `source/manual_proxy.list` | `Proxy` | 走代理 |
| `source/manual_direct.list` | `direct` | 直连 |
| `source/manual_reject.list` | `Reject` | 中断（去广告 / 拦截） |

每行一条，支持这些写法：

| 我写的 | 生成的规则 | 含义 |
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

- 域名不区分大小写，粘贴整条网址（`https://a.com/x?y=1`）会自动截成 `a.com`；
- 同一域名出现在多个列表时，按 **拒绝 > 直连 > 代理** 保留，构建日志会提示冲突；
- 和基线完全相同的规则行会被去重（效果一样，不重复出现）；
- 策略名在 `config/config.json` 里可改（例如把 `Reject` 换成 `REJECT-DROP`）。

## 方式一：用快捷指令改规则（推荐）

手机上点一下就能加/删域名。原理：快捷指令往自己仓库**提交一个 Issue**，标题就是指令；GitHub Actions 负责改列表、回帖、关闭 Issue，并自动重建配置。

### 第 1 步：准备 Token

已经有可用的细粒度 Token 就直接用；否则：

1. 打开 <https://github.com/settings/personal-access-tokens/new>；
2. `Token name` 随便写（如 `sr-rules-shortcut`），`Expiration` 按需；
3. `Repository access` → **Only select repositories** → 只勾 `yangsc6/myssrrule`；
4. `Permissions → Repository permissions`：
   - **Issues: Read and write** —— 快捷指令必需；
   - `Contents: Read and write` —— 网页控制台改文件才需要；
   - `Actions: Read and write` —— 控制台点「立即重建」才需要；
5. `Generate token` → 点旁边的复制图标（屏幕会截断显示，**别手抄**）。

### 第 2 步：搭「规则指令」快捷指令（5 个动作）

「快捷指令」App → 右上角 `+` → 命名「规则指令」：

| # | 动作 | 设置 |
| --- | --- | --- |
| 1 | **从菜单中选取** | 菜单项（标题即指令，别写成别的字）：`add proxy`、`add direct`、`add reject`、`del proxy`、`del direct`、`del reject`；中文写法「加入代理 / 加入直连 / 加入拒绝 / 删除代理 / 删除直连 / 删除拒绝」同样可用 |
| 2 | **要求输入** | 类型文本，提示「域名，可一行多个」，打开「允许换行」 |
| 3 | **获取 URL 内容** | 见下表 |
| 4 | **设定变量** | 变量名 `结果`，值选「URL 内容」 |
| 5 | **显示结果** | 显示变量 `结果`（**不要写死「✅ 已提交」**，否则 401 也会显示成功） |

第 3 个动作的具体字段：

| 字段 | 值 |
| --- | --- |
| URL | `https://api.github.com/repos/yangsc6/myssrrule/issues` |
| 方法 | `POST` |
| 头部 | `Authorization` = `Bearer ` + 你的 token（**Bearer 后面有一个空格**） |
| 头部 | `Accept` = `application/vnd.github+json` |
| 头部 | `Content-Type` = `application/json` |
| 请求体 | `JSON`：`title` = «菜单结果»，`body` = «提供的输入» |

点了之后几秒内：仓库里出现一个 Issue → 被自动改列表、回帖、关闭 → 触发一次构建 → 约 1 分钟后规则生效。

指令语法（标题就写这些）：

```text
add proxy a.com b.com     加入代理列表（a.com 含所有子域）
add direct *.qq.com       加入直连列表
add reject =ads.a.com     加入拒绝列表（= 只要这一个域名）
del proxy a.com           从代理列表删除
del reject *.ad.com       同上，按列表区分
list                      只查看当前三个列表，不修改
```

- 标题里可以一次写多个域名，空格或逗号分隔；
- 想一次加很多：标题只写 `add proxy`，域名一行一个写在**正文**（第 2 步的输入会进正文）；
- 也支持 `kw:关键字`、`ip:1.2.3.0/24`、`re:正则`、`ua:UA` 这些前缀写法。

### 第 3 步（可选）：从 Safari 分享直接加

1. 快捷指令详情页 → 打开「在共享表单中显示」→ 接收 `URL`、`文本`；
2. 删掉第 2 个动作「要求输入」，`body` 改为「快捷指令输入」；
3. 以后在 Safari 里点分享 → 运行「规则指令」→ 选 `add proxy` 即可。

### 出现问题了？

| 现象 | 原因 / 处理 |
| --- | --- |
| 显示 `Bad credentials` | Token 不对或过期；重新生成并替换 |
| 显示 `Requires authentication` | 头部没带上：`Authorization` 的值里 `Bearer ` 后要有空格 |
| 显示 `Not Found` | 仓库名写错，或 Token 没勾这个仓库 |
| 显示 `Resource not accessible` | Token 没勾 `Issues: Read and write` |
| Issue 建了但没人处理 | 看 <https://github.com/yangsc6/myssrrule/actions/workflows/commands.yml>；工作流只响应**仓库所有者本人**提交的 Issue |
| 处理了但规则没变 | 构建约 1 分钟；小火箭里要重新下载/更新配置 |

## 方式二：网页控制台

打开 <https://yangsc6.github.io/myssrrule/>：

- 顶部就是规则地址，点「复制」直接粘进小火箭；
- 「连接仓库」填一次仓库名和 Token（`Contents: Read and write`；想点「立即重建」还要 `Actions: Read and write`），Token 只存在本机浏览器；
- 三个标签页对应代理 / 直连 / 拒绝，可勾选批量删除，也可一次粘贴多行新增，保存后自动触发重建；
- 不填 Token 也能看列表（公开仓库走 raw 地址），只是不能改。

Safari 里「分享 → 添加到主屏幕」，用起来接近 App。

## 方式三：直接改文件

1. 打开 <https://github.com/yangsc6/myssrrule/tree/main/source>，点进对应的 `.list` 文件，点铅笔图标；
2. 一行一个域名，`Commit changes`；
3. 提交后自动构建，约 1 分钟生效。

也可以在手机上直接开 Issue：<https://github.com/yangsc6/myssrrule/issues/new>，效果和快捷指令完全一样。

## 换基线（我的规则叠加在什么之上）

> 只想换成品、不想动仓库：看上面「十套基线，各一个地址」。这一节讲的是改 `config.json` 自己定义基线的办法（比如上游新出的文件、或你 fork 的版本）。

基线文件**已经镜像到本仓的 `base` 分支**（每天 08:00 自动从上游同步，每次单提交 force push，不累积历史）。`config/config.json` 的 `base_url` 填下面这些**本仓相对路径**即可，构建时读镜像，不再实时依赖上游；上游哪天删库也不影响已镜像的内容。

**①～⑩ 每条一个代码块，点右上角复制按钮，直接填进 `base_url`**（记得同时改 `base_name`）。

**① 黑名单 + 去广告（当前默认）**

代理：被墙的网站；直连：其余网站

```text
base/sr_top500_banlist_ad.conf
```

**② 白名单 + 去广告**

代理：其余境外网站；直连：中国网站 + top500 可直连的境外站

```text
base/sr_top500_whitelist_ad.conf
```

**③ 国内外划分 + 去广告**

代理：国外网站；直连：中国网站

```text
base/sr_cnip_ad.conf
```

**④ 全局直连 + 去广告（只当去广告用）**

代理：无；直连：全部

```text
base/sr_direct_banad.conf
```

**⑤ 全局代理 + 去广告**

代理：全部；直连：仅局域网

```text
base/sr_proxy_banad.conf
```

**⑥ 回国 + 去广告（人在海外）**

代理：中国网站；直连：国外网站

```text
base/sr_backcn_ad.conf
```

**⑦ 仅去广告**

代理：无；直连：无（只拦广告）

```text
base/sr_ad_only.conf
```

**⑧ 黑名单（不带去广告）**

代理：被墙的网站；直连：其余网站

```text
base/sr_top500_banlist.conf
```

**⑨ 白名单（不带去广告）**

代理：其余境外网站；直连：中国网站 + top500 可直连

```text
base/sr_top500_whitelist.conf
```

**⑩ 国内外划分（不带去广告）**

代理：国外网站；直连：中国网站

```text
base/sr_cnip.conf
```

镜像缺失或读取失败时，`build.py` 会按这个顺序兜底：`base_url_origin`（上游原文）→ `cache/upstream.conf`（Actions 缓存）→ 全都拿不到就中止，**不会发布残缺规则**。

改完记得把同文件里的 `base_name` 一起改掉，构建横幅、`meta.json` 和 `sr.conf` 头部显示的就是新名字。

例：换成白名单

```json
"base_url": "base/sr_top500_whitelist_ad.conf",
"base_url_origin": "https://raw.githubusercontent.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/release/sr_top500_whitelist_ad.conf",
"base_name": "yangsc6 基线（白名单 + 去广告）",
```

> 上游的 `lazy.conf` / `lazy_group.conf` 带代理组定义，和这里的「纯规则叠加」不是一回事，没有镜像，想用请自己下载。

## 自动化细节

| 项目 | 说明 |
| --- | --- |
| 定时构建 | `.github/workflows/build.yml`，`cron: "5 0 * * *"`（UTC）= 北京时间 **08:05** |
| 改动触发 | 修改 `source/`、`config/`、`scripts/`、`docs/` 或该工作流后自动构建 |
| 手动触发 | <https://github.com/yangsc6/myssrrule/actions/workflows/build.yml> → Run workflow |
| 指令触发 | `.github/workflows/commands.yml` 处理 Issue，改完列表后自动调用一次构建 |
| 发布方式 | 生成的 `dist/` 被强制推送到 `release` 分支（每次一个提交，不累积历史） |
| 镜像基线 | `.github/workflows/mirror-base.yml`，`cron: "0 0 * * *"`（UTC）= 北京时间 **08:00**，把上游 10 份基线 force push 到 `base` 分支（单提交，约 20 MB） |
| 基线兜底 | 本仓镜像 → `base_url_origin` 上游原文 → Actions 缓存，全都拿不到才中止，避免发出残缺规则 |

GitHub 的定时任务在整点附近会排队，实际启动常在 08:05 之后几分钟，属正常现象。

### 首次自建（从零部署同样的仓库）

1. 新建 Public 仓库，把本仓库文件全部上传（含 `.github/`、`scripts/`、`source/`、`docs/`、`config/`）；
2. `Settings → Actions → General → Workflow permissions` → **Read and write permissions**（否则无法推 `release`）；
3. `Actions` → 构建规则 → `Run workflow`，等 1 分钟，`release` 分支自动出现；
4. `Settings → Pages` → Source `Deploy from a branch` → Branch `release`、目录 `/ (root)` → Save；
5. 一分钟后地址就绪：`https://<用户名>.github.io/<仓库名>/sr_top500_banlist_ad.conf`（兼容副本 `sr.conf` 同时生成）。

### 本地构建（可选）

需要 Python 3.10+：

```bash
python3 scripts/build.py                                        # 生成 dist/ 十套 .conf + 兼容副本 sr.conf + custom.conf + meta.json
python3 scripts/command.py --title "add proxy a.com" --dry-run   # 预演一条指令，不写文件
python3 scripts/command.py --title "list"                       # 查看三个列表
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
│       └── rule-command.yml     # 手机上开 Issue 的模板
├── config/
│   └── config.json              # 仓库名、基线地址、策略名
├── source/
│   ├── manual_proxy.list        # 我的代理规则
│   ├── manual_direct.list       # 我的直连规则
│   └── manual_reject.list       # 我的拒绝规则
├── scripts/
│   ├── ruleslib.py              # 列表解析 / 规则生成（build 与 command 共用）
│   ├── build.py                 # 合成十套 .conf + 兼容副本 + custom.conf + meta.json + index.html
│   └── command.py               # 把「一句话指令」翻译成列表改动
├── docs/
│   └── index.html               # 网页控制台，构建时复制到 release 根目录
├── LICENSE                      # CC BY-SA 4.0（与上游一致）
└── README.md
```

## 常见问题

**上千行的规则会影响上网速度吗？**
不会。小火箭加载配置时会生成搜索树（可理解为对主机名的有限状态机）并缓存匹配结果，不是逐行匹配；几万行和几十行在同一量级。

**改完规则，手机上没变化？**
先看 Actions 里「构建规则」是否成功，再看 `meta.json` 的 `build_time` 是否更新；然后在配置页点当前规则 → `更新`，必要时断开重连。

**Pages 打开是 404？**
确认三件事：仓库是 Public；Pages 的 Source 是 `release` 分支的 `/ (root)`；第一次构建已跑完（`release` 分支存在）。

**Actions 报 `remote: Permission to ... denied`？**
`Settings → Actions → General → Workflow permissions` 没设成 **Read and write**。

**google.cn 跳转异常 / 某站点打不开？**
点配置旁 `ⓘ` → HTTPS 解密 → 关闭再开启；或把相关域名加进 `source/manual_direct.list`。

**视频广告没去掉？**
去广告靠域名/URL 匹配，视频广告常与正片同域名下发，这类方案做不到 100%，上游也是这个局限。

**想加几十条规则，一条条发指令太慢？**
电脑上直接编辑 `source/manual_reject.list` 最省事；手机上用控制台的多行输入。

## 致谢

- [Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever)：本项目的基线，每日构建的思路也来自这里；
- [h2y/Shadowrocket-ADBlock-Rules](https://github.com/h2y/Shadowrocket-ADBlock-Rules)：这一系列规则最早的源头；
- 上游引用的数据源：[gfwlist](https://github.com/gfwlist/gfwlist)、[Loyalsoldier/cn-blocked-domain](https://github.com/Loyalsoldier/cn-blocked-domain)、[EasyList](https://adblockplus.org/)、[乘风规则](https://github.com/xinggsf/Adblock-Plus-Rule)、[blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)。

## 许可与免责声明

规则内容以 **CC BY-SA 4.0** 发布（与上游一致），详见 [LICENSE](LICENSE)。

本仓库只提供纯文本规则，不含任何代理服务或节点；规则仅供学习、研究与日常上网使用，使用前请自行确认符合你所在地区适用的法律法规。
