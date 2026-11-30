# GitHub Trending 交接

- 更新时间：2026-11-30（UTC+8）
- 项目：GitHub Trending，由 Mac mini 交接至新电脑
- 仓库及分支：[Larryxu001/github-trending](https://github.com/Larryxu001/github-trending)，`origin/main`
- Latest Commit（交接基准）：b42df55855a37743f5b75c938c4cb796ee71fd78
- 交接提交：`git log -1 --format=%H -- .handoff/CURRENT.md`
- 远程状态以现场 `git ls-remote origin refs/heads/main` 为准。Actions 会持续提交生产数据，远程可能继续前移。

## 当前状态

- 采集、报告生成和飞书推送在 GitHub Actions 运行。Cloudflare Worker 提供备用触发、收藏、访问验证和自有域名服务。关闭旧电脑不影响这些云端任务。
- 每 3 小时采集一次，08:00（UTC+8）开始发送到期日报、周一精选周报和月末精选月报。以 `report_jobs.py` 的当前守卫为准，旧运行手册中的 09:00 属于历史说明。
- 11 月 29 日完成稳定性修复。Pages 查询遇到短暂 404 时继续等待原部署，新的 Pages 部署排队。GitHub 网络错误有退避重试，重复调度会复用同一 UTC 时段的采集结果。
- 项目归档使用 `reports_web/`，收藏真源是 `saved.json`，飞书回执、冻结报告和去重状态保存在 `deliveries.json`、`pushed.json`、`last_push.json`。
- 保留发送前的公开页面检查及卡片回执。发送结果不确定时先核对飞书，勿清空状态或绕过去重直接推送。

## 新电脑接手

1. 登录 GitHub 并克隆 `https://github.com/Larryxu001/github-trending.git`，检出 `main`。若已有工作副本，先检查本地修改，再用 `git pull --ff-only origin main` 同步。
2. 在 Codex 打开仓库并读本文件。需要排查时读 `README.md`、`RUNBOOK.md`，自有域名见 `docs/custom-domain.md`，飞书导入见 `docs/feishu-import.md`。
3. 本地开发使用 Python（Actions 为 3.12）和 Node.js。运行 `python3 -m unittest discover -s tests -q` 和 `node --test workers/save/worker.test.mjs tests/page_access.test.mjs`。
4. 仅在需要手动管理 Actions 时登录 GitHub CLI。仅在需要维护 Worker 时重新登录 Cloudflare Wrangler，参见 `workers/save/README.md`。日常云端运行继续使用 GitHub Actions 和 Cloudflare 已配置的凭据。

## 云端与本机配置

- GitHub Actions 使用 `FEISHU_WEBHOOK`、`DEEPSEEK_API_KEY`，工作流自动注入 `GH_TOKEN`。
- Cloudflare Worker 使用既有 `GH_PAT`、`SAVE_KEY` 和飞书配置。访问密码、CLI 登录及本机私有配置应通过各自的安全渠道获取。
- 本机未跟踪文件 `.github/workflows/import 2.yml`、`import_project 2.py`、`workers/save/imports 2.js` 未纳入交接提交。生产入口分别是同目录中不带“ 2”的已跟踪文件。
- 本机 `.local/`、`.wrangler/` 保留在原设备，交接不含本地密码、凭据缓存和调试日志。

## 验证

- 2026-11-30：在从 GitHub 新克隆的基准提交上通过 36 项 Python 测试和 28 项 Node.js 测试。
- GitHub 生产回执显示 11 月 30 日日报、周报和月报分别于 08:01、08:02、08:03（UTC+8）完成。自有域名的 `/api/health` 返回正常。
- 验证没有重新发送报告或重新部署 Cloudflare Worker。
