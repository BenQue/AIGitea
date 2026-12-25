# 新项目接入 AISoft 平台 · v3 Runbook

> 本 runbook 面向任意 Gitea 项目。历史试点不是默认仓库、目录、端口或部署合同。按顺序完成，每步验收后再继续；目标项目未通过自己的验收前保持 implementation disabled。

初始化新项目与更新已接入项目是同一「对齐到平台当前合同」的幂等操作：操作入口见
[project-align.md](project-align.md)，确定性核对用 `aisoft project-check`。
本 runbook 保持唯一事实源；对齐 checklist 只指向本文与 `templates/`，不另立合同。

## 0. 两部分：采用与可选站点加固访问

本 runbook 分两部分（[ADR 0003](../../../docs/adr/0003-adoption-access-decoupling.md)）：

- **采用（项目自主）**：任何项目都走这一部分。采用通用流程不需要往平台仓新增项目记录：项目参数写在项目仓的 `.aisoft/project.json` 与 `AGENTS.md` 项目事实里，远端访问经项目入口 `.aisoft/bin/aisoft-access`，凭据是项目自己的非管理员身份。
- **可选站点加固访问（维护层）**：只适用于需要「会话拿不到凭据」这一层隔离的项目，即 §1.1 的 governance manifest、project-agent gate 与已安装 broker。这一部分才需要平台仓 Issue/PR 登记，人合并后在 Mac 与 OrbStack VM 两台重装 broker。

平台仓 Issue 只用于两种情形：登记站点加固访问；在采用中发现通用能力缺陷。项目自己的接入工作一律开在项目仓里。

### 0.1 接入既有项目（项目自主）

已有代码与历史的项目按下面的顺序接入。每一步都是项目仓里的 Issue（或同一张采用 Issue 的一个 ticket），按平台流程判级、确认、走唯一 PR：

1. **仓库落位**：仓库迁入本地 Gitea 并保持 private。核对历史完整（commit 数、tag、默认分支 `main`），确认 Mac 客户端可以 clone 并推 feature 分支。从别处导入时，记录源地址、导入时间与核对结果，不改写历史。
2. **项目身份与凭据**：建一个非管理员的项目身份，作为该仓库的 Write 协作者，PAT scope 至少要有 `read:user`、`write:issue`、`write:repository`。用户在自己的终端里把它配进 Git 凭据助手，并让它对应项目 remote 的 exact `http(s)` URL。AI 不代填 token。
3. **保护规则与证据**：设置受保护 `main`：禁止直推与强推，合并只许人，required CI context 启用。维护者用自己的管理员会话读回一次，在采用 Issue 写一条证据评论，至少记录：
   - 仓库完整地址、分支、项目身份、观测时间；
   - required contexts；
   - 合并 allowlist 是否启用，以及授权了哪些用户与团队；
   - 是否禁止直推与强推。
   
   身份或规则变化后要重新读回。
4. **采用使用发布包**：维护者运行 `usage-bundle.sh --adopt`（见 [project-align.md](project-align.md)「维护层」），在同一个 change 里写入 `.aisoft/project.json`。`protection_evidence` 指向第 3 步的 Issue。项目里还没有 `.aisoft/bin/aisoft-access` 时，首推与建 PR 的做法见 project-align.md「维护层」；合并后一律用项目内的 `.aisoft/bin/aisoft-access`。
5. **标签对齐**：运行 `.aisoft/bin/aisoft labels-provision`，按 canonical 标签集合对齐。这一步幂等，可以反复运行。
6. **首个 CI 与 runner 依赖**：项目自己的 CI 配置，加上 runner 上的语言运行时、SDK 与构建工具，都由项目 Issue 声明并验证。平台只提供 `templates/project/ci` 参考与 §4 的流程不变量，不替项目选型。runner 缺依赖时，在项目 Issue 里写清所需版本与安装方式；涉及共享 runner 主机时，交给维护者执行。
7. **对齐与 canary**：先运行 `.aisoft/bin/aisoft project-check`。它对依赖保护 API 的检查输出 `MANUAL`，引用第 3 步的证据；其余检查应当没有 `GAP:` 行。然后用一张低风险 Issue 走完 Issue → 判级 → 确认 → 唯一 PR → 人工合并 → 收尾。
8. **部署范围**：只有应用项目才继续 §4 与 §8 的首次非生产部署，纯文档或规范仓库不虚构部署流程。

以上任何一步需要平台通用能力而当前没有时，才在平台仓开 Issue，并且只写成「换成任意项目都成立」的通用缺陷，不写项目专属值。

## 1. 参数与仓库

先确定唯一项目 id，再确定 `GITEA_URL`、`OWNER`、`REPO`、Mac 工作克隆、技术栈、测试命令与 required CI。只有应用项目才需要应用端口、Nginx 端口、健康端点、数据存储和回滚方式；纯文档或平台规范仓库不需要虚构部署流程。

把仓库放到 Gitea，验证历史完整、默认分支正确、Mac/内网客户端可以 clone 和 push feature
branch。项目自主采用按 §0.1 继续。选用站点加固访问时，再把 exact repository、classification、visibility、project agent 和 required status
contexts 纳入 `codex/config/gitea-governance.json` 并经平台 PR 人工合并；未登记的仓库不能使用站点来源。

### 1.1 站点加固访问：governance manifest 与 project-agent gate（维护层，可选）

按顺序执行（治理合同来自 Issue #35，已 live）：

1. `gitea-governance.sh --manifest ... validate` 验证 strict contract；public 必须在 exact allowlist，
   其它仓库默认 private。
2. 以 `bootstrap-gitea-service-account.sh` 一次创建一个 manifest-declared bot/PAT。manager audit、
   manager mutation 和每项目 token 使用独立 mode 600 file；账号/PAT 不复制到其它项目。
3. 仅以人工 site admin credential 对一个 exact repository 运行 `bootstrap-manager`，把非 site-admin
   `aisoft-platform-manager` 校准为 repository Admin；pre/post snapshot 均须保存。
4. 使用 manager audit token 运行 `gitea-governance.sh check`，显示 current/expected/planned action、
   cross-project Write violations 和 protection blockers。默认只读。
5. 使用 manager mutation token 对一个 exact repository 运行 `apply`；命令必须携带 Issue #35、
   已合并 platform SHA、platform root 和独立 evidence directory。工具校准 visibility、project-agent
   Write、merge 后删分支和 `main` protection，同时保留 exact status/approval contract。
6. 在 host-access manifest 登记该项目并绑定它自己的 project-agent 凭据，经 broker 真实验证 private repo read、Issue/comment/label、feature push、
   PR、main push denied、main merge denied。只有 exact JSON evidence 全 PASS 后才允许
   `retire-shared-bot`。

所有 `main` 均禁止 direct/force push，merge allowlist 只能是人工 `admin`；routine 自动合并已随 #391 退出，
不得为任何仓库声明 routine merger。platform manager、project agent 与 legacy `ci-bot` 都不得 merge。任一 credential、API、
permission、visibility、protection、cross-project 或 read-back 失败均终止为 `BLOCKED_EXTERNAL`。

已在 host-access manifest 中的项目从 fixed broker 访问 host（#61/#70）；Mac checkout 只用
repo-local protected-file helper（VM `coder` project profile 已随 #391 退出）。manifest
允许项目声明 strict `git_remote_name`（#73）；未声明兼容 `origin`，已声明的项目
按各自 manifest 的取值（例如 `gitea`）。调用方不能传 remote name/URL/owner/repository/refspec，broker 也不创建或改写 remote。
选用站点加固访问的项目，必须先通过独立 AISoftPlatform Issue/PR 同时更新 governance 与 host-access manifests，再执行
本节的账号/权限流程。项目自主采用不走本节（§0）。
`orbstack-access-diagnostics` 不得作为接入前置，只在 broker failure 且真实状态仍矛盾时 emergency 使用。

选用站点加固访问时，平台 manifest PR 人工合并并安装后，逐项目按以下顺序接入：

1. `host.access.audit` 只读核对 protected-file metadata、token identity/scope、repository permission 与
   protected `main`/required CI。
2. credential 缺失时停止；credential provision/create/rotation 必须获得独立明确审批，Issue `approved`
   不构成 Secret mutation approval。
3. `mac.git.bind` 只在 canonical checkout 写 repo-local exact Gitea URL scoped helper/username 和
   `credential.useHttpPath=true`；不写 token/path，不修改 remote。
4. `host.onboarding.check` 只读聚合 access audit、canonical checkout、manifest remote fetch/push URL 和
   exact helper binding；任一缺失或 drift 均 fail closed。
5. `gitea.labels.provision` 以 project-agent 身份把仓库标签对齐到 canonical manifest（§5）。幂等，
   可在平台 taxonomy 演进后反复执行；无删除路径，退役取值只报告。必须早于下一步的 canary——
   canary 会创建 Issue 并由会话经 broker 写入生命周期标签，标签不在位则该验收无从执行。
6. 最后运行本项目 fresh-session typed Issue/change/PR/required-CI canary。一个项目的 PASS 不授权另一个
   项目；每个项目使用独立 adoption Issue 与 evidence。

站点加固访问的平台 manifest PR 人工合并前，不得创建该项目的站点 adoption Issue（项目自主采用的 Issue 见 §0.1，不受此限）；合并后才逐项目单独完成 binding/live
canary。其它项目不得批量启用。

标准入口（只替换尖括号；token file 只写路径，不打印内容；VM 检出根取 broker manifest 的 `site.platform_checkout_vm`）：

```bash
PLATFORM_ROOT=<site.platform_checkout_vm>
MANIFEST="$PLATFORM_ROOT/codex/config/gitea-governance.json"

"$PLATFORM_ROOT/codex/tools/gitea-governance.sh" \
  --manifest "$MANIFEST" validate

"$PLATFORM_ROOT/codex/tools/gitea-governance.sh" \
  --manifest "$MANIFEST" check \
  --token-file <manager-audit-token-file> \
  --repository admin/<repo>

"$PLATFORM_ROOT/codex/tools/gitea-governance.sh" \
  --manifest "$MANIFEST" apply \
  --token-file <manager-mutation-token-file> \
  --repository admin/<repo> \
  --issue 35 \
  --merged-sha <full-origin-main-sha-containing-issue-35> \
  --platform-root "$PLATFORM_ROOT" \
  --evidence-dir <new-mode-700-evidence-directory>
```

`bootstrap-manager` 使用人工 site-admin credential，但除此以外参数与 apply 相同；它只给一个
exact repository 添加 manager Admin 并写 pre/post snapshot，不修改 visibility、agent 或 protection。

### 1.2 共享 `ci-bot` gate（已退役）

共享 `ci-bot` 已退出全部 manifest 仓库的 collaborator；`ensure-gitea-collaborator.sh` 只保留为历史兼容与回归测试
对象，不得用于接入、回补或作为 broker fallback。历史对象与迁移证据见 `06` §「旧 `ci-bot` gate（已退役）」。

## 2. 共享项目契约

本节各项由 [project-align.md](project-align.md) 的对齐 checklist 覆盖；其中指针、语义
模板、标签、CI context、architecture 与交付形态声明可用 `aisoft project-check`
确定性复核。存量仓库回补与新仓首配走同一清单。

在仓库加入（文件由平台维护者在平台检出里用 `usage-bundle.sh --adopt <项目检出>` 生成，含 lock、使用合同副本
`.aisoft/platform-usage.md` 与会话工具 `.aisoft/bin/aisoft`，见 [project-align.md](project-align.md)「维护层」节）：

- 从平台 `templates/project/AGENTS.md` 复制并按项目填充的 `AGENTS.md`（前两节为平台常驻
  指针，除更新事实外不删改；「项目事实」节写真实命令、健康端点、交付形态与禁改边界——
  交付形态由本项目 delivery profile 决定，平台只统一流程不变量，不强制统一部署方案）。
- 从 `templates/project/CLAUDE.md` 复制的一行 `@AGENTS.md`。
- 需要平台 CI 参考时，从 `templates/project/ci/` 复制 `ci.yml`、`merge-preview.sh`、`registry-preflight.sh`（#223）到项目的
  `.gitea/workflows/` 与 CI 脚本目录，按项目的 required contexts 与 registry 裁剪；这是参考而不是逐字节 vendored 副本。
  采纳情况由 `aisoft project-check` 的 `ci-merge-preview`/`ci-registry-preflight` 只读回读。
- 已接入的存量仓库回补同一指针：逐仓独立 Issue + AI 判级的单一 PR（经该仓 project-agent 通道），把
  AGENTS.md 对齐模板前两节；不得批量脚本改写全部仓库。
- 从平台仓库 `templates/docs/changes/_template/` 复制 `summary.md`、`spec.md`、`plan.md`、`verification.md` 四个语义模板。复制出来的是 vendored 副本，该仓库因此是 `gitea-governance.json` 里的 holder（`vendors_change_templates` 未声明即为 `true`），后续由上游广播（平台侧 `change-template-sync.sh`）通知同步；确认不持有副本的仓库才显式声明 `false`。新 change 文档实名使用 `<role>-<short-description>-<YYMMDD>.md`，并在 summary front matter 的 `documents` 字段把 `summary`/`spec`/`plan`/`verification` 显式映射到真实 basename；remote/history evidence 已存在的 `change/N`、`docs/changes/N/` 与 pre-#57 纯数字文档只作读取或维护兼容，新 writer、first push 和 first PR 不得创建。
- Matt 编排初始化：显式调用 `$setup-matt-pocock-skills`，tracker 选 `Other`，使用平台 `templates/docs/agents/issue-tracker.md`、`triage-labels.md`、`domain.md` 三件套（经 `$aisoft-matt-workflow` 校验平台边界后执行），不得另建第二套 Gitea 模板。
- lockfile、包管理源和固定运行时版本。
- 能检查关键依赖的健康端点。

所有 change 文档的共同 front matter 至少包含 `issue`、`gitea_url`、`change_type`、`requested_complexity`、`assessed_complexity`、`effective_complexity`、`contract_effect`、`confidence`、`risk_flags`、`branch`、`created` 和 `updated`；`status` 只在 summary 与 verification 里（#408）。`pr_url` 是 summary 专属字段，由 `aisoft open-pr`（手工修复用 `aisoft backfill-pr-url`）在 PR 建出后与 `status: pr-open` 一起写入（#142）。映射的 `summary` 文档另外保存 analyzer 的 `reason`、`required_docs` 和 `override_reason`；`needs-human-decision` summary 必须在 front matter 和 `## AI 判级` YAML 中都省略 `effective_complexity`，且不得创建 complex spec/plan。

## 3. Mandatory host-role gate

项目注册（broker manifest 的 Gitea 坐标与 project agent）和 host profile（machine identity/capability）
是两个独立合同，不能互相代替。任何承载 SCM、CI 或应用 runtime 的 Linux 主机都必须在
自己的 complex Change 中选择且只选择一个 role：

- `scm-ci`：source checkout、build、bounded test、package、registry/artifact publish、
  批准的缓存/通知/Runner 和 artifact retention dry-run；
- `appserver-test`：消费已批准制品，执行非生产 deploy/migration/start/health/rollback；
- `appserver-prod`：只消费测试证明匹配的制品并运行确定性生产脚本。

平台 PR 合并并发布稳定版本后，运行 `codex/install-host-role.sh` 两次验证幂等；installer
只能复制 schema、catalog、guard 和示例，不得创建 live profile、credential、service、timer
或部署。目标主机从 `templates/hosts/host-profile.example.json` 生成
`/etc/aisoft/host-profile.json`，填入真实 hostname 与 `/etc/machine-id`，capability 集必须与
catalog 中 role 完全相同；文件 root-owned、mode `400/440/600/640`，父目录不得 group/other
writable。

所有 root-owned deploy/start/database wrapper 在 mutation 前调用固定入口：

```bash
/usr/local/libexec/aisoft/verify-host-role --action <fixed-action> --resource <fixed-resource>
```

调用接口不允许覆盖 profile/hostname/machine-id，不接受任意 shell。`0` 才可继续；`20`
表示 role deny，`30` 表示 profile/request 无效，`40` 表示 identity mismatch，`64` 表示调用
错误，任何非零都必须零 mutation。测试 fixture 只能通过 source 后替换 OS probe，不能形成
已安装 CLI 的测试模式或环境变量后门。

在 `scm-ci` 故意请求 `start/application`，必须连续两次返回 20，并证明 PID、listener、DB
和文件无变化。应用项目必须把部署目标指向独立 `appserver-test`；不能因为旧 pilot 曾在
平台 VM 上运行 PM2 就复制 legacy workflow。host profile 安装通过也不代表应用已迁移，
迁移/数据/回滚仍在应用自己的 Issue、branch、PR 和 live Gate 中验收。

## 4. CI 与部署

平台只给**环境级指导性意见**：对下面三类环境各给出原则与验收不变量，不给出真正的部署步骤
与全部细节。具体部署方案、脚本、参数与差异一律在各项目仓实现——即使环境相同，不同项目也
会有细微差异。CI 侧不变：`scm-ci` 只完成 checkout/build/test/package/publish，任何 workflow 或
wrapper 在 mutation 前都要通过 §3 的 host-role guard，application/database mutation 只发生在
AppServer role。

### 4.1 Linux 原生

宿主直接承载运行时（例如 systemd 直管的服务进程），不经容器，也不经进程管理器中间层。原则：

- 制品按 release 版本落盘，`current` 由符号链接切换；回滚即切回上一 release 并重启服务，必须
  实测。
- 服务单元、drop-in 与环境文件模板进版本库；Secret 只存在于目标机受保护的环境文件
  （`0400/0600`），单元文件、argv、日志和 verification 不保存 Secret 值。
- 重启策略、健康探测与失败判定明确写出，不得用自动重启掩盖启动失败或连接池打满。
- 选择这一形态的项目由自己的 complex Change 记录裁定理由，并在 architecture 声明中如实选取
  对应 profile 与 `delivery_contract`（§9）。

### 4.2 Linux 容器化

以 OCI 镜像加容器编排承载运行时。原则：

- 受控 builder 一次构建；测试与生产只消费同一组 digest 固定的镜像与同一份编排定义，目标机
  不 build、不 install、不 git pull、不访问公网。
- 镜像、编排定义与 architecture identity 一起进入以完整 merge SHA 为 ID 的不可变 release 标识；
  镜像仓库或离线包只是传输方式，不改变 identity。
- migration 与应用启动分离：migration 前完成可验证备份；migration 不启动应用，启动不做
  migration。
- 运行时（Engine、编排工具、镜像存储）版本只接受项目自己用真实 E2E 证明过的组合，不得凭
  源码结论或 fake PASS 扩展。
- 平台不提供任何交付形态的实现；容器发布 runtime、离线 handoff operator 等由项目仓自带并
  维护（#383 起平台已迁出原参考实现，历史版本见 `archive/` 迁出说明）。
- producer 宿主为 arm64 Mac 而目标为 `linux/amd64` 时，用 `docker buildx build --platform linux/amd64`
  （或 OrbStack Rosetta）交叉构建；在本地 DockerLab 以模拟 amd64 运行时得到的测试证据必须标注
  `emulated`，不得写成原生 amd64 证据。native 模块在模拟下失败是选择 GitHub Actions 候选 producer 的
  适用条件之一（§4.5）。

### 4.3 Windows

Windows Server 承载的 Web/服务运行时（例如 IIS 站点）。原则：

- 单一制品（ZIP 等）带校验和与 manifest，按 release 版本落盘，`current` 由 junction 切换；回滚
  即切回上一 release，必须实测。
- 上传与执行入口固定（例如 OpenSSH 加固定 PowerShell 入口）；部署脚本幂等、结构化日志、
  Secret 脱敏；外部配置、Secret、身份和地址只在目标机表达。
- 允许短暂计划停机时也必须先备份、后切换，健康检查通过才算完成。
- 平台 `12-Windows`、`14`、`15` 分册是设计与验收参考，不是部署步骤事实源；步骤与细节由项目仓
  实现。

### 4.4 对所有环境一致的流程不变量

- 不可变制品：一次构建、带版本、带完整 merge SHA 与校验和。
- producer 工具链钉版本：制品由固定版本的 SDK 容器（镜像 digest）构建，依赖 lock 文件进仓库，restore
  使用 locked-mode（`npm ci`、`dotnet restore --locked-mode` 等），不接受浮动版本；构建位置在开发侧
  （项目声明的 `release_producer`），公司内网不联网构建，公司侧只核验校验和与 release SHA。
- 测试与生产同字节晋级：生产消费的必须是测试环境验收过的同一制品，不重新构建。
- 部署前备份：数据库或数据目录先有可验证备份，migration 向后兼容。
- 健康检查含精确 release SHA：健康端点返回内容能证明正在运行的是哪一个 release。
- 可回滚：回滚路径是版本化脚本的一部分，并已实测。
- 生产 script-only：生产只运行已验证、版本化、可回滚的确定性脚本，不安装或调用 AI，不执行
  临时命令。
- AI 只参与非生产首次部署并固化为脚本：开发/测试环境的首次部署由 AI 参与，把所有成功手工
  步骤固化为脚本，连续运行两次幂等，另做一次故意失败验证回滚，真实结果写入关联 Issue 映射的
  `verification` 文档；平台 local fake PASS、安装候选或 PR CI 不能写成真实 AppServer/production
  deployed。
- 职责隔离：`scm-ci` 只构建/测试/发布制品，application/database mutation 只在 AppServer
  role（§3）。

### 4.5 项目仓必须自行声明与实现交付方案

- 声明：项目 `AGENTS.md`「项目事实」写明交付形态（Linux 容器化 / Linux 原生 / Windows / 其它）
  与部署方案位置；`.aisoft/architecture.json` 的 `delivery_contract` 如实选取（§9）。
- 声明 producer 与传输：`release_producer` 取 `local`（本机以钉版本 SDK 容器构建并在本地测试）或
  `github`（GitHub Actions 构建），一个项目只能一种，不得混用；`transport` 写明已测试发布包进入公司的
  介质（`github-release` 资产、`offline-bundle` checksum-pinned 离线包或其它）。介质不改变 release
  identity；源码同步（本机 Gitea 唯一源，GitHub 私有仓为原生 Push Mirror）与制品传输是两条独立通道。
- GitHub Actions 构建只是候选 producer，适用条件：需要原生 amd64/Windows runner、发布频繁、native 模块在
  模拟下失败。选它不改变公司侧只核验校验和与 release SHA 并独立授权部署、GitHub 不进入公司信任链的
  边界；公司内网不联网构建在两种 producer 下都成立。
- 实现：部署脚本、参数、环境差异与验收记录都在项目仓自己的 `docs/` 或脚本目录，走项目自己
  的 Issue/spec/plan/PR；平台 candidate、参考实现或分册都不能替代项目自己的验收。
- 已有的 legacy 交付方式在项目完成独立迁移验收前继续作为该项目自己的 adapter 维护，仍受本节
  不变量约束。

## 5. Gitea 治理

- 站点来源：先通过 §1.1 manifest/project-agent gate；platform manager 为 exact-repo Admin，项目 agent 为
  exact-repo Write，二者均不给 merge。项目来源：项目身份为非管理员 Write，保护规则由人读回并留证（§0.1 第 3 步）。
- 保护 `main`，禁止直接 push，要求准确的 `CI / test (pull_request)` context。
- 标签由平台 provision，不手工创建（§1.1 步骤 5，与 `host.access.audit` / `mac.git.bind` /
  `host.onboarding.check` 同级）：

  ```bash
  /usr/local/libexec/aisoft/host-access-broker --project <project-id> --operation gitea.labels.provision
  ```

  项目来源用 `.aisoft/bin/aisoft labels-provision`，效果相同。

  幂等：缺失则创建，`color`/`description` 漂移则更新，`retired` 取值只报告不创建，任何标签都不
  删除。已对齐时为 no-op，可在平台 taxonomy 演进后反复执行——接入与对齐是同一条命令。
  只读核对用 `--operation gitea.labels.read`，或 `aisoft project-check --remote` 的
  `labels-readback`（缺失/漂移、受管命名空间冲突、退役取值在用均为 `GAP`，并附所属 Issue 清单）。
- canonical 取值集合的唯一事实源是 `codex/config/gitea-labels.json`（`schema_version: 2`）的
  `canonical`；本文不复制枚举，复制即注定漂移。语义分工见下段四个维度。
- `type/*`、`complexity/*`、`triage/*` 是平台拥有的封闭集合，项目不得新增取值；项目本地维度须先在
  manifest 的 `project_extensions.allowed_prefixes` 声明前缀（当前为 `area/`、`priority/`），取值由
  项目自定、平台不枚举。未声明前缀的标签在 `labels-readback` 中报 `GAP`，这正是拼写错误
  （如 `aera/web`）不会被当成合法项目维度放行的原因。
- `triage/ready-for-agent` 不等于平台 `approved`。
- 新 Change 使用单一 `change/N-short-description` 分支和最终 PR `Closes #N`（编号仍是唯一主键，slug 只用于人类识别）；已存在于 remote/history 的 `change/N` 仅作证据驱动的维护兼容。

四个维度正交：`type/*` 是变更类型输入，`complexity/*` 是 AI 有效复杂度输出，八个无前缀标签是生命周期状态，`triage/*` 是 Matt 编排状态。`needs-analysis` 进入判级；`approved` 开始实现；`spec-review` 只是可选协作状态；`pr-open` 等最终 CI/review；`completed` 表示最终 PR 已合并且明确无需部署；`deployed` 表示确定性部署和验证完成。两个交付终态互斥。

## 6. 判级接入

- 在 Mac 上为项目准备 checkout 与依赖/索引。站点来源把它登记在 broker manifest 的 `projects[].mac_checkout`；项目来源以调用时所在的仓库为准，不登记。
- 安装 `$aisoft-platform` 与 `$gitea-analyze-change`。
- 先用低风险 Issue 验证：读取 evidence、输出五节 summary，并以 `change_type`、`requested_complexity`、`assessed_complexity`、`effective_complexity`、`contract_effect`、`risk_flags`、`required_docs`、`confidence` 和 `override_reason` 确定性判级。
- 用功能新增验证 `type/feature` 和 `effective_complexity: complex`；用信息不足的 Issue 验证 `needs-human-decision`、`contract_effect: unclear` 且不输出 `effective_complexity`。
- 判级只写映射的 `summary` 文档与 readable 分支；标签由 `aisoft classify` 经当前来源的 typed 操作入口投影，不创建最终 PR、不部署。
- 普通实现会话永远不得编辑约束本次运行的 `AGENTS.md`。complex spec 只能授权其生成治理 patch/proposal；目标文件之外的独立受控治理步骤负责应用，随后用 fresh run 验证并采用新规则。其他 protected files 仍要求 complex spec 精确列出文件、验证与回滚。

## 7. 会话开发接入

VM 上的 Development Loop 已随 #391 退出（ADR 0002）；开发由 Mac 上的 Claude 或 Codex 会话按 `issue-session-flow` 进行，所选工具的技能验收完成后启用：

- 每个 active Issue 使用自己的隔离 worktree，并用 `claim-worktree` 绑定会话。
- 同一根因三次失败、合同冲突、范围扩张或高风险决策时升级给人。
- 状态包含提交前 `AWAITING_PR_CONFIRMATION`、`READY_FOR_REVIEW`，以及 `NEEDS_HUMAN_DECISION`、`BLOCKED_EXTERNAL`、`FAILED_LIMIT`。
- 最终 PR 只有人可以合并；push 与建 PR 只在第二确认点（最终 PR 提交确认）明确授权后经 broker 进行。
  第一确认点仅批准合同/启动，不授权 push、PR、merge 或部署。
  例外：route 卡 `confirm: 1`（开发阶段，`change_control: development`）没有第二确认点，`approved` 同时授权本 Issue 分支的 push 与唯一最终 PR，仍不授权 merge 或部署。
  这里的 broker 指当前来源的 typed 操作入口：项目来源是 `aisoft-access`，站点来源是已安装 broker。

## 8. 接入验收

验收前后均可用 [project-align.md](project-align.md) 入口做幂等复核：接入完成的仓库
`aisoft project-check` 应无 `GAP:`；平台合同演进后重跑同一入口即得回补清单。

按顺序验证：

1. Trivial PR 的 CI context 正确且受分支保护约束。
2. governance check 证明 visibility 与 public allowlist/private default 一致，project agent 没有
   cross-project Write/Admin，manager/project agent/legacy bot 均不能 merge `main`。
3. `scm-ci` 的 application start 负向 guard 证明零 mutation。
4. 合并后由独立 `appserver-test` 确定性部署和精确 SHA health 通过。
5. 判级对真实 Issue 输出确定性分类，投影工具写入正确且互斥的标签。
6. Small Issue 从明确合同开始实现并准备绿色 PR。
7. 任何 Issue 缺 spec，或缺路由表「文档义务」要求的 plan 时拒绝，补齐后执行；#444 之前已批准、
   未声明 plan 的 development complex 旧合同从 spec 读取可测验收标准并使用合成 `T01`；已批准且
   `required_docs` 未声明 plan 的生产 small 旧合同按 spec 直接实现（#486）。
8. 普通测试失败由会话自修复。
9. 合同冲突、外部阻塞和三次同因失败正确升级。
10. CI failure feedback 能进入下一轮。
11. 非生产首次部署执行两次并完成故意失败回滚。
12. 生产负向测试证明会话无生产部署权限。
每个所选工具（Claude、Codex）独立完成至少一个明确标注的真实 pilot。每个新项目仍需完成与自身技术栈、CI 和部署范围对应的验收；两个工具共用同一合同，不复制项目专用状态机；一侧验收不替代另一侧。

### 合并后收尾

1. 证明 exact merge commit 已在主干后，先按 `issue-session-flow` 收尾第 2 步把本机主 checkout 的 `main`
   快进到远端，前置条件不满足就停下报告；再运行
   `aisoft complete --project <id> --range <range>`
   读取判定计划。核对第一行 `commits` 与逐 Issue 的 `commit` 就是本次 exact merge；
   然后用计划回给的 `pinned` Issue 编号运行
   `aisoft complete --project <id> --apply <pinned>`，
   不再传 `--range`，避免主干前进后误处理别的 Issue。终态判定由工具读取映射 summary
   的 `required_docs` 与 manifest 的 `deployment_lifecycle`：只有前者含 `verification`
   且后者为 `application-deploy` 才等待部署；`none` 与缺省
   `application-deploy-selective` 到 `completed`。`verification` 不等于部署；
   已 `deployed` 的 Issue 不会被降级。规则以 `03` §11 的合取表为准。
   项目来源下，`deployment_lifecycle` 取自 `.aisoft/project.json`，`aisoft complete` 不带 `--project`。

### 合并后收尾的接入配置（维护层）

1. 把 `codex/tools/mark-deployed-issues.sh` 复制或以固定版本纳入应用仓库，并只在
   应用健康检查成功后调用；工具会把包括 `completed` 在内的其它 lifecycle 替换为
   唯一 `deployed`。
   部署脚本会调用这个钩子的项目，首版不能启用[独立业务验收](independent-acceptance.md)。已启用的项目要接入它，先按该约定第 2 节逐票核实。
2. 用显式 `GITEA_URL/GITEA_OWNER/GITEA_REPO` 运行
   `codex/tools/sync-gitea-repository-settings.sh`，读回 merge 后删除源分支为 true。
3. 在应用自身 PR 中验证多 `Closes #N`、标签保留、API 失败 best-effort 和
   `--disable` 回滚；平台仓库验证不能替代应用验收。

### GitHub 入站项目

1. 从 `sync/templates/project.env.example` 创建 600 profile；GitHub 与 Gitea token
   分别存为 400/600 文件，不写入 profile、argv 或 Git config。
2. 运行 `sync/install.sh` 两次确认幂等。安装完成后 timer 必须仍为
   disabled/inactive。
3. 只运行 one-shot `inbound-sync.sh reconcile <profile>`，验证同 SHA 幂等、
   新 SHA 建不可变分支与 PR、history rewrite/conflict fail closed、secret redaction。
4. 真实读回 bot 不能 push/merge `main`，并由目标仓库 PR CI 与内部审批重新授权。
5. 以上证据写入该项目映射的 `verification` 文档后，才可单独批准 enable timer。

## 9. 安全回滚

新工具或新流程试点前记录当前开放 Issue/PR、worktree 和标签状态。试点失败时回到 Mac 人机交互开发；CI、制品和生产部署不受影响。未经单独批准，不删除旧脚本、认证或工具配置。

## 9. Architecture declaration onboarding

在 collaborator/branch-protection gate 通过后、任何 dependency upgrade 或部署前：

1. 从平台 `architecture/templates/project-architecture.example.json` 复制为项目
   `.aisoft/architecture.json`；只使用 strict JSON，V1 不接受 YAML。
2. 选择一个 versioned profile，按仓库 lock、Dockerfile/schema 和脱敏 runtime metadata
   声明精确 component。每个 slot 只能选择 preferred 或一个同 category、显式 allowlisted 的
   `supported`/`sunset` transition；禁止目录名推测、Secret、`latest`、semver range、
   mutable-only OCI 和 `prohibited`/EOL component。profile 必须匹配仓库的真实运行形态：
   `linux-node-postgres-v1` 用于容器化 Prisma/Next 栈，`linux-node-systemd-postgres-v1`
   用于 systemd 直管、无容器、无前端框架且查询层不限定 Prisma 的 Node 服务（§4 Linux 原生），
   `small-embedded-sqlite-v1` 用于单实例本地 SQLite，`linux-node-sqlite-v1` 用于单实例本地
   SQLite 且带前端框架、Prisma 与 TypeScript slot 的应用，`windows-dotnet-postgres-v1` 用于
   Windows/IIS。`required_components` 没有「本项目不适用」的逃生口：没有任何 profile 能
   如实描述该仓库时，正确处置是在平台仓开 Issue 新增 profile，而不是虚报 component 或
   套用最接近的 profile。
   项目实际运行的构建与 catalog pin 不同时，component 可以声明 `as_built: true` 如实记录，
   必须配唯一有效 exception、与 pin 同 major 且不相等；`0.x` major 下 minor 也必须相等，
   按 digest 固定的 component 一律拒绝 as-built。默认仍是精确相等，as_built 不是免检通道。
3. `delivery_contract` 必须属于所选 profile 的 `delivery_contracts`，并且如实描述交付形态：
   `docker-release/v1` 容器、`pm2-legacy` 既有 PM2、`systemd-native/v1` systemd 原生、
   `windows-iis/v1`、`embedded-sqlite/v1`。这些取值互相排斥，不得为了让校验通过而挑一个近似值；
   取值只声明交付形态类别，对应的部署方案由项目仓按 §4.5 自行实现。
   一个 profile 可以允许多个取值，但一份 declaration 只取一个。同一个仓库的多个环境如果交付
   归属不同，就各写一份 declaration 与一份 lock（例如 `.aisoft/architecture.<env>.json` 与
   `architecture.<env>.lock.json`），不要合并成一份——交付归属不同的环境通常 OS、架构与基镜像
   也不同，一份 declaration 本来就装不下两者。声明容器取值的那一份必须额外声明 catalog 中按
   digest 固定的基镜像 component。
4. 用 `aisoft-architecture lock` 生成并提交 `architecture.lock.json`，连续两次输出必须
   byte-identical；随后用 `validate --lock` 检查 drift。
5. 每个 transition 必须引用应用仓中真实可读的绝对 http 或 https migration Issue（不得带凭据、
   query 或 fragment，相对路径与 `#N` 简写不接受），并有唯一匹配的
   owner/reason/risk/controls exception；as-built 版本例外使用同一套字段与同一组上限；多个 component 可以引用一个逐项列明范围的 umbrella
   Issue，但不能共享 exception。expiry 不得超过创建日起 180 天或 component `migrate_by`，
   到期当日 fail closed。Preferred 不需要 exception；`prohibited`/EOL 不可绕过。
6. Docker target profile 可声明 `architecture_project_id`；一旦声明，release lock project、
   profile、catalog、checksum/self-hash 和 transition expiry 必须全部匹配，且在 Docker 调用前
   验证。已有未声明该字段的 v1 target profile 保持兼容。
7. Current lock 表达实际 release bytes，target candidate 只表达目标。Candidate lock 不等于
   项目已迁移或已部署，也不能复制成 current。多个相互依赖的 runtime/framework/ORM/database/
   container major 可以由应用仓一个 complex umbrella Change 统一治理，但必须逐 component
   保留 compatibility/test/rollback Gate，不能报告部分完成；#22 只接收治理 identity/checksum，
   不授权 migration。

平台 installer 只复制 versioned validator/catalog/schema/template，不创建项目 declaration、
凭据、service 或 timer。离线环境先验证官方 checksum/signature、SBOM/provenance 和 OCI digest，
再导入批准 mirror；production lock 不由自动 updater 修改。
